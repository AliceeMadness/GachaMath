"""GachaMath: servidor web. Ejecuta `python app.py` y abre http://localhost:8000

`application` es una app WSGI normal, así que también sirve con gunicorn,
waitress o PythonAnywhere.
"""
import gzip
import ipaddress
import json
import os
import socketserver
import sys
import threading
import time
import traceback
from http.cookies import CookieError, SimpleCookie
from pathlib import Path
from urllib.parse import parse_qs
from wsgiref.simple_server import WSGIRequestHandler, WSGIServer, make_server

from gacha import accounts, game, supabase
from gacha.cards import CARDS, DETAILS, FIELDS, RARITIES, TYPES

ROOT = Path(__file__).resolve().parent


def load_env(file):
    """Lee el archivo .env; las variables que ya existan en el sistema mandan."""
    if file.exists():
        for line in file.read_text("utf-8-sig").splitlines():
            name, eq, value = line.partition("=")
            if eq and not name.lstrip().startswith("#"):
                os.environ.setdefault(name.strip(), value.strip().strip("\"'"))


load_env(ROOT / ".env")
STATIC = (ROOT / "static").resolve()
DB = os.environ.get("GACHAMATH_DB", str(ROOT / "gachamath.db"))
# Actívalo solo si hay un proxy delante que escriba X-Forwarded-For y X-Forwarded-Proto.
TRUST_PROXY = os.environ.get("TRUST_PROXY") == "1"
MAX_BODY = 20_000
COOKIE = "gm_session"
MIME = {".html": "text/html; charset=utf-8", ".js": "text/javascript; charset=utf-8",
        ".css": "text/css; charset=utf-8", ".svg": "image/svg+xml", ".webp": "image/webp", ".woff2": "font/woff2"}
REASONS = {200: "OK", 304: "Not Modified", 400: "Bad Request", 401: "Unauthorized", 403: "Forbidden",
           404: "Not Found", 405: "Method Not Allowed", 409: "Conflict", 413: "Payload Too Large",
           415: "Unsupported Media Type", 429: "Too Many Requests", 500: "Internal Server Error",
           503: "Service Unavailable"}
SECURITY = [
    ("X-Content-Type-Options", "nosniff"), ("Referrer-Policy", "same-origin"),
    ("Content-Security-Policy", "default-src 'self'; style-src 'self' 'unsafe-inline'; img-src 'self' data:; "
                                "object-src 'none'; base-uri 'none'; form-action 'self'; frame-ancestors 'none'"),
]
CATALOG = gzip.compress(json.dumps({
    "cards": [{k: v for k, v in c.items() if k != "wiki"} for c in CARDS],
    "rarities": RARITIES, "fields": FIELDS, "types": TYPES,
    "rules": {"size": game.PACK_SIZE, "every": game.PACK_SECONDS, "max": game.PACK_MAX, "holo": game.HOLO_ODDS,
              "tradeMax": game.TRADE_MAX_CARDS, "tradeDays": game.TRADE_MIN_AGE // 86400,
              "tradeOpened": game.TRADE_MIN_OPENED, "tradeRatio": game.TRADE_MAX_RATIO, "tradeDaily": game.TRADE_MAX_DAILY,
              "holoMult": game.HOLO_MULT},
}, ensure_ascii=False).encode())

game.init(DB)
supabase.config()  # Si está mal escrito, se avisa al arrancar y no cuando alguien se registra.


class Limiter:
    """Límite de intentos en memoria por clave y ventana de tiempo."""

    def __init__(self, limit, seconds):
        self.limit, self.seconds, self.hits, self.lock = limit, seconds, {}, threading.Lock()

    def recent(self, key):
        return [t for t in self.hits.get(key, []) if t > time.time() - self.seconds]

    def take(self, key):
        """Comprueba y apunta de una vez: así cien peticiones a la vez no se cuelan todas."""
        with self.lock:
            recent = self.recent(key)
            if len(recent) >= self.limit:
                raise game.GameError("Demasiados intentos. Prueba dentro de unos minutos.", 429)
            if len(self.hits) > 5000:
                self.hits = {k: r for k in self.hits if (r := self.recent(k))}
            self.hits[key] = recent + [time.time()]

    def give_back(self, key):
        with self.lock:
            if self.hits.get(key):
                self.hits[key].pop()


