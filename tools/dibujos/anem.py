"""Cartas de la ANEM: personas, equipos de la Liga, ediciones del ENEM y universidades socias.

Son láminas altas (560x536): con cam(1) se ve x en [-1,3, 1,3] e y en [-1,24, 1,24].
Las personas llevan un medallón con sus iniciales y un anillo por cada grupo en el que están;
las universidades, la ANEM y la Liga, su logotipo."""
from pathlib import Path

from PIL import Image

from escenas import *
from cartas import CARDS
from discreta import logo

ANEM = [c for c in CARDS if c["type"] == "anem"]
LOGOS = Path(__file__).resolve().parent.parent.parent / "data" / "logos"
FOTOS = LOGOS.parent / "fotos"  # fotos oficiales de la Junta, ya recortadas en círculo
ROMANOS = ["I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X", "XI", "XII", "XIII", "XIV", "XV", "XVI",
           "XVII", "XVIII", "XIX", "XX", "XXI", "XXII", "XXIII", "XXIV", "XXV", "XXVI", "XXVII", "XXVIII"]
# Color del anillo de cada grupo de personas.
ANILLO = {"jda-2026": 0, "jda-2025": 3, "comite-liga": 4, "comite-enem": 1}
GRUPO_LIGA = {"Sarga": 5, "Taupi": 3, "Belinda": 1}


def redondeado(x0, x1, y0, y1, r, n=12):
    """Rectángulo con las esquinas redondeadas."""
    ps = []
    for cx, cy, a0 in ((x1 - r, y1 - r, 0), (x0 + r, y1 - r, pi / 2), (x0 + r, y0 + r, pi), (x1 - r, y0 + r, 3 * pi / 2)):
        t = lin(a0, a0 + pi / 2, n)
        ps += list(zip(cx + r * cos(t), cy + r * sin(t)))
    return ps


def claro(nombre):
    """¿El logotipo es casi todo blanco? Entonces va sobre una placa oscura."""
    a = np.asarray(Image.open(LOGOS / f"{nombre}.png").convert("RGBA")).astype(float) / 255
    op = a[..., 3] > .5
    if op.mean() > .9:  # con su propio fondo (un JPG blanco, por ejemplo): placa clara
        return False
    return (a[..., :3][op].mean(1) > .85).mean() > .25


def placa(nombre, cy=.05, ancho=2.1, alto=1.5):
    im = Image.open(LOGOS / f"{nombre}.png")
    k = im.width / im.height
    h = min(alto, ancho / k)
    fondo = 7 if claro(nombre) else 2
    poly(redondeado(-h * k / 2 - .14, h * k / 2 + .14, cy - h / 2 - .14, cy + h / 2 + .14, .1), fondo, 1, 2.5, e=0, z=3)
    logo(nombre, h, cy=cy)


def iniciales(nombre):
    w = nombre.split()
    return (w[0][0] + (w[-2] if len(w) >= 3 else w[-1])[0]).upper()


def foto(c):
    """La foto oficial, con un anillo por cada grupo alrededor."""
    grupos = [g for g in c["groups"] if g in ANILLO]
    r = 1.0 - .075 * max(0, len(grupos) - 1)
    a = np.asarray(Image.open(FOTOS / f"{c['id']}.png").convert("RGBA")).astype(float) / 255
    img(a, (-r, r, -r, r), z=4)
    circ(0, 0, r * .99, 2, f=0, w=2.5, z=4.5)  # borde claro: no todas las fotos traen el marco de la ANEM
    for k, g in enumerate(grupos):
        circ(0, 0, r + .05 + .075 * k, ANILLO[g], f=0, w=5, z=3)


