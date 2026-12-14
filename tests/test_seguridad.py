"""Intentos de hacer trampas, por HTTP contra un servidor de verdad y con un Supabase simulado."""
import http.client
import json
import os
import sys
import tempfile
import threading
import unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from wsgiref.simple_server import make_server

TMP = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
DB = os.environ["GACHAMATH_DB"] = str(Path(TMP.name) / "s.db")
# Vacías, para que un .env real no haga que las pruebas toquen tu proyecto.
os.environ["SUPABASE_URL"] = os.environ["SUPABASE_SECRET_KEY"] = ""
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import app
from gacha import accounts, game, supabase
from gacha.cards import BY_ID, BY_RARITY, CARDS, DETAILS

PW = "contraseña1"
KEY = "sb_secret_prueba"


class FakeSupabase(BaseHTTPRequestHandler):
    """Lo justo de la API de Supabase Auth, según su documentación."""
    users, down = {}, False

    def log_message(self, *args):
        pass

    def reply(self, status, data):
        raw = json.dumps(data).encode()
        self.send_response(status)
        self.send_header("Content-Length", str(len(raw)))
        self.end_headers()
        self.wfile.write(raw)

    def handle_any(self):
        body = json.loads(self.rfile.read(int(self.headers.get("Content-Length") or 0)) or b"{}")
        users = FakeSupabase.users
        if FakeSupabase.down:
            return self.reply(500, {"error_code": "unexpected_failure"})
        if self.headers.get("apikey") != KEY:
            return self.reply(401, {"message": "Invalid API key"})
        if self.command == "POST" and self.path == "/auth/v1/admin/users":
            if any(u["email"] == body["email"] for u in users.values()):
                return self.reply(422, {"error_code": "email_exists"})
            uid = f"id-{len(users) + 1}"
            users[uid] = {"id": uid, **body}
            return self.reply(200, {"id": uid})
        if self.path.startswith("/auth/v1/token"):
            for u in users.values():
                if (u["email"], u["password"]) == (body["email"], body["password"]):
                    return self.reply(200, {"user": {"id": u["id"], "app_metadata": u["app_metadata"]}})
            return self.reply(400, {"error_code": "invalid_credentials"})
        uid = self.path.rsplit("/", 1)[1]
        if self.command == "PUT":
            users[uid].update(body)
        else:
            del users[uid]
        self.reply(200, {})

    do_POST = do_PUT = do_DELETE = handle_any


def serve(server):
    threading.Thread(target=server.serve_forever, daemon=True).start()
    return server.server_address[1]


class Client:
    def __init__(self):
        self.cookie = ""

    def __call__(self, method, path, body=None, **headers):
        c = http.client.HTTPConnection("127.0.0.1", PORT, timeout=20)
        if body is not None and not isinstance(body, str):
            body = json.dumps(body)
        c.request(method, "/api/" + path, body, {"Content-Type": "application/json", "Cookie": self.cookie, **headers})
        res = c.getresponse()
        data = json.loads(res.read())
        if res.getheader("Set-Cookie"):
            self.cookie = res.getheader("Set-Cookie").split(";")[0]
        c.close()
        return res.status, data


