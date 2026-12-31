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
# Sistema de pena: tras tantos sobres seguidos sin Mítica ni Legendaria, el siguiente
# trae una seguro en la última carta, Legendaria con esta probabilidad y si no Mítica.
PITY_PACKS = 20
PITY_LEGENDARY = 0.05
# Mejora a holo: con esta cantidad de copias normales repetidas (además de la tuya), una pasa a holo.
UPGRADE_COST = 5
# Ultralegendaria: quien tiene todas las demás cartas la encuentra en la última carta de un sobre con esta probabilidad.
ULTRA_ODDS = 1 / 500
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
TRADE_PAIR_DAYS = 3  # con la misma persona, un intercambio cada tantos días
TRADE_PAIR_GAP = TRADE_PAIR_DAYS * 86400

# Mercado
MARKET_MAX = 5  # peticiones abiertas por jugador
MARKET_DAILY = 30  # peticiones nuevas al día
MARKET_LIST = 200  # peticiones de otros que se muestran

# Mensajes: el de una propuesta de intercambio y el chat global.
NOTE_MAX = 300  # letras del mensaje de una propuesta
CHAT_MAX = 300  # letras de un mensaje del chat
CHAT_GAP = 3  # segundos entre dos mensajes del mismo jugador
CHAT_DAILY = 300  # mensajes al día por jugador
CHAT_LIST = 100  # mensajes que se muestran
CHAT_KEEP_DAYS = 7  # los más antiguos se borran

# Minijuegos. El servidor elige las preguntas, guarda las respuestas y mide el tiempo.
# Cada premio se puede ganar una vez al día; se puede seguir jugando sin premio.
GAME_GAP = 3            # años que separan, como poco, dos cartas de la misma pregunta
CHRONO_CARDS = 4        # cartas que hay que ordenar en cada ronda de Cronología
CHRONO_SECONDS = 40     # tiempo por ronda
CHRONO_GOAL = 2         # rondas seguidas para el premio
CHRONO_RARITIES = "'ultrarare', 'epic', 'mythic', 'legendary'"  # en Cronología, solo cartas de más que Rara
CHRONO_REWARD = 2
HILO_SECONDS = 12       # tiempo por respuesta en Más alto o más bajo
HILO_GOAL = 5
HILO_REWARD = 2
PUZZLE_SIDE = 6         # 6 x 6 = 36 piezas
PUZZLE_MIN_SECONDS = 30 # un puzle resuelto antes no cuenta
PUZZLE_MAX_SWAPS = 600
PUZZLE_REWARD = 1       # por montarlo
PUZZLE_NAME_REWARD = 1  # y otro si se adivina de quién es
PUZZLE_GUESS_SECONDS = 20  # para elegir quién es entre tres nombres, desde que se monta

# Supabase identifica las cuentas por correo. Este dominio está reservado para uso interno:
# no existe ningún buzón y nunca se envía nada. Debe coincidir con docs/js/config.js.
EMAIL_DOMAIN = "gachamath.internal"

# id, texto, contador, objetivo (None: todas), sobres de premio
DAILY = [
    ("d-open", "Abre 5 sobres", "open", 5, 1),
    ("d-new", "Consigue 3 cartas que no tengas", "new", 3, 1),
    ("d-ultra", "Saca una carta Ultrarara o mejor", "ultra", 1, 1),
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
    ("m-mythic", "Saca tu primera Mítica", "mythic", 1, 2),
    ("m-legend", "Saca tu primera Legendaria", "legendary", 1, 5),
    ("m-legends", "Saca todas las Legendarias", "legendary", None, 20),
    ("m-holo", "Saca tu primera carta holo", "holos", 1, 1),
    ("m-holo-10", "Saca 10 cartas holo", "holos", 10, 3),
    ("m-100p", "Abre 100 sobres", "opened", 100, 3),
    ("m-1000p", "Abre 1000 sobres", "opened", 1000, 10),
]

# Minicolecciones: tener a la vez todas las cartas de un campo o de una categoría (cuentan también
# las de los intercambios). El premio, en sobres, crece con el tamaño y se recoge una vez.
# id, texto, ("campo" o "tipo", valor)
SETS = [
    ("c-matematicos", "Todos los matemáticos", ("tipo", "matematicos")),
    ("c-teoremas", "Todos los teoremas", ("tipo", "teoremas")),
    ("c-definiciones", "Todas las definiciones", ("tipo", "definiciones")),
    ("c-conjeturas", "Todas las conjeturas", ("tipo", "conjeturas")),
    ("c-problemas", "Los siete problemas del milenio", ("tipo", "problemas")),
    ("c-maquinas", "Todas las máquinas que demuestran", ("tipo", "maquinas")),
    ("c-paradojas", "Todas las paradojas", ("tipo", "paradojas")),
    ("c-acertijos", "Todos los problemas y acertijos", ("tipo", "acertijos")),
    ("c-software", "Todo el software", ("tipo", "software")),
    ("c-instrumentos", "Todas las máquinas e instrumentos", ("tipo", "instrumentos")),
    ("c-libros", "Todos los libros", ("tipo", "libros")),
    ("c-articulos", "Todos los artículos y cartas", ("tipo", "articulos")),
    ("c-divulgacion", "Toda la divulgación", ("tipo", "divulgacion")),
    ("c-anem", "Toda la ANEM", ("tipo", "anem")),
    ("c-g-jda-2026", "Toda la Junta Directiva de la ANEM 2026-27", ("grupo", "jda-2026")),
    ("c-g-jda-2025", "Toda la Junta Directiva de la ANEM 2025-26", ("grupo", "jda-2025")),
    ("c-g-comite-enem", "Todo el Comité Organizador del ENEM València 2027", ("grupo", "comite-enem")),
    ("c-g-comite-liga", "Todo el Comité de la Liga Matemática", ("grupo", "comite-liga")),
    ("c-g-socias", "Todas las universidades socias de la ANEM", ("grupo", "socias")),
    ("c-g-equipos", "Todos los equipos de la IV Liga Matemática", ("grupo", "equipos")),
    ("c-g-enem", "Todos los ENEM, del I al XXVIII", ("grupo", "enem")),
    ("c-geo", "Toda la geometría", ("campo", "geo")),
    ("c-ana", "Todo el análisis", ("campo", "ana")),
    ("c-alg", "Toda el álgebra", ("campo", "alg")),
    ("c-num", "Toda la teoría de números", ("campo", "num")),
    ("c-top", "Toda la topología", ("campo", "top")),
    ("c-com", "Toda la combinatoria", ("campo", "com")),
    ("c-pro", "Toda la probabilidad", ("campo", "pro")),
    ("c-log", "Toda la lógica y los conjuntos", ("campo", "log")),
    ("c-din", "Todos los sistemas dinámicos", ("campo", "din")),
    ("c-apl", "Toda la matemática aplicada", ("campo", "apl")),
]


def set_reward(size):
    """Sobres por completar una minicolección de tantas cartas."""
    return 2 if size <= 10 else 4 if size <= 40 else 6 if size <= 100 else 10 if size <= 250 else 15