def medallon(c):
    grupos = [g for g in c["groups"] if g in ANILLO]
    circ(0, .08, .62, 7, f=1, w=0, z=3)
    circ(0, .08, .62, 2, f=0, w=3, z=4)
    tx(0, .08, iniciales(c["name"]), 64, 2, b=True, z=6)
    for k, g in enumerate(grupos):
        circ(0, .08, .74 + .11 * k, ANILLO[g], f=0, w=7, z=3)
    if c["rarity"] == "mythic":  # laurel: dos ramas de hojas
        r = .8 + .11 * len(grupos)
        for lado in (-1, 1):
            for t in lin(-1.15, .95, 9):
                x, y = lado * r * cos(t), .08 + r * sin(t)
                ang_ = t + lado * pi / 2 + (0 if lado > 0 else pi)
                hoja = [(x + .09 * cos(ang_ + s) * (1 if s == 0 else .5), y + .09 * sin(ang_ + s) * (1 if s == 0 else .5))
                        for s in (0, 1.3, pi, -1.3)]
                poly(hoja, 0, .9, 1.2, z=5)
        tx(0, -1.06, "★", 30, 0, z=6)


def dragon(n=10):
    """Curva del dragón de Heighway tras n pliegues."""
    giros = [1]
    for _ in range(n - 1):
        giros = giros + [1] + [-g for g in giros[::-1]]
    p, d, ps = np.array([0., 0.]), np.array([1., 0.]), [(0., 0.)]
    for g in [0] + giros:
        if g:
            d = np.array([-d[1], d[0]]) * g
        p = p + d
        ps.append(tuple(p))
    return np.array(ps)


def escudo(color):
    ps = [(-.78, .9), (.78, .9)] + [(.78 * cos(a), .05 - .95 * sin(a)) for a in lin(0, pi, 40)]
    poly(ps, color, .85, 4, e=2, z=3)
    poly([(x * .86, (y - .05) * .86 + .05) for x, y in ps], 7, .55, 1.5, e=color, z=3.2)


def figura_equipo(i):
    """El símbolo de cada equipo, dentro del escudo (centrado en y=0)."""
    def ajusta(ps, w=1.0, h=1.0, cy=.05):
        ps = ps - ps.min(0)
        s = min(w / max(ps[:, 0].max(), 1e-9), h / max(ps[:, 1].max(), 1e-9))
        ps = ps * s
        return ps - [ps[:, 0].max() / 2, ps[:, 1].max() / 2 - cy]
    if i in ("dragon-de-heighway", "dragones-de-cantoblanco"):
        ps = ajusta(dragon(10 if i == "dragon-de-heighway" else 8), 1.2, 1.05)
        ln(ps[:, 0], ps[:, 1], 0 if i == "dragon-de-heighway" else 1, 2.2, z=6)
    elif i == "fibonachos":
        F = [1, 1, 2, 3, 5, 8]
        pts = []
        cx, cy, a = 0.0, 0.0, 0.0
        for k, f in enumerate(F):
            t = lin(a, a + pi / 2, 30)
            pts += list(zip(cx + f * cos(t), cy + f * sin(t)))
            nx_, ny_ = cx + f * cos(a + pi / 2), cy + f * sin(a + pi / 2)
            if k + 1 < len(F):
                cx, cy = nx_ - F[k + 1] * cos(a + pi / 2), ny_ - F[k + 1] * sin(a + pi / 2)
            a += pi / 2
        ps = ajusta(np.array(pts), 1.05, .9)
        ln(ps[:, 0], ps[:, 1], 0, 3.5, z=6)
        poly([(-.45, -.55), (.45, -.55), (0, -.2)], 0, .9, 2, e=1, z=6)  # un nacho
    elif i == "manzanitas":
        t = lin(0, tau, 200)
        r = .42 * (1 - .18 * sin(t) ** 8 + .05 * cos(2 * t))
        poly(np.c_[r * cos(t), .0 + r * sin(t) * .95 - .02], 1, .95, 2.5, e=2, z=6)
        seg((0, .36), (.06, .58), c=2, w=4, z=7)
        poly([(.07, .5), (.3, .62), (.12, .44)], 4, .95, 1.5, z=7)
    elif i == "los-manchematicos":
        poly([(-.12, -.6), (.12, -.6), (.07, .05), (-.07, .05)], 2, .9, 2, z=6)
        for k in range(4):
            a = pi / 4 + k * pi / 2
            seg((0, .1), (.62 * cos(a), .1 + .62 * sin(a)), c=0, w=4, z=7)
            poly([(.18 * cos(a) - .07 * sin(a), .1 + .18 * sin(a) + .07 * cos(a)),
                  (.6 * cos(a) - .1 * sin(a), .1 + .6 * sin(a) + .1 * cos(a)),
                  (.6 * cos(a), .1 + .6 * sin(a)), (.18 * cos(a), .1 + .18 * sin(a))], 0, .7, 1.5, z=7)
        dot(0, .1, 2, 10, z=8)
    elif i == "los-atmosfericos":
        s, P = .005, [np.array([1., 1., 1.])]
        for _ in range(5000):
            x, y, z = P[-1]
            P.append(P[-1] + s * np.array([10 * (y - x), x * (28 - z) - y, x * y - 8 / 3 * z]))
        P = np.array(P[300:])
        ps = ajusta(P[:, [0, 2]], 1.1, .95)
        ln(ps[:, 0], ps[:, 1], 3, 1.1, a=.95, z=6)
    elif i == "urracas-del-ebro":
        for k in range(3):
            x = lin(-.5 + .06 * k, .5 - .06 * k, 100)
            ln(x, -.22 - .13 * k + .04 * sin(10 * x + k), 3, 3, z=6)
        poly([(-.3, .15), (.25, .3), (.5, .2), (.25, .12), (-.1, .02), (-.45, -.05)], 7, 1, 2, e=2, z=7)
        poly([(.25, .12), (-.1, .02), (0, .14)], 2, 1, 0, z=7.5)
        dot(.38, .23, 2, 4, z=8)
    elif i == "pappus":
        A = [np.array(p) for p in ((-.6, .45), (-.05, .5), (.55, .56))]
        B = [np.array(p) for p in ((-.6, -.45), (.05, -.42), (.6, -.38))]
        def corta(p, q, r, s):
            d1, d2 = q - p, s - r
            x2 = lambda u, v: u[0] * v[1] - u[1] * v[0]
            t = x2(r - p, d2) / x2(d1, d2)
            return p + t * d1
        X = [corta(A[i_], B[j], A[j], B[i_]) for i_, j in ((0, 1), (0, 2), (1, 2))]
        for i_ in range(3):
            for j in range(3):
                if i_ != j:
                    seg(tuple(A[i_]), tuple(B[j]), c=6, w=1.5, z=5)
        seg(tuple(A[0]), tuple(A[2]), c=2, w=2.5, z=6)
        seg(tuple(B[0]), tuple(B[2]), c=2, w=2.5, z=6)
        seg(tuple(X[0] - (X[2] - X[0]) * .25), tuple(X[2] + (X[2] - X[0]) * .25), c=1, w=3, z=6)
        for p in A + B:
            dot(*p, 0, 9, z=7)
        for p in X:
            dot(*p, 1, 9, z=7)
    elif i == "eje-real":
        seg((-.65, -.05), (.65, -.05), c=2, w=3, z=6)
        for k in range(-3, 4):
            seg((k * .2, -.1), (k * .2, 0), c=2, w=2, z=6)
        dot(pi / 10 - .2, -.05, 1, 9, z=7)
        tx(0, .35, r"$\mathbb{R}$", 54, 0, z=7)
    elif i == "topologos-anonimos":
        t = lin(0, tau, 200)
        poly(np.c_[.55 * cos(t), .02 + .3 * sin(t)], 0, .9, 2.5, e=2, z=6)
        poly(np.c_[.2 * cos(t), .04 + .09 * sin(t)], 7, 1, 2, e=2, z=6.5)
        tx(0, -.48, r"$\cong$", 40, 2, z=7)
    else:
        s, size = {
            "galuab": (r"$\mathrm{Gal}(E/F)$", 38), "gaub": (r"$\mathbb{Z}[i]$", 50),
            "funtor-de-breogan": (r"$\mathcal{C}\!\to\!\mathcal{D}$", 44), "ramanullan": ("1729", 50),
            "factoriales": (r"$n!$", 70), "epsiloneta": (r"$\varepsilon$", 90), "poblema-fc": ("FC", 60),
            "udgenius": (r"$\infty$", 90), "lugrange": (r"$\nabla f=\lambda\nabla g$", 34),
            "deruvada": (r"$f\,'(x)$", 56), "creo-que-da-cqd": (r"$\blacksquare$", 64),
            "el-margen-de-fermat": (r"$x^n+y^n=z^n$", 34), "ni-si-ninot": (r"$\varphi\vee\neg\varphi$", 40),
            "equipo-sigma-algebra": (r"$\sigma$", 96), "funcion-z-de-camaron": (r"$\zeta(s)$", 56),
            "eulerianos": (r"$e^{i\pi}+1=0$", 36), "los-incompletos-de-godel": (r"$\nvdash G$", 56),
        }[i]
        tx(0, .08, s, size, 0, z=7)