REQUESTS = Limiter(300, 60)       # peticiones por IP
LOGIN_NAME = Limiter(10, 600)     # fallos por IP y usuario
LOGIN_IP = Limiter(60, 600)       # fallos por IP, para quien prueba muchos usuarios
REGISTER_TRIES = Limiter(30, 3600)
REGISTERS = Limiter(10, 24 * 3600)  # cuentas nuevas por IP


class Request:
    def __init__(self, env, db):
        self.env, self.db, self.cookies = env, db, []
        self.query = {k: v[0] for k, v in parse_qs(env.get("QUERY_STRING", "")).items()}
        try:
            jar = SimpleCookie(env.get("HTTP_COOKIE", ""))
        except CookieError:
            jar = {}
        self.token = jar[COOKIE].value if COOKIE in jar else None
        self.ip = env.get("REMOTE_ADDR", "")
        self.https = env.get("wsgi.url_scheme") == "https"
        if TRUST_PROXY:
            self.https = self.https or env.get("HTTP_X_FORWARDED_PROTO") == "https"
            if env.get("HTTP_X_FORWARDED_FOR"):
                self.ip = env["HTTP_X_FORWARDED_FOR"].split(",")[-1].strip()
        # Una casa con IPv6 tiene millones de direcciones: se cuenta la red entera.
        self.net = self.ip
        try:
            if ipaddress.ip_address(self.ip).version == 6:
                self.net = str(ipaddress.ip_network(self.ip + "/64", strict=False))
        except ValueError:
            pass

    def user(self):
        uid = game.session_user(self.db, self.token)
        if not uid:
            raise game.GameError("Inicia sesión para continuar.", 401)
        return uid

    def body(self):
        # Exigir JSON impide que un formulario de otra web envíe peticiones.
        if not self.env.get("CONTENT_TYPE", "").startswith("application/json"):
            raise game.GameError("Se esperaba JSON.", 415)
        try:
            size = int(self.env.get("CONTENT_LENGTH") or 0)
        except ValueError:
            size = 0
        if not 0 <= size <= MAX_BODY:
            raise game.GameError("Petición demasiado grande.", 413)
        try:
            data = json.loads(self.env["wsgi.input"].read(size) or b"{}")
        except (ValueError, RecursionError):
            data = None
        if not isinstance(data, dict):
            raise game.GameError("JSON no válido.")
        return data

    def set_session(self, token):
        age = game.SESSION_SECONDS if token else 0
        self.cookies.append(("Set-Cookie", f"{COOKIE}={token}; Path=/; Max-Age={age}; HttpOnly; SameSite=Lax"
                                           + ("; Secure" if self.https else "")))


def as_int(value, default=0):
    try:
        return max(-2**53, min(2**53, int(value)))
    except (TypeError, ValueError, OverflowError):
        return default


def api_register(r, data):
    REGISTER_TRIES.take(r.net)
    REGISTERS.take(r.net)
    try:
        uid = accounts.register(r.db, data.get("name"), data.get("password"), r.ip)
    except BaseException:
        REGISTERS.give_back(r.net)
        raise
    r.set_session(game.new_session(r.db, uid))
    return game.me(r.db, uid)


def api_login(r, data):
    name = str(data.get("name", ""))[:40]
    key = (r.net, name.lower())
    LOGIN_NAME.take(key)
    LOGIN_IP.take(r.net)
    uid = accounts.login(r.db, name, data.get("password", ""), r.ip)
    LOGIN_NAME.give_back(key)
    LOGIN_IP.give_back(r.net)
    r.set_session(game.new_session(r.db, uid))
    return game.me(r.db, uid)


def api_logout(r, data):
    if r.token:
        game.end_session(r.db, r.token)
    r.set_session("")
    return {}


def api_password(r, data):
    uid = r.user()
    key = (r.net, uid)
    LOGIN_NAME.take(key)
    try:
        accounts.change_password(r.db, uid, data.get("old", ""), data.get("new"), r.ip)
    except game.GameError as e:
        if e.status != 403:
            LOGIN_NAME.give_back(key)
        raise
    LOGIN_NAME.give_back(key)
    r.set_session(game.new_session(r.db, uid))
    return {}


def api_player(r):
    user = game.find_user(r.db, r.query.get("name", ""))
    return {**game.public_user(r.db, user), "owned": game.collection(r.db, user["id"])}


def api_card(r):
    detail = DETAILS.get(r.query.get("id"))
    if not detail:
        raise game.GameError("Esa carta no tiene explicación.", 404)
    return detail


