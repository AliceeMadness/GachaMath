"""Catálogo de cartas: lee data/*.txt una vez al importarse."""
import json
import re
import unicodedata
from pathlib import Path
from urllib.parse import quote

DATA = Path(__file__).resolve().parent.parent / "data"

# De menor a mayor. "odds" es la probabilidad de cada carta normal del sobre.
RARITIES = [
    {"id": "common", "name": "Común", "points": 10, "odds": 0.60},
    {"id": "rare", "name": "Rara", "points": 30, "odds": 0.25},
    {"id": "ultrarare", "name": "Ultrarara", "points": 100, "odds": 0.10},
    {"id": "epic", "name": "Épica", "points": 300, "odds": 0.038},
    {"id": "mythic", "name": "Mítica", "points": 1000, "odds": 0.010},
    {"id": "legendary", "name": "Legendaria", "points": 5000, "odds": 0.002},
    # No sale en el sorteo normal: solo a quien tiene todas las demás (reglas.ULTRA_ODDS).
    {"id": "ultralegendary", "name": "Ultralegendaria", "points": 25000, "odds": 0},
]
ULTRA = "ultralegendary"
RARITY_RANK = {r["id"]: i for i, r in enumerate(RARITIES)}
POINTS = {r["id"]: r["points"] for r in RARITIES}

FIELDS = {
    "geo": "Geometría", "ana": "Análisis", "alg": "Álgebra", "num": "Teoría de números",
    "top": "Topología", "com": "Combinatoria", "pro": "Probabilidad", "log": "Lógica y conjuntos",
    "din": "Sistemas dinámicos", "apl": "Matemática aplicada", "anem": "ANEM",
}
TYPES = {
    "problemas": "Problema del milenio", "matematicos": "Matemáticos",
    "teoremas": "Teoremas", "definiciones": "Definiciones", "conjeturas": "Conjeturas",
    "maquinas": "Máquinas que demuestran", "paradojas": "Paradojas", "acertijos": "Problemas y acertijos",
    "software": "Software", "instrumentos": "Máquinas e instrumentos", "libros": "Libros",
    "articulos": "Artículos y cartas", "divulgacion": "Divulgación", "anem": "ANEM", "unica": "Carta única",
}
# Las cartas de la ANEM van en grupos (una persona puede estar en varios): cada uno es una minicolección.
GROUPS = {
    "jda-2026": "Junta Directiva 2026-27", "jda-2025": "Junta Directiva 2025-26",
    "comite-liga": "Comité de la Liga", "comite-enem": "Comité del ENEM València 2027",
    "socias": "Universidades socias", "equipos": "Equipos de la IV Liga", "enem": "Ediciones del ENEM",
}
GREEK = {"π": "pi", "φ": "phi", "γ": "gamma", "σ": "sigma", "χ": "chi", "℘": "p"}

# Cartas publicadas que han cambiado de nombre: id antiguo -> id actual. Así nadie las pierde.
RENAMED = {
    "metodo-de-euler": "metodo-de-euler-explicito",
    "teorema-de-los-siete-puentes-de-konigsberg": "problema-de-los-siete-puentes-de-konigsberg",
}


def year(card):
    """Año de la carta para los minijuegos: el primero que dice su origen. None si es aproximado."""
    if "enem" in card.get("groups", ()):
        return int(card["name"].rsplit(" ", 1)[1])
    if card["type"] == "anem" and (card.get("groups") or re.search(r"de la ANEM, \d{4}-", card["meta"])):
        return None  # las personas: su año es el del cargo, no sirve
    m = card["meta"]
    if re.search(r"hacia|siglo|\bs\. |años|antes de|^desde", m, re.I):
        return None
    x = re.search(r"\b(\d{3,4})\b(\s*a\.\s*C\.)?", m)
    y = x and int(x[1]) * (-1 if x[2] else 1)
    return y if y and -3000 <= y <= 2030 else None


def slug(name):
    name = "".join(GREEK.get(ch, ch) for ch in name).replace("ł", "l")
    name = unicodedata.normalize("NFKD", name).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", "-", name).strip("-")


