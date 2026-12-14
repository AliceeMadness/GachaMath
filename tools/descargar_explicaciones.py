"""Descarga la explicación larga de cada carta de la Wikipedia en español.

Guarda data/explicaciones.json. Solo baja las cartas que aún no tienen texto, así
que basta con volver a ejecutarlo al añadir cartas. Para rehacer una, borra su
entrada del JSON; para rehacerlas todas, añade --todo. Las de data/explicaciones_propias.txt no se descargan.
"""
import html, json, re, sys, time, urllib.error, urllib.parse, urllib.request
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from cartas import CARDS, OWN_TEXTS

OUT = ROOT / "data" / "explicaciones.json"
MIN, MAX = 750, 1500
# Cartas cuyo nombre no coincide con el del artículo, o coincide con otra cosa.
TITULOS = {
    "clasificacion-de-los-grupos-finitos-simples": "Teorema de clasificación de grupos simples",
    "teorema-de-modularidad": "Teorema de Taniyama-Shimura", "teorema-egregio": "Theorema egregium",
    "teorema-de-geometrizacion": "Conjetura de geometrización de Thurston",
    "indecidibilidad-del-problema-de-la-parada": "Problema de la parada",
    "independencia-de-la-hipotesis-del-continuo": "Hipótesis del continuo",
    "grupo": "Grupo (matemática)", "esquema": "Esquema (matemática)", "variedad": "Variedad (matemáticas)",
    "teorema-de-liouville": "Teorema de Liouville (análisis complejo)",
    "teorema-de-la-aplicacion-de-riemann": "Teorema de representación conforme de Riemann",
    "teorema-de-dirichlet-sobre-progresiones": "Teorema de Dirichlet sobre progresiones aritméticas",
    "formula-de-euler-para-poliedros": "Teorema de Euler para poliedros", "teorema-minimax": "Minimax",
    "teorema-de-codificacion-de-canal-de-shannon": "Segundo teorema de Shannon",
    "trascendencia-de-pi": "Teorema de Lindemann-Weierstrass",
    "irracionalidad-de-la-raiz-de-2": "Raíz cuadrada de dos", "teorema-del-panal": "Conjetura del panal de abeja",
    "limite": "Límite (matemática)", "axiomas-zfc": "Axiomas de Zermelo-Fraenkel", "homologia": "Homología (matemática)",
    "teorema-de-euler-sobre-congruencias": "Teorema de Euler",
    "teorema-de-lagrange-sobre-grupos": "Teorema de Lagrange (teoría de grupos)",
    "desigualdad-isoperimetrica": "Isoperimetría",
    "teorema-de-los-siete-puentes-de-konigsberg": "Problema de los puentes de Königsberg",
    "teorema-de-los-numeros-pentagonales": "Teorema del número pentagonal",
    "teorema-de-zermelo-del-buen-orden": "Teorema del buen orden", "teorema-de-baire": "Teorema de categorías de Baire",
    "teorema-de-los-dos-cuadrados-de-fermat": "Teorema de Fermat sobre la suma de dos cuadrados",
    "continuidad": "Función continua", "ecuacion-de-ondas": "Ecuación de onda", "nudo": "Nudo (matemática)",
    "cuerpo": "Cuerpo (matemáticas)", "ideal": "Ideal (teoría de anillos)",
    "autovalores-y-autovectores": "Vector, valor y espacio propios", "determinante": "Determinante (matemática)",
    "congruencia": "Congruencia (teoría de números)", "criptografia-rsa": "RSA",
    "numero-ordinal": "Número ordinal (teoría de conjuntos)", "exponente-de-liapunov": "Exponente de Lyapunov",
    "teorema-del-angulo-inscrito": "Ángulo inscrito", "teorema-de-las-cuerdas": "Potencia de un punto",
    "formulas-de-cardano-vieta": "Relaciones de Cardano-Vieta",
    "teorema-de-las-raices-racionales": "Teorema de la raíz racional", "suma-de-una-serie-geometrica": "Serie geométrica",
    "divergencia-de-la-serie-armonica": "Serie armónica (matemática)", "regla-del-producto": "Regla del producto (cálculo)",
    "formula-de-cayley-para-arboles": "Fórmula de Cayley",
    "desigualdad-aritmetico-geometrica": "Desigualdad de las medias aritmética y geométrica",
    "numero-par-e-impar": "Números pares e impares", "primos-de-mersenne": "Número primo de Mersenne",
    "combinacion": "Combinación (matemáticas)", "punto": "Punto (geometría)", "area-del-circulo": "Círculo",
    "parabola": "Parábola (matemática)", "cono": "Cono (geometría)", "piramide": "Pirámide (geometría)",
    "seno": "Seno (trigonometría)", "tangente": "Tangente (trigonometría)", "funcion": "Función (matemática)",
    "sucesion": "Sucesión (matemática)", "matriz": "Matriz (matemática)", "traza": "Traza (álgebra lineal)",
    "distribucion-uniforme": "Distribución uniforme continua", "media-mediana-y-moda": "Medida de tendencia central",
    "cuboide-de-euler-perfecto": "Ladrillo de Euler", "problema-de-los-numeros-de-lychrel": "Número de Lychrel",
    "toro": "Toro (geometría)", "categoria": "Teoría de categorías", "arbol": "Árbol (teoría de grafos)", "anillo": "Anillo (matemática)",
}


