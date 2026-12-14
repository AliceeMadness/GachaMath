"""Reglas del juego y acceso a la base de datos.

Las funciones que escriben se ejecutan dentro de transaction(), que bloquea la
base de datos: dos peticiones simultáneas no pueden gastar el mismo sobre ni
intercambiar dos veces la misma carta.
"""
import hashlib
import hmac
import math
import os
import re
import secrets
import sqlite3
import time
from contextlib import contextmanager

from .cards import BY_ID, BY_RARITY, CARDS, POINTS, RARITIES, RARITY_RANK
from .errors import GameError

PACK_SECONDS = 5 * 60
PACK_MAX = 20
PACK_START = 10
PACK_SIZE = 5
HOLO_ODDS = 0.06
HOLO_MULT = 3
SESSION_SECONDS = 60 * 24 * 3600
TRADE_MAX_CARDS = 6
TRADE_MAX_PENDING = 20
# Frenan las granjas de cuentas: crear muchas, abrir sus sobres y pasar lo bueno a una sola.
TRADE_MIN_AGE = 3 * 24 * 3600
TRADE_MIN_OPENED = 30
TRADE_MAX_RATIO = 3
TRADE_MAX_DAILY = 5
PAGE_SIZE = 50

SCHEMA = """
CREATE TABLE IF NOT EXISTS users(
  id INTEGER PRIMARY KEY, name TEXT NOT NULL UNIQUE COLLATE NOCASE, pw TEXT NOT NULL,
  created INTEGER NOT NULL, packs INTEGER NOT NULL, tick INTEGER NOT NULL,
  opened INTEGER NOT NULL DEFAULT 0, score INTEGER NOT NULL DEFAULT 0,
  uniq INTEGER NOT NULL DEFAULT 0, holos INTEGER NOT NULL DEFAULT 0, total INTEGER NOT NULL DEFAULT 0,
  sb TEXT);
CREATE INDEX IF NOT EXISTS users_score ON users(score DESC, id);
CREATE TABLE IF NOT EXISTS sessions(
  token TEXT PRIMARY KEY, user INTEGER NOT NULL REFERENCES users(id), expires INTEGER NOT NULL);
CREATE TABLE IF NOT EXISTS owned(
  user INTEGER NOT NULL REFERENCES users(id), card TEXT NOT NULL,
  n INTEGER NOT NULL DEFAULT 0 CHECK(n >= 0), h INTEGER NOT NULL DEFAULT 0 CHECK(h >= 0),
  last INTEGER NOT NULL, PRIMARY KEY(user, card)) WITHOUT ROWID;
CREATE TABLE IF NOT EXISTS pulled(
  user INTEGER NOT NULL REFERENCES users(id), card TEXT NOT NULL, PRIMARY KEY(user, card)) WITHOUT ROWID;
CREATE TABLE IF NOT EXISTS trades(
  id INTEGER PRIMARY KEY, src INTEGER NOT NULL REFERENCES users(id), dst INTEGER NOT NULL REFERENCES users(id),
  status TEXT NOT NULL DEFAULT 'pending', created INTEGER NOT NULL, closed INTEGER);
CREATE INDEX IF NOT EXISTS trades_src ON trades(src, status);
CREATE INDEX IF NOT EXISTS trades_dst ON trades(dst, status);
CREATE TABLE IF NOT EXISTS trade_items(
  trade INTEGER NOT NULL REFERENCES trades(id), side TEXT NOT NULL, card TEXT NOT NULL, holo INTEGER NOT NULL);
CREATE INDEX IF NOT EXISTS trade_items_trade ON trade_items(trade);
CREATE TABLE IF NOT EXISTS progress(
  user INTEGER NOT NULL, day INTEGER NOT NULL, key TEXT NOT NULL, n INTEGER NOT NULL,
  PRIMARY KEY(user, day, key)) WITHOUT ROWID;
CREATE TABLE IF NOT EXISTS claims(
  user INTEGER NOT NULL, quest TEXT NOT NULL, day INTEGER NOT NULL, PRIMARY KEY(user, quest, day)) WITHOUT ROWID;
"""


def connect(path):
    db = sqlite3.connect(path, timeout=15, isolation_level=None)
    db.row_factory = sqlite3.Row
    db.execute("PRAGMA foreign_keys=ON")
    return db