def load():
    credits_file = DATA / "creditos.json"
    credits = json.loads(credits_file.read_text("utf8")) if credits_file.exists() else {}
    # Las cartas que llevan un logo como dibujo: su autor y licencia.
    logos = json.loads((DATA / "logos" / "creditos.json").read_text("utf8"))
    cards = []
    for kind in TYPES:
        rarity = None
        for n, line in enumerate((DATA / f"{kind}.txt").read_text("utf8").splitlines(), 1):
            if not line.strip() or line.startswith("#"):
                continue
            if line.startswith("= "):
                rarity = line[2:].strip().lower()
                if rarity not in RARITY_RANK:
                    raise ValueError(f"{kind}.txt:{n}: rareza desconocida {rarity!r}")
                continue
            parts = line.split(" :: ")
            # La carta única no es de ningún campo: es de todos.
            if len(parts) != 5 or rarity is None or (parts[1] not in FIELDS and not (kind == "unica" and parts[1] == "*")):
                raise ValueError(f"{kind}.txt:{n}: línea mal formada: {line[:60]}")
            name, field, meta, extra, text = (p.strip() for p in parts)
            card = {"id": slug(name), "name": name, "type": kind, "field": field,
                    "rarity": rarity, "meta": meta, "text": text}
            if kind == "anem":  # la cuarta columna son los grupos; la imagen es alta
                card["groups"] = [g for g in extra.split(",") if g]
                if any(g not in GROUPS for g in card["groups"]):
                    raise ValueError(f"{kind}.txt:{n}: grupo desconocido en {extra!r}")
                if card["id"] in logos:
                    card["credit"] = logos[card["id"]]
            elif kind == "matematicos":
                card["wiki"] = extra
                if card["id"] in credits:
                    card["credit"] = credits[card["id"]]
            else:
                if extra:  # sin fórmula, la carta lleva la imagen alta
                    card["tex"] = extra
                if card["id"] in logos:
                    card["credit"] = logos[card["id"]]
            cards.append(card)
    for card in cards:
        card["year"] = year(card)
    if len({c["id"] for c in cards}) != len(cards):
        ids = [c["id"] for c in cards]
        raise ValueError(f"cartas repetidas: {sorted({i for i in ids if ids.count(i) > 1})}")
    # El número de carta va de lo más raro a lo más común; el id no cambia nunca.
    cards.sort(key=lambda c: -RARITY_RANK[c["rarity"]])
    for number, card in enumerate(cards, 1):
        card["n"] = number
    return cards


CARDS = load()
BY_ID = {c["id"]: c for c in CARDS}
BY_RARITY = {r["id"]: [c["id"] for c in CARDS if c["rarity"] == r["id"]] for r in RARITIES}
# La colección «completa» son todas menos la Ultralegendaria, que se desbloquea al completarla.
BASE = [c for c in CARDS if c["rarity"] != ULTRA]


def load_own_texts():
    """data/explicaciones_propias.txt y _anem.txt: bloques "= id" seguidos de párrafos."""
    out = {}
    for file in (DATA / "explicaciones_propias.txt", DATA / "explicaciones_anem.txt"):
        for block in re.split(r"^= ", file.read_text("utf8") if file.exists() else "", flags=re.M)[1:]:
            card, _, text = block.partition("\n")
            out[card.strip()] = "\n".join(line for line in text.splitlines() if line.strip() and not line.startswith("#"))
    return out


OWN_TEXTS = load_own_texts()


def load_details():
    """Explicación larga de cada carta: {id: {"text", "source"}}."""
    file = DATA / "explicaciones.json"
    wiki = json.loads(file.read_text("utf8")) if file.exists() else {}
    out = {card: {"text": d["texto"], "title": d["titulo"],
                  "source": "https://es.wikipedia.org/wiki/" + quote(d["titulo"].replace(" ", "_"))}
           for card, d in wiki.items()}
    return out | {card: {"text": text} for card, text in OWN_TEXTS.items()}


DETAILS = load_details()
