"""Catálogo de cartas: lee data/*.txt una vez al importarse."""
import json
import re
import unicodedata
from pathlib import Path
from urllib.parse import quote

DATA = Path(__file__).resolve().parent.parent / "data"

# De menor a mayor. "odds" es la probabilidad de cada carta normal del sobre.
RARITIES = [
    {"id": "common", "name": "Common", "points": 10, "odds": 0.60},
    {"id": "rare", "name": "Rare", "points": 30, "odds": 0.25},
    {"id": "ultrarare", "name": "Ultrarare", "points": 100, "odds": 0.10},
    {"id": "epic", "name": "Epic", "points": 300, "odds": 0.038},
    {"id": "mythic", "name": "Mythic", "points": 1000, "odds": 0.010},
    {"id": "legendary", "name": "Legendary", "points": 5000, "odds": 0.002},
]
RARITY_RANK = {r["id"]: i for i, r in enumerate(RARITIES)}
POINTS = {r["id"]: r["points"] for r in RARITIES}

FIELDS = {
    "geo": "Geometría", "ana": "Análisis", "alg": "Álgebra", "num": "Teoría de números",
    "top": "Topología", "com": "Combinatoria", "pro": "Probabilidad", "log": "Lógica y conjuntos",
    "din": "Sistemas dinámicos", "apl": "Matemática aplicada",
}
TYPES = {
    "problemas": "Problema del milenio", "matematicos": "Matemáticos",
    "teoremas": "Teoremas", "definiciones": "Definiciones", "conjeturas": "Conjeturas",
    "maquinas": "Máquinas que demuestran",
}
GREEK = {"π": "pi", "φ": "phi", "γ": "gamma", "σ": "sigma", "χ": "chi", "℘": "p"}

# Cartas publicadas que han cambiado de nombre: id antiguo -> id actual. Así nadie las pierde.
RENAMED = {
    "metodo-de-euler": "metodo-de-euler-explicito",
    "teorema-de-los-siete-puentes-de-konigsberg": "problema-de-los-siete-puentes-de-konigsberg",
}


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
            if len(parts) != 5 or parts[1] not in FIELDS or rarity is None:
                raise ValueError(f"{kind}.txt:{n}: línea mal formada: {line[:60]}")
            name, field, meta, extra, text = (p.strip() for p in parts)
            card = {"id": slug(name), "name": name, "type": kind, "field": field,
                    "rarity": rarity, "meta": meta, "text": text}
            if kind == "matematicos":
                card["wiki"] = extra
                if card["id"] in credits:
                    card["credit"] = credits[card["id"]]
            else:
                if extra:  # sin fórmula, la carta lleva la imagen alta
                    card["tex"] = extra
                if card["id"] in logos:
                    card["credit"] = logos[card["id"]]
            cards.append(card)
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


def load_own_texts():
    """data/explicaciones_propias.txt: bloques "= id" seguidos de párrafos."""
    out, file = {}, DATA / "explicaciones_propias.txt"
    for block in re.split(r"^= ", file.read_text("utf8") if file.exists() else "", flags=re.M)[1:]:
        card, _, text = block.partition("\n")
        out[card.strip()] = "\n".join(line for line in text.splitlines() if line.strip())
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