def init(path):
    db = connect(path)
    db.execute("PRAGMA journal_mode=WAL")
    tables = {r["name"] for r in db.execute("SELECT name FROM sqlite_master WHERE type='table'")}
    db.executescript(SCHEMA)
    with transaction(db):
        # Bases de datos de versiones anteriores.
        if "sb" not in {r["name"] for r in db.execute("PRAGMA table_info(users)")}:
            db.execute("ALTER TABLE users ADD COLUMN sb TEXT")
        db.execute("CREATE UNIQUE INDEX IF NOT EXISTS users_sb ON users(sb)")
        if "owned" in tables and "pulled" not in tables:
            db.execute("INSERT INTO pulled SELECT user,card FROM owned")
    db.close()


@contextmanager
def transaction(db):
    db.execute("BEGIN IMMEDIATE")
    try:
        yield
    except BaseException:
        db.execute("ROLLBACK")
        raise
    db.execute("COMMIT")


# ---------------------------------------------------------------- cuentas

def hash_password(password, salt=None):
    salt = salt or os.urandom(16)
    digest = hashlib.scrypt(password.encode("utf8", "replace"), salt=salt, n=2**14, r=8, p=1)
    return f"{salt.hex()}${digest.hex()}"


def check_password(password, stored):
    salt = bytes.fromhex(stored.split("$")[0])
    return hmac.compare_digest(hash_password(password, salt), stored)


DUMMY_HASH = hash_password(secrets.token_hex(8))


def validate_password(password):
    # Supabase no admite más de 72 bytes.
    if not isinstance(password, str) or len(password) < 8 or len(password.encode("utf8", "replace")) > 72:
        raise GameError("La contraseña debe tener entre 8 y 72 caracteres.")


def valid_name(name):
    return isinstance(name, str) and re.fullmatch(r"[A-Za-z0-9_]{3,20}", name) is not None


def validate_name(name):
    if not valid_name(name):
        raise GameError("El usuario debe tener entre 3 y 20 letras sin tilde, números o guiones bajos.")


def register(db, name, password, now=None):
    validate_name(name)
    validate_password(password)
    return insert_user(db, name, hash_password(password), now)


def insert_user(db, name, pw, now=None, sb=None):
    now = int(now or time.time())
    try:
        cur = db.execute("INSERT INTO users(name,pw,created,packs,tick,sb) VALUES(?,?,?,?,?,?)",
                         (name, pw, now, PACK_START, now, sb))
    except sqlite3.IntegrityError:
        raise GameError("Ese nombre de usuario ya está cogido.", 409)
    return cur.lastrowid


def login(db, name, password):
    user = db.execute("SELECT id,pw FROM users WHERE name=?", (str(name),)).fetchone()
    # Se calcula siempre el hash para no revelar por el tiempo si el usuario existe.
    ok = check_password(str(password)[:128], user["pw"] if user else DUMMY_HASH)
    if not user or not ok:
        raise GameError("Usuario o contraseña incorrectos.", 401)
    return user["id"]


def token_hash(token):
    return hashlib.sha256(token.encode()).hexdigest()


def new_session(db, user_id, now=None):
    now = int(now or time.time())
    token = secrets.token_urlsafe(32)
    db.execute("DELETE FROM sessions WHERE expires<?", (now,))
    db.execute("INSERT INTO sessions VALUES(?,?,?)", (token_hash(token), user_id, now + SESSION_SECONDS))
    return token


def session_user(db, token, now=None):
    if not token:
        return None
    row = db.execute("SELECT user FROM sessions WHERE token=? AND expires>?",
                     (token_hash(token), int(now or time.time()))).fetchone()
    return row["user"] if row else None


def end_session(db, token):
    db.execute("DELETE FROM sessions WHERE token=?", (token_hash(token),))


def change_password(db, user_id, old, new):
    stored = db.execute("SELECT pw FROM users WHERE id=?", (user_id,)).fetchone()["pw"]
    if not check_password(str(old)[:128], stored):
        raise GameError("La contraseña actual no es correcta.", 403)
    validate_password(new)
    with transaction(db):
        db.execute("UPDATE users SET pw=? WHERE id=?", (hash_password(new), user_id))
        db.execute("DELETE FROM sessions WHERE user=?", (user_id,))


# ---------------------------------------------------------------- sobres

