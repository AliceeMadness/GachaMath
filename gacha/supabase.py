"""Cuentas en Supabase Auth (opcional).

Con SUPABASE_URL y SUPABASE_SECRET_KEY, Supabase guarda los usuarios y las
contraseñas. Solo este servidor habla con Supabase: el navegador nunca ve la clave.
"""
import ipaddress
import json
import os
import secrets
import urllib.error
import urllib.request
from urllib.parse import urlsplit

from .errors import GameError

# Supabase identifica las cuentas por correo. Este dominio está reservado para uso
# interno, así que no existe ningún buzón y nunca se envía nada.
EMAIL_DOMAIN = "gachamath.internal"


class NoRedirect(urllib.request.HTTPRedirectHandler):
    """Una redirección reenviaría la clave secreta a otro servidor."""
    def redirect_request(self, *args):
        return None


OPENER = urllib.request.build_opener(NoRedirect)


def config():
    url = os.environ.get("SUPABASE_URL", "").strip().rstrip("/")
    key = os.environ.get("SUPABASE_SECRET_KEY", "").strip()
    if not url and not key:
        return None
    if not url or not key:
        raise SystemExit("Supabase a medias: hacen falta SUPABASE_URL y SUPABASE_SECRET_KEY en el archivo .env.")
    parts = urlsplit(url)
    if parts.path or not parts.hostname or (parts.scheme != "https" and parts.hostname not in ("localhost", "127.0.0.1")):
        raise SystemExit("SUPABASE_URL debe tener la forma https://tu-proyecto.supabase.co, sin nada detrás.")
    if not key.startswith("sb_secret_"):
        raise SystemExit("SUPABASE_SECRET_KEY debe ser la clave secreta, la que empieza por sb_secret_.")
    return url, key


def enabled():
    return config() is not None


def call(method, path, body=None, ip=None):
    url, key = config()
    # Con «IP address forwarding» activado, los límites de Supabase cuentan por jugador.
    headers = {"apikey": key, "Content-Type": "application/json", "User-Agent": "python-server/1.0"}
    try:
        headers["Sb-Forwarded-For"] = str(ipaddress.ip_address(ip))
    except ValueError:
        pass
    data = None if body is None else json.dumps(body).encode()
    request = urllib.request.Request(url + "/auth/v1/" + path, data, headers, method=method)
    try:
        with OPENER.open(request, timeout=12) as res:
            status, raw = res.status, res.read()
    except urllib.error.HTTPError as e:
        status, raw = e.code, e.read()
    except OSError as e:
        print("Supabase no responde:", e, flush=True)
        raise GameError("El servicio de cuentas no responde. Prueba dentro de un momento.", 503)
    try:
        out = json.loads(raw or b"{}")
    except ValueError:
        out = {}
    return status, out if isinstance(out, dict) else {}


def fail(status, out):
    code = out.get("error_code") or out.get("code")
    if code in ("email_exists", "user_already_exists"):
        raise GameError("Ese nombre de usuario ya está cogido.", 409)
    if code == "weak_password":
        raise GameError("Esa contraseña es demasiado fácil. Elige otra más larga.")
    if status == 429:
        raise GameError("Demasiados intentos. Prueba dentro de unos minutos.", 429)
    # El motivo se queda en la consola del servidor; al jugador no le sirve.
    print(f"Supabase ha respondido {status}: {code} {out.get('msg') or out.get('message') or ''}", flush=True)
    raise GameError("El servicio de cuentas ha fallado. Prueba dentro de un momento.", 503)


def email(name):
    return f"{name.lower()}@{EMAIL_DOMAIN}"


def create(name, password, ip=None):
    # app_metadata solo lo puede escribir el servidor; user_metadata lo puede cambiar el propio usuario.
    status, out = call("POST", "admin/users", {"email": email(name), "password": password, "email_confirm": True,
                                               "app_metadata": {"username": name}}, ip)
    if status not in (200, 201) or not out.get("id"):
        fail(status, out)
    return out["id"]


def login(name, password, ip=None):
    """(id, nombre) si la contraseña es correcta; None si no lo es."""
    status, out = call("POST", "token?grant_type=password", {"email": email(name), "password": password}, ip)
    if status == 200 and out.get("user", {}).get("id"):
        user = out["user"]
        return user["id"], (user.get("app_metadata") or {}).get("username") or name
    if (out.get("error_code") or out.get("code")) == "invalid_credentials":
        return None
    fail(status, out)


def set_password(user_id, password):
    status, out = call("PUT", f"admin/users/{user_id}", {"password": password})
    if status != 200:
        fail(status, out)


def delete(user_id):
    status, out = call("DELETE", f"admin/users/{user_id}")
    if status not in (200, 204):
        fail(status, out)


def check():
    """Crea una cuenta de prueba, entra con ella y la borra."""
    if not enabled():
        raise SystemExit("No hay datos de Supabase. Copia .env.example como .env y rellénalo.")
    name, password = "prueba_" + secrets.token_hex(4), secrets.token_urlsafe(16)
    try:
        uid = create(name, password)
        print("1/4 Cuenta de prueba creada")
        try:
            if login(name, password) != (uid, name):
                raise GameError("Supabase no ha dejado entrar con la cuenta de prueba.")
            print("2/4 Entrar con la contraseña correcta funciona")
            if login(name, password + "x"):
                raise GameError("Supabase ha aceptado una contraseña incorrecta.")
            print("3/4 Una contraseña incorrecta se rechaza")
        finally:
            delete(uid)
        print("4/4 Cuenta de prueba borrada\nSupabase está listo.")
    except GameError as e:
        raise SystemExit(f"Ha fallado: {e}")
