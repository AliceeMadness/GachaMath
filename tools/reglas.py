"""Reglas del juego. Al cambiar algo, ejecuta `python tools/construir.py` y vuelve a
pegar supabase/instalar.sql en el SQL Editor de Supabase."""

PACK_SECONDS = 5 * 60
PACK_SECONDS_WEEKEND = 4 * 60  # sábados y domingos, en hora de España
WEEKEND_ZONE = "Europe/Madrid"
# Racha diaria: el día n seguido se recogen n sobres, hasta este máximo. Saltarse un día la reinicia.
STREAK_MAX = 7
PACK_MAX = 20
PACK_START = 10
PACK_SIZE = 5
HOLO_ODDS = 0.05  # una de cada 20 cartas
HOLO_MULT = 10
# Sistema de pena: tras tantos sobres seguidos sin Mythic ni Legendary, el siguiente
# trae una seguro en la última carta, Legendary con esta probabilidad y si no Mythic.
PITY_PACKS = 20
PITY_LEGENDARY = 0.05
PAGE_SIZE = 50
NAMES_MAX = 8  # sugerencias del buscador de jugadores
NAME_MAX = 25  # letras del nombre de usuario

# Frenan las granjas de cuentas: crear muchas, abrir sus sobres y pasar lo bueno a una sola.
TRADE_MAX_CARDS = 6
TRADE_MAX_PENDING = 20
TRADE_MAX_PROPOSALS = 60  # al día
TRADE_MIN_HOURS = 12
TRADE_MIN_OPENED = 30
TRADE_MAX_RATIO = 20
TRADE_MAX_DAILY = 5

# Supabase identifica las cuentas por correo. Este dominio está reservado para uso interno:
# no existe ningún buzón y nunca se envía nada. Debe coincidir con docs/js/config.js.
EMAIL_DOMAIN = "gachamath.internal"

# id, texto, contador, objetivo (None: todas), sobres de premio
DAILY = [
    ("d-open", "Abre 5 sobres", "open", 5, 1),
    ("d-new", "Consigue 3 cartas que no tengas", "new", 3, 1),
    ("d-ultra", "Saca una carta Ultrarare o mejor", "ultra", 1, 1),
    ("d-open-15", "Abre 15 sobres", "open", 15, 2),
    ("d-trade", "Completa un intercambio", "trade", 1, 1),
]
MILESTONES = [
    ("m-50", "Saca 50 cartas distintas en tus sobres", "unique", 50, 2),
    ("m-150", "Saca 150 cartas distintas en tus sobres", "unique", 150, 3),
    ("m-300", "Saca 300 cartas distintas en tus sobres", "unique", 300, 4),
    ("m-500", "Saca 500 cartas distintas en tus sobres", "unique", 500, 5),
    ("m-750", "Saca 750 cartas distintas en tus sobres", "unique", 750, 6),
    ("m-1000", "Saca 1000 cartas distintas en tus sobres", "unique", 1000, 8),
    ("m-1500", "Saca 1500 cartas distintas en tus sobres", "unique", 1500, 10),
    ("m-all", "Saca todas las cartas de la colección", "unique", None, 20),
    ("m-mythic", "Saca tu primera Mythic", "mythic", 1, 2),
    ("m-legend", "Saca tu primer problema del milenio", "legendary", 1, 5),
    ("m-legends", "Saca los siete problemas del milenio", "legendary", None, 20),
    ("m-holo", "Saca tu primera carta holo", "holos", 1, 1),
    ("m-holo-10", "Saca 10 cartas holo", "holos", 10, 3),
    ("m-100p", "Abre 100 sobres", "opened", 100, 3),
    ("m-1000p", "Abre 1000 sobres", "opened", 1000, 10),
]