def accrue(packs, tick, now):
    """Sobres acumulados y nuevo inicio del contador. Los sobres de premio pueden
    pasar del máximo; mientras tanto el contador se detiene."""
    if packs >= PACK_MAX:
        return packs, now
    earned = max(0, (now - tick) // PACK_SECONDS)
    if packs + earned >= PACK_MAX:
        return PACK_MAX, now
    return packs + earned, tick + earned * PACK_SECONDS


def settle(db, user_id, now):
    row = db.execute("SELECT packs,tick FROM users WHERE id=?", (user_id,)).fetchone()
    packs, tick = accrue(row["packs"], row["tick"], now)
    db.execute("UPDATE users SET packs=?, tick=? WHERE id=?", (packs, tick, user_id))
    return packs, tick


def pack_state(packs, tick, now):
    return {"packs": packs, "max": PACK_MAX, "every": PACK_SECONDS,
            "next": None if packs >= PACK_MAX else tick + PACK_SECONDS - now}


def draw(rng, minimum="common"):
    pool = [r for r in RARITIES if RARITY_RANK[r["id"]] >= RARITY_RANK[minimum]]
    rarity = rng.choices(pool, [r["odds"] for r in pool])[0]["id"]
    return rng.choice(BY_RARITY[rarity]), rng.random() < HOLO_ODDS


def score_of(card_id, normal, holo):
    """La copia k vale 1/k; las holo cuentan primero y valen el triple."""
    base = POINTS[BY_ID[card_id]["rarity"]]
    return base * sum((HOLO_MULT if k <= holo else 1) / k for k in range(1, normal + holo + 1))


def refresh_stats(db, user_id):
    rows = [r for r in db.execute("SELECT card,n,h FROM owned WHERE user=?", (user_id,)) if r["card"] in BY_ID]
    score = math.floor(math.fsum(score_of(r["card"], r["n"], r["h"]) for r in rows))
    db.execute("UPDATE users SET score=?, uniq=?, holos=?, total=? WHERE id=?",
               (score, len(rows), sum(r["h"] > 0 for r in rows), sum(r["n"] + r["h"] for r in rows), user_id))


def add_card(db, user_id, card, holo, now):
    db.execute("""INSERT INTO owned VALUES(?,?,?,?,?) ON CONFLICT(user,card)
                  DO UPDATE SET n=n+excluded.n, h=h+excluded.h, last=excluded.last""",
               (user_id, card, int(not holo), int(holo), now))


def rank_at_least(card_id, rarity):
    return RARITY_RANK[BY_ID[card_id]["rarity"]] >= RARITY_RANK[rarity]


def open_pack(db, user_id, now=None, rng=None):
    now = int(now or time.time())
    rng = rng or secrets.SystemRandom()
    with transaction(db):
        packs, tick = settle(db, user_id, now)
        if packs < 1:
            raise GameError("No te quedan sobres. Espera al siguiente.", 409)
        db.execute("UPDATE users SET packs=packs-1, opened=opened+1 WHERE id=?", (user_id,))
        pulls = [draw(rng) for _ in range(PACK_SIZE - 1)] + [draw(rng, "rare")]
        have = {r["card"] for r in db.execute("SELECT card FROM owned WHERE user=?", (user_id,))}
        result = []
        for card, holo in pulls:
            result.append({"id": card, "holo": holo, "new": card not in have})
            have.add(card)
            add_card(db, user_id, card, holo, now)
            db.execute("INSERT OR IGNORE INTO pulled VALUES(?,?)", (user_id, card))
        result.sort(key=lambda c: (RARITY_RANK[BY_ID[c["id"]]["rarity"]], c["holo"]))
        refresh_stats(db, user_id)
        bump(db, user_id, now, "open")
        bump(db, user_id, now, "new", sum(c["new"] for c in result))
        bump(db, user_id, now, "ultra", sum(rank_at_least(c["id"], "ultrarare") for c in result))
        bump(db, user_id, now, "holo", sum(c["holo"] for c in result))
    return {"cards": result, "pack": pack_state(packs - 1, tick, now)}


# ---------------------------------------------------------------- consultas

def collection(db, user_id):
    rows = db.execute("SELECT card,n,h,last FROM owned WHERE user=? ORDER BY last DESC", (user_id,))
    return [{"id": r["card"], "n": r["n"], "h": r["h"], "last": r["last"]} for r in rows if r["card"] in BY_ID]


def rank_of(db, user):
    return 1 + db.execute("SELECT COUNT(*) FROM users WHERE score>? OR (score=? AND id<?)",
                          (user["score"], user["score"], user["id"])).fetchone()[0]


def public_user(db, user):
    return {"name": user["name"], "score": user["score"], "unique": user["uniq"], "holos": user["holos"],
            "total": user["total"], "opened": user["opened"], "created": user["created"], "rank": rank_of(db, user)}


def me(db, user_id, now=None):
    now = int(now or time.time())
    user = db.execute("SELECT * FROM users WHERE id=?", (user_id,)).fetchone()
    packs, tick = accrue(user["packs"], user["tick"], now)
    incoming = db.execute("SELECT COUNT(*) FROM trades WHERE dst=? AND status='pending'", (user_id,)).fetchone()[0]
    return {**public_user(db, user), "pack": pack_state(packs, tick, now), "incoming": incoming,
            "claimable": sum(q["done"] and not q["claimed"] for q in quests(db, user_id, now)["quests"]),
            "owned": collection(db, user_id)}


def find_user(db, name):
    user = db.execute("SELECT * FROM users WHERE name=?", (str(name),)).fetchone()
    if not user:
        raise GameError("No existe ningún jugador con ese nombre.", 404)
    return user


def leaderboard(db, page=1, search=""):
    like = "%" + re.sub(r"([\\%_])", r"\\\1", search[:20]) + "%"
    total = db.execute("SELECT COUNT(*) FROM users WHERE name LIKE ? ESCAPE '\\'", (like,)).fetchone()[0]
    pages = max(1, math.ceil(total / PAGE_SIZE))
    page = min(max(1, page), pages)
    rows = db.execute("""SELECT * FROM (SELECT name,score,uniq,holos,ROW_NUMBER() OVER(ORDER BY score DESC,id) rank
                         FROM users) WHERE name LIKE ? ESCAPE '\\' ORDER BY rank LIMIT ? OFFSET ?""",
                      (like, PAGE_SIZE, (page - 1) * PAGE_SIZE))
    return {"page": page, "pages": pages, "total": total,
            "players": db.execute("SELECT COUNT(*) FROM users").fetchone()[0],
            "rows": [{"rank": r["rank"], "name": r["name"], "score": r["score"], "unique": r["uniq"], "holos": r["holos"]}
                     for r in rows]}


# ---------------------------------------------------------------- misiones

# id, texto, contador, objetivo, sobres de premio
DAILY = [
    ("d-open", "Abre 5 sobres", "open", 5, 3),
    ("d-new", "Consigue 3 cartas que no tengas", "new", 3, 2),
    ("d-ultra", "Saca una carta Ultrarare o mejor", "ultra", 1, 2),
    ("d-holo", "Saca una carta holo", "holo", 1, 1),
    ("d-trade", "Completa un intercambio", "trade", 1, 1),
]
MILESTONES = [
    ("m-50", "Saca 50 cartas distintas en tus sobres", "unique", 50, 5),
    ("m-150", "Saca 150 cartas distintas en tus sobres", "unique", 150, 10),
    ("m-300", "Saca 300 cartas distintas en tus sobres", "unique", 300, 15),
    ("m-500", "Saca 500 cartas distintas en tus sobres", "unique", 500, 20),
    ("m-all", "Saca todas las cartas de la colección", "unique", len(CARDS), 50),
    ("m-mythic", "Saca tu primera Mythic", "mythic", 1, 5),
    ("m-legend", "Saca tu primer problema del milenio", "legendary", 1, 10),
    ("m-legends", "Saca los siete problemas del milenio", "legendary", len(BY_RARITY["legendary"]), 50),
    ("m-100p", "Abre 100 sobres", "opened", 100, 10),
    ("m-1000p", "Abre 1000 sobres", "opened", 1000, 40),
]


def day_of(now):
    return int(now) // 86400


def bump(db, user_id, now, key, n=1):
    if n:
        db.execute("INSERT INTO progress VALUES(?,?,?,?) ON CONFLICT(user,day,key) DO UPDATE SET n=n+excluded.n",
                   (user_id, day_of(now), key, n))


def quests(db, user_id, now=None):
    now = int(now or time.time())
    day = day_of(now)
    opened = db.execute("SELECT opened FROM users WHERE id=?", (user_id,)).fetchone()["opened"]
    stats = {r["key"]: r["n"] for r in db.execute("SELECT key,n FROM progress WHERE user=? AND day=?", (user_id, day))}
    # Los hitos cuentan lo que ha salido en sus sobres. Si contasen las cartas recibidas, una
    # sola Legendary daría premio a todas las cuentas por las que pasara.
    pulled = [BY_ID[r["card"]]["rarity"] for r in db.execute("SELECT card FROM pulled WHERE user=?", (user_id,))
              if r["card"] in BY_ID]
    stats.update(unique=len(pulled), opened=opened, mythic=pulled.count("mythic"), legendary=pulled.count("legendary"))
    claimed = {(r["quest"], r["day"]) for r in db.execute("SELECT quest,day FROM claims WHERE user=?", (user_id,))}
    out = []
    for daily, group in ((True, DAILY), (False, MILESTONES)):
        for qid, text, key, goal, reward in group:
            n = min(stats.get(key, 0), goal)
            taken = (qid, day if daily else 0) in claimed
            out.append({"id": qid, "text": text, "n": goal if taken else n, "goal": goal, "reward": reward,
                        "daily": daily, "done": taken or n >= goal, "claimed": taken})
    return {"quests": out, "reset": (day + 1) * 86400 - now}


def claim(db, user_id, quest_id, now=None):
    now = int(now or time.time())
    with transaction(db):
        quest = next((q for q in quests(db, user_id, now)["quests"] if q["id"] == quest_id), None)
        if not quest:
            raise GameError("Esa misión no existe.", 404)
        if quest["claimed"]:
            raise GameError("Ya has recogido esta recompensa.", 409)
        if not quest["done"]:
            raise GameError("Todavía no has terminado esta misión.", 409)
        settle(db, user_id, now)
        db.execute("INSERT INTO claims VALUES(?,?,?)", (user_id, quest_id, day_of(now) if quest["daily"] else 0))
        db.execute("UPDATE users SET packs=packs+? WHERE id=?", (quest["reward"], user_id))
    return {"reward": quest["reward"]}


# ---------------------------------------------------------------- intercambios

def parse_items(items):
    if not isinstance(items, list) or len(items) > TRADE_MAX_CARDS:
        raise GameError(f"Puedes poner como máximo {TRADE_MAX_CARDS} cartas por lado.")
    out = []
    for item in items:
        if not isinstance(item, dict) or not isinstance(item.get("id"), str) or item["id"] not in BY_ID:
            raise GameError("Alguna de las cartas no existe.")
        out.append((item["id"], bool(item.get("holo"))))
    return out


def has_cards(db, user_id, items):
    for card, holo in set(items):
        row = db.execute("SELECT n,h FROM owned WHERE user=? AND card=?", (user_id, card)).fetchone()
        if not row or row["h" if holo else "n"] < items.count((card, holo)):
            return False
    return True


def trade_value(items):
    return sum(POINTS[BY_ID[card]["rarity"]] * (HOLO_MULT if holo else 1) for card, holo in items)


def check_trade(db, users, give, want, now):
    low, high = sorted((trade_value(give), trade_value(want)))
    if high > low * TRADE_MAX_RATIO:
        raise GameError(f"El cambio está muy descompensado: un lado no puede valer más de {TRADE_MAX_RATIO} veces "
                        f"lo que el otro ({low} y {high} puntos).")
    for uid in users:
        user = db.execute("SELECT name,created,opened FROM users WHERE id=?", (uid,)).fetchone()
        if now - user["created"] < TRADE_MIN_AGE or user["opened"] < TRADE_MIN_OPENED:
            raise GameError(f"{user['name']} aún no puede intercambiar. Hacen falta {TRADE_MIN_AGE // 86400} días de "
                            f"antigüedad y {TRADE_MIN_OPENED} sobres abiertos.", 403)
        done = db.execute("SELECT n FROM progress WHERE user=? AND day=? AND key='trade'", (uid, day_of(now))).fetchone()
        if done and done["n"] >= TRADE_MAX_DAILY:
            raise GameError(f"{user['name']} ya ha hecho {TRADE_MAX_DAILY} intercambios hoy.", 409)


def propose_trade(db, user_id, to_name, give, want, now=None):
    now = int(now or time.time())
    give, want = parse_items(give), parse_items(want)
    if not give or not want:
        raise GameError("Elige al menos una carta de cada lado.")
    with transaction(db):
        other = find_user(db, to_name)["id"]
        if other == user_id:
            raise GameError("No puedes intercambiar contigo.")
        check_trade(db, (user_id, other), give, want, now)
        pending = db.execute("SELECT COUNT(*) FROM trades WHERE src=? AND status='pending'", (user_id,)).fetchone()[0]
        if pending >= TRADE_MAX_PENDING:
            raise GameError("Tienes demasiadas propuestas pendientes. Cancela alguna.", 409)
        if not has_cards(db, user_id, give):
            raise GameError("Ya no tienes alguna de las cartas que ofreces.", 409)
        if not has_cards(db, other, want):
            raise GameError("El otro jugador ya no tiene alguna de esas cartas.", 409)
        tid = db.execute("INSERT INTO trades(src,dst,created) VALUES(?,?,?)", (user_id, other, now)).lastrowid
        db.executemany("INSERT INTO trade_items VALUES(?,?,?,?)",
                       [(tid, "give", c, int(h)) for c, h in give] + [(tid, "want", c, int(h)) for c, h in want])
    return {"id": tid}


def move_card(db, src, dst, card, holo, now):
    col = "h" if holo else "n"
    db.execute(f"UPDATE owned SET {col}={col}-1 WHERE user=? AND card=?", (src, card))
    db.execute("DELETE FROM owned WHERE user=? AND card=? AND n=0 AND h=0", (src, card))
    add_card(db, dst, card, holo, now)


def answer_trade(db, user_id, trade_id, accept, now=None):
    now = int(now or time.time())
    with transaction(db):
        trade = db.execute("SELECT * FROM trades WHERE id=? AND (src=? OR dst=?)",
                           (trade_id, user_id, user_id)).fetchone()
        if not trade:
            raise GameError("Esa propuesta no existe.", 404)
        if trade["status"] != "pending":
            raise GameError("Esa propuesta ya está cerrada.", 409)
        if accept:
            if trade["dst"] != user_id:
                raise GameError("Solo puede aceptarla quien la recibe.", 403)
            items = {"give": [], "want": []}
            for r in db.execute("SELECT * FROM trade_items WHERE trade=?", (trade_id,)):
                items[r["side"]].append((r["card"], bool(r["holo"])))
            if not all(card in BY_ID for side in items.values() for card, _ in side):
                raise GameError("Alguna de las cartas ya no existe.", 409)
            check_trade(db, (trade["src"], trade["dst"]), items["give"], items["want"], now)
            if not has_cards(db, trade["src"], items["give"]) or not has_cards(db, trade["dst"], items["want"]):
                raise GameError("Uno de los dos ya no tiene alguna de las cartas.", 409)
            for card, holo in items["give"]:
                move_card(db, trade["src"], trade["dst"], card, holo, now)
            for card, holo in items["want"]:
                move_card(db, trade["dst"], trade["src"], card, holo, now)
            for uid in (trade["src"], trade["dst"]):
                refresh_stats(db, uid)
                bump(db, uid, now, "trade")
        status = "accepted" if accept else ("cancelled" if trade["src"] == user_id else "declined")
        db.execute("UPDATE trades SET status=?, closed=? WHERE id=?", (status, now, trade_id))
    return {"status": status}


def trades(db, user_id):
    rows = db.execute("""SELECT t.*, a.name src_name, b.name dst_name FROM trades t
        JOIN users a ON a.id=t.src JOIN users b ON b.id=t.dst WHERE t.src=? OR t.dst=?
        ORDER BY t.status='pending' DESC, COALESCE(t.closed,t.created) DESC LIMIT 80""", (user_id, user_id)).fetchall()
    out = []
    for t in rows:
        items = {"give": [], "want": []}
        for r in db.execute("SELECT * FROM trade_items WHERE trade=?", (t["id"],)):
            if r["card"] in BY_ID:
                items[r["side"]].append({"id": r["card"], "holo": bool(r["holo"])})
        mine = t["src"] == user_id
        out.append({"id": t["id"], "status": t["status"], "mine": mine, "created": t["created"],
                    "with": t["dst_name"] if mine else t["src_name"],
                    "give": items["give" if mine else "want"], "get": items["want" if mine else "give"]})
    return out
