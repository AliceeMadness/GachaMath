"""Comprueba las reglas de supabase/instalar.sql, incluidos los intentos de hacer trampas.

    pip install pgserver "psycopg[binary]"
    python tests/test_reglas.py
"""
import sys
import threading
import unittest
from collections import Counter
from pathlib import Path

import psycopg

sys.path.insert(0, str(Path(__file__).resolve().parent))
from entorno import ROOT, Entorno

sys.path.insert(0, str(ROOT / "tools"))
import construir
import reglas
from cartas import BASE, BY_ID, BY_RARITY, CARDS, RARITIES, ULTRA

ENV = Entorno()
COMMON, LEGEND = BY_RARITY["common"], BY_RARITY["legendary"]
RANK = {r["id"]: i for i, r in enumerate(RARITIES)}


def item(*cards, holo=False):
    return [{"id": c, "holo": holo} for c in cards]


def at_once(n, job):
    out = []
    threads = [threading.Thread(target=lambda i=i: out.append(job(i))) for i in range(n)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()
    return out
PRIZE = {q[0]: q[-1] for q in reglas.DAILY + reglas.MILESTONES}


class Reglas(unittest.TestCase):
    def setUp(self):
        ENV.sql("delete from auth.users"), ENV.sql("delete from juego.puzles")
        self.ana, self.blas = ENV.signup("Ana"), ENV.signup("blas")

    def ok(self, uid, fn, **args):
        status, data = ENV.call(uid, fn, args)
        self.assertEqual(status, 200, data)
        return data

    def status(self, uid, fn, **args):
        return ENV.call(uid, fn, args)[0]

    def packs(self, uid=None):
        return self.ok(uid or self.ana, "gm_me")["pack"]

    def back(self, seconds, uid=None):
        """Hace como si hubieran pasado unos segundos."""
        ENV.sql("update juego.jugadores set tick = tick - %s where id = %s", seconds, uid or self.ana)

    def veterans(self):
        ENV.sql("update juego.jugadores set creado = 0, opened = 500")

    def grant(self, uid, card, n=1, h=0):
        for holo in [False] * n + [True] * h:
            ENV.sql("select juego.da_carta(%s, %s, %s, 1)", uid, card, holo)
        ENV.sql("select juego.recalcula(%s)", uid)

    def have(self, uid):
        return {c["id"]: (c["n"], c["h"]) for c in self.ok(uid, "gm_me")["owned"]}

    # ---------------------------------------------------------------- juego

    def test_catalogo(self):
        self.assertEqual(ENV.sql("select count(*) from juego.cartas where activa")[0][0], len(CARDS))
        self.assertEqual(construir.sql(), (ROOT / "supabase/instalar.sql").read_text("utf8"), "ejecuta tools/construir.py")

    def test_sobres_cada_cinco_minutos_hasta_veinte(self):
        self.assertEqual(self.packs()["packs"], 10)
        every = self.packs()["every"]  # 300, o 240 en fin de semana
        self.assertIn(every, (reglas.PACK_SECONDS, reglas.PACK_SECONDS_WEEKEND))
        self.back(every - 5)
        self.assertEqual(self.packs()["packs"], 10)
        self.assertLessEqual(self.packs()["next"], 5)
        self.back(5)
        self.assertEqual(self.packs()["packs"], 11)
        self.back(10**6)
        self.assertEqual((self.packs()["packs"], self.packs()["next"]), (20, None))
        out = self.ok(self.ana, "gm_open")
        every = out["pack"]["every"]
        self.assertEqual(out["pack"], {"packs": 19, "max": 20, "every": every, "next": every})

    def test_fin_de_semana(self):
        # 2026-12-12 fue sábado y 2026-12-14 lunes; a las 12:00 en España.
        sat, mon = 1797073200, 1797246000
        self.assertEqual(ENV.sql("select juego.intervalo(%s), juego.intervalo(%s)", sat, mon)[0],
                         (reglas.PACK_SECONDS_WEEKEND, reglas.PACK_SECONDS))
        # Cada sobre tarda lo que marque su comienzo: dos de sábado y uno de lunes.
        w, d = reglas.PACK_SECONDS_WEEKEND, reglas.PACK_SECONDS
        self.assertEqual(ENV.sql("select * from juego.acumula(0, %s, %s)", sat, sat + 2 * w + 1)[0], (2, sat + 2 * w))
        self.assertEqual(ENV.sql("select * from juego.acumula(0, %s, %s)", mon, mon + 2 * d - 1)[0], (1, mon + d))
        self.assertEqual(ENV.sql("select * from juego.acumula(15, %s, %s)", mon, mon + 10**6)[0], (20, mon + 10**6))

    def test_racha_diaria(self):
        def daily(expected):
            out = self.ok(self.ana, "gm_daily")
            self.assertEqual(out["reward"], expected)
            return out
        def yesterday(racha):
            ENV.sql("update juego.jugadores set racha = %s, racha_dia = juego.ahora() / 86400 - 1", racha)
        streak = lambda: self.ok(self.ana, "gm_me")["streak"]
        self.assertEqual(streak(), {"day": 0, "claimed": False, "reward": 1})
        daily(1)
        self.assertEqual(streak(), {"day": 1, "claimed": True, "reward": 2})
        self.assertEqual(self.status(self.ana, "gm_daily"), 409)
        self.assertEqual(self.packs()["packs"], 11)
        yesterday(1)
        self.assertEqual(streak(), {"day": 1, "claimed": False, "reward": 2})
        daily(2)
        yesterday(6)
        daily(7)
        yesterday(12)
        self.assertEqual(daily(reglas.STREAK_MAX)["day"], 13)
        ENV.sql("update juego.jugadores set racha = 5, racha_dia = juego.ahora() / 86400 - 2")
        self.assertEqual(streak(), {"day": 0, "claimed": False, "reward": 1})
        daily(1)
        ENV.sql("update juego.jugadores set racha_dia = -1")
        before = self.packs()["packs"]
        self.assertEqual(at_once(10, lambda i: self.status(self.ana, "gm_daily")).count(200), 1)
        self.assertEqual(self.packs()["packs"], before + 1)

    def test_abrir(self):
        have = Counter()
        for i in range(10):
            out = self.ok(self.ana, "gm_open")
            self.assertEqual(len(out["cards"]), 5)
            ranks = [RANK[BY_ID[c["id"]]["rarity"]] for c in out["cards"]]
            self.assertEqual(ranks, sorted(ranks))
            self.assertGreaterEqual(ranks[-1], 1)
            for c in out["cards"]:
                self.assertEqual(c["new"], c["id"] not in have)
                have[c["id"]] += 1
        status, error = ENV.call(self.ana, "gm_open")
        self.assertEqual((status, error["message"]), (409, "No te quedan sobres. Espera al siguiente."))
        me = self.ok(self.ana, "gm_me")
        self.assertEqual((me["opened"], me["total"], me["unique"], me["name"]), (10, 50, len(have), "Ana"))
        points = {r["id"]: r["points"] for r in RARITIES}
        score = sum(points[BY_ID[c["id"]]["rarity"]] * sum((reglas.HOLO_MULT if k <= c["h"] else 1) / k for k in range(1, c["n"] + c["h"] + 1))
                    for c in me["owned"])
        self.assertEqual(me["score"], int(score + 1e-6))

    def test_probabilidades(self):
        n = 40_000
        rows = ENV.sql("""select c.rareza, count(*), count(*) filter (where s.holo) from generate_series(1, %s) g
            cross join lateral (select * from juego.sortea(g * 0)) s join juego.cartas c on c.id = s.carta group by 1""", n)
        seen = {r: c for r, c, _ in rows}
        for r in RARITIES:
            self.assertAlmostEqual(seen.get(r["id"], 0) / n, r["odds"], delta=0.009)
        self.assertAlmostEqual(sum(h for *_, h in rows) / n, reglas.HOLO_ODDS, delta=0.006)
        self.assertGreater(ENV.sql("select count(distinct s.carta) from generate_series(1, 20000) g "
                                   "cross join lateral (select * from juego.sortea(g * 0)) s")[0][0], 1000)

    def test_puntuacion(self):
        for n, h, score in ((1, 0, 10), (2, 0, 15), (3, 0, 18), (1, 1, 10 * reglas.HOLO_MULT + 5)):
            ENV.sql("delete from juego.owned")
            self.grant(self.ana, COMMON[0], n, h)
            self.assertEqual(self.ok(self.ana, "gm_me")["score"], score)

    def test_misiones(self):
        self.assertEqual(self.status(self.ana, "gm_claim", p_id="d-open"), 409)
        for _ in range(5):
            self.ok(self.ana, "gm_open")
        self.assertEqual(self.ok(self.ana, "gm_claim", p_id="d-open"), {"reward": PRIZE["d-open"]})
        self.assertEqual(self.packs()["packs"], 5 + PRIZE["d-open"])
        self.assertEqual(self.status(self.ana, "gm_claim", p_id="d-open"), 409)
        ENV.sql("update juego.progreso set dia = dia - 1")
        ENV.sql("update juego.recogidas set dia = dia - 1")
        quest = next(q for q in self.ok(self.ana, "gm_quests")["quests"] if q["id"] == "d-open")
        self.assertEqual((quest["n"], quest["claimed"]), (0, False))
        for q in [q["id"] for q in self.ok(self.blas, "gm_quests")["quests"]] + ["x", None, "m-50' or 1=1"]:
            self.assertIn(self.status(self.blas, "gm_claim", p_id=q), (404, 409))

    def test_premios_pueden_pasar_del_maximo(self):
        self.back(10**6)
        ENV.sql("update juego.jugadores set opened = 100 where id = %s", self.ana)
        self.ok(self.ana, "gm_claim", p_id="m-100p")
        self.assertEqual((self.packs()["packs"], self.packs()["next"]), (20 + PRIZE["m-100p"], None))

    def test_clasificacion(self):
        self.grant(self.blas, LEGEND[0])
        board = self.ok(None, "gm_leaderboard")
        self.assertEqual([(r["rank"], r["name"]) for r in board["rows"]], [(1, "blas"), (2, "Ana")])
        found = self.ok(None, "gm_leaderboard", p_page=9, p_q="AN")
        self.assertEqual([(r["name"], r["rank"]) for r in found["rows"]], [("Ana", 2)])
        self.assertEqual(self.ok(None, "gm_leaderboard", p_page=1, p_q="%")["total"], 0)
        self.assertEqual(self.ok(None, "gm_player", p_name="BLAS")["rank"], 1)
        self.assertEqual(self.status(None, "gm_player", p_name="nadie"), 404)

    def test_sugerencias_de_nombres(self):
        carla, anabel = ENV.signup("Carla"), ENV.signup("anabel")
        self.grant(anabel, LEGEND[0])
        names = lambda q, uid=None: self.ok(uid or self.blas, "gm_names", p_q=q)
        self.assertEqual(names("a"), ["anabel", "Ana", "Carla"])  # primero los que empiezan por "a"
        self.assertEqual(names(" AN "), ["anabel", "Ana"])
        self.assertEqual(names("a", self.ana), ["anabel", "blas", "Carla"])  # tú no sales
        self.assertEqual((names(""), names("%"), names("_")), ([], [], []))
        self.assertEqual(self.status(None, "gm_names", p_q="a"), 401)

    def test_intercambio(self):
        self.veterans()
        x, y = BY_RARITY["ultrarare"][0], COMMON[1]  # valen parecido: la holo multiplica
        self.grant(self.ana, x, 1), self.grant(self.blas, y, 0, 1)
        deal = dict(p_to="BLAS", p_give=item(x), p_want=item(y, holo=True))
        first, second = self.ok(self.ana, "gm_trade", **deal)["id"], self.ok(self.ana, "gm_trade", **deal)["id"]
        self.assertEqual(self.status(self.ana, "gm_answer", p_id=first, p_accept=True), 403)
        seen = self.ok(self.blas, "gm_trades")[1]
        self.assertEqual((seen["mine"], seen["with"], seen["give"], seen["get"]), (False, "Ana", item(y, holo=True), item(x)))
        self.assertEqual(self.ok(self.blas, "gm_answer", p_id=first, p_accept=True), {"status": "accepted"})
        self.assertEqual((self.have(self.ana), self.have(self.blas)), ({y: (0, 1)}, {x: (1, 0)}))
        self.assertEqual(self.status(self.blas, "gm_answer", p_id=first, p_accept=True), 409)
        self.assertEqual(self.status(self.blas, "gm_answer", p_id=second, p_accept=True), 409)
        self.assertEqual(self.ok(self.ana, "gm_answer", p_id=second, p_accept=False), {"status": "cancelled"})
        self.assertEqual(self.status(self.blas, "gm_trade", p_to="ana", p_give=item(x, x), p_want=item(y, y, holo=True)), 409)
        self.assertEqual(self.ok(self.ana, "gm_me")["score"], 10 * reglas.HOLO_MULT)

    def test_un_intercambio_cada_tres_dias_con_la_misma_persona(self):
        self.veterans()
        carla = ENV.signup("Carla")
        self.veterans()
        x, y, z = COMMON[0], COMMON[1], COMMON[2]
        self.grant(self.ana, x, 3), self.grant(self.blas, y, 3), self.grant(carla, z, 3)
        pending = self.ok(self.ana, "gm_trade", p_to="blas", p_give=item(x), p_want=item(y))["id"]
        first = self.ok(self.ana, "gm_trade", p_to="blas", p_give=item(x), p_want=item(y))["id"]
        self.ok(self.blas, "gm_answer", p_id=first, p_accept=True)
        # Ni se puede proponer otro ni aceptar uno que ya estaba enviado, en ninguna dirección.
        self.assertEqual(self.status(self.blas, "gm_trade", p_to="ana", p_give=item(y), p_want=item(x)), 409)
        self.assertEqual(self.status(self.blas, "gm_answer", p_id=pending, p_accept=True), 409)
        # Con otra persona sí.
        self.ok(carla, "gm_answer", p_id=self.ok(self.ana, "gm_trade", p_to="carla", p_give=item(x), p_want=item(z))["id"], p_accept=True)
        ENV.sql("update juego.trades set cerrado = cerrado - %s where status = 'accepted'", reglas.TRADE_PAIR_GAP - 3600)
        status, data = ENV.call(self.ana, "gm_trade", {"p_to": "blas", "p_give": item(x), "p_want": item(y)})
        self.assertEqual((status, "1 horas" in data["message"]), (409, True))
        ENV.sql("update juego.trades set cerrado = cerrado - 3601 where status = 'accepted'")
        self.assertEqual(self.ok(self.blas, "gm_answer", p_id=pending, p_accept=True), {"status": "accepted"})

    def test_reinstalar_conserva_las_colecciones(self):
        self.ok(self.ana, "gm_open")
        before = self.have(self.ana)
        ENV.install()
        self.assertEqual(self.have(self.ana), before)
        self.assertEqual(self.packs()["packs"], 9)

    def test_renombrar_conserva_la_carta(self):
        before, now = next(iter(construir.RENAMED.items()))
        self.grant(self.ana, before, 2, 1)
        ENV.install()
        self.assertEqual(self.have(self.ana), {now: (2, 1)})
        self.assertGreater(self.ok(self.ana, "gm_me")["score"], 0)

    # ---------------------------------------------------------------- trampas

    def test_nadie_toca_las_tablas(self):
        tables = [r[0] for r in ENV.sql("select tablename from pg_tables where schemaname = 'juego'")]
        self.assertEqual(len(tables), 14)
        with ENV.connect() as db:
            for role in ("anon", "authenticated"):
                db.execute(f"set role {role}")
                for t in tables:
                    for q in (f"select * from juego.{t}", f"delete from juego.{t}"):
                        with self.assertRaises(psycopg.errors.InsufficientPrivilege):
                            db.execute(q)
                for q in ("update juego.jugadores set packs = 999", "select juego.da_carta(null, 'x', true, 1)",
                          "select * from juego.sortea(5)"):
                    with self.assertRaises(psycopg.errors.InsufficientPrivilege):
                        db.execute(q)
                db.execute("reset role")

    def test_mensaje_en_la_propuesta(self):
        self.veterans()
        x, y = COMMON[0], COMMON[1]
        self.grant(self.ana, x), self.grant(self.blas, y)
        self.ok(self.ana, "gm_trade", p_to="blas", p_give=item(x), p_want=item(y), p_note="  Hola,\n\tte la cambio  ")
        self.ok(self.ana, "gm_trade", p_to="blas", p_give=item(x), p_want=item(y), p_note="   ")
        self.ok(self.ana, "gm_trade", p_to="blas", p_give=item(x), p_want=item(y))
        self.assertEqual(self.status(self.ana, "gm_trade", p_to="blas", p_give=item(x), p_want=item(y),
                                     p_note="a" * (reglas.NOTE_MAX + 1)), 400)
        notes = [t["note"] for t in self.ok(self.blas, "gm_trades")]
        self.assertEqual(sorted(notes, key=str), sorted(["Hola, te la cambio", None, None], key=str))

    def test_chat(self):
        self.assertEqual(self.ok(self.ana, "gm_chat"), [])
        self.assertEqual(self.ok(self.ana, "gm_me")["chat"], 0)
        self.ok(self.ana, "gm_say", p_text="  Hola <b>a todos</b>\n ")
        self.assertEqual(self.status(self.ana, "gm_say", p_text="otra"), 429)  # demasiado seguido
        self.ok(self.blas, "gm_say", p_text="¡Hola!")
        for bad in ("", "   ", "x" * (reglas.CHAT_MAX + 1)):
            self.assertEqual(self.status(self.blas, "gm_say", p_text=bad), 400)
        seen = self.ok(self.blas, "gm_chat")
        self.assertEqual([(m["name"], m["text"], m["mine"]) for m in seen], [("Ana", "Hola <b>a todos</b>", False), ("blas", "¡Hola!", True)])
        self.assertEqual(self.ok(self.ana, "gm_chat", p_after=seen[0]["id"]), [dict(seen[1], mine=False)])
        self.assertEqual(self.ok(self.ana, "gm_me")["chat"], seen[1]["id"])
        # Los viejos se borran al escribir y solo se ven los últimos.
        ENV.sql("update juego.chat set creado = creado - %s", reglas.CHAT_KEEP_DAYS * 86400 + 10)
        self.ok(self.ana, "gm_say", p_text="nuevo")
        self.assertEqual([m["text"] for m in self.ok(self.ana, "gm_chat")], ["nuevo"])
        ENV.sql("insert into juego.chat(jugador, texto, creado) select %s, 'm' || g, juego.ahora() from generate_series(1, %s) g",
                self.blas, reglas.CHAT_LIST + 5)
        last = self.ok(self.ana, "gm_chat")
        self.assertEqual((len(last), last[-1]["text"]), (reglas.CHAT_LIST, f"m{reglas.CHAT_LIST + 5}"))
        self.assertEqual((self.status(None, "gm_chat"), self.status(None, "gm_say", p_text="hola")), (401, 401))

    def test_lo_que_se_puede_llamar(self):
        rows = ENV.sql("""select p.proname, has_function_privilege('anon', p.oid, 'execute'),
            has_function_privilege('authenticated', p.oid, 'execute'), p.prosecdef, p.proconfig
            from pg_proc p join pg_namespace n on n.oid = p.pronamespace where n.nspname = 'public'""")
        self.assertEqual({r[0] for r in rows if r[1]}, {"gm_player", "gm_leaderboard"})
        self.assertEqual({r[0] for r in rows if r[2]}, {"gm_me", "gm_player", "gm_leaderboard", "gm_names", "gm_open", "gm_quests",
                                                        "gm_claim", "gm_daily", "gm_upgrade", "gm_upgrade_all", "gm_market", "gm_request",
                                                        "gm_unrequest", "gm_trade", "gm_answer", "gm_trades", "gm_chat", "gm_say",
                                                        "gm_games", "gm_chrono_round", "gm_chrono_answer", "gm_hilo_round",
                                                        "gm_hilo_answer", "gm_puzzle_start", "gm_puzzle_solve", "gm_puzzle_guess"})
        self.assertTrue(all(r[3] and r[4] == ['search_path=""'] for r in rows))
        self.assertFalse(any(a or b for a, b in ENV.sql("""select has_function_privilege('anon', p.oid, 'execute'),
            has_function_privilege('authenticated', p.oid, 'execute') from pg_proc p where pronamespace = 'juego'::regnamespace""")))

    # ---------------------------------------------------------------- minijuegos

    def year_of(self, card):
        return ENV.sql("select anio from juego.cartas where id = %s", card)[0][0]

    def late(self, game, seconds, uid=None):
        ENV.sql("update juego.partidas set empezada = empezada - %s where jugador = %s and juego = %s", seconds, uid or self.ana, game)

    def chrono(self, right=True):
        r = self.ok(self.ana, "gm_chrono_round")
        order = sorted(r["cards"], key=self.year_of)
        return self.ok(self.ana, "gm_chrono_answer", p_order=order if right else order[::-1])

    def test_cronologia(self):
        r = self.ok(self.ana, "gm_chrono_round")
        self.assertEqual(len(set(r["cards"])), reglas.CHRONO_CARDS)
        self.assertTrue(all(BY_ID[c]["rarity"] in ("ultrarare", "epic", "mythic", "legendary") for c in r["cards"]))
        years = sorted(self.year_of(c) for c in r["cards"])
        self.assertTrue(all(b - a >= reglas.GAME_GAP for a, b in zip(years, years[1:])))
        for bad in (None, [], r["cards"][:3], r["cards"][:3] + ["no-existe"], r["cards"] + r["cards"][:1]):
            self.assertEqual(self.status(self.ana, "gm_chrono_answer", p_order=bad), 400, bad)
        self.assertEqual(self.status(self.blas, "gm_chrono_answer", p_order=r["cards"]), 409)
        start = self.packs()["packs"]
        for i in range(1, reglas.CHRONO_GOAL + 1):
            a = self.chrono()
            self.assertEqual((a["ok"], a["streak"]), (True, i))
            # Una vez respondida no se puede volver a responder la misma ronda.
            self.assertEqual(self.status(self.ana, "gm_chrono_answer", p_order=a["order"]), 409)
        self.assertEqual((a["reward"], self.packs()["packs"]), (reglas.CHRONO_REWARD, start + reglas.CHRONO_REWARD))
        a = self.chrono(right=False)
        self.assertEqual((a["ok"], a["streak"], a["best"]), (False, reglas.CHRONO_GOAL, reglas.CHRONO_GOAL))
        # Sin límite: la racha vuelve a empezar y cada racha completa paga otra vez,
        # también al seguir (el doble de rondas, otro premio), pero no a medias.
        for i in range(2 * reglas.CHRONO_GOAL):
            a = self.chrono()
            self.assertEqual(a["reward"], reglas.CHRONO_REWARD if a["streak"] % reglas.CHRONO_GOAL == 0 else 0)
        self.assertEqual(self.packs()["packs"], start + 3 * reglas.CHRONO_REWARD)
        self.assertEqual(self.ok(self.ana, "gm_games")["chrono"]["best"], 2 * reglas.CHRONO_GOAL)

    def test_cronologia_fuera_de_tiempo_o_abandonada(self):
        self.chrono(), self.chrono()
        r = self.ok(self.ana, "gm_chrono_round")
        self.late("crono", reglas.CHRONO_SECONDS + 5)
        a = self.ok(self.ana, "gm_chrono_answer", p_order=sorted(r["cards"], key=self.year_of))
        self.assertEqual((a["ok"], a["late"], a["streak"]), (False, True, 2))
        self.assertEqual(self.ok(self.ana, "gm_chrono_round")["streak"], 0)
        self.chrono()
        # Pedir otra ronda sin responder la que hay es rendirse: la racha se pierde.
        self.ok(self.ana, "gm_chrono_round")
        self.assertEqual(self.ok(self.ana, "gm_chrono_round")["streak"], 0)

    def hilo(self, right=True):
        r = self.ok(self.ana, "gm_hilo_round")
        self.assertEqual(r["year"], self.year_of(r["a"]))
        newer = self.year_of(r["b"]) > r["year"]
        return r, self.ok(self.ana, "gm_hilo_answer", p_newer=newer if right else not newer)

    def test_mas_alto_o_mas_bajo(self):
        self.assertEqual(self.status(self.ana, "gm_hilo_answer", p_newer=True), 409)
        start, prev = self.packs()["packs"], None
        for i in range(1, reglas.HILO_GOAL + 1):
            r, a = self.hilo()
            self.assertEqual((a["ok"], a["streak"], a["year"]), (True, i, self.year_of(r["b"])))
            self.assertTrue(abs(a["year"] - r["year"]) >= reglas.GAME_GAP)
            if prev:
                self.assertEqual(r["a"], prev)  # la carta nueva pasa a ser la de referencia
            prev = r["b"]
        self.assertEqual((a["reward"], self.packs()["packs"]), (reglas.HILO_REWARD, start + reglas.HILO_REWARD))
        self.assertEqual(self.status(self.ana, "gm_hilo_answer", p_newer=True), 409)
        self.ok(self.ana, "gm_hilo_round")
        self.assertEqual(self.status(self.ana, "gm_hilo_answer", p_newer=None), 400)
        self.late("hilo", reglas.HILO_SECONDS + 5)
        a = self.ok(self.ana, "gm_hilo_answer", p_newer=True)
        self.assertEqual((a["ok"], a["late"], a["best"]), (False, True, reglas.HILO_GOAL))
        r, a = self.hilo(right=False)
        self.assertEqual((r["streak"], a["ok"], a["streak"]), (0, False, 0))
        for i in range(reglas.HILO_GOAL):
            r, a = self.hilo()
        self.assertEqual((a["streak"], a["reward"]), (reglas.HILO_GOAL, reglas.HILO_REWARD))

    gauss = next(c["id"] for c in CARDS if c["name"] == "Carl Friedrich Gauss")

    def puzzle(self):
        others = [c["id"] for c in CARDS if c["type"] == "matematicos" and c["id"] != self.gauss][:2]
        anem = next(c["id"] for c in CARDS if c["type"] == "anem")
        for token, card in (("abc123", self.gauss), ("t1", others[0]), ("t2", others[1]), ("t3", anem)):
            ENV.sql("insert into juego.puzles values (%s, %s) on conflict do nothing", token, card)
        r = self.ok(self.ana, "gm_puzzle_start")
        while r["image"] != "abc123":  # la que se va a adivinar es la de Gauss
            r = self.ok(self.ana, "gm_puzzle_start")
        self.assertEqual((r["side"], sorted(r["pieces"])), (reglas.PUZZLE_SIDE, list(range(reglas.PUZZLE_SIDE ** 2))))
        p, swaps = list(r["pieces"]), []
        for i in range(len(p)):
            while p[i] != i:
                j = p[i]
                p[i], p[j] = p[j], p[i]
                swaps.append([i, j])
        return r, swaps

    def test_puzle(self):
        self.assertEqual(self.status(self.ana, "gm_puzzle_start"), 503)
        r, swaps = self.puzzle()
        self.assertEqual(self.status(self.ana, "gm_puzzle_guess", p_pick=self.gauss), 409)
        for bad in (None, {}, [[0]], [[0, 99]], [["0", 1]], [[-1, 1]], [[0.5, 1]], [[0, 1]] * (reglas.PUZZLE_MAX_SWAPS + 1)):
            self.assertEqual(self.status(self.ana, "gm_puzzle_solve", p_swaps=bad), 400, bad)
        self.assertEqual(self.status(self.ana, "gm_puzzle_solve", p_swaps=swaps[:-1]), 409)
        self.assertEqual(self.status(self.ana, "gm_puzzle_solve", p_swaps=swaps), 409)  # demasiado rápido
        self.late("puzle", reglas.PUZZLE_MIN_SECONDS)
        start = self.packs()["packs"]
        s = self.ok(self.ana, "gm_puzzle_solve", p_swaps=swaps)
        self.assertEqual(s["reward"], reglas.PUZZLE_REWARD)
        # Tres opciones distintas, la buena entre ellas, y las otras dos también matemáticos con puzle.
        self.assertEqual((len(set(s["options"])), self.gauss in s["options"]), (3, True))
        self.assertTrue(all(BY_ID[o]["type"] == "matematicos" for o in s["options"]))
        self.assertEqual(self.status(self.ana, "gm_puzzle_solve", p_swaps=swaps), 409)
        self.assertEqual(self.status(self.ana, "gm_puzzle_guess", p_pick="leonhard-euler-no-ofrecida"), 400)
        g = self.ok(self.ana, "gm_puzzle_guess", p_pick=self.gauss)
        self.assertEqual((g["ok"], g["name"], g["reward"]), (True, "Carl Friedrich Gauss", reglas.PUZZLE_NAME_REWARD))
        self.assertEqual(self.packs()["packs"], start + reglas.PUZZLE_REWARD + reglas.PUZZLE_NAME_REWARD)
        self.assertEqual(self.status(self.ana, "gm_puzzle_guess", p_pick=self.gauss), 409)
        # El puzle no tiene límite: otro el mismo día da otra vez sus sobres.
        r, swaps = self.puzzle()
        self.late("puzle", reglas.PUZZLE_MIN_SECONDS)
        self.assertEqual(self.ok(self.ana, "gm_puzzle_solve", p_swaps=swaps)["reward"], reglas.PUZZLE_REWARD)
        self.assertEqual(self.ok(self.ana, "gm_puzzle_guess", p_pick=self.gauss)["reward"], reglas.PUZZLE_NAME_REWARD)
        self.assertEqual(self.packs()["packs"], start + 2 * (reglas.PUZZLE_REWARD + reglas.PUZZLE_NAME_REWARD))

    def test_puzle_nombre_fuera_de_tiempo_o_equivocado(self):
        r, swaps = self.puzzle()
        self.late("puzle", reglas.PUZZLE_MIN_SECONDS)
        self.ok(self.ana, "gm_puzzle_solve", p_swaps=swaps)
        self.late("puzle", reglas.PUZZLE_GUESS_SECONDS + 5)
        g = self.ok(self.ana, "gm_puzzle_guess", p_pick=self.gauss)
        self.assertEqual((g["ok"], g["reward"]), (False, 0))
        r, swaps = self.puzzle()
        self.late("puzle", reglas.PUZZLE_MIN_SECONDS)
        wrong = next(o for o in self.ok(self.ana, "gm_puzzle_solve", p_swaps=swaps)["options"] if o != self.gauss)
        self.assertEqual(self.ok(self.ana, "gm_puzzle_guess", p_pick=wrong)["ok"], False)
        # Rendirse (sin elegir) también cierra la partida.
        r, swaps = self.puzzle()
        self.late("puzle", reglas.PUZZLE_MIN_SECONDS)
        self.ok(self.ana, "gm_puzzle_solve", p_swaps=swaps)
        self.assertEqual((self.ok(self.ana, "gm_puzzle_guess", p_pick=None)["ok"]), False)
        self.assertEqual(self.status(self.ana, "gm_puzzle_guess", p_pick=None), 409)

    def test_sin_sesion(self):
        for fn, args in (("gm_open", {}), ("gm_me", {}), ("gm_claim", {"p_id": "d-open"}), ("gm_trades", {})):
            self.assertEqual(ENV.call(None, fn, args)[0], 401)
        self.assertEqual(self.status("00000000-0000-0000-0000-000000000000", "gm_open"), 401)

    def test_el_cliente_no_decide_nada(self):
        for args in ({"packs": 99}, {"p_ahora": 9**12}, {"p_minimo": 5}):
            self.assertEqual(self.status(self.ana, "gm_open", **args), 404)

    def test_peticiones_simultaneas(self):
        out = at_once(40, lambda i: self.status(self.ana, "gm_open"))
        self.assertEqual((out.count(200), out.count(409)), (10, 30))
        out = at_once(20, lambda i: self.status(self.ana, "gm_claim", p_id="d-open"))
        self.assertEqual((out.count(200), out.count(409)), (1, 19))
        self.assertEqual(self.packs()["packs"], PRIZE["d-open"])

    def test_intercambios_simultaneos_no_duplican_cartas(self):
        self.veterans()
        eva = ENV.signup("eva")
        self.veterans()
        x, y = COMMON[0], COMMON[1]
        self.grant(self.ana, x), self.grant(self.blas, y, 3), self.grant(eva, y, 3)
        ids = [(u, self.ok(self.ana, "gm_trade", p_to=n, p_give=item(x), p_want=item(y))["id"])
               for u, n in ((self.blas, "blas"), (eva, "eva"), (self.blas, "blas"), (eva, "eva"))]
        out = at_once(12, lambda i: self.status(ids[i % 4][0], "gm_answer", p_id=ids[i % 4][1], p_accept=True))
        self.assertEqual((out.count(200), out.count(409)), (1, 11))
        total = Counter()
        for uid in (self.ana, self.blas, eva):
            for card, (n, h) in self.have(uid).items():
                total[card] += n + h
        self.assertEqual(total, {x: 1, y: 6})

    def test_cambios_cruzados_no_se_bloquean(self):
        self.veterans()
        x, y = COMMON[0], COMMON[1]
        self.grant(self.ana, x, 9), self.grant(self.blas, y, 9)
        a = self.ok(self.ana, "gm_trade", p_to="blas", p_give=item(x), p_want=item(y))["id"]
        b = self.ok(self.blas, "gm_trade", p_to="ana", p_give=item(y), p_want=item(x))["id"]
        jobs = [lambda: self.status(self.blas, "gm_answer", p_id=a, p_accept=True),
                lambda: self.status(self.ana, "gm_answer", p_id=b, p_accept=True),
                lambda: self.status(self.ana, "gm_open"), lambda: self.status(self.blas, "gm_open"),
                lambda: self.status(self.ana, "gm_trade", p_to="blas", p_give=item(x), p_want=item(y)),
                lambda: self.status(self.blas, "gm_trade", p_to="ana", p_give=item(y), p_want=item(x))]
        out = at_once(6, lambda i: (i, jobs[i]()))
        got = dict(out)
        # Nadie se queda esperando: todo termina, y solo uno de los dos cambios cruzados se hace
        # (con la misma persona, uno cada pocos días).
        self.assertEqual((got[2], got[3], sorted([got[0], got[1]])), (200, 200, [200, 409]))
        self.assertTrue(set(got.values()) <= {200, 409})

    def test_granjas_de_cuentas(self):
        self.grant(self.ana, COMMON[0], 9), self.grant(self.blas, COMMON[1], 9), self.grant(self.ana, LEGEND[0])
        deal = dict(p_to="blas", p_give=item(COMMON[0]), p_want=item(COMMON[1]))
        self.assertEqual(self.status(self.ana, "gm_trade", **deal), 403)
        ENV.sql("update juego.jugadores set creado = 0, opened = 500 where id = %s", self.ana)
        self.assertEqual(self.status(self.ana, "gm_trade", **deal), 403)  # los dos han de cumplir
        self.veterans()
        self.assertEqual(self.status(self.ana, "gm_trade", p_to="blas", p_give=item(LEGEND[0]), p_want=item(COMMON[1])), 400)
        for expected in [200] * 5 + [409]:
            status, out = ENV.call(self.ana, "gm_trade", deal)
            self.assertEqual(status, expected)
            if status == 200:
                self.ok(self.blas, "gm_answer", p_id=out["id"], p_accept=True)
                ENV.sql("update juego.trades set cerrado = cerrado - %s", reglas.TRADE_PAIR_GAP)  # aquí cuenta el límite del día

    def test_antiguedad_para_intercambiar(self):
        self.grant(self.ana, COMMON[0]), self.grant(self.blas, COMMON[1])
        deal = dict(p_to="blas", p_give=item(COMMON[0]), p_want=item(COMMON[1]))
        age = reglas.TRADE_MIN_HOURS * 3600
        ENV.sql("update juego.jugadores set opened = 500, creado = juego.ahora() - %s", age - 60)
        self.assertEqual(self.status(self.ana, "gm_trade", **deal), 403)
        ENV.sql("update juego.jugadores set creado = juego.ahora() - %s", age + 60)
        self.assertEqual(self.status(self.ana, "gm_trade", **deal), 200)

    def test_sistema_de_pena(self):
        top = {"mythic", "legendary"}
        self.assertEqual(self.ok(self.ana, "gm_me")["pity"], reglas.PITY_PACKS + 1)
        ENV.sql("update juego.jugadores set sequia = %s", reglas.PITY_PACKS - 1)
        self.assertEqual(self.ok(self.ana, "gm_me")["pity"], 2)
        for _ in range(5):
            ENV.sql("update juego.jugadores set sequia = %s, packs = 10", reglas.PITY_PACKS)
            self.assertEqual(self.ok(self.ana, "gm_me")["pity"], 1)
            out = self.ok(self.ana, "gm_open")
            pity = [c for c in out["cards"] if c.get("pity")]
            self.assertEqual(len(pity), 1)
            self.assertIn(BY_ID[pity[0]["id"]]["rarity"], top)
            self.assertEqual(out["pity"], reglas.PITY_PACKS + 1)
            self.assertEqual(ENV.sql("select sequia from juego.jugadores where id = %s", self.ana)[0][0], 0)
        # Sin pena, la sequía sube o vuelve a cero según salga o no una Mythic o Legendary.
        for _ in range(8):
            ENV.sql("update juego.jugadores set sequia = 3, packs = 10")
            out = self.ok(self.ana, "gm_open")
            lucky = any(BY_ID[c["id"]]["rarity"] in top for c in out["cards"])
            self.assertFalse(any(c.get("pity") for c in out["cards"]))
            self.assertEqual(ENV.sql("select sequia from juego.jugadores where id = %s", self.ana)[0][0], 0 if lucky else 4)
            self.assertEqual(out["pity"], reglas.PITY_PACKS + 1 if lucky else reglas.PITY_PACKS - 3)
        self.assertEqual({BY_ID[r[0]]["rarity"] for r in ENV.sql(
            "select (juego.sortea(0, 'legendary')).carta from generate_series(1, 20)")}, {"legendary"})

    def test_mejora_a_holo(self):
        card, cost = COMMON[0], reglas.UPGRADE_COST
        self.grant(self.ana, card, cost)
        self.assertEqual(self.status(self.ana, "gm_upgrade", p_id=card), 409)  # hacen falta cost repetidas además de la tuya
        before = self.ok(self.ana, "gm_me")["score"]
        self.grant(self.ana, card)
        self.assertEqual(self.ok(self.ana, "gm_upgrade", p_id=card), {"id": card, "n": 1, "h": 1})
        self.assertEqual(self.have(self.ana)[card], (1, 1))
        self.assertGreater(self.ok(self.ana, "gm_me")["score"], before)
        self.assertEqual(self.status(self.ana, "gm_upgrade", p_id=card), 409)
        for bad in (COMMON[1], "no-existe", None):
            self.assertIn(self.status(self.ana, "gm_upgrade", p_id=bad), (404, 409))
        self.assertEqual(self.status(None, "gm_upgrade", p_id=card), 401)

    def test_mercado(self):
        self.veterans()
        want, other = COMMON[0], COMMON[1]
        self.assertEqual(self.ok(self.ana, "gm_market"), {"mine": [], "others": []})
        first = self.ok(self.ana, "gm_request", p_id=want, p_holo=False)["id"]
        self.assertEqual(self.status(self.ana, "gm_request", p_id=want, p_holo=False), 409)  # repetida
        self.ok(self.ana, "gm_request", p_id=want, p_holo=True)
        seen = self.ok(self.blas, "gm_market")["others"]
        self.assertEqual({(r["name"], r["card"], r["holo"]) for r in seen}, {("Ana", want, False), ("Ana", want, True)})
        self.assertEqual(self.ok(self.blas, "gm_market")["mine"], [])
        # No se pide lo que ya se tiene, ni la Ultralegendaria, ni cartas que no existen.
        self.grant(self.ana, other)
        self.assertEqual(self.status(self.ana, "gm_request", p_id=other, p_holo=False), 409)
        self.assertEqual(self.status(self.ana, "gm_request", p_id=BY_RARITY[ULTRA][0], p_holo=False), 400)
        for bad in ("no-existe", None):
            self.assertEqual(self.status(self.ana, "gm_request", p_id=bad, p_holo=False), 404)
        # Al recibir la carta en un intercambio, la petición normal se cierra y la holo sigue.
        self.grant(self.blas, want)
        tid = self.ok(self.blas, "gm_trade", p_to="ana", p_give=item(want), p_want=item(other))["id"]
        self.ok(self.ana, "gm_answer", p_id=tid, p_accept=True)
        self.assertEqual([(r["card"], r["holo"]) for r in self.ok(self.ana, "gm_market")["mine"]], [(want, True)])
        # Solo quien la hizo puede retirarla.
        holo = self.ok(self.ana, "gm_market")["mine"][0]["id"]
        self.assertEqual(self.status(self.blas, "gm_unrequest", p_id=holo), 404)
        self.assertEqual(self.ok(self.ana, "gm_unrequest", p_id=holo), {})
        self.assertEqual(self.status(self.ana, "gm_unrequest", p_id=first), 404)
        # Máximo de peticiones abiertas.
        for c in COMMON[2:2 + reglas.MARKET_MAX]:
            self.ok(self.ana, "gm_request", p_id=c, p_holo=False)
        self.assertEqual(self.status(self.ana, "gm_request", p_id=COMMON[10], p_holo=False), 409)
        # Una holo que sale en un sobre o con una mejora también cumple la petición.
        ENV.sql("delete from juego.pedidos")
        self.ok(self.ana, "gm_request", p_id=want, p_holo=True)
        self.grant(self.ana, want, 5)
        self.ok(self.ana, "gm_upgrade", p_id=want)
        self.assertEqual(self.ok(self.ana, "gm_market")["mine"], [])
        self.assertEqual(self.status(None, "gm_market"), 401)

    def test_mejorar_todas(self):
        cost = reglas.UPGRADE_COST
        a, b, c = COMMON[0], COMMON[1], COMMON[2]
        self.grant(self.ana, a, 2 * cost + 3, 1)  # dos holo más, quedan 3 normales
        self.grant(self.ana, b, cost + 1)         # una holo, queda 1 normal
        self.grant(self.ana, c, cost)             # no llega
        self.grant(self.blas, a, 20)
        self.ok(self.ana, "gm_request", p_id=b, p_holo=True)
        before = self.ok(self.ana, "gm_me")["score"]
        self.assertEqual(self.ok(self.ana, "gm_upgrade_all"), {"cards": 2, "holos": 3})
        self.assertEqual({k: v for k, v in self.have(self.ana).items()}, {a: (3, 3), b: (1, 1), c: (cost, 0)})
        self.assertEqual(self.have(self.blas), {a: (20, 0)})
        self.assertEqual(self.ok(self.ana, "gm_market")["mine"], [])
        self.assertGreater(self.ok(self.ana, "gm_me")["score"], before)
        self.assertEqual(self.status(self.ana, "gm_upgrade_all"), 409)
        self.assertEqual(self.status(None, "gm_upgrade_all"), 401)

    def test_ultralegendaria(self):
        ultra = BY_RARITY[ULTRA][0]
        self.assertEqual(ENV.sql("select count(*) from generate_series(1, 20000) g cross join lateral juego.sortea(g * 0) s "
                                 "join juego.cartas c on c.id = s.carta where c.rareza = %s", ULTRA)[0][0], 0)
        self.assertFalse(self.ok(self.ana, "gm_me")["ultra"])
        ENV.sql("insert into juego.owned select %s, id, 1, 0, 1 from juego.cartas where rareza <> %s", self.ana, ULTRA)
        ENV.sql("delete from juego.owned where jugador = %s and carta = %s", self.ana, BASE[-1]["id"])
        self.assertFalse(self.ok(self.ana, "gm_me")["ultra"])
        self.grant(self.ana, BASE[-1]["id"])
        self.assertTrue(self.ok(self.ana, "gm_me")["ultra"])
        # Con la probabilidad al máximo, la última carta del sobre es la Ultralegendaria.
        reglas.ULTRA_ODDS, odds = 1.0, reglas.ULTRA_ODDS
        try:
            ENV.sql(construir.sql())
            self.assertEqual(self.ok(self.ana, "gm_open")["cards"][-1]["id"], ultra)
            self.assertEqual(self.ok(self.blas, "gm_open")["cards"][-1]["id"] == ultra, False)
        finally:
            reglas.ULTRA_ODDS = odds
            ENV.sql(construir.sql())
        self.veterans()
        self.grant(self.blas, COMMON[1])
        self.assertEqual(self.status(self.ana, "gm_trade", p_to="blas", p_give=item(ultra), p_want=item(COMMON[1])), 400)

    def test_minicolecciones(self):
        sets = {q[0]: q for q in construir.sets()}
        qid, _, size, reward, (kind, value) = sets["c-problemas"]
        cards = [c["id"] for c in BASE if c["type"] == value]
        self.assertEqual(len(cards), size)
        for c in cards[:-1]:
            self.grant(self.blas, c)  # las de otro jugador no cuentan
            self.grant(self.ana, c)
        quest = next(q for q in self.ok(self.ana, "gm_quests")["quests"] if q["id"] == qid)
        self.assertEqual((quest["n"], quest["goal"], quest["done"]), (size - 1, size, False))
        self.assertEqual(self.status(self.ana, "gm_claim", p_id=qid), 409)
        self.grant(self.ana, cards[-1], h=1, n=0)  # vale también la holo
        before = self.packs()["packs"]
        self.assertEqual(self.ok(self.ana, "gm_claim", p_id=qid), {"reward": reward})
        self.assertEqual(self.packs()["packs"], before + reward)
        self.assertEqual(self.status(self.ana, "gm_claim", p_id=qid), 409)
        self.assertEqual(self.status(self.blas, "gm_claim", p_id=qid), 409)
        for qid, _, size, _, (kind, value) in sets.values():
            if kind == "grupo":
                self.assertEqual(size, sum(1 for c in BASE if value in c.get("groups", ())))
            else:
                self.assertEqual(size, sum(1 for c in BASE if c["type" if kind == "tipo" else "field"] == value))

    def test_grupos_de_la_anem(self):
        sets = {q[0]: q for q in construir.sets()}
        qid, _, size, reward, _ = sets["c-g-comite-liga"]
        cards = [c["id"] for c in BASE if "comite-liga" in c.get("groups", ())]
        self.assertEqual((len(cards), size), (8, 8))
        # Una persona de la Junta y del Comité cuenta para las dos minicolecciones.
        both = next(c for c in cards if "jda-2026" in next(x for x in BASE if x["id"] == c)["groups"])
        for c in cards[:-1]:
            self.grant(self.ana, c)
        quests = {q["id"]: q for q in self.ok(self.ana, "gm_quests")["quests"]}
        self.assertEqual((quests[qid]["n"], quests[qid]["done"]), (size - 1, False))
        self.assertGreaterEqual(quests["c-g-jda-2026"]["n"], 1 if both in cards[:-1] else 0)
        self.assertEqual(quests["c-anem"]["n"], size - 1)
        self.grant(self.ana, cards[-1])
        self.assertEqual(self.ok(self.ana, "gm_claim", p_id=qid), {"reward": reward})

    def test_una_legendary_recibida_no_da_premio(self):
        self.grant(self.ana, LEGEND[0])
        self.assertEqual(self.status(self.ana, "gm_claim", p_id="m-legend"), 409)

    def test_tercero_no_responde(self):
        eva = ENV.signup("eva")
        self.veterans()
        self.grant(self.ana, COMMON[0]), self.grant(self.blas, COMMON[1])
        tid = self.ok(self.ana, "gm_trade", p_to="blas", p_give=item(COMMON[0]), p_want=item(COMMON[1]))["id"]
        self.assertEqual(self.status(eva, "gm_answer", p_id=tid, p_accept=True), 404)
        self.assertEqual(self.ok(eva, "gm_trades"), [])

    def test_entradas_raras(self):
        self.veterans()
        self.grant(self.ana, COMMON[0]), self.grant(self.blas, COMMON[1])
        good = item(COMMON[1])
        for bad in ([], {}, [1], ["x"], [None], [[]], [{"id": [1]}], [{"id": "no-existe"}], item(*[COMMON[0]] * 7), [{}]):
            self.assertEqual(self.status(self.ana, "gm_trade", p_to="blas", p_give=bad, p_want=good), 400, bad)
        self.assertEqual(self.status(self.ana, "gm_trade", p_to="blas", p_give=None, p_want=good), 400)
        self.assertEqual(self.status(self.ana, "gm_trade", p_to=None, p_give=good, p_want=good), 404)
        self.assertEqual(self.status(self.ana, "gm_trade", p_to="ana", p_give=item(COMMON[0]), p_want=item(COMMON[0])), 400)
        self.assertEqual(self.status(self.ana, "gm_answer", p_id=-1, p_accept=True), 404)

    def test_altas(self):
        for email in ("ana@gmail.com", "a@gachamath.internal", "Ana2@gachamath.internal", "ana.b@gachamath.internal",
                      "ana3@gachamath.internal.com", "ana4@gachamathxinternal"):
            with self.assertRaises(psycopg.Error, msg=email):
                ENV.signup("x", email=email)
        with self.assertRaises(psycopg.Error):
            ENV.sql("insert into auth.users(id) values (gen_random_uuid())")
        with self.assertRaises(psycopg.errors.UniqueViolation):
            ENV.signup("ANA")
        with self.assertRaises(psycopg.Error):
            ENV.sql("update auth.users set email = 'otro@gachamath.internal' where id = %s", self.ana)
        # No se puede uno llamar como quiera inventándose los datos del registro.
        uid = ENV.signup("eva", meta={"username": "<b>Ana", "packs": 999})
        me = self.ok(uid, "gm_me")
        self.assertEqual((me["name"], me["pack"]["packs"]), ("eva", 10))


if __name__ == "__main__":
    try:
        unittest.main(exit=False)
    finally:
        ENV.close()
