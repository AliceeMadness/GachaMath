"""Descarga retratos con licencia libre de Wikimedia y guarda sus créditos.

Necesita Pillow. Solo hace falta volver a ejecutarlo al añadir matemáticos.
"""
import html, io, json, re, sys, time, urllib.error, urllib.parse, urllib.request
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from cartas import CARDS

API = "https://en.wikipedia.org/w/api.php?"
OUT = ROOT / "docs" / "img" / "retratos"
CREDITS = ROOT / "data" / "creditos.json"
# Su imagen en la Wikipedia es una portada, un grupo o no se ve a la persona.
SIN_RETRATO = {
    "qin-jiushao", "rafael-bombelli", "luitzen-brouwer",
    "al-karaji", "ludovico-ferrari", "christian-goldbach",
    "jean-robert-argand", "gilles-de-roberval", "papo-de-alejandria",
    "ernst-steinitz", "klaus-wagner", "mitchell-feigenbaum", "grant-sanderson",
}


def get(url):
    for attempt in range(6):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "portrait-fetcher/1.0 (python-urllib)"})
            return urllib.request.urlopen(req, timeout=40).read()
        except urllib.error.HTTPError as e:
            if e.code not in (429, 503):
                raise
            time.sleep(int(e.headers.get("Retry-After") or 5) + attempt * 3)
    raise RuntimeError("demasiados reintentos: " + url)


def query(titles, **params):
    params.update(action="query", format="json", formatversion=2, redirects=1, titles="|".join(titles))
    return json.loads(get(API + urllib.parse.urlencode(params)))["query"]


def chunks(items, n=40):
    for i in range(0, len(items), n):
        yield items[i:i + n]


def plain(text):
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", text or ""))).strip()[:140]


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    credits = json.loads(CREDITS.read_text("utf8")) if CREDITS.exists() else {}
    todo = [c for c in CARDS if c.get("wiki") and c["id"] not in credits and c["id"] not in SIN_RETRATO]
    files = {}
    for group in chunks(todo):
        q = query([c["wiki"] for c in group], prop="pageimages", piprop="name", pilimit=50)
        alias = {r["from"]: r["to"] for k in ("normalized", "redirects") for r in q.get(k, [])}
        pages = {p["title"]: p for p in q["pages"]}
        for c in group:
            t = c["wiki"]
            while t in alias:
                t = alias[t]
            name = pages.get(t, {}).get("pageimage")
            print("ok " if name else "SIN IMAGEN", c["name"], name or "")
            if name:
                files[c["id"]] = "File:" + name.replace("_", " ")
    info = {}
    for group in chunks(sorted(set(files.values()))):
        q = query(group, prop="imageinfo", iiprop="url|extmetadata", iiurlwidth=500)
        alias = {r["to"]: r["from"] for r in q.get("normalized", [])}
        for p in q["pages"]:
            if p.get("imageinfo"):
                info[p["title"]] = info[alias.get(p["title"], p["title"])] = p["imageinfo"][0]
    for cid, name in files.items():
        i = info.get(name)
        if not i:
            print("SIN INFO", cid, name)
            continue
        meta = i["extmetadata"]
        lic = plain(meta.get("LicenseShortName", {}).get("value"))
        if not re.match(r"(public domain|pd|cc|no restrictions|attribution|gfdl|ogl)", lic, re.I):
            print("LICENCIA NO VÁLIDA", cid, lic)
            continue
        try:
            im = Image.open(io.BytesIO(get(i.get("thumburl") or i["url"]))).convert("RGB")
        except Exception as e:
            print("FALLO", cid, e)
            continue
        im.thumbnail((360, 520))
        im.save(OUT / f"{cid}.webp", quality=78)
        credits[cid] = {"autor": plain(meta.get("Artist", {}).get("value")) or "Autor desconocido",
                        "licencia": lic, "fuente": i["descriptionurl"]}
        CREDITS.write_text(json.dumps(credits, ensure_ascii=False, indent=1), "utf8")
        time.sleep(0.4)
    print(len(credits), "retratos")


main()