def equipo(c):
    grupo = c["meta"].rsplit("grupo ", 1)[1]
    escudo(GRUPO_LIGA[grupo])
    figura_equipo(c["id"])
    tx(0, -1.12, grupo, 22, GRUPO_LIGA[grupo], b=True, z=7)


def medalla(numero, anio=None, linea=False):
    """El ENEM número `numero` (0: todos) en un anillo de 28 puntos."""
    for k in range(28):
        a = pi / 2 - k * tau / 28
        x, y = 1.02 * cos(a), .04 + 1.02 * sin(a)
        if numero == 0 or k + 1 == numero:
            dot(x, y, 0, 20 if numero else 12, z=6, e=2)
        else:
            dot(x, y, 2 if k + 1 < numero else 6, 8, z=5, a=.75 if k + 1 < numero else .45)
    circ(0, .04, .78, 1, f=.9, w=0, z=3)
    circ(0, .04, .78, 0, f=0, w=5, z=4)
    circ(0, .04, .66, 2, f=0, w=1.5, a=.7, z=4)
    if numero:
        rom = ROMANOS[numero - 1]
        tx(0, .17, rom, 64 if len(rom) <= 4 else 50 if len(rom) <= 6 else 42, 2, b=True, z=7)
        tx(0, -.3, str(anio), 34, 0, b=True, z=7)
        if linea:
            tx(0, -.52, "en línea", 16, 2, z=7)
    else:
        tx(0, .04, "ENEM", 58, 2, b=True, z=7)


def pinta(c):
    def f():
        cam(1)
        g = c["groups"]
        if c["id"] == "anem":
            logo("anem", 1.95, cy=.04)
        elif c["id"] == "enem":
            medalla(0)
        elif c["id"].startswith("liga-matematica-"):
            logo(c["id"], 1.6, cy=.22)
            tx(0, -.83, "III" if "iii" in c["id"] else "IV", 54, 0, b=True, z=7)
            tx(0, -1.12, "Edición " + c["meta"].split(",")[0], 20, 2, z=7)
        elif "socias" in g:
            placa(c["id"])
        elif "enem" in g:
            numero = ROMANOS.index(c["meta"].split()[0]) + 1
            anio = int(c["name"].rsplit(" ", 1)[1])
            medalla(numero, anio, anio in (2020, 2021))
        elif "equipos" in g:
            equipo(c)
        elif (FOTOS / f"{c['id']}.png").exists():
            foto(c)
        else:
            medallon(c)
    return f


for _c in ANEM:
    d(_c["id"])(pinta(_c))