def get(url):
    for attempt in range(8):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "article-fetcher/1.0 (python-urllib)"})
            return urllib.request.urlopen(req, timeout=40).read().decode("utf8")
        except urllib.error.HTTPError as e:
            if e.code == 404:
                return None
            if e.code not in (429, 503):
                raise
            time.sleep(int(e.headers.get("Retry-After") or 5) + attempt * 3)
        except (urllib.error.URLError, TimeoutError):
            time.sleep(5 + attempt * 5)
    raise RuntimeError("demasiados reintentos: " + url)


def api(host, **params):
    params.update(format="json", formatversion=2, redirects=1)
    return json.loads(get(f"https://{host}.wikipedia.org/w/api.php?" + urllib.parse.urlencode(params)))


def article(title):
    """(título real, HTML del cuerpo), o None si no existe o es una página de desambiguación."""
    page = get("https://es.wikipedia.org/wiki/" + urllib.parse.quote(title.replace(" ", "_")))
    if not page or "Wikipedia:Desambiguaci" in page:
        return None
    real = re.search(r"<title>(.*?) - Wikipedia", page).group(1)
    start = page.index('id="mw-content-text"')
    return html.unescape(real), page[page.index(">", start) + 1:]


# Comandos que la Wikipedia acepta y KaTeX no.
KATEX = [(r"\\mbox\b", r"\\text"), (r"\\sen(?![a-z])", r"\\operatorname{sen}"), (r"\\and(?![a-z])", r"\\land"),
         (r"\\or(?![a-z])", r"\\lor"), (r"\{align\*?\}", "{aligned}"), (r"(?<!\\)(\\\\)*\\$", "")]


class Article(HTMLParser):
    """Convierte el artículo en párrafos, con las fórmulas entre \\( y \\)."""
    VOID = {"br", "img", "hr", "input", "link", "meta", "wbr", "source", "col", "area"}
    SKIP_TAGS = {"table", "style", "script", "figure", "math", "sup.reference", "ol", "gallery"}
    SKIP_CLASS = re.compile(r"reference|infobox|hatnote|noprint|thumb|mw-editsection|rellink|toc|navbox|metadata|mw-empty|gallery|error")
    BLOCKS = {"p", "li", "dd", "blockquote"}
    END = re.compile(r"véase|referencia|nota|bibliograf|enlaces|fuentes|lecturas|galería|obras? |publicaci", re.I)

    def __init__(self):
        super().__init__()
        self.stack, self.skip, self.blocks, self.buf = [], 0, [], ""
        self.heading = None
        self.ended = False

    def flush(self):
        text = re.sub(r"\[\s*(?:cita requerida|\d+|n \d+)[^\]]*\]", "", self.buf)
        text = re.sub(r"[​⁠﻿]", "", text)
        text = re.sub(r"/[^/\s][^/]{0,60}/\s*ⓘ|ⓘ|[?]?ⓘ|\[[^\]]{1,40}\]ⓘ", "", text)  # pronunciación
        text = re.sub(r"\(\s*[,;]?\s*(?=[^\s\\])", "(", re.sub(r"\s+", " ", text)).strip()
        text = re.sub(r"\s+([,.;:)])(?!\S*\\\))", r"\1", text)
        self.buf = ""
        if text and not self.ended and not text.startswith("Este artículo "):
            self.blocks.append(text)

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "math" and not self.skip:
            # La página trae el LaTeX original en data-mw.
            tex = json.loads(attrs.get("data-mw") or "{}").get("body", {}).get("extsrc") or ""
            tex = re.sub(r"\s+", " ", tex).strip()
            for pattern, new in KATEX:
                tex = re.sub(pattern, new, tex)
            space = "" if not self.buf or self.buf[-1] in " (¿«\xa0" else " "
            self.buf += f"{space}\\({tex}\\)" if tex and self.heading is None else ""
        if tag in self.VOID:
            if tag == "br":
                self.buf += " "
            return
        # Los enunciados de los teoremas van en una tabla con este margen.
        statement = tag == "table" and "margin-right:4em" in (attrs.get("style") or "")
        skip = tag in self.SKIP_TAGS and not statement or bool(self.SKIP_CLASS.search(attrs.get("class") or ""))
        if not self.skip and (tag in self.BLOCKS or tag in ("h2", "h3", "h4", "ul", "dl")):
            self.flush()
            if tag in ("h2", "h3", "h4"):
                self.heading = ""
        if tag in ("sup", "sub") and not skip and not self.skip and self.heading is None:
            self.small = len(self.buf)
        self.stack.append((tag, skip))
        self.skip += skip

    small = None

    def handle_endtag(self, tag):
        if tag in self.VOID or not any(t == tag for t, _ in self.stack):
            return
        while self.stack:
            t, skip = self.stack.pop()
            self.skip -= skip
            if t == tag:
                break
        if self.skip:
            return
        if tag in ("sup", "sub") and self.small is not None:
            inner = self.buf[self.small:].strip()
            if self.buf[:self.small][-1:] not in "».,”" and re.fullmatch(r"[\w+\-−*/(), ]{1,15}", inner) and inner not in ("o", "a", "er", "os", "as"):
                mark = "^" if tag == "sup" else "_"
                self.buf = self.buf[:self.small] + f"\\({mark}{{{inner.replace('−', '-')}}}\\)"
            self.small = None
        elif tag in ("h2", "h3", "h4"):
            if tag == "h2":
                self.ended = self.ended or bool(self.END.search(self.heading or ""))
                if not self.ended:
                    self.blocks.append("##")
            self.heading = None
        elif tag in self.BLOCKS:
            self.flush()

    def handle_data(self, data):
        if self.skip:
            return
        if self.heading is not None:
            self.heading += data
        else:
            self.buf += data