GET = {
    "card": api_card,
    "me": lambda r: game.me(r.db, r.user()),
    "player": api_player,
    "leaderboard": lambda r: game.leaderboard(r.db, as_int(r.query.get("page"), 1), r.query.get("q", "").strip()),
    "quests": lambda r: game.quests(r.db, r.user()),
    "trades": lambda r: game.trades(r.db, r.user()),
}
POST = {
    "register": api_register, "login": api_login, "logout": api_logout, "password": api_password,
    "open": lambda r, d: game.open_pack(r.db, r.user()),
    "claim": lambda r, d: game.claim(r.db, r.user(), d.get("id")),
    "trade": lambda r, d: game.propose_trade(r.db, r.user(), d.get("to", ""), d.get("give"), d.get("want")),
    "trade/answer": lambda r, d: game.answer_trade(r.db, r.user(), as_int(d.get("id")), d.get("accept") is True),
}


def api(env, name):
    method = env["REQUEST_METHOD"]
    json_type = ("Content-Type", "application/json; charset=utf-8")
    if name == "cards" and method == "GET":
        return 200, CATALOG, [json_type, ("Content-Encoding", "gzip"), ("Cache-Control", "no-cache")]
    db = game.connect(DB)
    request = Request(env, db)
    try:
        REQUESTS.take(request.net)
        if method == "GET" and name in GET:
            status, data = 200, GET[name](request)
        elif method == "POST" and name in POST:
            status, data = 200, POST[name](request, request.body())
        else:
            status, data = (405 if name in GET or name in POST else 404), {"error": "Esa ruta no existe."}
    except game.GameError as e:
        status, data = e.status, {"error": str(e)}
    except UnicodeError:
        status, data = 400, {"error": "Hay caracteres que no son válidos."}
    except Exception:
        traceback.print_exc()
        status, data = 500, {"error": "Ha fallado el servidor. Vuelve a intentarlo."}
    finally:
        db.close()
    return status, json.dumps(data, ensure_ascii=False).encode(), [json_type, ("Cache-Control", "no-store")] + request.cookies


def static(env, path):
    missing = 404, "No encontrado".encode(), [("Content-Type", "text/plain; charset=utf-8")]
    try:
        # Cualquier otra ruta la resuelve el navegador, así que recibe index.html.
        file = (STATIC / path.removeprefix("/static/")).resolve() if path.startswith("/static/") else STATIC / "index.html"
        if not file.is_relative_to(STATIC) or file.suffix not in MIME or not file.is_file():
            return missing
    except (ValueError, OSError):
        return missing
    stat = file.stat()
    etag = f'"{stat.st_mtime_ns:x}-{stat.st_size:x}"'
    fixed = file.suffix in (".woff2", ".webp")
    headers = [("ETag", etag), ("Cache-Control", "public, max-age=604800" if fixed else "no-cache")]
    if env.get("HTTP_IF_NONE_MATCH") == etag:
        return 304, b"", headers
    return 200, file.read_bytes(), headers + [("Content-Type", MIME[file.suffix])]


def application(env, start_response):
    path = env.get("PATH_INFO", "/")
    if path.startswith("/api/"):
        status, body, headers = api(env, path[5:])
    else:
        status, body, headers = static(env, path)
    if env.get("wsgi.url_scheme") == "https" or (TRUST_PROXY and env.get("HTTP_X_FORWARDED_PROTO") == "https"):
        headers = headers + [("Strict-Transport-Security", "max-age=31536000")]
    start_response(f"{status} {REASONS[status]}", headers + SECURITY + [("Content-Length", str(len(body)))])
    return [b"" if env["REQUEST_METHOD"] == "HEAD" else body]


class Server(socketserver.ThreadingMixIn, WSGIServer):
    daemon_threads = True


class QuietHandler(WSGIRequestHandler):
    timeout = 20  # Corta a quien abre conexiones y no envía nada.

    def log_message(self, *args):
        pass


if __name__ == "__main__":
    if "--probar-supabase" in sys.argv:
        supabase.check()
        sys.exit()
    host, port = os.environ.get("HOST", "127.0.0.1"), int(os.environ.get("PORT", 8000))
    with make_server(host, port, application, Server, QuietHandler) as server:
        print(f"GachaMath en http://localhost:{port}  (Ctrl+C para parar)", flush=True)
        print("Cuentas en Supabase" if supabase.enabled() else "Cuentas en local (Supabase sin configurar)", flush=True)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass
