"""Prepara las fotos del minijuego del puzle.

    python tools/puzles.py

Cada foto (retratos de matemáticos y fotos de la gente de la ANEM) se guarda cuadrada en
docs/img/puzle/<nombre al azar>.webp. Qué nombre corresponde a qué carta se apunta en
data/secreto/puzles.json y en supabase/secreto.sql, que no se suben al repositorio: así nadie
puede saber de quién es la cara mirando el archivo. Después de instalar.sql, pega también
supabase/secreto.sql en Supabase.
"""
import json
import secrets
from pathlib import Path

from PIL import Image

from cartas import CARDS

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "docs" / "img" / "puzle"
SECRET = ROOT / "data" / "secreto" / "puzles.json"
SIZE = 480
FONDO = (58, 15, 34)  # granate, detrás de las fotos redondas de la ANEM


def source(card):
    if card["type"] == "matematicos" and card.get("credit"):
        return ROOT / "docs" / "img" / "retratos" / f"{card['id']}.webp"
    foto = ROOT / "data" / "fotos" / f"{card['id']}.png"
    return foto if card["type"] == "anem" and foto.exists() else None


def square(path):
    im = Image.open(path).convert("RGBA")
    w, h = im.size
    if h > w:  # retrato: la cara suele estar arriba
        y0 = min(h - w, int(h * 0.06))
        im = im.crop((0, y0, w, y0 + w))
    elif w > h:
        x0 = (w - h) // 2
        im = im.crop((x0, 0, x0 + h, h))
    bg = Image.new("RGBA", im.size, FONDO + (255,))
    bg.alpha_composite(im)
    return bg.convert("RGB").resize((SIZE, SIZE), Image.LANCZOS)


def main():
    tokens = json.loads(SECRET.read_text("utf8")) if SECRET.exists() else {}
    cards = [(c, source(c)) for c in CARDS]
    cards = [(c, s) for c, s in cards if s]
    for c, _ in cards:
        tokens.setdefault(c["id"], secrets.token_hex(8))
    tokens = {c["id"]: tokens[c["id"]] for c, _ in cards}
    OUT.mkdir(parents=True, exist_ok=True)
    for c, src in cards:
        dst = OUT / f"{tokens[c['id']]}.webp"
        if not dst.exists() or dst.stat().st_mtime < src.stat().st_mtime:
            square(src).save(dst, quality=80, method=6)  # sin metadatos: no lleva el nombre dentro
    keep = {f"{t}.webp" for t in tokens.values()}
    for f in OUT.glob("*.webp"):
        if f.name not in keep:
            f.unlink()
    SECRET.parent.mkdir(parents=True, exist_ok=True)
    SECRET.write_text(json.dumps(tokens, indent=1, sort_keys=True) + "\n", "utf8")
    rows = ",\n".join(f"  ('{t}', '{i}')" for i, t in sorted(tokens.items(), key=lambda x: x[1]))
    (ROOT / "supabase" / "secreto.sql").write_text(
        "-- Qué foto es cada puzle. NO lo subas a GitHub. Pégalo en Supabase después de instalar.sql.\n"
        f"delete from juego.puzles;\ninsert into juego.puzles(token, carta) values\n{rows};\n"
        "select count(*) as puzles from juego.puzles;\n", "utf8")
    print(f"{len(tokens)} puzles. Pega supabase/secreto.sql en Supabase después de instalar.sql.")


if __name__ == "__main__":
    main()
