"""Alta, entrada y cambio de contraseña, en Supabase si está configurado y si no en local."""
from . import game, supabase
from .errors import GameError


def register(db, name, password, ip=None):
    if not supabase.enabled():
        return game.register(db, name, password)
    game.validate_name(name)
    game.validate_password(password)
    if db.execute("SELECT 1 FROM users WHERE name=?", (name,)).fetchone():
        raise GameError("Ese nombre de usuario ya está cogido.", 409)
    sb = supabase.create(name, password, ip)
    try:
        return game.insert_user(db, name, "", sb=sb)
    except GameError:
        supabase.delete(sb)
        raise


def login(db, name, password, ip=None):
    if not supabase.enabled():
        return game.login(db, name, password)
    wrong = GameError("Usuario o contraseña incorrectos.", 401)
    if not game.valid_name(name) or not isinstance(password, str) or not password:
        raise wrong
    row = db.execute("SELECT id,name,sb FROM users WHERE name=?", (name,)).fetchone()
    if row and not row["sb"]:
        # Cuenta creada antes de activar Supabase: se pasa al entrar.
        uid = game.login(db, name, password)
        try:
            sb = supabase.create(row["name"], password, ip)
            db.execute("UPDATE users SET sb=?, pw='' WHERE id=?", (sb, uid))
        except GameError as e:
            print(f"La cuenta {row['name']} sigue en local: {e}", flush=True)
        return uid
    found = supabase.login(name, password[:128], ip)
    if not found:
        raise wrong
    sb, real_name = found
    if row:
        if row["sb"] != sb:
            raise wrong
        return row["id"]
    # La cuenta está en Supabase pero no en esta base de datos (servidor nuevo): empieza de cero.
    return game.insert_user(db, real_name, "", sb=sb)


def change_password(db, user_id, old, new, ip=None):
    row = db.execute("SELECT name,sb FROM users WHERE id=?", (user_id,)).fetchone()
    if not row["sb"]:
        return game.change_password(db, user_id, old, new)
    found = supabase.login(row["name"], str(old)[:128], ip) if old else None
    if not found or found[0] != row["sb"]:
        raise GameError("La contraseña actual no es correcta.", 403)
    game.validate_password(new)
    supabase.set_password(row["sb"], new)
    db.execute("DELETE FROM sessions WHERE user=?", (user_id,))
