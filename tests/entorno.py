"""Imita Supabase en local: un Postgres de verdad con las reglas instaladas y un servidor
con lo justo de las API de cuentas (Auth) y de funciones (PostgREST).

    pip install pgserver "psycopg[binary]"
    python tests/entorno.py      # abre la web en http://localhost:8200 con datos de prueba
"""
import json
import re
import secrets
import sys
import tempfile
import threading
import uuid
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import pgserver
import psycopg

ROOT = Path(__file__).resolve().parent.parent
SQL = (ROOT / "supabase" / "instalar.sql").read_text("utf8")
KEY = "sb_publishable_prueba"
# Lo que Supabase trae ya hecho, incluidos los permisos que da por defecto a las funciones nuevas.
BASE = """
create role anon; create role authenticated; create role service_role;
create schema auth;
create table auth.users(id uuid primary key, email text unique, raw_user_meta_data jsonb, raw_app_meta_data jsonb, pw text);
create function auth.uid() returns uuid language sql stable as
  $$ select nullif(current_setting('request.jwt.claim.sub', true), '')::uuid $$;
grant usage on schema public, auth to anon, authenticated;
alter default privileges in schema public grant all on functions to anon, authenticated;
alter default privileges in schema public grant all on tables to anon, authenticated;
"""


class Entorno:
    def __init__(self):
        self.tmp = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
        self.pg = pgserver.get_server(self.tmp.name)
        self.dsn = self.pg.get_uri()
        with self.connect() as db:
            db.execute(BASE)
        self.install()
        self.tokens = {}

    def connect(self):
        return psycopg.connect(self.dsn, autocommit=True)

    def install(self):
        with self.connect() as db:
            db.execute(SQL)

    def sql(self, query, *args):
        with self.connect() as db:
            cur = db.execute(query, args or None)
            return cur.fetchall() if cur.description else None

    def signup(self, name, password="contraseña1", email=None, meta=None):
        uid = str(uuid.uuid4())
        self.sql("insert into auth.users values (%s, %s, %s, '{}', %s)", uid,
                 email or f"{name.lower()}@gachamath.internal", json.dumps(meta or {"username": name}), password)
        return uid

    def call(self, uid, fn, args=None):
        """Llama a una función como lo haría la web. Devuelve (estado, datos)."""
        with self.connect() as db:
            try:
                with db.transaction():
                    db.execute("select set_config('request.jwt.claim.sub', %s, true)", [uid or ""])
                    db.execute(f"set local role {'authenticated' if uid else 'anon'}")
                    if not re.fullmatch(r"\w+", fn) or not all(re.fullmatch(r"\w+", k) for k in args or {}):
                        return 400, {}
                    # PostgREST pasa los argumentos como JSON y Postgres los convierte al tipo de cada uno.
                    values = {k: json.dumps(v) if isinstance(v, (list, dict)) else v for k, v in (args or {}).items()}
                    params = ", ".join(f"{k} => {'%(' + k + ')s'}" for k in values)
                    return 200, db.execute(f"select public.{fn}({params})", values, prepare=False).fetchone()[0]
            except psycopg.Error as e:
                code = e.sqlstate or ""
                status = int(code[2:]) if re.fullmatch(r"PT\d{3}", code) else {"42501": 403 if uid else 401, "42883": 404}.get(code, 400)
                return status, {"code": "PGRST202" if code == "42883" else code, "message": e.diag.message_primary}

    def close(self):
        self.pg.cleanup()


def handler(env):
    class Handler(SimpleHTTPRequestHandler):
        def __init__(self, *args):
            super().__init__(*args, directory=str(ROOT / "docs"))

        def log_message(self, *args):
            pass

        def reply(self, status, data):
            raw = json.dumps(data).encode()
            self.send_response(status)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(raw)))
            self.end_headers()
            self.wfile.write(raw)

        def session(self, uid):
            access, refresh = secrets.token_hex(8), secrets.token_hex(8)
            env.tokens[access] = env.tokens[refresh] = uid
            self.reply(200, {"access_token": access, "refresh_token": refresh, "expires_in": 3600})

        def do_GET(self):
            # La web se sirve igual que en GitHub Pages, dentro de una carpeta.
            self.path = self.path.removeprefix("/GachaMath")
            if self.path.startswith("/js/config.js"):
                port = self.server.server_address[1]
                text = (ROOT / "docs/js/config.js").read_text("utf8")
                text = re.sub(r'(SUPABASE_URL = )".*"', rf'\1"http://localhost:{port}"', text)
                raw = re.sub(r'(SUPABASE_KEY = )".*"', rf'\1"{KEY}"', text).encode()
                self.send_response(200)
                self.send_header("Content-Type", "text/javascript")
                self.send_header("Content-Length", str(len(raw)))
                self.end_headers()
                return self.wfile.write(raw)
            super().do_GET()

        def do_POST(self):
            raw = self.rfile.read(int(self.headers.get("Content-Length") or 0))
            body = json.loads(raw or b"{}") or {}
            if self.headers.get("apikey") != KEY:
                return self.reply(401, {"message": "Invalid API key"})
            uid = env.tokens.get((self.headers.get("Authorization") or "").removeprefix("Bearer "))
            if self.path.startswith("/rest/v1/rpc/"):
                return self.reply(*env.call(uid, self.path.rsplit("/", 1)[1], body))
            if self.path == "/auth/v1/signup":
                try:
                    return self.session(env.signup(None, body["password"], body["email"], body.get("data")))
                except psycopg.errors.UniqueViolation:
                    return self.reply(422, {"error_code": "user_already_exists"})
            if self.path.endswith("grant_type=password"):
                row = env.sql("select id::text from auth.users where email = %s and pw = %s", body["email"], body["password"])
                return self.session(row[0][0]) if row else self.reply(400, {"error_code": "invalid_credentials"})
            if self.path.endswith("grant_type=refresh_token"):
                uid = env.tokens.pop(body["refresh_token"], None)
                return self.session(uid) if uid else self.reply(400, {"error_code": "refresh_token_not_found"})
            if self.path == "/auth/v1/user" and uid:
                env.sql("update auth.users set pw = %s where id = %s", body["password"], uid)
            self.reply(200, {})

        do_PUT = do_POST
    return Handler


def serve(env, port=0):
    server = ThreadingHTTPServer(("127.0.0.1", port), handler(env))
    threading.Thread(target=server.serve_forever, daemon=True).start()
    return server.server_address[1]


if __name__ == "__main__":
    env = Entorno()
    print(f"GachaMath de prueba en http://localhost:{serve(env, 8200)}/GachaMath/  (Ctrl+C para parar)", flush=True)
    try:
        threading.Event().wait()
    except KeyboardInterrupt:
        env.close()
        sys.exit()
