import random
import sys
import tempfile
import threading
import unittest
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from gacha import game
from gacha.cards import BY_ID, BY_RARITY, CARDS, RARITIES, RARITY_RANK

T0 = 1_800_000_000


class GameTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.path = str(Path(self.tmp.name) / "t.db")
        game.init(self.path)
        self.db = game.connect(self.path)
        self.a = game.register(self.db, "ana", "contraseña1", T0)
        self.b = game.register(self.db, "blas", "contraseña2", T0)

    def tearDown(self):
        self.db.close()
        self.tmp.cleanup()

    def packs(self, now):
        return game.me(self.db, self.a, now)["pack"]

    def give(self, user, card, n=1, h=0):
        for holo in [False] * n + [True] * h:
            game.add_card(self.db, user, card, holo, T0)
        game.refresh_stats(self.db, user)

    def test_catalogo(self):
        self.assertEqual(len(BY_RARITY["legendary"]), 7)
        self.assertTrue(all(BY_ID[c]["type"] == "problemas" for c in BY_RARITY["legendary"]))
        self.assertAlmostEqual(sum(r["odds"] for r in RARITIES), 1)
        self.assertEqual([r["name"] for r in RARITIES][::-1],
                         ["Legendary", "Mythic", "Epic", "Ultrarare", "Rare", "Common"])

    def test_un_sobre_cada_cinco_minutos_hasta_veinte(self):
        self.assertEqual(self.packs(T0)["packs"], 10)
        self.assertEqual(self.packs(T0 + 299)["packs"], 10)
        self.assertEqual(self.packs(T0 + 300)["packs"], 11)
        self.assertEqual(self.packs(T0 + 450)["next"], 150)
        full = self.packs(T0 + 10**6)
        self.assertEqual((full["packs"], full["next"]), (20, None))
        game.open_pack(self.db, self.a, T0 + 10**6)
        self.assertEqual(self.packs(T0 + 10**6), {"packs": 19, "max": 20, "every": 300, "next": 300})

    def test_abrir_conserva_el_contador_y_se_agota(self):
        for _ in range(10):
            out = game.open_pack(self.db, self.a, T0 + 100)
            self.assertEqual(len(out["cards"]), 5)
            self.assertGreaterEqual(RARITY_RANK[BY_ID[out["cards"][-1]["id"]]["rarity"]], 1)
        self.assertEqual(out["pack"]["next"], 200)
        with self.assertRaises(game.GameError):
            game.open_pack(self.db, self.a, T0 + 100)
        me = game.me(self.db, self.a, T0 + 100)
        self.assertEqual((me["opened"], me["total"]), (10, 50))

    def test_no_se_gasta_dos_veces_el_mismo_sobre(self):
        self.db.execute("UPDATE users SET packs=3 WHERE id=?", (self.a,))
        ok = []

        def run():
            db = game.connect(self.path)
            try:
                game.open_pack(db, self.a, T0)
                ok.append(1)
            except game.GameError:
                pass
            finally:
                db.close()
        threads = [threading.Thread(target=run) for _ in range(12)]
        for t in threads:
            t.start()
        for t in threads:
            t.join()
        self.assertEqual(len(ok), 3)
        self.assertEqual(self.packs(T0)["packs"], 0)

    def test_probabilidades(self):
        rng = random.Random(1)
        n = 100_000
        seen = Counter(BY_ID[game.draw(rng)[0]]["rarity"] for _ in range(n))
        for r in RARITIES:
            self.assertAlmostEqual(seen[r["id"]] / n, r["odds"], delta=0.006)

    def test_puntuacion(self):
        card = BY_RARITY["common"][0]
        self.assertEqual(game.score_of(card, 1, 0), 10)
        self.assertEqual(game.score_of(card, 2, 0), 15)
        self.assertEqual(game.score_of(card, 1, 1), 35)

    def test_cuentas(self):
        self.assertEqual(game.login(self.db, "ANA", "contraseña1"), self.a)
        for name, pw in (("ana", "mal"), ("nadie", "contraseña1")):
            with self.assertRaises(game.GameError):
                game.login(self.db, name, pw)
        for name, pw in (("Ana", "contraseña1"), ("a", "contraseña1"), ("<b>hola", "contraseña1"), ("carla", "corta")):
            with self.assertRaises(game.GameError):
                game.register(self.db, name, pw)
        token = game.new_session(self.db, self.a, T0)
        self.assertEqual(game.session_user(self.db, token, T0), self.a)
        self.assertIsNone(game.session_user(self.db, token, T0 + game.SESSION_SECONDS + 1))
        game.change_password(self.db, self.a, "contraseña1", "contraseña9")
        self.assertIsNone(game.session_user(self.db, token, T0))

    def test_intercambio(self):
        x, y = CARDS[0]["id"], CARDS[1]["id"]
        self.db.execute("UPDATE users SET created=0, opened=?", (game.TRADE_MIN_OPENED,))
        self.give(self.a, x)
        self.give(self.b, y, 0, 1)
        offer = game.propose_trade(self.db, self.a, "blas", [{"id": x}], [{"id": y, "holo": True}], T0)["id"]
        other = game.propose_trade(self.db, self.a, "blas", [{"id": x}], [{"id": y, "holo": True}], T0)["id"]
        with self.assertRaises(game.GameError):  # quien propone no puede aceptar
            game.answer_trade(self.db, self.a, offer, True, T0)
        game.answer_trade(self.db, self.b, offer, True, T0)
        self.assertEqual([(c["id"], c["n"], c["h"]) for c in game.collection(self.db, self.a)], [(y, 0, 1)])
        self.assertEqual([(c["id"], c["n"], c["h"]) for c in game.collection(self.db, self.b)], [(x, 1, 0)])
        with self.assertRaises(game.GameError):  # las cartas ya no están
            game.answer_trade(self.db, self.b, other, True, T0)
        with self.assertRaises(game.GameError):  # no se ofrecen dos copias teniendo una
            game.propose_trade(self.db, self.b, "ana", [{"id": x}, {"id": x}], [{"id": y, "holo": True}], T0)

    def test_misiones(self):
        with self.assertRaises(game.GameError):
            game.claim(self.db, self.a, "d-open", T0)
        for _ in range(5):
            game.open_pack(self.db, self.a, T0)
        game.claim(self.db, self.a, "d-open", T0)
        self.assertEqual(self.packs(T0)["packs"], 8)
        with self.assertRaises(game.GameError):
            game.claim(self.db, self.a, "d-open", T0)
        tomorrow = next(q for q in game.quests(self.db, self.a, T0 + 86400)["quests"] if q["id"] == "d-open")
        self.assertEqual((tomorrow["n"], tomorrow["claimed"]), (0, False))

    def test_clasificacion(self):
        self.give(self.b, BY_RARITY["legendary"][0])
        board = game.leaderboard(self.db)
        self.assertEqual([r["name"] for r in board["rows"]], ["blas", "ana"])
        found = game.leaderboard(self.db, 1, "an")
        self.assertEqual([(r["name"], r["rank"]) for r in found["rows"]], [("ana", 2)])
        self.assertEqual(game.leaderboard(self.db, 1, "%")["total"], 0)


if __name__ == "__main__":
    unittest.main()