def summarize(blocks):
    """La introducción entera si cabe, más lo que siga hasta tener un texto con cuerpo."""
    out, size = [], 0
    for block in blocks:
        if block == "##":
            if size >= MIN:
                break
            continue
        if out and out[-1].endswith(":") and len(block) < 70 and re.match(r"(Teorema|Lema|Desigualdad|Regla|Fórmula|Corolario)[^.:]*$", block):
            continue  # título del recuadro del enunciado
        if size >= MIN and size + len(block) > MAX and not out[-1].endswith(":"):
            break
        if size + len(block) > MAX + 500:
            cut = ""
            for sentence in re.split(r"(?<=[.!?]) (?=[A-ZÁÉÍÓÚÑ¿¡])", block):
                if size + len(cut) + len(sentence) > MAX + 200 or cut.count("\\(") != cut.count("\\)"):
                    break
                cut = (cut + " " + sentence).strip()
            if cut:
                out.append(cut)
            break
        out.append(block)
        size += len(block)
    while out and out[-1].endswith((":", ",", ";")):
        out.pop()
    return "\n".join(out)


def titles():
    found, people = {}, [c for c in CARDS if c.get("wiki")]
    for i in range(0, len(people), 40):
        group = people[i:i + 40]
        q = api("en", action="query", titles="|".join(c["wiki"] for c in group), prop="langlinks", lllang="es", lllimit=500)["query"]
        alias = {r["from"]: r["to"] for k in ("normalized", "redirects") for r in q.get(k, [])}
        pages = {p["title"]: p for p in q["pages"]}
        for c in group:
            t = c["wiki"]
            while t in alias:
                t = alias[t]
            links = pages.get(t, {}).get("langlinks")
            found[c["id"]] = links[0]["title"] if links else c["name"]
    return found


def main():
    done = json.loads(OUT.read_text("utf8")) if OUT.exists() and "--todo" not in sys.argv else {}
    todo = [c for c in CARDS if c["id"] not in done and c["id"] not in OWN_TEXTS]
    people = titles() if any(c.get("wiki") for c in todo) else {}
    missing = []
    for n, card in enumerate(todo, 1):
        title = TITULOS.get(card["id"]) or people.get(card["id"]) or card["name"]
        time.sleep(1)
        page = article(title)
        if not page:
            missing.append(f"{card['id']} ({title})")
            continue
        reader = Article()
        reader.feed(page[1])
        reader.flush()
        text = summarize(reader.blocks)
        if len(text) < 200:
            missing.append(f"{card['id']} ({title}: solo {len(text)} caracteres)")
            continue
        done[card["id"]] = {"titulo": page[0], "texto": text}
        if n % 25 == 0 or n == len(todo):
            print(f"{n}/{len(todo)}", flush=True)
            OUT.write_text(json.dumps(done, ensure_ascii=False, indent=0), "utf8")
    OUT.write_text(json.dumps(done, ensure_ascii=False, indent=0), "utf8")
    print("Sin texto:", *missing, sep="\n  ")


if __name__ == "__main__":
    main()