class SecurityTest(unittest.TestCase):
    def setUp(self):
        for limiter in (app.REQUESTS, app.LOGIN_NAME, app.LOGIN_IP, app.REGISTER_TRIES, app.REGISTERS):
            limiter.hits.clear()
        self.db = game.connect(DB)
        for table in ("trade_items", "trades", "sessions", "owned", "pulled", "progress", "claims", "users"):
            self.db.execute(f"DELETE FROM {table}")
        FakeSupabase.users, FakeSupabase.down = {}, False
        os.environ["SUPABASE_URL"] = os.environ["SUPABASE_SECRET_KEY"] = ""

    def tearDown(self):
        self.db.close()

    def use_supabase(self):
        os.environ.update(SUPABASE_URL=f"http://127.0.0.1:{FAKE_PORT}", SUPABASE_SECRET_KEY=KEY)

    def join(self, name):
        c = Client()
        self.assertEqual(c("POST", "register", {"name": name, "password": PW})[0], 200)
        return c

    def veteran(self, name):
        c = self.join(name)
        self.db.execute("UPDATE users SET created=0, opened=500 WHERE name=?", (name,))
        return c

    def grant(self, name, card, n=1):
        uid = self.db.execute("SELECT id FROM users WHERE name=?", (name,)).fetchone()["id"]
        for _ in range(n):
            game.add_card(self.db, uid, card, False, 1)

    def test_el_cliente_no_decide_nada(self):
        ana = self.join("ana")
        extra = {"packs": 999, "cards": [BY_RARITY["legendary"][0]], "rarity": "legendary", "now": 9**12, "id": 1,
                 "pack": {"packs": 999}, "user": 1, "seed": 1}
        status, out = ana("POST", "open", extra)
        self.assertEqual((status, len(out["cards"]), out["pack"]["packs"]), (200, 5, 9))
        for path in ("me", "player", "packs", "cards", "owned"):
            self.assertIn(ana("POST", path, {"packs": 999, "owned": []})[0], (404, 405))
            self.assertIn(ana("PUT", path, {"packs": 999})[0], (404, 405))
        ana("POST", "register", {"name": "eva", "password": PW, "packs": 999, "score": 10**9, "created": 0})
        self.assertEqual(ana("GET", "me")[1]["pack"]["packs"], 10)

    def test_peticiones_simultaneas_no_regalan_sobres(self):
        ana, ok = self.join("ana"), []
        threads = [threading.Thread(target=lambda: ok.append(ana("POST", "open", {})[0])) for _ in range(40)]
        for t in threads:
            t.start()
        for t in threads:
            t.join()
        self.assertEqual((ok.count(200), ok.count(409)), (10, 30))
        got = []
        threads = [threading.Thread(target=lambda: got.append(ana("POST", "claim", {"id": "d-open"})[0])) for _ in range(20)]
        for t in threads:
            t.start()
        for t in threads:
            t.join()
        self.assertEqual(got.count(200), 1)
        self.assertEqual(ana("GET", "me")[1]["pack"]["packs"], 3)

    def test_sesion_falsa(self):
        self.join("ana")
        for cookie in ("gm_session=1", "gm_session=' OR 1=1 --", "gm_session=", "user=1; name=ana"):
            c = Client()
            c.cookie = cookie
            self.assertEqual(c("POST", "open", {})[0], 401)
        stored = self.db.execute("SELECT token FROM sessions").fetchone()["token"]
        c = Client()  # ni siquiera con una copia de la base de datos
        c.cookie = "gm_session=" + stored
        self.assertEqual(c("GET", "me")[0], 401)

    def test_misiones_sin_terminar(self):
        ana = self.join("ana")
        for q in [q["id"] for q in ana("GET", "quests")[1]["quests"]] + ["x", None, [1], "m-50' OR 1=1"]:
            self.assertIn(ana("POST", "claim", {"id": q, "n": 999, "done": True})[0], (404, 409))

    def test_cuentas_nuevas_no_intercambian(self):
        ana, blas = self.join("ana"), self.join("blas")
        a, b = ana("POST", "open", {})[1]["cards"][0], blas("POST", "open", {})[1]["cards"][0]
        pick = lambda c: [{"id": c["id"], "holo": c["holo"]}]
        self.assertEqual(ana("POST", "trade", {"to": "blas", "give": pick(a), "want": pick(b)})[0], 403 if
                         BY_ID[a["id"]]["rarity"] == BY_ID[b["id"]]["rarity"] and a["holo"] == b["holo"] else 400)
        common = BY_RARITY["common"]
        self.grant("ana", common[0]), self.grant("blas", common[1])
        deal = {"to": "blas", "give": [{"id": common[0]}], "want": [{"id": common[1]}]}
        self.assertEqual(ana("POST", "trade", deal)[0], 403)
        self.db.execute("UPDATE users SET created=0, opened=500 WHERE name='ana'")
        self.assertEqual(ana("POST", "trade", deal)[0], 403)  # los dos han de cumplir

    def test_intercambio_descompensado_y_limite_diario(self):
        ana, blas = self.veteran("ana"), self.veteran("blas")
        legend, common = BY_RARITY["legendary"][0], BY_RARITY["common"]
        self.grant("ana", legend), self.grant("ana", common[0], 9), self.grant("blas", common[1], 9)
        item = lambda c: [{"id": c}]
        self.assertEqual(ana("POST", "trade", {"to": "blas", "give": item(legend), "want": item(common[1])})[0], 400)
        for expected in [200] * 5 + [409]:
            status, out = ana("POST", "trade", {"to": "blas", "give": item(common[0]), "want": item(common[1])})
            self.assertEqual(status, expected)
            if status == 200:
                self.assertEqual(blas("POST", "trade/answer", {"id": out["id"], "accept": True})[0], 200)

    def test_una_legendary_no_da_premio_a_quien_la_recibe(self):
        ana = self.veteran("ana")
        self.grant("ana", BY_RARITY["legendary"][0])
        self.assertEqual(ana("POST", "claim", {"id": "m-legend"})[0], 409)

    def test_tercero_no_responde_intercambios(self):
        ana, _, eva = self.veteran("ana"), self.veteran("blas"), self.veteran("eva")
        common = BY_RARITY["common"]
        self.grant("ana", common[0]), self.grant("blas", common[1])
        tid = ana("POST", "trade", {"to": "blas", "give": [{"id": common[0]}], "want": [{"id": common[1]}]})[1]["id"]
        self.assertEqual(eva("POST", "trade/answer", {"id": tid, "accept": True})[0], 404)
        self.assertEqual(ana("POST", "trade/answer", {"id": tid, "accept": True})[0], 403)

    def test_limites(self):
        self.join("ana")
        wrong, out = Client(), []
        threads = [threading.Thread(target=lambda: out.append(wrong("POST", "login", {"name": "ana", "password": "x"})[0]))
                   for _ in range(25)]
        for t in threads:
            t.start()
        for t in threads:
            t.join()
        self.assertEqual((out.count(401), out.count(429)), (10, 15))
        made = [Client()("POST", "register", {"name": f"bot_{i}", "password": PW})[0] for i in range(12)]
        self.assertEqual((made.count(200), made.count(429)), (9, 3))  # con ana son diez
        for _ in range(300):
            last = wrong("GET", "cards-no")[0]
        self.assertEqual(last, 429)

    def test_entradas_raras(self):
        ana = self.veteran("ana")
        for path, body in (("open", "[" * 9000), ("open", "[]"), ("trade", '{"to":"\\ud800","give":[],"want":[]}'),
                           ("trade", '{"to":{},"give":"x"}'), ("trade", {"to": "ana", "give": [{"id": [1]}], "want": [1]}),
                           ("login", '{"name":"\\ud800","password":"\\ud800"}'), ("password", {"old": 1, "new": None}),
                           ("trade/answer", {"id": -1, "accept": True}), ("trade/answer", {"id": "1e999"})):
            self.assertIn(ana("POST", path, body)[0], (400, 401, 403, 404), (path, body))
        self.assertEqual(ana("POST", "open", "x=1", **{"Content-Type": "application/x-www-form-urlencoded"})[0], 415)

    # -------------------------------------------------------------- Supabase

    def test_supabase(self):
        self.use_supabase()
        ana = self.join("Ana")
        user = self.db.execute("SELECT * FROM users").fetchone()
        self.assertEqual((user["pw"], user["sb"]), ("", "id-1"))  # la contraseña no se queda aquí
        self.assertEqual(ana("GET", "me")[1]["pack"]["packs"], 10)
        self.assertNotIn("sb", ana("GET", "player?name=ana")[1])
        self.assertEqual(Client()("POST", "register", {"name": "ANA", "password": PW})[0], 409)
        self.assertEqual(Client()("POST", "login", {"name": "ana", "password": "otra cosa"})[0], 401)
        self.assertEqual(Client()("POST", "login", {"name": "ana@x.com", "password": PW})[0], 401)
        self.assertEqual(Client()("POST", "login", {"name": "aNa", "password": PW})[0], 200)
        self.assertEqual(ana("POST", "password", {"old": "mala", "new": "contraseña2"})[0], 403)
        self.assertEqual(ana("POST", "password", {"old": PW, "new": "contraseña2"})[0], 200)
        self.assertEqual(Client()("POST", "login", {"name": "ana", "password": PW})[0], 401)
        self.assertEqual(Client()("POST", "login", {"name": "ana", "password": "contraseña2"})[0], 200)
        # Con Supabase apagado, una cuenta suya no queda abierta en local.
        os.environ["SUPABASE_URL"] = os.environ["SUPABASE_SECRET_KEY"] = ""
        self.assertEqual(Client()("POST", "login", {"name": "ana", "password": ""})[0], 401)

    def test_supabase_pasa_las_cuentas_locales(self):
        self.join("ana")("POST", "open", {})
        self.use_supabase()
        self.assertEqual(Client()("POST", "login", {"name": "ana", "password": "mala mala"})[0], 401)
        self.assertEqual(FakeSupabase.users, {})
        status, me = Client()("POST", "login", {"name": "ana", "password": PW})
        self.assertEqual((status, me["total"]), (200, 5))
        self.assertEqual(Client()("POST", "login", {"name": "ana", "password": PW})[1]["total"], 5)
        self.assertEqual(self.db.execute("SELECT pw,sb FROM users").fetchone()["sb"], "id-1")

    def test_supabase_caido_o_mal_configurado(self):
        self.use_supabase()
        self.join("ana")
        FakeSupabase.down = True
        self.assertEqual(Client()("POST", "login", {"name": "ana", "password": PW})[0], 503)
        self.assertEqual(Client()("POST", "register", {"name": "blas", "password": PW})[0], 503)
        self.assertEqual(self.db.execute("SELECT COUNT(*) FROM users").fetchone()[0], 1)
        for url, key in (("https://x.supabase.co", "sb_publishable_x"), ("http://x.supabase.co", KEY),
                         ("https://x.supabase.co/rest/v1", KEY), ("https://x.supabase.co", "")):
            os.environ.update(SUPABASE_URL=url, SUPABASE_SECRET_KEY=key)
            with self.assertRaises(SystemExit):
                supabase.config()

    def test_todas_las_cartas_tienen_explicacion(self):
        self.assertEqual([c["id"] for c in CARDS if len(DETAILS.get(c["id"], {}).get("text", "")) < 200], [])


PORT = serve(make_server("127.0.0.1", 0, app.application, app.Server, app.QuietHandler))
FAKE_PORT = serve(ThreadingHTTPServer(("127.0.0.1", 0), FakeSupabase))

if __name__ == "__main__":
    unittest.main()
