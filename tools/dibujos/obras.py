"""Libros, artículos, programas, instrumentos, canales de divulgación y la carta única.

Cada objeto lleva su marco (tapa, hoja, ventana o vídeo) y dentro la idea por la que se le recuerda."""
from escenas import *
from azar import RNG, carta, dado, moneda
from aplicada import degr, sol
from discreta import nodo, tablero
from geometria2 import bola, cur
from numeros import ficha

T = lin(0, tau, 500)


# ---------------------------------------------------------------- marcos

def tapa(c=1, x=0.0, y=0.0, w=.72, h=1.0, t=None, ts=15, tc=2):
    poly([(x - w + .07, y - h - .06), (x + w + .07, y - h - .06), (x + w + .07, y + h - .06), (x - w + .07, y + h - .06)], 2, .85, 0, z=1)
    rect(x - w, y - h, x + w, y + h, c, .95, 2.5, e=7, z=1.5); rect(x - w, y - h, x - w + .1, y + h, 7, .3, 0, z=1.6)
    if t:
        tx(x + .05, y + h * .78, t, ts, tc)


def abierto(c=2, x=0.0, y=0.0, w=1.35, h=.85):
    poly([(x - w, y - h), (x, y - h + .1), (x, y + h + .05), (x - w, y + h - .05)], c, .92, 2, 6, z=1.5); poly([(x + w, y - h), (x, y - h + .1), (x, y + h + .05), (x + w, y + h - .05)], c, .92, 2, 6, z=1.5)


def renglones(x0, x1, y0, n, dy=.13, c=6, a=.6):
    R = RNG(int(abs(x0 * 1000 + y0 * 100)))
    for k in range(n):
        seg((x0, y0 - k * dy), (x0 + (x1 - x0) * R.uniform(.6, 1), y0 - k * dy), c=c, w=2, a=a)


def hoja(x=0.0, y=0.0, w=.8, h=1.05, c=2, lin_=0):
    poly([(x - w, y - h), (x + w, y - h), (x + w, y + h - .2), (x + w - .2, y + h), (x - w, y + h)], c, .95, 2, 6, z=1.5); poly([(x + w - .2, y + h), (x + w - .2, y + h - .2), (x + w, y + h - .2)], 6, .6, 1.5, 6, z=1.6)
    if lin_:
        renglones(x - w + .12, x + w - .12, y + h - .25, lin_)


def ventana(x=0.0, y=0.0, w=1.4, h=.88, c=7, barra=6, t=None):
    rect(x - w, y - h, x + w, y + h, c, .92, 2.5, e=6, z=1.5); rect(x - w, y + h - .16, x + w, y + h, barra, .95, 0, z=1.6)
    [dot(x - w + .1 + .1 * k, y + h - .08, k, 6, z=7) for k in (1, 0, 4)]
    if t:
        tx(x, y + h - .08, t, 11, 2)


def video(c=1, x=0.0, y=0.0, w=1.4, h=.85, prog=.4):
    from matplotlib.patches import FancyBboxPatch
    L.ax.add_patch(FancyBboxPatch((x - w, y - h), 2 * w, 2 * h, boxstyle="round,pad=0.02,rounding_size=0.08", fc=mix(7, 6, .25), ec=col(2), lw=2.5, zorder=1.5))
    seg((x - w + .1, y - h + .1), (x + w - .1, y - h + .1), c=6, w=4); seg((x - w + .1, y - h + .1), (x - w + .1 + (2 * w - .2) * prog, y - h + .1), c=c, w=4); dot(x - w + .1 + (2 * w - .2) * prog, y - h + .1, c, 10)


def play(x, y, r=.18, c=2):
    poly([(x - r * .5, y - r * .7), (x - r * .5, y + r * .7), (x + r * .7, y)], c, .9, 0, z=8)


def ruedas(x, y, n=3, r=.2, c=0):
    for k in range(n):
        a = lin(0, tau, 2 * 12 + 1); rr = np.where(np.arange(25) % 2, r, r * .82); xs = x + k * r * 1.75; ys = y + (k % 2) * r * .9
        poly(np.c_[xs + rr * cos(a + k * .26), ys + rr * sin(a + k * .26)], c if k % 2 == 0 else 6, .9, 1.5, 7); circ(xs, ys, r * .2, 7, 1, 0, z=5)


# ---------------------------------------------------------------- carta única

@d("matematicas")
def _():
    cam(1); R = RNG(31)
    for k in range(9):
        circ(0, 0, .2 + .12 * k, rampa(np.array([k / 9]), (5, 3, 4, 0, 1))[0], 0, 1.6, a=.55)
    S_ = ["π", "e", "∞", "∑", "∫", "√2", "φ", "i", "ζ", "∂", "ℵ₀", "∀", "∃", "≡", "∇", "0", "1", "Δ", "λ", "ω"]
    for k, s in enumerate(S_):
        a = tau * k / len(S_) + .1; r = .82 + .22 * (k % 2); tx(r * cos(a), r * sin(a), s, 20 + 6 * (k % 3), (0, 1, 3, 4, 5, 2)[k % 6])
    t = lin(0, 4 * pi, 400); ln(.04 * exp(.18 * t) * cos(t), .04 * exp(.18 * t) * sin(t), 0, 3); poly(aro(5, .3), 5, 0, 2); circ(0, 0, .3, 3, 0, 2); dot(0, 0, 2, 12)


# ---------------------------------------------------------------- matemáticos sin retrato

@d("nilakantha-somayaji")
def _():
    cam(1); circ(0, .25, .65, 0, .12, 4); [poly(aro(n, .65, pi / 2, 0, .25), c, 0, 2) for n, c in ((6, 3), (12, 1), (24, 4))]; tx(0, -.75, "π = 3 + 4/(2·3·4) − 4/(4·5·6) + …", 14)


@d("vladimir-drinfeld")
def _():
    cam(1); y = lin(-1, 1, 200)
    for k, (a, b, c) in enumerate(((-.8, .8, 0), (0, -.8, 3), (.8, 0, 1))):
        x = a + (b - a) * (1 - cos(pi * (y + 1) / 2)) / 2; ln(x, y, c, 7)
    tx(0, -1.15, "R₁₂ R₁₃ R₂₃ = R₂₃ R₁₃ R₁₂", 14)


@d("william-feller")
def _():
    cam(1); R = RNG(3); [degr(lin(-1.2, 1.2, 400), np.cumsum(R.choice((-1, 1), 400)) * .035, (c, c), 2.5) for c in (0, 1, 3, 4)]; seg((-1.2, 0), (1.2, 0), c=2, w=1.5)


@d("joan-birman")
def _():
    cam(1); y = lin(-1.1, 1.1, 300)
    for k, c in zip(range(4), (0, 1, 3, 4)):
        x = -.75 + .5 * k + .25 * np.sign(sin(pi * (y * 2 + k))) * (np.abs(sin(pi * (y * 2 + k))) ** .5) * ((-1) ** k); ln(x, y, c, 6)


@d("jonathan-borwein")
def _():
    cam(1); tx(0, .85, "π", 50, 0); D_ = "1415926535897932384626433832795028841971693993751058209749445923"
    for k, ch in enumerate(D_):
        a = k * .38; r = .12 + k * .014; tx(r * cos(a), -.1 + r * sin(a), ch, 9 + k * .15, (0, 1, 3, 4, 5)[int(ch) % 5])


@d("daniel-shanks")
def _():
    cam(1); [rect(-1.1 + .22 * (k % 10), .7 - .2 * (k // 10), -.92 + .22 * (k % 10), .55 - .2 * (k // 10), 3, .3 + .6 * (k % 7 == 0), 0) for k in range(80)]; tx(0, -1.0, "100 000 decimales, 1961", 15, 0)


@d("john-harsanyi")
def _():
    cam(1); P = {0: (0, .9), 1: (-.65, .2), 2: (.65, .2), 3: (-1.0, -.6), 4: (-.35, -.6), 5: (.35, -.6), 6: (1.0, -.6)}; [seg(P[a], P[b], c=2, w=3) for a, b in ((0, 1), (0, 2), (1, 3), (1, 4), (2, 5), (2, 6))]
    [dot(*P[k], (6, 3, 3, 0, 0, 0, 0)[k], 18, e=2) for k in P]; from matplotlib.patches import Ellipse; L.ax.add_patch(Ellipse((0, .2), 1.75, .4, fill=False, ls="--", ec=col(1), lw=3, zorder=5)); tx(0, .9, "?", 14, 7)


@d("oskar-morgenstern")
def _():
    cam(1); P = [["3 , 3", "0 , 5"], ["5 , 0", "1 , 1"]]; [ficha(-.4 + .8 * j, .4 - .8 * i, P[i][j], 1 if (i, j) == (1, 1) else 6, .38, 20, h=.36) for i in range(2) for j in range(2)]


@d("harry-markowitz")
def _():
    win(0, 1.2, 0, 1.2); ejes(0, 0); R = RNG(4); P = R.uniform((.2, .15), (1.1, 1.0), (40, 2)); P = P[P[:, 1] < .2 + 1.2 * np.sqrt(np.clip(P[:, 0] - .15, 0, 1))]; [dot(*p, 3, 8) for p in P]
    x = lin(.15, 1.15, 200); ln(x, .2 + .9 * np.sqrt(x - .15), 0, 4)


@d("edward-thorp")
def _():
    cam(1); carta(-.35, .15, "A", 1, .42, -.2); carta(.3, .15, "K", 7, .42, .15); tx(0, -.95, "+1  −1  0  +1 …", 18, 0)


@d("w-t-tutte")
def _():
    cam(1); O = aro(5, 1.0); M = aro(5, .7, pi / 2 + pi / 5); I = aro(5, .38); P = O + M + I
    E = [(i, (i + 1) % 5) for i in range(5)] + [(i, 5 + i) for i in range(5)] + [(5 + i, 5 + (i + 1) % 5) for i in range(5)] + [(5 + i, 10 + i) for i in range(5)] + [(10 + i, 10 + (i + 2) % 5) for i in range(5)]
    grafo(P, [(a, b, 3) for a, b in E], cn=0, s=14)


@d("kenkichi-iwasawa")
def _():
    cam(1); [(circ(0, -.9 + .3 * k, .3 + .25 * k, rampa(np.array([k / 4]), (3, 5, 1))[0], .12, 3)) for k in range(4)]; [tx(0, -.95 + .58 * k, t, 16) for k, t in enumerate(("ℚ", "ℚ(ζₚ)", "ℚ(ζₚ²)", "…"))]


# ---------------------------------------------------------------- libros

@d("elementos-de-euclides")
def _():
    cam(1); tapa(0, t="ΣΤΟΙΧΕΙΑ", ts=13, tc=7); A, B = np.array((-.3, -.35)), np.array((.3, -.35)); circ(*A, .6, 7, 0, 2.5); circ(*B, .6, 7, 0, 2.5); poly([A, B, (0, -.35 + .6 * sqrt(3) / 2)], 1, .6, 2.5, 7)


@d("principia-de-newton")
def _():
    cam(1); tapa(7, w=1.0, h=.88, t="PRINCIPIA", ts=17, tc=0); from matplotlib.patches import Ellipse; L.ax.add_patch(Ellipse((.05, -.15), 1.3, .8, fill=False, ec=col(0), lw=2.5, zorder=4)); dot(.4, -.15, 0, 18); dot(-.55, -.15, 3, 9); arr((-.55, -.15), (-.25, -.15), 2, 2)


@d("disquisitiones-arithmeticae")
def _():
    cam(1); tapa(3, w=1.0, h=.88, t="DISQUISITIONES", ts=14, tc=7); P = aro(17, .52, pi / 2, .05, -.2); poly(P, 7, .2, 2.5, 7); [dot(*p, 0, 6) for p in P]


@d("al-jabr-de-al-juarismi")
def _():
    cam(1); tapa(4, w=1.0, h=.88); rect(-.5, -.75, .1, -.15, 7, .5, 2.5, e=2); rect(.1, -.75, .35, -.15, 0, .7, 2, e=2); rect(-.5, -.15, .1, .1, 0, .7, 2, e=2); rect(.1, -.15, .35, .1, 1, .8, 2, e=2); tx(.05, .55, "x² + 10x = 39", 16, 7)


@d("los-nueve-capitulos-sobre-el-arte-matematico")
def _():
    cam(1); tapa(1, w=1.0, h=.88, t="JIUZHANG SUANSHU", ts=12); [[(seg((-.45 + .35 * j, .25 - .3 * i), (-.45 + .35 * j, .45 - .3 * i), c=2, w=3) if v % 2 else seg((-.55 + .35 * j, .35 - .3 * i), (-.35 + .35 * j, .35 - .3 * i), c=2, w=3)) for j, v in enumerate(r)] for i, r in enumerate(((3, 2, 1), (2, 3, 1), (1, 2, 3)))]


@d("principia-mathematica")
def _():
    cam(1); tapa(6, w=1.0, h=.88, t="PRINCIPIA MATHEMATICA", ts=12, tc=7); tx(0, -.1, "∗54·43", 20, 7); tx(0, -.45, "1 + 1 = 2", 24, 0)


@d("la-geometrie")
def _():
    cam(1); tapa(2, w=1.0, h=.88, t="LA GÉOMÉTRIE", ts=14, tc=7); seg((-.7, -.7), (.75, -.7), c=7, w=2); seg((-.6, -.8), (-.6, .4), c=7, w=2); x = lin(-.55, .7, 100); ln(x, -.7 + .9 * ((x + .55) / 1.25) ** 2, 1, 3.5); dot(.2, -.7 + .9 * (.75 / 1.25) ** 2, 3, 12)


@d("ars-magna")
def _():
    cam(1); tapa(1, w=1.0, h=.88, t="ARS MAGNA", ts=17); tx(0, -.05, "x³ + px = q", 22, 2); tx(0, -.5, "∛(q/2 + √…) + ∛(q/2 − √…)", 11, 0)


@d("almagesto")
def _():
    cam(1); tapa(0, t="ΜΑΘΗΜΑΤΙΚΗ", ts=12, tc=7); circ(0, -.15, .55, 7, 0, 2.5); dot(0, -.15, 3, 14); circ(.55 * cos(.6), -.15 + .55 * sin(.6), .18, 1, 0, 2.5); dot(.55 * cos(.6) + .18, -.15 + .55 * sin(.6), 7, 8)


@d("papiro-de-rhind")
def _():
    cam(1); poly([(-1.4, -.5), (1.4, -.5), (1.4, .5), (-1.4, .5)], "#d9c08a", .95, 2, 6); circ(-1.4, 0, .12, "#b39a63", 1, 0); circ(1.4, 0, .12, "#b39a63", 1, 0)
    for k in range(6):
        x = -1.1 + .42 * k; [seg((x + .06 * i, .1), (x + .06 * i, .35), c=7, w=2.5) for i in range(k % 3 + 1)]; arc(x + .25, .1, .08, 0, pi, 7, 2.5) if k % 2 else None
    tx(0, -.22, "2/5 = 1/3 + 1/15", 18, 7)


@d("tablilla-plimpton-322")
def _():
    cam(1); poly([(-1.3, -.7), (1.2, -.75), (1.3, .7), (-1.25, .75)], "#b08a5a", .95, 2, 7)
    for i in range(4):
        for j in range(5):
            x, y = -1.0 + .5 * j, .45 - .3 * i
            for q in range(1 + (i + j) % 3):
                poly([(x + .09 * q, y + .08), (x + .09 * q + .07, y + .08), (x + .09 * q + .035, y - .08)], 7, .9, 0)


@d("tablilla-ybc-7289")
def _():
    cam(1); circ(0, 0, .85, "#b08a5a", .95, 3, e=7); rect(-.5, -.5, .5, .5, 7, 0, 3); seg((-.5, -.5), (.5, .5), c=7, w=3); [poly([(-.15 + .1 * q, .7), (-.08 + .1 * q, .7), (-.115 + .1 * q, .56)], 7, .9, 0) for q in range(3)]; tx(.05, .05, "1;24,51,10", 13, 7, rot=45)


@d("liber-abaci")
def _():
    cam(1); tapa(1, w=1.0, h=.88, t="LIBER ABACI", ts=15); x = -.5; f = [1, 1, 2, 3, 5, 8]
    for k, n in enumerate(f):
        [circ(-.65 + .25 * k, -.6 + .2 * j, .08, 2, 1, 0) for j in range(min(n, 5))]
    tx(0, .3, "1 1 2 3 5 8 13", 16, 0)


@d("brahmasphutasiddhanta")
def _():
    cam(1); tapa(0, w=1.0, h=.88, t="BRAHMASPHUTA", ts=13, tc=7); tx(0, -.1, "0", 70, 7, b=True); tx(0, -.7, "a − a = 0", 18, 7)


@d("ars-conjectandi")
def _():
    cam(1); tapa(5, w=1.0, h=.88, t="ARS CONJECTANDI", ts=14); x = lin(0, 1, 300); R = RNG(2); n = np.arange(1, 301); y = np.cumsum(R.random(300) < .4) / n; ln(-.75 + 1.5 * x, -.75 + y * 1.2, 0, 3); seg((-.75, -.75 + .48), (.75, -.75 + .48), c=2, w=2, s="--")


@d("fundamentos-de-la-geometria")
def _():
    cam(1); tapa(3, w=1.0, h=.88, t="GRUNDLAGEN", ts=15, tc=7); tx(0, -.2, "mesas, sillas\ny jarras de cerveza", 15, 7); [dot(-.5 + .5 * k, -.65, 7, 10) for k in range(3)]; seg((-.7, -.65), (.7, -.65), c=7, w=2)


@d("begriffsschrift")
def _():
    cam(1); tapa(6, w=1.0, h=.88, t="BEGRIFFSSCHRIFT", ts=13, tc=7); seg((-.6, .2), (.4, .2), c=7, w=3); seg((-.3, .2), (-.3, -.3), c=7, w=3); seg((-.3, -.3), (.4, -.3), c=7, w=3); seg((-.6, .2), (-.6, .32), c=7, w=3); tx(.55, .2, "B", 18, 7); tx(.55, -.3, "A", 18, 7)


@d("elementos-de-matematica-de-bourbaki")
def _():
    cam(1); [(tapa((0, 1, 3, 4, 5, 6)[k], -1.0 + .4 * k, 0, .17, .85), tx(-.97 + .4 * k, 0, "BOURBAKI", 9, 2, rot=90)) for k in range(6)]; tx(1.3, -.9, "☡", 26, 1)


@d("the-art-of-computer-programming")
def _():
    cam(1); [(tapa((0, 1, 3, 5)[k], -1.05 + .55 * k, 0, .24, .85), tx(-1.02 + .55 * k, .35, str(k + 1), 22, 7), tx(-1.02 + .55 * k, -.2, "TAOCP", 11, 7, rot=90)) for k in range(4)]; tx(1.2, .6, "$2,56", 15, 0)


@d("elements-de-geometrie-algebrique")
def _():
    cam(1); tapa(0, w=1.0, h=.88, t="ÉGA", ts=22, tc=7); x = lin(-.7, .7, 400); ln(x, -.2 + .3 * sin(4 * x), 7, 3); [(dot(a, -.2 + .3 * sin(4 * a), 1, 10), seg((a, -.2 + .3 * sin(4 * a)), (a, -.75), c=7, w=1, a=.5)) for a in lin(-.6, .6, 7)]; tx(0, -.85, "Spec A", 13, 7)


@d("teoria-de-juegos-y-comportamiento-economico")
def _():
    cam(1); tapa(3, w=1.0, h=.88, t="THEORY OF GAMES", ts=13, tc=7); mat([[2, -1], [-1, 1]], lambda i, j, v: str(v), .4, 0, -.2, cs=lambda i, j, v: 0 if v > 0 else 1, ts=20)


@d("como-plantear-y-resolver-problemas")
def _():
    cam(1); tapa(4, t="HOW TO SOLVE IT", ts=12, tc=7); [ficha(0, .35 - .33 * k, t, (0, 1, 3, 5)[k], .45, 12, h=.12) for k, t in enumerate(("entender", "planear", "ejecutar", "revisar"))]


@d("godel-escher-bach")
def _():
    ver(35, 25, .62); s = .7
    cara([(-s, -s, -s), (s, -s, -s), (s, s, -s), (-s, s, -s)], 6, 1, None); cara([(-s, -s, -s), (-s, s, -s), (-s, s, s), (-s, -s, s)], 6, 1, None); cara([(-s, -s, -s), (s, -s, -s), (s, -s, s), (-s, -s, s)], 6, 1, None)
    cara([(-.5, -s + .01, -.45), (-.1, -s + .01, -.45), (-.1, -s + .01, .45), (-.5, -s + .01, .45)], 0, 1, None); cara([(-s + .01, -.5, -.45), (-s + .01, .4, -.45), (-s + .01, .4, -.05), (-s + .01, -.5, -.05)], 1, 1, None); cara([(.0, -.5, -s + .01), (.5, -.5, -s + .01), (.5, .4, -s + .01), (.0, .4, -s + .01)], 3, 1, None)


@d("teoria-analitica-del-calor")
def _():
    cam(1); tapa(1, w=1.0, h=.88, t="THÉORIE ANALYTIQUE", ts=12); x = lin(-.75, .75, 300); u = pi * (x + .75) / 1.5
    for k, c in enumerate((2, 0, 4, 3)):
        y = sum(4 / pi / n * sin(n * u) * exp(-n * n * .02 * k * k * 3) for n in range(1, 40, 2)); ln(x, -.25 + .3 * y, c, 3)


@d("papiro-de-moscu")
def _():
    cam(1); poly([(-1.4, -.6), (1.4, -.6), (1.4, .6), (-1.4, .6)], "#d9c08a", .95, 2, 6); poly([(-.6, -.4), (.6, -.4), (.3, .35), (-.3, .35)], 1, .5, 3, 7); seg((-.3, .35), (.3, .35), c=7, w=3); tx(.95, 0, "V = h/3 (a² + ab + b²)", 11, 7)


@d("sulba-sutras")
def _():
    cam(1); [seg((x, -.8), (x, .3), c=2, w=1.5, a=.4) for x in (-.6, .6)]; rect(-.6, -.6, .6, .6, 0, .25, 3); seg((-.6, -.6), (.6, .6), c=1, w=3); poly([(-.6, -.6), (.6, -.6), (.6, .6), (-.6, .6)], 0, 0, 0); arc(0, 0, .85, 0, tau, 4, 2.5); tx(1.05, -.85, "√2", 22, 1)


@d("el-arenario")
def _():
    cam(1); circ(0, 0, 1.05, 3, .1, 3); R = RNG(5); P = R.uniform(-1, 1, (1500, 2)); P = P[np.hypot(*P.T) < 1]; [dot(*p, 0, 1.8, a=.8) for p in P]; tx(0, -1.15, "10⁶³ granos", 18, 0)


@d("palimpsesto-de-arquimedes")
def _():
    cam(1); poly([(-1.4, -.8), (1.4, -.8), (1.4, .8), (-1.4, .8)], "#cdb68a", .95, 2, 6); renglones(-1.25, 1.25, .65, 11, .13, 7, .35); rect(-.4, -.55, .4, .45, 3, .15, 2.5); circ(0, -.05, .4, 1, .2, 2.5); tx(.95, -.6, "2/3", 20, 1)


@d("lilavati")
def _():
    cam(1); tapa(0, w=1.0, h=.88, t="LILAVATI", ts=16, tc=7); [circ(-.5 + .25 * k, -.1 + .12 * sin(k), .08, (1, 3, 4, 5, 1)[k], 1, 0) for k in range(5)]; tx(0, -.6, "abejas, flores y loto", 13, 7)


@d("analyse-des-infiniment-petits")
def _():
    cam(1); tapa(5, w=1.0, h=.88, t="ANALYSE", ts=16); x = lin(-.7, .7, 200); ln(x, -.2 + .5 * x / (1 + 4 * x * x) * 2, 2, 3); tx(0, -.7, "0/0 → f′/g′", 16, 0)


@d("the-doctrine-of-chances")
def _():
    cam(1); tapa(1, w=1.0, h=.88, t="DOCTRINE OF CHANCES", ts=11); v = [comb_ for comb_ in (1, 8, 28, 56, 70, 56, 28, 8, 1)]; [rect(-.6 + .14 * k, -.75, -.5 + .14 * k, -.75 + v[k] / 70 * .9, 0, .9, 0) for k in range(9)]; x = lin(-.65, .6, 200); ln(x, -.75 + .9 * exp(-((x + .02) / .27) ** 2), 2, 2.5)


@d("mecanique-analytique")
def _():
    cam(1); tapa(3, w=1.0, h=.88, t="MÉCANIQUE ANALYTIQUE", ts=11, tc=7); seg((0, .35), (.45, -.35), c=7, w=3); dot(.45, -.35, 1, 22, e=7); dot(0, .35, 7, 8); arc(0, .35, .84, -pi / 2 - .3, -pi / 2 + .6, 7, 1.5)


@d("cours-d-analyse")
def _():
    cam(1); tapa(7, w=1.0, h=.88, t="COURS D'ANALYSE", ts=13, tc=0); n = np.arange(1, 30); [dot(-.7 + .05 * k, -.2 + .45 * (-1) ** k / (k + 1), 0, 6) for k in n]; seg((-.75, -.2), (.75, -.2), c=1, w=2, s="--"); tx(0, -.75, "ε > 0", 16, 2)


@d("las-leyes-del-pensamiento")
def _():
    cam(1); tapa(6, w=1.0, h=.88, t="LAWS OF THOUGHT", ts=13, tc=7); tx(0, -.05, "x² = x", 30, 0); tx(0, -.55, "0  1", 22, 7)


@d("was-sind-und-was-sollen-die-zahlen")
def _():
    cam(1); tapa(4, w=1.0, h=.88, t="WAS SIND …?", ts=15, tc=7); [(dot(-.7 + .28 * k, -.25, 7, 14), arr((-.66 + .28 * k, -.25), (-.46 + .28 * k, -.25), 7, 2, hs=8) if k < 5 else None) for k in range(6)]


@d("arithmetices-principia")
def _():
    cam(1); tapa(2, w=1.0, h=.88, t="ARITHMETICES PRINCIPIA", ts=11, tc=7); tx(0, 0, "0, S0, SS0, SSS0", 17, 1); tx(0, -.5, "S(n) ≠ 0", 18, 7)


@d("fundamentos-de-la-teoria-de-la-probabilidad")
def _():
    cam(1); tapa(5, w=1.0, h=.88, t="GRUNDBEGRIFFE", ts=14); rect(-.65, -.75, .65, .2, 2, .15, 2.5); conj(-.15, -.3, .3, .25, 0, .4); conj(.2, -.35, .25, .2, 1, .4); tx(.55, .05, "Ω", 18, 2)


@d("apologia-de-un-matematico")
def _():
    cam(1); tapa(1, t="A MATHEMATICIAN'S APOLOGY", ts=10); tx(0, 0, "√2", 40, 2); tx(0, -.5, "infinitos primos", 14, 0)


@d("que-son-las-matematicas")
def _():
    cam(1); tapa(3, t="WHAT IS MATHEMATICS?", ts=11, tc=7); r = .35 + .22 * cos(3 * T) * 0; ln(.4 * sin(T) / (1 + cos(T) ** 2) * 1.6, .4 * sin(T) * cos(T) / (1 + cos(T) ** 2) * 1.6 - .1, 7, 4)


@d("matematicas-concretas")
def _():
    cam(1); tapa(4, w=1.0, h=.88, t="CONCRETE MATHEMATICS", ts=11, tc=7); tx(0, -.05, "∑ₖ (n k) = 2ⁿ", 20, 7); tx(0, -.55, "⌊x⌋   ⌈x⌉", 20, 7)


@d("planilandia")
def _():
    cam(1); tapa(0, t="FLATLAND", ts=16, tc=7); seg((-.6, -.55), (-.1, -.55), c=7, w=4); poly([(.05, -.6), (.45, -.6), (.25, -.25)], 1, .9, 2, 7); poly(aro(4, .22, pi / 4, -.35, .1), 3, .9, 2, 7); poly(aro(6, .2, 0, .3, .2), 5, .9, 2, 7)


@d("alicia-en-el-pais-de-las-maravillas")
def _():
    cam(1); tapa(3, t="ALICE", ts=18, tc=7); [carta(-.35 + .35 * k, -.25, "♥♠♣"[k], (1, 7, 7)[k], .22, -.25 + .25 * k) for k in range(3)]; circ(.35, .3, .14, 2, 1, 0); dot(.3, .33, 7, 3)


@d("el-hombre-que-calculaba")
def _():
    cam(1); tapa(0, t="EL HOMBRE QUE CALCULABA", ts=10, tc=7); [poly([(-.55 + .38 * k, -.65), (-.35 + .38 * k, -.65), (-.35 + .38 * k, -.35), (-.45 + .38 * k, -.25), (-.55 + .38 * k, -.35)], 1, .9, 2, 7) for k in range(3)]; tx(0, .15, "35 camellos", 14, 7)


@d("el-diablo-de-los-numeros")
def _():
    cam(1); tapa(1, t="EL DIABLO DE\nLOS NÚMEROS", ts=12); circ(0, -.1, .3, 1, 1, 2, e=7); poly([(-.25, .1), (-.15, .35), (-.08, .15)], 7, 1, 0); poly([(.25, .1), (.15, .35), (.08, .15)], 7, 1, 0); tx(0, -.65, "1 · 1 · 2 · 3 · 5", 13, 2)


@d("summa-de-arithmetica")
def _():
    cam(1); tapa(7, w=1.0, h=.88, t="SUMMA", ts=17, tc=0); rect(-.6, -.6, .6, .25, 2, .9, 2, e=6); seg((0, -.6), (0, .25), c=6, w=2); tx(-.3, .05, "Debe", 12, 7); tx(.3, .05, "Haber", 12, 7); [seg((-.55, -.15 - .12 * k), (.55, -.15 - .12 * k), c=6, w=1) for k in range(3)]


@d("de-divina-proportione")
def _():
    cam(1); tapa(0, t="DIVINA PROPORTIONE", ts=11, tc=7); ver(30, 20, .32, 0, -.2); g = (1 + sqrt(5)) / 2
    V_ = [(0, a, b * g) for a in (-1, 1) for b in (-1, 1)] + [(a, b * g, 0) for a in (-1, 1) for b in (-1, 1)] + [(b * g, 0, a) for a in (-1, 1) for b in (-1, 1)]; poliedro(V_, (1, 3), 1, 7, .03)


@d("mirifici-logarithmorum-canonis-descriptio")
def _():
    cam(1); tapa(6, w=1.0, h=.88, t="MIRIFICI LOGARITHMORUM", ts=11, tc=7); [(tx(-.45, .25 - .22 * k, str(2 ** k), 14, 7), tx(.35, .25 - .22 * k, f"{k * .301:.3f}", 14, 0)) for k in range(5)]


@d("dialogos-sobre-dos-nuevas-ciencias")
def _():
    cam(1); tapa(5, w=1.0, h=.88, t="DISCORSI", ts=16); seg((-.7, .35), (.6, -.6), c=2, w=3); [dot(-.6 + .1 * k * k / 2.5, .27 - .07 * k * k / 2.5 * .7, 0, 12) for k in range(5)]


@d("horologium-oscillatorium")
def _():
    cam(1); tapa(0, t="HOROLOGIUM", ts=15, tc=7); t = lin(0, tau, 200); r = .2; ln(r * (t - sin(t)) - pi * r, -.65 + r * (1 - cos(t)) * 0 - r * (1 - cos(t)) + .45, 7, 3); seg((0, .45), (.2, -.2), c=7, w=2); dot(.2, -.2, 1, 16, e=7)


@d("tratado-del-triangulo-aritmetico")
def _():
    from math import comb
    cam(1); tapa(2, t="TRAITÉ DU TRIANGLE", ts=11, tc=7); [[tx((j - i / 2) * .22, .35 - .22 * i, str(comb(i, j)), 12, 1 if comb(i, j) % 2 else 7) for j in range(i + 1)] for i in range(6)]


@d("cartas-a-una-princesa-de-alemania")
def _():
    cam(1); tapa(5, t="LETTRES À UNE PRINCESSE", ts=10); conj(-.2, -.1, .35, .35, 0, .5); conj(.2, -.1, .35, .35, 3, .5); conj(0, -.45, .25, .2, 1, .5)


@d("teoria-analitica-de-las-probabilidades")
def _():
    cam(1); tapa(1, w=1.0, h=.88, t="THÉORIE ANALYTIQUE", ts=12); x = lin(-.7, .7, 200); ln(x, -.7 + .9 * exp(-x ** 2 / .08), 2, 3.5); area(lambda x: -.7 + .9 * exp(-x ** 2 / .08), -.2, .2, 0, .5)


@d("moderne-algebra")
def _():
    cam(1); tapa(1, t="MODERNE ALGEBRA", ts=14); tabla_ = [[(i + j) % 4 for j in range(4)] for i in range(4)]; mat(tabla_, lambda i, j, v: str(v), .22, 0, -.25, cs=lambda i, j, v: (0, 3, 4, 5)[v], ts=12)


@d("cibernetica")
def _():
    cam(1); tapa(3, t="CYBERNETICS", ts=14, tc=7); [ficha(*p, t, 2, .2, 13, h=.12) for p, t in (((-.35, .1), "sistema"), ((.35, -.5), "sensor"))]; arr((-.1, .1), (.5, .1), 7, 2.5); arr((.5, .05), (.5, -.35), 7, 2.5); arr((.1, -.5), (-.5, -.5), 7, 2.5); arr((-.55, -.45), (-.55, -.05), 7, 2.5)


@d("principles-of-mathematical-analysis")
def _():
    cam(1); tapa(1, t="PRINCIPLES OF MATHEMATICAL ANALYSIS", ts=9); tx(0, .15, "∀ε>0 ∃δ>0", 14, 2); x = lin(-.55, .55, 100); ln(x, -.45 + .35 * x + .1 * sin(6 * x), 2, 3); rect(-.12, -.6, .12, -.3, 0, .3, 1.5)


@d("calculus-de-spivak")
def _():
    cam(1); tapa(0, t="CALCULUS", ts=18, tc=7); [circ(0, -.2, .1 + .08 * k, (1, 3, 5, 7)[k % 4], 0, 2.5) for k in range(7)]


@d("algebraic-topology-de-hatcher")
def _():
    cam(1); tapa(2, t="ALGEBRAIC TOPOLOGY", ts=11, tc=7); from escenas import toro as toro_
    ver(25, 35, .3, 0, -.25); toro_(.95, .42, 3, malla=(16, 8), cm=7)


@d("algebraic-geometry-de-hartshorne")
def _():
    cam(1); tapa(3, t="ALGEBRAIC GEOMETRY", ts=11, tc=7); impl(lambda x, y: (y + .2) ** 2 - (x ** 3 - .25 * x) * 1.2, 7, 4)


@d("categories-for-the-working-mathematician")
def _():
    cam(1); tapa(4, t="CATEGORIES", ts=15, tc=7); P = [(-.45, .1), (.45, .1), (-.45, -.65), (.45, -.65)]; [arr(P[a], P[b], 7, 3) for a, b in ((0, 1), (0, 2), (1, 3), (2, 3))]; [dot(*p, 7, 12) for p in P]


@d("introduction-to-algorithms")
def _():
    cam(1); tapa(3, w=1.0, h=.88, t="INTRODUCTION TO ALGORITHMS", ts=10, tc=7); [seg((-.3 + .2 * k, -.2), (-.6 + .45 * k * .9, -.8), c=7, w=1) for k in range(4)]; P = {0: (0, .25), 1: (-.4, -.15), 2: (.4, -.15), 3: (-.6, -.55), 4: (-.2, -.55), 5: (.2, -.55), 6: (.6, -.55)}; grafo(P, [(0, 1, 7), (0, 2, 7), (1, 3, 7), (1, 4, 7), (2, 5, 7), (2, 6, 7)], cn=0, s=14, e=7)


@d("pruebas-y-refutaciones")
def _():
    cam(1); tapa(1, w=1.0, h=.88, t="PROOFS AND REFUTATIONS", ts=11); ver(30, 25, .3, 0, -.2); poliedro([(x, y, z) for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)], (0, 3, 2), 1, 7)


@d("la-geometria-fractal-de-la-naturaleza")
def _():
    X, Y = pix(1); tapa(0, t="FRACTAL GEOMETRY", ts=11, tc=7); C = X * 1.0 - .55 + 1j * Y * 1.0; Z = np.zeros_like(C); n = np.zeros(C.shape)
    for k in range(60):
        m = np.abs(Z) < 2; Z[m] = Z[m] * Z[m] + C[m]; n[m] += 1
    m = (np.abs(X) < .65) & (Y < .55) & (Y > -.95); im = np.zeros(X.shape + (4,)); im[..., :3] = rampa(n / 60, (7, 5, 3, 2)); im[..., 3] = m * 1.0; im[(n == 60) & m, :3] = rgb(7); img(im, z=5)


@d("introduccion-a-la-teoria-de-numeros-de-hardy-y-wright")
def _():
    cam(1); tapa(5, t="AN INTRODUCTION TO THE THEORY OF NUMBERS", ts=8); P = [p for p in range(2, 60) if all(p % q for q in range(2, int(p ** .5) + 1))]; [tx(-.45 + .22 * (k % 5), .25 - .2 * (k // 5), str(p), 12, 2) for k, p in enumerate(P[:17])]


@d("curso-de-matematica-pura")
def _():
    cam(1); tapa(6, t="A COURSE OF PURE MATHEMATICS", ts=9, tc=7); x = lin(.1, 1, 100); ln(-.6 + 1.2 * x, -.7 + .8 * np.log(1 + 3 * x), 0, 3.5); tx(0, -.85, "lím", 14, 7)


@d("caos-la-creacion-de-una-ciencia")
def _():
    t = lin(0, 50, 9000); X = sol(lambda t, p: (10 * (p[1] - p[0]), p[0] * (28 - p[2]) - p[1], p[0] * p[1] - 8 / 3 * p[2]), (1, 1, 1), t); cam(1); tapa(7, t="CHAOS", ts=18, tc=0); degr(X[0] / 30, X[2] / 40 - .85, (3, 5, 1, 0), 1, 500)


@d("el-enigma-de-fermat")
def _():
    cam(1); tapa(1, t="EL ENIGMA DE FERMAT", ts=12); tx(0, 0, "xⁿ + yⁿ = zⁿ", 20, 2); tx(0, -.45, "n > 2", 18, 0)


@d("los-codigos-secretos")
def _():
    cam(1); tapa(7, t="LOS CÓDIGOS SECRETOS", ts=12, tc=0); [circ(0, -.15, r, c, 0, 3) for r, c in ((.55, 0), (.38, 3))]; [tx(.47 * cos(a), -.15 + .47 * sin(a), ch, 12, 0) for a, ch in zip(lin(pi / 2, pi / 2 - tau, 13, endpoint=False), "ABCDEFGHIJKLM")]; [tx(.3 * cos(a), -.15 + .3 * sin(a), ch, 10, 3) for a, ch in zip(lin(pi / 2 - .5, pi / 2 - tau - .5, 13, endpoint=False), "DEFGHIJKLMNOP")]


@d("la-musica-de-los-numeros-primos")
def _():
    cam(1); tapa(5, t="LA MÚSICA DE LOS PRIMOS", ts=11); [seg((-.6, .1 - .1 * k), (.6, .1 - .1 * k), c=2, w=1) for k in range(5)]; [(dot(-.5 + .15 * i, .1 - .05 * p % .4 - .05, 0, 12), seg((-.45 + .15 * i, .1 - .05 * p % .4 - .05), (-.45 + .15 * i, .3 - .05 * p % .4), c=0, w=2)) for i, p in enumerate((2, 3, 5, 7, 11, 13, 17, 19))]


@d("el-hombre-que-solo-amaba-los-numeros")
def _():
    cam(1); tapa(0, t="EL HOMBRE QUE SOLO\nAMABA LOS NÚMEROS", ts=10, tc=7); P = [(0, -.2)] + aro(6, .45, pi / 2, 0, -.2); grafo(P, [(0, k, 7) for k in range(1, 7)] + [(1, 2, 7), (3, 4, 7)], cn=[1] + [7] * 6, s=14, e=2); tx(0, -.2, "0", 11, 2)


@d("una-mente-maravillosa")
def _():
    cam(1); tapa(3, t="UNA MENTE MARAVILLOSA", ts=11, tc=7); mat([["2, 1", "0, 0"], ["0, 0", "1, 2"]], lambda i, j, v: v, .45, 0, -.2, cs=lambda i, j, v: 0 if i == j else 6, ts=15)


@d("el-hombre-que-conocia-el-infinito")
def _():
    cam(1); tapa(1, t="EL HOMBRE QUE\nCONOCÍA EL INFINITO", ts=10); tx(0, 0, "1729", 34, 2, b=True); tx(0, -.5, "1³+12³ = 9³+10³", 13, 0)


@d("logicomix")
def _():
    cam(1); [rect(-1.3 + .9 * (k % 3), .05 - .95 * (k // 3) + .0, -.45 + .9 * (k % 3), .9 - .95 * (k // 3), 2, .9, 3, e=7) for k in range(6)]; tx(-.87, .48, "R = {x : x ∉ x}", 9, 7); poly([(-.2, .65), (.3, .65), (.3, .35), (.05, .35), (-.05, .25), (-.05, .35), (-.2, .35)], 2, 1, 2, 7); tx(.05, .5, "?", 18, 1); [circ(-.85 + .9 * k, -.5, .15, (0, 1, 3)[k], 1, 0) for k in range(3)]


@d("humble-pi")
def _():
    cam(1); tapa(5, t="HUMBLE PI", ts=17); tx(0, -.1, "π", 70, 2, rot=8); tx(0, -.75, "errores", 15, 0)


@d("uno-dos-tres-infinito")
def _():
    cam(1); tapa(4, t="ONE TWO THREE…\nINFINITY", ts=12, tc=7); tx(-.4, -.1, "1", 28, 7); tx(0, -.1, "2", 28, 7); tx(.4, -.1, "3", 28, 7); tx(0, -.6, "∞", 40, 1)


@d("el-tio-petros-y-la-conjetura-de-goldbach")
def _():
    cam(1); tapa(0, t="EL TÍO PETROS", ts=15, tc=7); tx(0, .1, "4 = 2 + 2", 14, 7); tx(0, -.15, "6 = 3 + 3", 14, 7); tx(0, -.4, "8 = 3 + 5", 14, 7); tx(0, -.65, "…", 18, 7)


@d("la-soledad-de-los-numeros-primos")
def _():
    cam(1); tapa(3, t="LA SOLEDAD DE LOS\nNÚMEROS PRIMOS", ts=11, tc=7); tx(-.25, -.2, "11", 28, 1); tx(.25, -.2, "13", 28, 1); [dot(-.6 + .13 * k, -.65, 7, 5) for k in range(10)]


@d("el-curioso-incidente-del-perro-a-medianoche")
def _():
    cam(1); tapa(1, t="EL CURIOSO INCIDENTE", ts=11); [ficha(-.45 + .3 * k, -.1, str(p), 2, .12, 14, tc=7) for k, p in enumerate((2, 3, 5, 7))]; tx(0, -.55, "capítulos primos", 13, 2)


@d("la-formula-preferida-del-profesor")
def _():
    cam(1); tapa(4, t="LA FÓRMULA PREFERIDA\nDEL PROFESOR", ts=10, tc=7); tx(0, -.2, r"$e^{i\pi}+1=0$", 20, 7); tx(0, -.6, "28 = 1+2+4+7+14", 11, 7)


@d("el-teorema-del-loro")
def _():
    cam(1); tapa(4, t="EL TEOREMA DEL LORO", ts=12, tc=7); poly([(-.1, -.6), (.2, -.2), (.15, .2), (-.05, .35), (-.25, .2), (-.3, -.2)], 1, 1, 2, 7); poly([(-.25, .25), (-.45, .2), (-.3, .1)], 0, 1, 2, 7); dot(-.12, .22, 7, 5)


@d("crimenes-imperceptibles")
def _():
    cam(1); tapa(7, t="CRÍMENES IMPERCEPTIBLES", ts=10, tc=0); [poly(aro(k, .45, pi / 2, 0, -.2), c, .15, 3) for k, c in ((3, 1), (4, 0), (5, 3))]; tx(0, -.85, "1 · 2 · 3 · 4 ?", 13, 2)


@d("arcadia")
def _():
    cam(1); tapa(4, t="ARCADIA", ts=17, tc=7); X = [.2]; [X.append(3.9 * X[-1] * (1 - X[-1])) for _ in range(40)]; ln(lin(-.6, .6, 41), -.75 + np.array(X) * .9, 7, 2.5); poly([(-.2, .25), (.2, .25), (.15, .45), (-.15, .45)], 2, .8, 0)


@d("mathematical-recreations-and-essays")
def _():
    cam(1); tapa(1, t="MATHEMATICAL RECREATIONS", ts=11); [rect(-.6 + .24 * (k % 5), -.75 + .24 * (k // 5), -.4 + .24 * (k % 5), -.55 + .24 * (k // 5), (2, 7)[(k + k // 5) % 2], .9, 0) for k in range(20)]


@d("the-canterbury-puzzles")
def _():
    cam(1); tapa(0, t="THE CANTERBURY PUZZLES", ts=11, tc=7); poly([(-.6, -.7), (.6, -.7), (0, .25)], 1, .8, 2.5, 7); rect(-.3, -.7, .3, -.15, 3, .8, 2, e=7)


@d("cyclopedia-of-puzzles")
def _():
    cam(1); tapa(5, t="CYCLOPEDIA OF PUZZLES", ts=11); n = list(range(1, 14)) + [15, 14, 0]; mat([n[4 * i:4 * i + 4] for i in range(4)], lambda i, j, v: str(v) if v else "", .22, 0, -.3, cs=lambda i, j, v: None if not v else 1 if v in (14, 15) else 2, ts=11)


@d("winning-ways-for-your-mathematical-plays")
def _():
    cam(1); tapa(3, t="WINNING WAYS", ts=15, tc=7); [[(seg((-.5 + .2 * i, -.7 + .35 * r), (-.5 + .2 * i, -.45 + .35 * r), c=0, w=5), dot(-.5 + .2 * i, -.45 + .35 * r, 1, 9)) for i in range(n)] for r, n in enumerate((5, 3, 1))]


@d("on-numbers-and-games")
def _():
    cam(1); tapa(7, t="ON NUMBERS AND GAMES", ts=11, tc=0); P = {0: (0, .2), 1: (-.4, -.2), 2: (.4, -.2), 3: (-.6, -.6), 4: (-.2, -.6), 5: (.2, -.6), 6: (.6, -.6)}; grafo(P, [(0, 1, 3), (0, 2, 1), (1, 3, 3), (1, 4, 1), (2, 5, 3), (2, 6, 1)], cn=0, s=12)


@d("indra-s-pearls")
def _():
    cam(1); tapa(7, t="INDRA'S PEARLS", ts=14, tc=0)
    def perlas(x, y, r, n):
        circ(x, y, r, rampa(np.array([n / 4]), (3, 5, 1, 0))[0], .25, 1.5)
        if n < 4:
            [perlas(x + r * .6 * cos(a), y + r * .6 * sin(a), r * .38, n + 1) for a in lin(0, tau, 4, endpoint=False) + .4 * n]
    perlas(0, -.2, .6, 0)


@d("juegos-matematicos-de-martin-gardner")
def _():
    cam(1); tapa(1, t="MATHEMATICAL GAMES", ts=12); P = aro(6, .4, pi / 2, 0, -.25); [poly([(0, -.25), P[k], P[(k + 1) % 6]], (0, 3, 4)[k % 3], .9, 2, 7) for k in range(6)]


@d("euclides-y-sus-rivales-modernos")
def _():
    cam(1); tapa(2, t="EUCLID AND HIS\nMODERN RIVALS", ts=11, tc=7); tx(-.35, -.2, "Ε", 34, 7); tx(.35, -.2, "vs", 22, 1); dot(0, -.65, 7, 6)


@d("gravitation")
def _():
    cam(1); tapa(7, w=1.0, h=.88, t="GRAVITATION", ts=16, tc=0); x = lin(-.8, .8, 40); [ln(x, -.1 + .1 * k - .4 * exp(-x * x * 6) * (1 - .15 * k), 3, 1.5, .8) for k in range(-3, 3)]; dot(0, -.45, 0, 14)


@d("structure-and-interpretation-of-computer-programs")
def _():
    cam(1); tapa(5, t="SICP", ts=20); tx(0, .1, "λ", 60, 2); tx(0, -.55, "(eval (apply …))", 13, 0)


# ---------------------------------------------------------------- artículos y cartas

@d("sobre-los-numeros-computables")
def _():
    cam(1); hoja(-.55, 0, .7, 1.0, lin_=3); [rect(-1.2 + .19 * k, -.35, -1.03 + .19 * k, -.15, 2, .9, 1.5, e=7) for k in range(7)]; [tx(-1.115 + .19 * k, -.25, "0110101"[k], 12, 7) for k in range(7)]; poly([(-.6, -.5), (-.5, -.5), (-.55, -.4)], 1, 1, 0)
    ficha(.85, .1, "q₃", 1, .3, 20, h=.2); arr((.55, .1), (-.4, -.3), 2, 2)


@d("sobre-proposiciones-formalmente-indecidibles")
def _():
    cam(1); hoja(-.7, 0, .75, .95, lin_=7); tx(.75, .2, "G", 50, 0, b=True); tx(.75, -.45, "«no soy\ndemostrable»", 13, 2)


@d("una-teoria-matematica-de-la-comunicacion")
def _():
    cam(1); [ficha(x, .1, t, c, .3, 13, h=.18) for x, t, c in ((-1.1, "fuente", 3), (0, "canal", 6), (1.1, "destino", 4))]; arr((-.78, .1), (-.32, .1), 2, 3); arr((.32, .1), (.78, .1), 2, 3); tx(0, -.32, "ruido", 13, 1); arr((0, -.45), (0, -.1), 1, 2.5)


@d("sobre-el-numero-de-primos-menores-que-una-cantidad-dada")
def _():
    win(-.2, 1.2, 0, 32); [seg((0, y), (1, y), c=2, w=.5, a=.3) for y in range(0, 33, 4)]; seg((.5, 0), (.5, 32), c=1, w=3); seg((0, 0), (0, 32), c=2, w=2); seg((1, 0), (1, 32), c=2, w=2)
    [dot(.5, t, 0, 12) for t in (14.13, 21.02, 25.01, 30.42)]; tx(.5, -1.0 + 1.5, "Re s = 1/2", 13, 1)


@d("nova-methodus-pro-maximis-et-minimis")
def _():
    win(-1.6, 1.6, -1, 1); hoja(-1.0, 0, .45, .85, lin_=8); x = lin(-.4, 1.5, 200); ln(x, .3 - .5 * (x - .55) ** 2, 0, 4); seg((.2, .3), (.9, .3), c=1, w=3); dot(.55, .3, 1, 12); tx(.55, -.6, "dy = 0", 18, 2)


@d("solutio-problematis-ad-geometriam-situs-pertinentis")
def _():
    cam(1); rect(-1.6, -.2, 1.6, .2, 3, .45, 0); rect(-1.6, -.55, 1.6, -.35, 3, .0, 0); P = {"A": (0, .65), "B": (-.6, 0), "C": (0, -.75), "D": (1.05, 0)}
    E = [("A", "B", .25), ("A", "B", -.25), ("C", "B", .25), ("C", "B", -.25), ("A", "D", 0), ("C", "D", 0), ("B", "D", .0)]
    for a, b, cv in E:
        arr(P[a], P[b], 0, 3.5, hs=0.1, cv=cv)
    [nodo(*P[k], k, 1, 46, 16) for k in P]


@d("memoria-de-galois")
def _():
    cam(1); hoja(0, 0, .9, 1.0, lin_=6); tx(0, -.3, "S₅", 34, 7); [dot(.5 * cos(a), -.3 + .3 * sin(a), 1, 6) for a in lin(0, tau, 5, endpoint=False)]; tx(0, -.75, "1831", 14, 6)


@d("carta-de-galois-a-chevalier")
def _():
    cam(1); hoja(0, 0, .9, 1.0, lin_=7); tx(.3, -.6, "« Je n'ai pas le temps »", 11, 1, rot=-5); seg((-.4, -.75), (.5, -.75), c=7, w=1.5)


@d("sobre-las-hipotesis-en-que-se-funda-la-geometria")
def _():
    ver(30, 30, .7); sur(lambda u, v: (u, v, .35 * sin(1.5 * u) * cos(1.5 * v)), (-1.2, 1.2), (-1.2, 1.2), 3, malla=(12, 12), cm=2, a=.95)


@d("programa-de-erlangen")
def _():
    cam(1); [(circ(0, -.95 + .38 * k, .38 * (k + 1), (3, 4, 0, 1)[k], .1, 3)) for k in range(4)]; [tx(0, -.75 + .76 * k, t, 13, 2) for k, t in enumerate(("euclídea", "afín", "proyectiva", "topología"))]


@d("analysis-situs")
def _():
    ver(25, 30, .55); from escenas import toro as toro_
    toro_(.95, .42, 4, malla=(20, 10)); t = lin(0, tau, 200); cur(np.c_[(.95 + .43 * cos(t)) * 1, 0 * t, .43 * sin(t)], .03, 1); cur(np.c_[1.38 * cos(t), 1.38 * sin(t), 0 * t], .03, 0)


@d("computing-machinery-and-intelligence")
def _():
    cam(1); rect(-.1, -1, .1, 1, 6, .6, 0); ventana(-.85, .1, .6, .55, 7); tx(-.85, .1, "¿humano?", 15, 4); persona_(.9, .0)


def persona_(x, y, c=3, s=.28):
    circ(x, y + .3 * s / .28, s * .55, c, 1, 0, z=5); poly([(x - s * .9, y - s), (x + s * .9, y - s), (x + s * .6, y + .12), (x - s * .6, y + .12)], c, 1, 0, z=5)


@d("puntos-de-equilibrio-en-juegos-de-n-personas")
def _():
    cam(1); hoja(-.9, 0, .5, .95, lin_=7); x = lin(.0, 1.4, 100); ln(x, -.6 + 1.2 * x / 1.4, 3, 4); ln(x, .6 - 1.2 * (x / 1.4) ** 2, 1, 4); dot(.82, -.6 + 1.2 * .82 / 1.4, 0, 18, e=2)


@d("deterministic-nonperiodic-flow")
def _():
    t = lin(0, 60, 12000); X = sol(lambda t, p: (10 * (p[1] - p[0]), p[0] * (28 - p[2]) - p[1], p[0] * p[1] - 8 / 3 * p[2]), (1, 1, 1), t); win(-24, 24, 0, 50); degr(X[0], X[2], (3, 5, 1, 0), 1.3, 700)


@d("the-complexity-of-theorem-proving-procedures")
def _():
    cam(1); circ(-.35, 0, .85, 3, .15, 3); circ(-.65, 0, .45, 4, .25, 3); tx(-.65, 0, "P", 26, 4); tx(.05, .35, "NP", 24, 3); dot(.25, -.3, 1, 18, e=2); tx(.6, -.3, "SAT", 20, 1)


@d("new-directions-in-cryptography")
def _():
    cam(1); persona_(-1.1, -.1, 3); persona_(1.1, -.1, 1); [ficha(x, .55, t, c, .28, 15, h=.15) for x, t, c in ((-1.1, "gᵃ", 3), (1.1, "gᵇ", 1))]; arr((-.8, .55), (.8, .55), 2, 2.5, cv=-.2); arr((.8, .45), (-.8, .45), 2, 2.5, cv=-.2); ficha(0, -.6, "gᵃᵇ", 0, .3, 18, h=.17)


@d("modular-elliptic-curves-and-fermat-s-last-theorem")
def _():
    win(-2, 2.6, -2.2, 2.2); impl(lambda x, y: y * y - (x ** 3 - 2 * x + 1), 0, 4.5); seg((-2, 0), (2.6, 0), c=2, w=1, a=.4); tx(1.6, -1.6, "Annals, 1995", 14, 2)


@d("the-entropy-formula-for-the-ricci-flow")
def _():
    ver(25, 15, .55)
    for k, (dx, c) in enumerate(((-1.6, 3), (0, 5), (1.6, 0))):
        f = lambda u, v, k=k, dx=dx: (dx + (1 + (.35 - .12 * k) * cos(2 * v)) * sin(v) * cos(u) * .55, (1 + (.35 - .12 * k) * cos(2 * v)) * sin(v) * sin(u) * .55, cos(v) * .75 * (1 - .2 * k * 0))
        sur(f, (0, tau), (0, pi), c, n=500, m=500, malla=(10, 8))


@d("primes-is-in-p")
def _():
    cam(1); [ficha(-1.25 + .5 * k, 0, str(n), 0 if all(n % q for q in range(2, int(n ** .5) + 1)) else 6, .2, 15) for k, n in enumerate((97, 98, 99, 101, 103, 105))]; tx(0, .6, "AKS, 2002", 18, 2); tx(0, -.55, "¿primo? en tiempo polinómico", 15, 3)


@d("carta-de-godel-a-von-neumann")
def _():
    cam(1); hoja(0, 0, 1.0, .95, lin_=8); tx(.35, -.6, "Princeton, 1956", 12, 7); tx(-.4, .05, "φ(n) ~ k·n ?", 16, 1)


@d("nota-al-margen-de-fermat")
def _():
    cam(1); abierto("#e6d6ad"); renglones(-1.2, -.15, .6, 9, .14, 7, .45); tx(.6, .35, "Cuius rei\ndemonstrationem\nmirabilem…", 12, 7, rot=-4); tx(.6, -.35, "xⁿ + yⁿ = zⁿ", 15, 1)


@d("cartas-de-ramanujan-a-hardy")
def _():
    cam(1); hoja(.0, 0, 1.0, .95, 2); [tx(-.85, .6 - .25 * k, s, 13, 7, ha="left") for k, s in enumerate(("1 + 2 + 3 + ⋯ = −1/12", "1 − 5(1/2)³ + 9(1·3/2·4)³ − … = 2/π", "∫₀^∞ …", "π ≈ 9801 / (2206 √2)"))]; tx(.55, -.7, "Madrás, 1913", 12, 6)


@d("invariante-variationsprobleme")
def _():
    cam(1); [arc(0, 0, .3 + .2 * k, 0, tau, (3, 5)[k % 2], 2) for k in range(4)]; arr((.9, 0), (.9 * cos(.6), .9 * sin(.6)), 0, 3, cv=.25); tx(-.85, .9, "simetría", 15, 3); tx(.85, -.9, "conservación", 15, 0)


@d("sobre-grafos-aleatorios")
def _():
    cam(1); R = RNG(3); P = R.uniform((-1.5, -.95), (1.5, .95), (40, 2)); [seg(P[i], P[j], c=3, w=1.5, a=.8) for i in range(40) for j in range(i + 1, 40) if R.random() < .045]; [dot(*p, 0, 9) for p in P]


@d("a-symbolic-analysis-of-relay-and-switching-circuits")
def _():
    cam(1); seg((-1.4, .4), (1.4, .4), c=2, w=3); seg((-1.4, -.4), (1.4, -.4), c=2, w=3); seg((-1.4, -.4), (-1.4, .4), c=2, w=3); seg((1.4, -.4), (1.4, .4), c=2, w=3)
    [(rect(x - .15, .3, x + .15, .5, 7, 1, 0), seg((x - .15, .4), (x + .12, .52), c=0, w=3)) for x in (-.5, .3)]; tx(-.5, .7, "A", 16); tx(.3, .7, "B", 16); tx(0, -.75, "A · B", 18, 0)


@d("first-draft-of-a-report-on-the-edvac")
def _():
    cam(1); [ficha(x, y, t, c, .32, 13, h=.18) for x, y, t, c in ((-.9, .5, "control", 5), (.9, .5, "aritmética", 1), (0, -.15, "memoria", 3), (-.9, -.75, "entrada", 4), (.9, -.75, "salida", 4))]; [arr(a, b, 2, 2) for a, b in (((-.6, .45), (-.2, .0)), ((.6, .45), (.2, .0)), ((-.6, -.7), (-.2, -.25)), ((.2, -.25), (.6, -.7)))]


@d("equation-of-state-calculations-by-fast-computing-machines")
def _():
    cam(1); R = RNG(4); P = R.uniform(-1, 1, (60, 2)) * (1.4, .85); [circ(*p, .07, 3, .7, 0) for p in P]; p = P[7]; circ(*p, .07, 0, 1, 0); arr(p, p + (.25, .15), 1, 2.5)


@d("an-algorithm-for-the-machine-calculation-of-complex-fourier-series")
def _():
    cam(1); n = 8; [seg((-1.2, .85 - .24 * i), (1.2, .85 - .24 * i), c=2, w=1, a=.3) for i in range(n)]
    for s in range(3):
        h = 2 ** s; x0, x1 = -1.2 + .8 * s, -.4 + .8 * s
        for i in range(n):
            j = i ^ h; seg((x0, .85 - .24 * i), (x1, .85 - .24 * j), c=(3, 5, 1)[s], w=2)
    [dot(-1.2 + .8 * s, .85 - .24 * i, 0, 6) for s in range(4) for i in range(n)]


@d("how-long-is-the-coast-of-britain")
def _():
    cam(1); R = RNG(9); a = T; r = .8 + .1 * sin(3 * a); P = np.c_[r * cos(a) * .8, r * sin(a) * 1.1]
    for k in range(5):
        Q = []
        for p, q in zip(P, np.roll(P, -1, 0)):
            m = (p + q) / 2 + R.normal(0, .08 * .55 ** k) * np.array((-(q - p)[1], (q - p)[0])) / max(np.hypot(*(q - p)), 1e-9); Q += [p, m]
        P = np.array(Q)
    poly(P, 4, .45, 2.5); ln(*np.r_[P[::200], P[:1]].T, 1, 3)


@d("simple-mathematical-models-with-very-complicated-dynamics")
def _():
    from aplicada import logis
    logis(2.8, 4)


@d("reducibility-among-combinatorial-problems")
def _():
    cam(1); N = ["SAT", "3-SAT", "CLIQUE", "COLOR", "HAM", "TSP", "KNAP"]; P = [(0, .85), (-.7, .3), (.7, .3), (-1.1, -.35), (-.3, -.35), (.3, -.35), (1.1, -.35)]; E = [(0, 1), (0, 2), (1, 3), (1, 4), (2, 5), (2, 6)]
    [arr(P[a], P[b], 2, 2) for a, b in E]; [ficha(*p, t, (0, 3, 1, 4, 5, 3, 1)[k], .25, 11, h=.12) for k, (p, t) in enumerate(zip(P, N))]


@d("articulo-del-rsa")
def _():
    cam(1); ficha(-1.0, 0, "m", 3, .22, 22); ficha(1.0, 0, "c", 1, .22, 22); arr((-.75, .2), (.75, .2), 0, 3, cv=-.3); arr((.75, -.2), (-.75, -.2), 4, 3, cv=-.3); tx(0, .72, "mᵉ mod n", 16, 0); tx(0, -.72, "cᵈ mod n", 16, 4)


@d("articulo-de-google")
def _():
    cam(1); P = [(-1.1, .5), (0, .75), (1.1, .4), (-.6, -.5), (.5, -.55), (0, 0)]; E = [(0, 5), (1, 5), (2, 5), (3, 5), (4, 5), (5, 1), (0, 1), (3, 0), (4, 2)]; [arr(P[a], P[b], 2, 2, hs=9) for a, b in E]
    [circ(*p, .1 + .1 * r, 3 if k != 5 else 0, .9, 2, e=7) for k, (p, r) in enumerate(zip(P, (.3, .8, .4, .2, .3, 1.6)))]


@d("articulo-de-la-retropropagacion")
def _():
    cam(1); L_ = [3, 4, 4, 2]; X = [[(-1.2 + .8 * i, (j - (n - 1) / 2) * .45) for j in range(n)] for i, n in enumerate(L_)]
    [seg(a, b, c=6, w=1.5, a=.6) for i in range(3) for a in X[i] for b in X[i + 1]]; [dot(*p, (3, 5, 5, 0)[i], 18, e=2) for i, l in enumerate(X) for p in l]; arr((1.3, -.85), (-1.3, -.85), 1, 3); tx(0, -.7, "∂E/∂w", 14, 1)


@d("every-planar-map-is-four-colorable")
def _():
    X, Y = pix(1); R = RNG(17); S_ = R.uniform((-1.6, -1), (1.6, 1), (18, 2)); k = ((X[..., None] - S_[:, 0]) ** 2 + (Y[..., None] - S_[:, 1]) ** 2).argmin(-1)
    from scipy.ndimage import sobel
    from scipy.spatial import Voronoi
    A = {i: set() for i in range(18)}; [(A[a].add(b), A[b].add(a)) for a, b in Voronoi(S_).ridge_points]; c = {}
    for i in sorted(A, key=lambda i: -len(A[i])):
        c[i] = min(q for q in range(6) if all(c.get(j) != q for j in A[i]))
    C = np.array([rgb(q) for q in (0, 1, 3, 4, 5, 2)]); im = C[np.array([c[i] for i in range(18)])[k]] * .9; b = (np.abs(sobel(k.astype(float), 0)) + np.abs(sobel(k.astype(float), 1))) > 0; im[b] = rgb(7); img(im)


@d("carta-de-russell-a-frege")
def _():
    cam(1); hoja(0, 0, 1.0, .95, lin_=5); tx(0, -.35, "R = { x : x ∉ x }", 20, 1); tx(.4, -.72, "16 de junio de 1902", 11, 6)


@d("ensayo-de-bayes")
def _():
    win(0, 1, -.15, 3.4); x = lin(0, 1, 300); F(lambda x: 1 + 0 * x, 0, 1, 3, 3, s="--"); F(lambda x: 30 * x ** 4 * (1 - x) ** 1 * 1.0 * 1.0, 0, 1, 0, 4); area(lambda x: 30 * x ** 4 * (1 - x), 0, 1, 0, .25); seg((0, 0), (1, 0), c=2, w=2)


@d("diario-de-gauss")
def _():
    cam(1); hoja(0, 0, 1.0, .95, "#e6d6ad"); tx(0, .3, "ΕΥΡΗΚΑ!", 24, 7); tx(0, -.15, "num = Δ + Δ + Δ", 18, 1); tx(.4, -.65, "10 julio 1796", 12, 6)


@d("carta-de-goldbach-a-euler")
def _():
    cam(1); hoja(-.6, 0, .75, .95, "#e6d6ad", 5); [tx(.85, .6 - .3 * k, s, 15, (0, 3, 1, 4, 5)[k]) for k, s in enumerate(("4 = 2+2", "6 = 3+3", "8 = 3+5", "10 = 5+5", "12 = 5+7"))]


@d("go-to-statement-considered-harmful")
def _():
    cam(1); ventana(0, 0, 1.4, .88, 7); [tx(-1.2, .5 - .22 * k, s, 13, c, ha="left") for k, (s, c) in enumerate((("10  x = x + 1", 2), ("20  IF x < 9", 2), ("30  GOTO 10", 1), ("40  GOTO 70", 1), ("50  PRINT x", 2)))]; seg((-1.1, -.55), (1.1, .5), c=1, w=6); seg((-1.1, .5), (1.1, -.55), c=1, w=6)


@d("the-chemical-basis-of-morphogenesis")
def _():
    n = 160; R = RNG(1); u = np.ones((n, n)); v = np.zeros((n, n)); v[70:90, 70:90] = .5; u += R.normal(0, .02, (n, n)); v += R.normal(0, .02, (n, n))
    lap = lambda z: np.roll(z, 1, 0) + np.roll(z, -1, 0) + np.roll(z, 1, 1) + np.roll(z, -1, 1) - 4 * z
    for _ in range(6000):
        uvv = u * v * v; u += .16 * lap(u) - uvv + .035 * (1 - u); v += .08 * lap(v) + uvv - (.035 + .065) * v
    cam(1); img(rampa(v / v.max(), (7, 3, 0, 2)), (-1.6, 1.6, -1, 1))


@d("articulo-de-mcculloch-y-pitts")
def _():
    cam(1); [(arr((-1.4, .6 - .6 * k), (-.35, .05 - .05 * k), 2, 2.5), tx(-1.5, .6 - .6 * k, f"x{k + 1}", 15, 3)) for k in range(3)]; circ(0, 0, .35, 0, .9, 3); tx(0, 0, "θ", 26, 7); arr((.35, 0), (1.2, 0), 2, 3); tx(1.4, 0, "y", 18, 1)


@d("la-irrazonable-eficacia-de-las-matematicas")
def _():
    cam(1); tx(-.75, .1, "∇·E = ρ/ε₀\niħ∂ψ/∂t = Ĥψ\nG = 8πT", 14, 3); arr((-.05, .1), (.35, .1), 0, 3); [circ(.95, .1, r, c, 0, 2) for r, c in ((.15, 0), (.35, 3), (.55, 5))]; dot(.95, .1, 0, 10)


@d("articulo-de-bitcoin")
def _():
    cam(1); [(rect(-1.45 + .75 * k, -.35, -.95 + .75 * k, .35, 0, .85, 2.5, e=7), tx(-1.2 + .75 * k, .1, f"#{k}", 13, 7), tx(-1.2 + .75 * k, -.15, "a3f…", 10, 7), arr((-.95 + .75 * k, 0), (-.7 + .75 * k, 0), 2, 2.5, hs=8) if k < 3 else None) for k in range(4)]


@d("attention-is-all-you-need")
def _():
    cam(1); W = "el gato come pescado".split(); [tx(-1.1 + .73 * k, .75, w, 14, 2) for k, w in enumerate(W)]; [tx(-1.1 + .73 * k, -.75, w, 14, 2) for k, w in enumerate(W)]
    M = [[.7, .1, .1, .1], [.2, .5, .2, .1], [.1, .4, .3, .2], [.05, .15, .3, .5]]; [seg((-1.1 + .73 * i, .6), (-1.1 + .73 * j, -.6), c=0, w=8 * M[i][j], a=.85) for i in range(4) for j in range(4)]


@d("articulo-de-tohoku")
def _():
    cam(1); P = [(-1.0, .5), (1.0, .5), (-1.0, -.5), (1.0, -.5)]; [arr(P[a], P[b], 2, 3) for a, b in ((0, 1), (0, 2), (1, 3), (2, 3))]; [ficha(*p, t, 3, .22, 15) for p, t in zip(P, ("A", "B", "C", "D"))]; tx(0, 0, "↺", 30, 0); tx(0, -.9, "Hⁿ, Ext, Tor…", 14, 0)


@d("a-proof-of-the-kepler-conjecture")
def _():
    ver(30, 22, .42); [bola(np.array((i + (k % 2) * .5, j + (k % 2) * .5, k * .707)) - (1, 1, .6), .5, (0, 3, 1)[k % 3]) for i in range(3) for j in range(3) for k in range(3) if (i + j) < 4 - k * 0]


@d("formal-proof-the-four-color-theorem")
def _():
    cam(1); ventana(0, 0, 1.4, .88, 7, t="fourcolor.v"); [tx(-1.25, .5 - .2 * k, s, 12, c, ha="left") for k, (s, c) in enumerate((("Theorem four_color :", 3), ("  forall m, planar m ->", 2), ("  four_colorable m.", 2), ("Proof.", 3), ("  ...", 6), ("Qed.", 4)))]; tx(1.0, -.6, "✓", 40, 4)


@d("articulo-de-cohen-sobre-el-continuo")
def _():
    cam(1); seg((-1.4, 0), (1.4, 0), c=2, w=3); dot(-1.0, 0, 3, 18); tx(-1.0, .3, "ℵ₀", 20, 3); dot(1.0, 0, 1, 18); tx(1.0, .3, r"$2^{\aleph_0}$", 20, 1); tx(0, .35, "?", 40, 0, b=True); tx(0, -.55, "forcing", 18, 0)


# ---------------------------------------------------------------- software

def codigo(lineas, x=-1.25, y=.5, dy=.2, ts=13):
    for k, (s, c) in enumerate(lineas):
        tx(x, y - dy * k, s, ts, c, ha="left")


@d("tex")
def _():
    cam(1); tx(-.55, .35, "T", 60, 2); tx(-.05, .2, "E", 60, 2); tx(.5, .35, "X", 60, 2); tx(0, -.55, r"$\int_0^1 x^2\,dx=\frac{1}{3}$", 24, 0)


@d("oeis")
def _():
    cam(1); ventana(); rect(-1.2, .3, 1.2, .55, 2, .9, 1.5, e=6); tx(-1.1, .43, "1, 1, 2, 5, 14, 42", 14, 7, ha="left"); tx(-1.1, .05, "A000108", 16, 3, ha="left"); tx(-1.1, -.2, "Números de Catalan", 13, 2, ha="left"); tx(-1.1, -.45, "C(n) = binomial(2n, n)/(n+1)", 11, 6, ha="left")


@d("mathematica")
def _():
    cam(1); ventana(c=2); codigo([("In[1]:= Integrate[Sin[x]^2, x]", 3), ("Out[1]= x/2 − Sin[2x]/4", 7)], -1.25, .45, .25, 12); x = lin(-1.1, 1.1, 200); ln(x, -.45 + .25 * sin(4 * x) ** 2, 1, 3)


@d("matlab")
def _():
    ver(30, 30, .7); f = lambda u, v: (u, v, .55 * (3 * (1 - u) ** 2 * exp(-u * u - (v + 1) ** 2) - 10 * (u / 5 - u ** 3 - v ** 5) * exp(-u * u - v * v) - exp(-(u + 1) ** 2 - v * v) / 3) / 8); sur(lambda u, v: (u * .45, v * .45, f(u, v)[2]), (-3, 3), (-3, 3), lambda U, V, x, y, z: rampa((z + .5) / 1.1, (3, 4, 0, 1)), malla=(20, 20), cm=7)


@d("fortran")
def _():
    cam(1); poly([(-1.5, -.7), (1.5, -.7), (1.5, .7), (-1.35, .7), (-1.5, .55)], "#e8d9b0", .95, 2, 6); tx(-1.3, .5, "      DO 10 I = 1, N", 13, 7, ha="left"); R = RNG(2)
    for i in range(30):
        for j in range(5):
            if R.random() < .25: rect(-1.35 + .093 * i, .2 - .16 * j, -1.31 + .093 * i, .28 - .16 * j, 7, 1, 0)


@d("latex")
def _():
    cam(1); ventana(-.75, 0, .7, .8, 7); codigo([(r"\begin{equation}", 5), (r"  e^{i\pi}+1=0", 2), (r"\end{equation}", 5)], -1.38, .35, .22, 11); hoja(.75, 0, .65, .8); tx(.75, .05, r"$e^{i\pi}+1=0$", 18, 7); tx(1.25, .05, "(1)", 11, 7)


@d("geogebra")
def _():
    cam(1); ventana(c=2); grid(.2, .1); A, B, C = np.array((-.8, -.6)), np.array((.9, -.5)), np.array((.1, .55)); poly([A, B, C], 3, .15, 3)
    from ideas import circun
    O, r = circun(A, B, C); circ(*O, r, 1, 0, 2.5); [dot(*p, 3, 12, e=7) for p in (A, B, C)]; dot(*O, 1, 9)


@d("arxiv")
def _():
    cam(1); ventana(c=2, barra=1); [(tx(-1.25, .5 - .32 * k, t, 12, 1, ha="left"), renglones(-.55, 1.25, .52 - .32 * k, 2, .1, 6, .7)) for k, t in enumerate(("[math.NT]", "[math.AG]", "[math.CO]", "[math.PR]"))]


@d("python")
def _():
    cam(1); ventana(); codigo([("import numpy as np", 5), ("x = np.linspace(0, 1, 100)", 2), ("def f(n):", 3), ("    return n * f(n-1) if n else 1", 2), ("print(f(10))", 4), ("3628800", 0)], -1.25, .55, .2, 12)


@d("gimps")
def _():
    cam(1); tx(0, .65, r"$2^{136\,279\,841}-1$", 26, 0); R = RNG(4); [rect(-1.4 + .14 * (k % 20), -.85 + .14 * (k // 20), -1.3 + .14 * (k % 20), -.75 + .14 * (k // 20), 4 if R.random() < .6 else 6, .9, 0) for k in range(160)]


@d("alphago")
def _():
    cam(1); n = 9; s = .2; [seg((-.8, -.8 + s * k), (.8, -.8 + s * k), c=7, w=1.5) for k in range(n)]; [seg((-.8 + s * k, -.8), (-.8 + s * k, .8), c=7, w=1.5) for k in range(n)]; rect(-.9, -.9, .9, .9, "#d9a85a", .95, 0, z=1)
    R = RNG(6); [circ(-.8 + s * i, -.8 + s * j, .085, (7 if k % 2 else 2), 1, 0, z=5) for k, (i, j) in enumerate(R.integers(0, 9, (26, 2)))]; circ(-.8 + s * 5, -.8 + s * 4, .085, 1, 0, 3, z=6)


@d("maple")
def _():
    cam(1); ventana(c=2, barra=1); codigo([("> int(x^2*exp(x), x);", 1), ("      (x² − 2x + 2) eˣ", 7), ("> solve(x^2 = 2, x);", 1), ("      √2, −√2", 7)], -1.25, .45, .25, 13)


@d("macsyma")
def _():
    cam(1); ventana(c="#0a1a0a", barra=6); codigo([("(c1) integrate(1/(1+x^3), x);", 4), ("(d1) log(x+1)/3 − …", 4), ("(c2) factor(x^4 − 1);", 4), ("(d2) (x−1)(x+1)(x²+1)", 4)], -1.25, .45, .25, 12)


@d("sagemath")
def _():
    cam(1); ventana(c=2); codigo([("sage: E = EllipticCurve([0, 1])", 3), ("sage: E.rank()", 3), ("0", 7)], -1.25, .5, .2, 12); x = lin(-1, 1.2, 300); y = np.sqrt(np.clip(x ** 3 + 1, 0, None)) * .3
    ln(x, -.35 + y, 1, 3); ln(x, -.35 - y, 1, 3)


@d("gap")
def _():
    cam(1); ventana(); codigo([("gap> G := SymmetricGroup(5);;", 3), ("gap> Size(G);", 3), ("120", 0)], -1.25, .5, .2, 12); P = aro(5, .35, pi / 2, .7, -.35); [seg(P[i], P[(i + 2) % 5], c=1, w=2) for i in range(5)]; [dot(*p, 0, 9) for p in P]


@d("pari-gp")
def _():
    cam(1); ventana(); codigo([("? factor(2^64 + 1)", 3), ("[274177 1]", 0), ("[67280421310721 1]", 0), ("? isprime(2^127 − 1)", 3), ("1", 0)], -1.25, .5, .22, 13)


@d("r")
def _():
    cam(1); R = RNG(2)
    for k, c in enumerate((3, 1, 4)):
        d_ = R.normal(k * .2, .3 + .1 * k, 80); q = np.percentile(d_, (5, 25, 50, 75, 95)) * .8; x = -.8 + .8 * k; seg((x, q[0]), (x, q[4]), c=2, w=2); rect(x - .2, q[1], x + .2, q[3], c, .7, 2, e=2); seg((x - .2, q[2]), (x + .2, q[2]), c=7, w=3)


@d("numpy")
def _():
    from ideas import cubos_iso
    cam(1); cubos_iso([(i, j, k) for i in range(4) for j in range(3) for k in range(3)], .17, (3, 5, 1), 0, -.35)


@d("lisp")
def _():
    cam(1); ventana(); codigo([("(defun fact (n)", 2), ("  (if (= n 0)", 2), ("      1", 0), ("      (* n (fact (- n 1)))))", 2), ("(fact 20)", 3)], -1.25, .45, .25, 14)


@d("logo")
def _():
    cam(1); p, a, P = np.array((0., 0.)), 0., [np.zeros(2)]
    for k in range(80):
        p = p + .03 * k * np.array((cos(a), sin(a))); a += np.radians(121); P.append(p)
    P = np.array(P) * .55; degr(*P.T, (3, 4, 0, 1), 2.5); q = P[-1]; poly([q + (.12, 0), q + (-.08, .08), q + (-.08, -.08)], 4, 1, 2, 7)


@d("visicalc")
def _():
    cam(1); rect(-1.5, -.9, 1.5, .9, 7, 1, 2, e=6); [tx(-1.15 + .65 * j, .7, "ABCD"[j], 13, 4) for j in range(4)]; [tx(-1.42, .45 - .25 * i, str(i + 1), 12, 4) for i in range(5)]
    V = [["120", "80", "45", "245"], ["90", "60", "30", "180"], ["210", "140", "75", "425"]]; [[tx(-1.15 + .65 * j, .45 - .25 * i, v, 13, 4) for j, v in enumerate(r)] for i, r in enumerate(V)]; tx(-1.4, -.6, "D3: @SUM(A3...C3)", 12, 4, ha="left")


@d("desmos")
def _():
    cam(1); grid(.25, .12); ejes(); x = lin(-1.6, 1.6, 400); [ln(x, f, c, 3.5) for f, c in ((sin(3 * x) * .6, 1), (x ** 2 - .7, 3), (.5 * x, 4), (np.cos(x * 2) * .3 + .4, 5))]; seg((-1.4, -.85), (-.4, -.85), c=2, w=3); dot(-.75, -.85, 1, 12)


@d("wolfram-alpha")
def _():
    cam(1); rect(-1.4, .4, 1.4, .7, 2, .95, 2, e=1); tx(-1.3, .55, "integrate x^2 sin x", 14, 7, ha="left"); rect(-1.4, -.85, 1.4, .25, 7, .7, 1.5, e=6); tx(0, -.1, r"$2x\sin x-(x^2-2)\cos x$", 18, 2); tx(-1.3, .1, "Resultado:", 11, 1, ha="left")


@d("mathoverflow")
def _():
    cam(1); ventana(c=2); [(rect(-1.3, .4 - .38 * k, -.95, .65 - .38 * k, 0 if k == 0 else 6, .8, 0), tx(-1.12, .52 - .38 * k, str(v), 13, 7), renglones(-.85, 1.25, .58 - .38 * k, 2, .1, 6, .8)) for k, v in enumerate((241, 87, 45, 12))]


@d("y-cruncher")
def _():
    cam(1); ventana(c="#0a0f1e"); D_ = "3.14159265358979323846264338327950288419716939937510582097494459230781640628620899862803482534211706798214808651328230664709384460955058223172535940812848111745028410270193852110555964462294895493038196"
    [tx(-1.25, .5 - .17 * k, D_[k * 34:(k + 1) * 34], 11, (0, 4, 3)[k % 3], ha="left") for k in range(6)]; rect(-1.25, -.75, .9, -.65, 4, .9, 0); rect(.9, -.75, 1.25, -.65, 6, .6, 0)


@d("polymath")
def _():
    cam(1); hoja(0, 0, .5, .7, lin_=6); [(persona_(1.15 * cos(a), .85 * sin(a), (0, 1, 3, 4, 5, 2)[k % 6], .13), arr((.95 * cos(a), .7 * sin(a)), (.55 * cos(a), .5 * sin(a)), 2, 1.5, hs=7)) for k, a in enumerate(lin(0, tau, 8, endpoint=False))]


@d("chinook")
def _():
    cam(1.05); p = tablero(8, .23, "#e9d3a6", "#6b3b1f")
    for i in range(8):
        for j in range(8):
            if (i + j) % 2 == 1 and j != 3 and j != 4 and (i * j) % 5 != 2:
                x, y = p(i, j); circ(x, y, .085, 1 if j < 3 else 7, 1, 2, e=2, z=6)


@d("magma")
def _():
    cam(1); P = {0: (0, -.85), 1: (-.8, -.3), 2: (0, -.3), 3: (.8, -.3), 4: (-.5, .3), 5: (.5, .3), 6: (0, .85)}; E = [(0, 1), (0, 2), (0, 3), (1, 4), (2, 4), (2, 5), (3, 5), (4, 6), (5, 6)]
    grafo(P, [(a, b, 3) for a, b in E], cn=0, s=16); [tx(P[k][0] + .2, P[k][1], t, 13, 2) for k, t in ((0, "1"), (6, "G"))]


@d("macaulay2")
def _():
    cam(1); s = .22; H = [6, 4, 4, 2, 1, 1]; [rect(-1.0 + s * i, -.8, -1.0 + s * (i + 1), -.8 + s * h, 3, .5, 1.5, e=2) for i, h in enumerate(H)]; [dot(-1.0 + s * i, -.8 + s * h, 1, 12) for i, h in enumerate(H) if i == 0 or H[i - 1] > h]
    tx(.6, .5, "gb ideal(x³, x²y, y⁴)", 12, 2)


@d("maxima")
def _():
    cam(1); ventana(c=2, barra=3); codigo([("(%i1) diff(sin(x)^2, x);", 3), ("(%o1) 2 cos(x) sin(x)", 7), ("(%i2) limit(sin(x)/x, x, 0);", 3), ("(%o2) 1", 7)], -1.25, .45, .25, 13)


@d("octave")
def _():
    cam(1); ventana(c=2); codigo([(">> x = 0:0.1:2*pi;", 3), (">> plot(x, sin(x))", 3)], -1.25, .5, .2, 12); x = lin(-1.1, 1.1, 200); ln(x, -.35 + .35 * sin(pi * x), 3, 3); seg((-1.15, -.35), (1.15, -.35), c=6, w=1)


@d("julia")
def _():
    cam(1); ventana(); codigo([("julia> f(x) = x^2 + 2x + 1", 5), ("julia> @time sum(f, 1:10^8)", 5), ("  0.08 seconds", 4), ("333333348333333500000000", 0)], -1.25, .45, .25, 12)


@d("sympy")
def _():
    cam(1); ventana(); codigo([(">>> from sympy import *", 3), (">>> simplify(sin(x)**2 + cos(x)**2)", 3), ("1", 0), (">>> series(exp(x), x)", 3), ("1 + x + x**2/2 + x**3/6 + …", 0)], -1.25, .5, .22, 12)


@d("jupyter")
def _():
    cam(1); ventana(c=2, barra=1); [(tx(-1.3, .5 - .62 * k, f"In [{k + 1}]:", 11, 3, ha="left"), rect(-.75, .38 - .62 * k, 1.3, .6 - .62 * k, 6, .25, 1, e=6)) for k in range(2)]; x = lin(-.7, 1.2, 100); ln(x, -.65 + .2 * sin(5 * x), 1, 3)


@d("derive")
def _():
    cam(1); rect(-1.5, -.9, 1.5, .9, "#1a2fa0", 1, 2, e=6); codigo([("1: ∫ x·LN(x) dx", 0), ("2: x²·LN(x)/2 − x²/4", 2), ("COMMAND: Author Expand Factor", 3)], -1.35, .5, .3, 14)


@d("cabri-geometre")
def _():
    cam(1); A, B, C = np.array((-.9, -.6)), np.array((.9, -.6)), np.array((.3, .6)); poly([A, B, C], 2, .1, 3); M = [(B + C) / 2, (A + C) / 2, (A + B) / 2]; [seg(p, m, c=3, w=2) for p, m in zip((A, B, C), M)]; dot(*(A + B + C) / 3, 1, 14); dot(*C, 0, 16, e=7)
    poly([C + (.05, -.05), C + (.25, -.2), C + (.15, -.22), C + (.2, -.35), C + (.15, -.37), C + (.1, -.24), C + (.03, -.3)], 2, 1, 1.5, 7)


@d("scratch")
def _():
    cam(1); [(rect(-1.0 + .15 * (k in (2, 3)), .55 - .38 * k, .9, .85 - .38 * k, c, .95, 0), tx(-.9 + .15 * (k in (2, 3)), .7 - .38 * k, t, 14, 2, ha="left")) for k, (t, c) in enumerate((("al hacer clic", 0), ("repetir 4", 0), ("mover 100 pasos", 3), ("girar 90 grados", 3)))]; rect(-1.0, -.85, -.85, .2, 0, .95, 0)


@d("excel")
def _():
    cam(1); [[rect(-1.5 + .3 * j, .55 - .2 * i, -1.2 + .3 * j, .75 - .2 * i, 2 if i else 4, .9 if i else .7, .8, e=6) for j in range(4)] for i in range(5)]; [tx(-1.35 + .3 * j, .65, "ABCD"[j], 11, 7) for j in range(4)]
    [rect(.0 + .3 * k, -.85, .2 + .3 * k, -.85 + h, (4, 3, 0, 1)[k], .9, 0) for k, h in enumerate((.6, 1.1, .8, 1.5))]


@d("manim")
def _():
    cam(1); [poly(np.c_[(.5 + .15 * k) * cos(T) * (1 - k / 4) + (.5 + .15 * k) * np.clip(1 / np.maximum(np.abs(cos(T)), np.abs(sin(T))), 0, 2) * cos(T) * (k / 4) - .7 + .45 * k, (.5) * sin(T) * (1 - k / 4) + .5 * np.clip(1 / np.maximum(np.abs(cos(T)), np.abs(sin(T))), 0, 2) * sin(T) * (k / 4) * .9], (3, 3, 4, 0, 0)[k], .1, 3, a=.4 + .15 * k) for k in range(5)]


@d("katex")
def _():
    cam(1); ventana(c=2); tx(0, .3, r"$\sum_{n=1}^{\infty}\frac{1}{n^2}=\frac{\pi^2}{6}$", 26, 7); tx(0, -.5, r"\sum_{n=1}^{\infty}\frac{1}{n^2}", 12, 6)


@d("mathjax")
def _():
    cam(1); ventana(c=2); tx(0, .3, r"$x=\frac{-b\pm\sqrt{b^2-4ac}}{2a}$", 24, 7); tx(0, -.5, r"$$x=\frac{-b\pm\sqrt{b^2-4ac}}{2a}$$".replace("$", "\\$"), 11, 6)


@d("overleaf")
def _():
    cam(1); ventana(-.75, 0, .7, .85, 7, barra=4); codigo([(r"\section{Intro}", 4), (r"Sea $G$ un grupo", 2), (r"\begin{theorem}", 5)], -1.38, .45, .2, 10); hoja(.75, 0, .65, .85); tx(.75, .45, "1  Intro", 13, 7); renglones(.2, 1.3, .2, 5, .12, 6, .8); tx(.75, -.55, "Teorema 1.", 11, 7)


@d("tikz")
def _():
    cam(1); P = [(-.8, .5), (.8, .5), (-.8, -.5), (.8, -.5)]; [arr(np.array(P[a]) + d1, np.array(P[b]) - d1, 2, 2.5) for a, b, d1 in ((0, 1, (.2, 0)), (0, 2, (0, .15)), (1, 3, (0, .15)), (2, 3, (.2, 0)))]; [tx(*p, t, 22, 0) for p, t in zip(P, "ABCD")]; tx(0, 0, "↻", 26, 1); tx(0, -.9, r"\draw[->] (A) -- (B);", 12, 6)


@d("lmfdb")
def _():
    cam(1); ventana(c=2); [(tx(-1.25, .45 - .25 * k, a, 13, 3, ha="left"), tx(-.3, .45 - .25 * k, b, 13, 7, ha="left")) for k, (a, b) in enumerate((("11.a2", "y² + y = x³ − x² − 10x − 20"), ("37.a1", "y² + y = x³ − x"), ("389.a1", "rango 2"), ("5077.a1", "rango 3")))]


@d("project-euler")
def _():
    cam(1); ventana(); [(tx(-1.25, .45 - .25 * k, f"Problema {k + 1}", 13, 3, ha="left"), tx(.9, .45 - .25 * k, "✓" if k < 3 else "", 16, 4)) for k in range(5)]; tx(.0, -.75, "233168", 14, 0)


@d("art-of-problem-solving")
def _():
    cam(1); A, B, C = np.array((-1.1, -.75)), np.array((1.1, -.75)), np.array((-.2, .85)); poly([A, B, C], 3, .1, 3)
    from ideas import circun, incirc
    O, r = circun(A, B, C); circ(*O, r, 2, 0, 2); I, ri = incirc(A, B, C); circ(*I, ri, 0, .2, 2.5); [seg(p, I, c=1, w=1.5, s="--") for p in (A, B, C)]


@d("mactutor")
def _():
    cam(1); [(rect(-1.3 + .45 * (k % 6), .35 - .6 * (k // 6), -.95 + .45 * (k % 6), .8 - .6 * (k // 6), 6, .4, 1.5, e=2), persona_(-1.125 + .45 * (k % 6), .47 - .6 * (k // 6), (0, 1, 3, 4, 5, 2)[k % 6], .1)) for k in range(12)]; tx(0, -.85, "biografías", 14, 0)


@d("mathematics-genealogy-project")
def _():
    cam(1); P = {0: (0, .8), 1: (-.7, .25), 2: (.7, .25), 3: (-1.1, -.35), 4: (-.35, -.35), 5: (.35, -.35), 6: (1.1, -.35), 7: (-.35, -.85), 8: (.35, -.85)}; E = [(0, 1), (0, 2), (1, 3), (1, 4), (2, 5), (2, 6), (4, 7), (5, 8)]
    [seg(P[a], P[b], c=2, w=2.5) for a, b in E]; [persona_(*P[k], (0, 1, 3, 4, 5, 2, 0, 1, 3)[k], .1) for k in P]


@d("zbmath")
def _():
    cam(1); ventana(c=2); [(tx(-1.25, .45 - .27 * k, a, 12, 1, ha="left"), renglones(-.55, 1.25, .47 - .27 * k, 1, .1, 6, .8)) for k, a in enumerate(("11M26", "14H52", "05C15", "60G50"))]; tx(1.2, -.8, "Zbl", 12, 6)


@d("primegrid")
def _():
    cam(1); circ(0, 0, .85, 3, .25, 3); [arc(0, 0, .85, a, a + 1e-3, 3) for a in (0,)]; from matplotlib.patches import Ellipse; [L.ax.add_patch(Ellipse((0, 0), 1.7 * abs(cos(a)), 1.7, fill=False, ec=col(3), lw=1, alpha=.6, zorder=3)) for a in lin(0, pi / 2, 4)]
    R = RNG(3); P = R.normal(0, .4, (25, 2)); [dot(*p, 0, 7) for p in P if np.hypot(*p) < .8]; tx(0, -1.0, "p = k·2ⁿ + 1", 16, 0)


@d("alphazero")
def _():
    cam(1.05); p = tablero(8, .2); [tx(*p(i, j), ch, 18, 7 if j > 4 else 2) for (i, j), ch in (((4, 7), "♔"), ((3, 7), "♕"), ((6, 6), "♙"), ((4, 0), "♚"), ((2, 2), "♞"), ((5, 4), "♝"))]; arr(p(5, 4), p(2, 1), 1, 3); arr(p(2, 2), p(3, 4), 4, 3)


@d("stockfish")
def _():
    cam(1.05); p = tablero(8, .2); rect(.9, -.8, 1.05, .8, 2, 1, 1); rect(.9, -.8, 1.05, .3, 7, 1, 0); tx(.98, .5, "+1,7", 10, 7, rot=90); [tx(*p(i, j), ch, 18, 7 if j > 4 else 2) for (i, j), ch in (((6, 7), "♔"), ((5, 6), "♖"), ((1, 0), "♚"), ((3, 3), "♛"))]


# ---------------------------------------------------------------- instrumentos

@d("mecanismo-de-anticitera")
def _():
    cam(1); poly([(-1.2, -1.0), (1.1, -1.1), (1.25, .9), (-1.1, 1.05)], "#2f5a4f", .9, 2, 7); [(circ(x, y, r, "#b5893d", .6, 2.5, e=7), [seg((x + r * .85 * cos(a), y + r * .85 * sin(a)), (x + r * cos(a), y + r * sin(a)), c="#e0b768", w=1.5) for a in lin(0, tau, int(r * 90), endpoint=False)]) for x, y, r in ((-.3, .2, .65), (.55, -.45, .35), (.6, .55, .25), (-.65, -.7, .22))]


@d("maquina-analitica")
def _():
    cam(1); [[circ(-1.2 + .4 * i, .7 - .25 * j, .12, "#b5893d", .9, 1.5, e=7) for j in range(7)] for i in range(7)]; [seg((-1.2 + .4 * i, .85), (-1.2 + .4 * i, -.85), c=6, w=2, a=.8) for i in range(7)]; rect(-1.45, -1.0, 1.45, -.88, 6, 1, 0)


@d("bombe")
def _():
    cam(1); rect(-1.5, -.9, 1.5, .9, "#3a3f4a", 1, 2, e=7); [[(circ(-1.25 + .31 * i, .6 - .4 * j, .14, (1, 0, 4, 3)[j], .9, 2, e=7), dot(-1.25 + .31 * i, .6 - .4 * j, 7, 4)) for i in range(9)] for j in range(4)]


@d("eniac")
def _():
    cam(1); [rect(-1.5 + .5 * k, -.9, -1.05 + .5 * k, .9, 7, .9, 1.5, e=6) for k in range(6)]; R = RNG(3); [dot(-1.4 + .5 * (k % 6) + .12 * (k // 6 % 3), .7 - .15 * (k // 18), 1 if R.random() < .3 else 0, 5) for k in range(216)]
    x = lin(-1.4, 1.4, 100); [ln(x, -.6 + .1 * sin(3 * x + k) + .08 * k, (3, 4, 1)[k], 2) for k in range(3)]


@d("hueso-de-ishango")
def _():
    cam(1); poly(np.r_[np.c_[lin(-1.0, 1.0, 50), .12 + .05 * sin(lin(0, pi, 50))], np.c_[lin(1.0, -1.0, 50), -.12 - .03 * sin(lin(0, pi, 50))]], "#d9c8a0", .95, 2, 6); circ(-1.05, 0, .17, "#d9c8a0", .95, 2, e=6); circ(1.05, 0, .14, "#d9c8a0", .95, 2, e=6)
    x = -.85
    for n, c in ((11, 1), (13, 3), (17, 4), (19, 0)):
        [seg((x + .02 * i, -.1), (x + .02 * i + .015, .1), c=7, w=1.3) for i in range(n)]; tx(x + .01 * n, -.35, str(n), 14, c); x += .02 * n + .1


@d("abaco")
def _():
    cam(1); rect(-1.3, -.85, 1.3, .85, "#8a5a2b", 0, 8, e="#8a5a2b"); seg((-1.3, .35), (1.3, .35), c="#8a5a2b", w=6); v = [3, 1, 4, 1, 5, 9, 2]
    for i, n in enumerate(v):
        x = -1.05 + .35 * i; seg((x, -.85), (x, .85), c=6, w=2)
        top = 1 if n >= 5 else 0; [circ(x, .6 - .25 * (k == 0 and top) + 0 * k, .1, 1, 1, 1.5, e=7) for k in range(1)]; [circ(x, (.15 if k < n % 5 else -.45) - .19 * k + (.0 if k < n % 5 else .19 * (n % 5)), .1, 0, 1, 1.5, e=7) for k in range(4)]


@d("maquina-diferencial")
def _():
    cam(1); [[(rect(-.9 + .6 * i - .2, .75 - .3 * j - .12, -.9 + .6 * i + .2, .75 - .3 * j + .12, "#b5893d", .9, 1.5, e=7), tx(-.9 + .6 * i, .75 - .3 * j, str((i * 3 + j * 7) % 10), 13, 7)) for j in range(6)] for i in range(4)]; rect(-1.3, -1.0, 1.3, -.9, 6, 1, 0)


@d("regla-de-calculo")
def _():
    cam(1); rect(-1.5, -.15, 1.5, .55, 2, .95, 2, e=6); rect(-1.0, -.55, 2.0, -.15, 0, .95, 2, e=6); [(seg((-1.5 + 3 * np.log10(k), .55), (-1.5 + 3 * np.log10(k), .4), c=7, w=2), tx(-1.5 + 3 * np.log10(k), .3, str(k), 11, 7)) for k in range(1, 11)]
    [(seg((-1.0 + 3 * np.log10(k), -.15), (-1.0 + 3 * np.log10(k), -.3), c=7, w=2), tx(-1.0 + 3 * np.log10(k), -.4, str(k), 11, 7)) for k in range(1, 9)]; seg((-1.0 + 3 * np.log10(3), -.7), (-1.0 + 3 * np.log10(3), .7), c=1, w=2.5)


@d("pascalina")
def _():
    cam(1); rect(-1.4, -.7, 1.4, .5, "#8a5a2b", .95, 2, e=7); [(circ(-1.05 + .42 * k, -.15, .17, "#b5893d", 1, 1.5, e=7), [dot(-1.05 + .42 * k + .13 * cos(a), -.15 + .13 * sin(a), 7, 2.5) for a in lin(0, tau, 10, endpoint=False)], rect(-1.12 + .42 * k, .2, -.98 + .42 * k, .38, 2, 1, 1, e=7), tx(-1.05 + .42 * k, .29, "314159"[k], 10, 7)) for k in range(6)]


@d("colossus")
def _():
    cam(1); t = lin(0, tau, 300); ln(.5 * cos(t) - .5, .55 * sin(t), "#e8d9b0", 8); [dot(.5 * cos(a) - .5, .55 * sin(a), 7, 3) for a in lin(0, tau, 40)]; [(rect(.3 + .25 * (k % 4), -.6 + .4 * (k // 4), .45 + .25 * (k % 4), -.3 + .4 * (k // 4), 6, .6, 1, e=7), dot(.375 + .25 * (k % 4), -.45 + .4 * (k // 4), 0, 7)) for k in range(12)]


@d("maquina-enigma")
def _():
    cam(1); rect(-1.45, -.95, 1.45, .95, "#3a2a1a", .95, 2, e=7); [rect(-.6 + .4 * k, .35, -.35 + .4 * k, .85, 6, .9, 1.5, e=7) for k in range(3)]; [tx(-.475 + .4 * k, .6, "QEV"[k], 14, 7) for k in range(3)]
    for r, fila in enumerate(("QWERTZUIO", "ASDFGHJK", "PYXCVBNML")):
        [(circ(-1.2 + .28 * i + .14 * r, .05 - .32 * r, .11, 7, 1, 1.5, e=2), tx(-1.2 + .28 * i + .14 * r, .05 - .32 * r, ch, 10, 2)) for i, ch in enumerate(fila)]


@d("z3-de-zuse")
def _():
    cam(1); R = RNG(5); [rect(-1.4 + .2 * i, .7 - .2 * j, -1.25 + .2 * i, .82 - .2 * j, 0 if R.random() < .5 else 6, .9, 0) for i in range(15) for j in range(5)]; tx(0, -.55, "1 0 1 1 0 1 0 0 1 1", 18, 0); tx(0, -.85, "binario, coma flotante, 1941", 12, 2)


@d("quipu")
def _():
    cam(1); seg((-1.2, .9), (1.2, .9), c="#c9a56b", w=6); R = RNG(2)
    for k in range(9):
        x = -1.1 + .275 * k; c = ("#c9a56b", "#8a3b2a", "#e8d9b0", "#4a6a3a")[k % 4]; y = lin(.9, -.9 + .1 * (k % 3), 50); ln(x + .03 * sin(y * 4 + k), y, c, 3.5)
        [dot(x + .03 * sin(yy * 4 + k), yy, c, 9, e=7) for yy in (.5 - .05 * k % .3, .1, -.3 - .1 * (k % 2))]


@d("astrolabio")
def _():
    cam(1); circ(0, 0, 1.05, "#b5893d", .25, 4); [seg((1.05 * cos(a), 1.05 * sin(a)), (.95 * cos(a), .95 * sin(a)), c="#e0b768", w=1.5) for a in lin(0, tau, 72, endpoint=False)]
    [circ(0, -.3 + .1 * k, .3 + .12 * k, "#e0b768", 0, 1.2, a=.7) for k in range(5)]; circ(.15, .15, .55, 0, 0, 2.5); seg((-1.0, -.1), (1.0, .1), c=2, w=3); dot(0, 0, 2, 10)


@d("huesos-de-napier")
def _():
    cam(1)
    for k, d1 in enumerate((1, 4, 7, 9)):
        x = -1.1 + .55 * k; rect(x, -.95, x + .45, .95, "#e8d9b0", .95, 1.5, e=7); tx(x + .225, .8, str(d1), 16, 1)
        for m in range(1, 7):
            y = .8 - .27 * m; seg((x, y - .12), (x + .45, y + .12), c=7, w=1); v = d1 * m; tx(x + .12, y + .04, str(v // 10), 11, 7); tx(x + .33, y - .05, str(v % 10), 11, 7)


@d("calculadora-de-leibniz")
def _():
    ver(20, 15, .9); sur(lambda u, v: (u, .35 * cos(v), .35 * sin(v)), (-1.2, 1.2), (0, tau), "#b5893d", malla=(9, 0), cm=7)
    for k in range(9):
        a = -1.2 + .26 * k; cara([(a, -.05, .35), (a + .25, -.05, .35), (a + .25, .05, .35), (a, .05, .35)], 0, 1, None) if False else None
        cur(np.c_[lin(-1.2, -1.2 + .26 * (k + 1), 10), np.full(10, .36 * cos(k * .6)), np.full(10, .36 * sin(k * .6))], .03, 0)


@d("aritmometro")
def _():
    cam(1); rect(-1.45, -.55, 1.45, .45, "#3a2a1a", .95, 2, e="#b5893d"); [(seg((-1.1 + .3 * k, -.4), (-1.1 + .3 * k, .3), c="#b5893d", w=2), rect(-1.15 + .3 * k, -.25 + .07 * k, -1.05 + .3 * k, -.15 + .07 * k, 2, 1, 0)) for k in range(7)]; circ(1.25, 0, .15, "#b5893d", 1, 1.5, e=7); seg((1.25, 0), (1.25, .4), c="#b5893d", w=4); dot(1.25, .4, 1, 10)


@d("analizador-diferencial")
def _():
    ver(30, 30, .8); sur(lambda u, v: (u * cos(v), u * sin(v), 0 * u), (0, 1), (0, tau), "#b5893d", malla=(5, 24), cm=7, n=400, m=400); t = lin(0, tau, 120); cur(np.c_[.5 + 0 * t, .3 * cos(t), .3 + .3 * sin(t)], .03, 1); cur(np.c_[.5 + 0 * t, 0 * t - 1.2 + 1.2 * (t / tau), 0 * t + .3], .025, 2)


@d("deep-blue")
def _():
    cam(1.05); p = tablero(8, .2); [tx(*p(i, j), ch, 18, 7 if j > 4 else 2) for (i, j), ch in (((6, 7), "♔"), ((4, 4), "♘"), ((2, 0), "♚"), ((3, 1), "♛"), ((5, 6), "♙"))]; tx(1.3, .7, "1997", 14, 0, rot=90)


@d("planimetro")
def _():
    cam(1); r = .6 + .15 * sin(3 * T); poly(np.c_[.4 + r * cos(T), r * sin(T) * .9], 4, .25, 3); P = np.array((-1.2, -.8)); E = np.array((-.3, .1)); Q = np.array((.4 + .75 * cos(.4), .75 * sin(.4) * .9)); seg(P, E, c=0, w=5); seg(E, Q, c=0, w=5); dot(*P, 7, 14, e=0); circ(*E, .07, 2, 1, 2, e=7); dot(*Q, 1, 12)


@d("compas")
def _():
    cam(1); A = np.array((-.45, -.75)); B = np.array((.55, -.75)); H = np.array((.05, .85)); seg(H, A, c=6, w=6); seg(H, B, c=6, w=6); circ(*H, .08, 0, 1, 2, e=7); seg(H, H + (0, .2), c=0, w=5); arc(-.45, -.75, 1.0, -.15, pi / 2.5, 0, 2.5); dot(*A, 2, 6)


@d("calculadora-hp-35")
def _():
    cam(1); rect(-.6, -1.15, .6, 1.15, "#2a2a2a", 1, 2, e=6); rect(-.5, .7, .5, 1.0, 7, 1, 1, e=6); tx(0, .85, "3.141592654", 13, 1)
    [rect(-.48 + .25 * (k % 4), .45 - .2 * (k // 4), -.3 + .25 * (k % 4), .58 - .2 * (k // 4), (6, 2, 1, 0)[(k * 7) % 4] if k < 8 else 2, .9, 0) for k in range(28)]


@d("calculadora-grafica")
def _():
    cam(1); rect(-.65, -1.15, .65, 1.15, "#1f2a3a", 1, 2, e=6); rect(-.52, .15, .52, 1.0, "#a8b89a", 1, 1, e=7); x = lin(-.5, .5, 200); ln(x, .55 + .3 * sin(9 * x) * np.exp(-x * x * 3), 7, 2); seg((-.52, .55), (.52, .55), c=7, w=.6)
    [rect(-.5 + .26 * (k % 4), -.05 - .18 * (k // 4), -.32 + .26 * (k % 4), .05 - .18 * (k // 4), 6 if k > 3 else 3, .9, 0) for k in range(24)]


@d("bastones-de-genaille-lucas")
def _():
    cam(1)
    for k in range(4):
        x = -1.1 + .55 * k; rect(x, -.95, x + .45, .95, "#e8d9b0", .95, 1.5, e=7); tx(x + .225, .8, str((3, 7, 2, 8)[k]), 16, 1)
        for m in range(2, 7):
            y = .9 - .3 * m; poly([(x, y + .1), (x + .45, y + .05), (x, y - .05)], 7, .9, 0); [tx(x + .34, y + .12 - .07 * i, str(((3, 7, 2, 8)[k] * m + i) % 10), 7, 7) for i in range(3)]


# ---------------------------------------------------------------- máquinas que demuestran

@d("alphaproof")
def _():
    cam(1); ventana(-.35, 0, 1.15, .85); codigo([("theorem imo_2024_p1 :", 3), ("  ... := by", 2), ("  intro α", 2), ("  nlinarith", 2)], -1.38, .45, .22, 12); circ(1.15, -.25, .35, "#c9ccd6", 1, 3, e=7); tx(1.15, -.25, "IMO\n2024", 11, 7)


@d("rocq")
def _():
    cam(1); [seg((-1.0 + .5 * k, -.1 + .45 * (k % 2) * 0), (-.6 + .5 * k, -.1), c=2, w=2) for k in range(0)]
    for (x, y, w_), t in (((0, -.6, 1.0), "⊢ A → (B → A)"), ((0, -.05, .7), "A ⊢ B → A"), ((0, .5, .45), "A, B ⊢ A")):
        seg((x - w_, y + .2), (x + w_, y + .2), c=2, w=2.5); tx(x, y, t, 16, 2)
    tx(0, -1.0, "Qed.", 18, 4)


@d("mathlib")
def _():
    cam(1); C = (0, 1, 3, 4, 5, 2, 6); [[(rect(-1.4 + .2 * i, -.85 + .62 * j, -1.24 + .2 * i, -.35 + .62 * j - .05 * (i % 3), C[(i + j) % 7], .9, 1, e=7)) for i in range(14)] for j in range(3)]; [seg((-1.45, -.85 + .62 * j), (1.45, -.85 + .62 * j), c="#8a5a2b", w=5) for j in range(3)]


@d("alphageometry")
def _():
    cam(1); A, B, C = np.array((-1.0, -.7)), np.array((1.0, -.7)), np.array((-.2, .85)); poly([A, B, C], 3, .1, 3); M = (A + B) / 2; seg(C, M, c=2, w=2); D_ = 2 * M - C; seg(A, D_, c=1, w=3, s="--"); seg(B, D_, c=1, w=3, s="--"); dot(*D_, 1, 14); [dot(*p, 2, 12) for p in (A, B, C, M)]


@d("isabelle")
def _():
    cam(1); ventana(); tx(-.95, .1, "λ", 70, 0); codigo([("theorem sqrt2_not_rational:", 3), ('  "sqrt 2 ∉ ℚ"', 2), ("  by (auto simp: ...)", 2)], -.45, .45, .25, 12)


@d("hol-light")
def _():
    cam(1); circ(0, 0, 1.05, 3, .1, 2); circ(0, 0, .55, 0, .3, 3); tx(0, .05, "núcleo", 14, 0); tx(0, -.2, "10 reglas", 12, 2); [tx(.82 * cos(a), .82 * sin(a), t, 11, 3) for a, t in zip(lin(.3, tau + .3, 6, endpoint=False), ("Kepler", "Jordan", "π", "primos", "reales", "∑"))]


@d("logic-theorist")
def _():
    cam(1); hoja(0, 0, 1.0, .95); [(tx(-.85, .55 - .22 * k, t, 12, 7, ha="left"), tx(.8, .55 - .22 * k, "✓", 16, 4)) for k, t in enumerate(("∗2·01  (p ⊃ ∼p) ⊃ ∼p", "∗2·02  q ⊃ (p ⊃ q)", "∗2·03  …", "∗2·04  …", "∗2·05  …"))]; tx(.5, -.75, "1956", 13, 6)


@d("agda")
def _():
    cam(1); ventana(); codigo([("data Vec (A : Set) : ℕ → Set where", 3), ("  []  : Vec A zero", 2), ("  _∷_ : A → Vec A n → Vec A (suc n)", 2)], -1.25, .45, .25, 11); [ficha(-.6 + .4 * k, -.5, "a", (0, 1, 4)[k], .15, 14) for k in range(3)]


@d("mizar")
def _():
    cam(1); [rect(-1.4 + .14 * k, -.85, -1.3 + .14 * k, -.1 + .04 * (k % 5), (0, 1, 3, 4, 5)[k % 5], .9, 1, e=7) for k in range(20)]; seg((-1.45, -.87), (1.45, -.87), c="#8a5a2b", w=5); tx(0, .55, "MML", 34, 0); tx(.9, -.5, "1973", 13, 2)


@d("metamath")
def _():
    cam(1); P = {0: (0, .85), 1: (-.65, .25), 2: (.65, .25), 3: (-1.0, -.35), 4: (-.3, -.35), 5: (.3, -.35), 6: (1.0, -.35)}; [seg(P[a], P[b], c=2, w=2) for a, b in ((0, 1), (0, 2), (1, 3), (1, 4), (2, 5), (2, 6))]
    [ficha(*P[k], t, (0, 5, 5, 3, 3, 3, 3)[k], .25, 11, h=.12) for k, t in zip(P, ("⊢ 2+2=4", "ax-mp", "ax-mp", "ax-1", "ax-2", "ax-3", "df-2"))]


@d("acl2")
def _():
    cam(1); ventana(); codigo([("(defthm rev-rev", 3), ("  (implies (true-listp x)", 2), ("           (equal (rev (rev x)) x)))", 2), ("Q.E.D.", 4)], -1.25, .45, .25, 12)


@d("vampire")
def _():
    cam(1); R = RNG(4); [ficha(*R.uniform((-1.3, -.7), (1.3, .7)), t, 6, .18, 10, h=.1) for t in ("p ∨ q", "¬p", "¬q ∨ r", "¬r", "q", "r")]; circ(0, 0, .25, 1, .9, 3); tx(0, 0, "⊥", 30, 2)


@d("z3")
def _():
    cam(1); ventana(); codigo([("x, y = Ints('x y')", 2), ("s.add(x + y == 10, x > 2*y)", 2), ("s.check()", 2), ("sat", 4), ("[x = 7, y = 3]", 0)], -1.25, .5, .22, 13)


@d("eqp")
def _():
    cam(1); tx(0, .45, "¬(¬(x ∨ y) ∨ ¬(x ∨ ¬y)) = x", 17, 0); tx(0, -.1, "¿toda álgebra de Robbins es booleana?", 13, 2); tx(0, -.6, "sí: EQP, 1996", 20, 4)


@d("automath")
def _():
    cam(1); tx(0, .5, "λ λ (1 0)", 34, 0); tx(0, -.1, "índices de De Bruijn", 15, 2); tx(0, -.6, "Grundlagen der Analysis, 1977", 12, 3)


# ---------------------------------------------------------------- divulgación

@d("topos-atipicos")
def _():
    cam(1); video(1); from matplotlib.patches import Ellipse; L.ax.add_patch(Ellipse((0, -.05), 1.9, .95, fc=col(4), ec=col(2), alpha=.35, lw=2.5, zorder=3)); L.ax.add_patch(Ellipse((0, .02), .7, .22, fc=mix(7, 6, .25), ec=col(2), lw=2, zorder=4))
    circ(.55, .35, .3, "#6b4a35", 1, 2, e=7, z=6); circ(.55, .25, .09, "#f2a7b0", 1, 0, z=7); dot(.45, .42, 7, 7, z=8); dot(.65, .42, 7, 7, z=8); [seg((.55 + .12 * s, .24), (.55 + .3 * s, .2 + .04 * k), c=2, w=1, z=8) for s in (-1, 1) for k in range(2)]


@d("mates-mike")
def _():
    cam(1); video(3); circ(-.75, .05, .4, 3, .15, 3); a = 1.0; p = (-.75 + .4 * cos(a), .05 + .4 * sin(a)); seg((-.75, .05), p, c=0, w=3); dot(*p, 1, 12); x = lin(-.2, 1.25, 200); ln(x, .05 + .4 * sin(a - (x + .2) * 4), 1, 3.5); seg(p, (-.2, p[1]), c=2, w=1.5, s="--")


@d("numberphile")
def _():
    cam(1); video(1); rect(-1.2, -.6, 1.2, .7, "#c49a6c", 1, 0, z=2); tx(-.5, .25, "1729", 30, 7, rot=-4); tx(.5, -.1, "e^π ≈ 23,14", 16, 1, rot=3); seg((-.9, -.4), (.0, -.35), c=7, w=2); play(.95, .45, .12)


@d("khan-academy")
def _():
    cam(1); video(4); rect(-1.3, -.65, 1.3, .75, 7, 1, 0, z=2); tx(-.6, .35, "y = mx + b", 18, 4); x = lin(-.2, 1.1, 50); ln(x, -.5 + .6 * (x + .2), 0, 3); tx(-.6, -.2, "m = Δy/Δx", 14, 3)


@d("mathologer")
def _():
    cam(1); video(0); s = .14
    for k in range(5):
        c = (0, 1, 3, 4, 5)[k]; [rect(-.4 + s * i, -.55 + s * k, -.4 + s * (i + 1), -.55 + s * (k + 1), c, .9, 1, e=7) for i in range(k + 1)]; [rect(-.4 + s * k, -.55 + s * j, -.4 + s * (k + 1), -.55 + s * (j + 1), c, .9, 1, e=7) for j in range(k)]
    tx(.85, .1, "1+3+5+7+9\n= 5²", 14, 2)


@d("stand-up-maths")
def _():
    cam(1); video(1); M = [[29, 1, 47], [41, 37, 1], [23, 41, 29]]; mat(M, lambda i, j, v: f"{v}²", .3, -.3, .05, cs=lambda i, j, v: 1 if v in (1, 29, 41) and (i, j) in ((0, 1), (1, 2), (0, 0), (2, 2), (1, 0), (2, 1)) else 6, ts=13); tx(.85, .05, "casi\nmágico", 14, 0)


@d("vi-hart")
def _():
    cam(1); poly([(-1.35, -.85), (1.35, -.85), (1.35, .85), (-1.35, .85)], 2, .95, 2, 6); [seg((-1.35, .7 - .18 * k), (1.35, .7 - .18 * k), c=3, w=1, a=.4) for k in range(9)]; seg((-1.05, -.85), (-1.05, .85), c=1, w=1.5, a=.6)
    t = lin(0, 6 * pi, 300); ln(-.4 + .03 * t * cos(t), .1 + .03 * t * sin(t), 5, 2.5); x = lin(.2, 1.2, 100); ln(x, -.3 + .15 * sin(8 * x), 4, 5); dot(1.2, -.3 + .15 * sin(9.6), 4, 10); poly(aro(6, .25, 0, .7, .45), 0, .5, 2)


@d("clara-grima")
def _():
    cam(1); Q = [(-1.2, -.7), (-.3, -.7), (-.3, -.1), (.4, -.1), (.4, -.8), (1.2, -.8), (1.2, .8), (.2, .8), (.2, .35), (-.6, .35), (-.6, .8), (-1.2, .8)]; poly(Q, 3, .2, 3); [(dot(*p, 0, 16, e=7)) for p in ((-.6, -.1), (.8, .2))]
    [poly([(-.6, -.1), Q[i], Q[i + 1]], 0, .12, 0) for i in (0, 1, 8, 9, 10)]; [poly([(.8, .2), Q[i], Q[i + 1]], 1, .12, 0) for i in (3, 4, 5, 6, 7)]


@d("adrian-paenza")
def _():
    cam(1); tx(0, .45, "¿estás ahí?", 26, 0); [tx(-1.0 + .5 * k, -.35, s, 30, (3, 1, 4, 5, 2)[k]) for k, s in enumerate(("π", "∞", "?", "√2", "e"))]


@d("ian-stewart")
def _():
    t = lin(0, 40, 6000); X = sol(lambda t, p: (10 * (p[1] - p[0]), p[0] * (28 - p[2]) - p[1], p[0] * p[1] - 8 / 3 * p[2]), (1, 1, 1), t); cam(1); degr(X[0] / 22 + .3, X[2] / 26 - .9, (3, 5, 1, 0), 1.2, 500); dado(-.9, .7, 5, .2, 2); dado(-.4, .85, 3, .17, 2)


@d("marcus-du-sautoy")
def _():
    cam(1); [(poly([(0, 0), (.95 * cos(a), .95 * sin(a)), (.5 * cos(a + pi / 6), .5 * sin(a + pi / 6))], (3, 5)[k % 2], .7, 2, 7), poly([(0, 0), (.95 * cos(a), .95 * sin(a)), (.5 * cos(a - pi / 6), .5 * sin(a - pi / 6))], (0, 1)[k % 2], .7, 2, 7)) for k, a in enumerate(lin(0, tau, 6, endpoint=False))]


@d("hannah-fry")
def _():
    cam(1); R = RNG(8); P = R.normal(0, .5, (40, 2)) * (1.3, .8); [seg(P[i], P[j], c=3, w=1, a=.5) for i in range(40) for j in range(i + 1, 40) if np.hypot(*(P[i] - P[j])) < .45]; [dot(*p, (0, 1, 4)[k % 3], 10) for k, p in enumerate(P)]


@d("steven-strogatz")
def _():
    cam(1); R = RNG(3)
    for k in range(4):
        y = .75 - .5 * k; ph = R.uniform(0, tau, 12) * (1 - k / 3.2); [dot(-1.2 + .22 * i, y, 0, 6 + 14 * max(0, cos(p)) ** 4, a=.3 + .7 * max(0, cos(p))) for i, p in enumerate(ph)]


@d("unicoos")
def _():
    cam(1); rect(-1.35, -.8, 1.35, .8, "#1f3b2a", 1, 3, e="#8a5a2b"); [tx(-1.2, .5 - .3 * k, s, 15, 2, ha="left") for k, s in enumerate(("2x + 3 = 11", "2x = 8", "x = 4"))]; tx(.9, -.3, "✓", 40, 4)


@d("quanta-magazine")
def _():
    cam(1); hoja(0, 0, 1.0, .95); rect(-.85, .55, .85, .75, 7, 1, 0); renglones(-.85, .85, .35, 3, .12, 7, .8); t = lin(0, tau, 300); [circ(.0, -.4, .1 + .08 * k, (3, 5, 1, 0)[k % 4], 0, 2) for k in range(5)]


@d("eugenia-cheng")
def _():
    cam(1); poly([(-.9, -.6), (.9, -.6), (.75, -.1), (-.75, -.1)], "#d9a85a", 1, 2, 7); poly([(-.75, -.1), (.75, -.1), (.65, .05), (-.65, .05)], 2, 1, 2, 7); [dot(-.5 + .25 * k, .12, 1, 12) for k in range(5)]; arr((-1.2, .6), (-.2, .6), 3, 3); arr((.2, .6), (1.2, .6), 3, 3); tx(-.7, .75, "F", 16, 3); tx(.7, .75, "G", 16, 3)


@d("simon-singh")
def _():
    cam(1); tx(0, .55, "xⁿ + yⁿ ≠ zⁿ", 22, 0); [circ(0, -.35, r, c, 0, 3) for r, c in ((.5, 3), (.33, 1))]; [tx(.42 * cos(a), -.35 + .42 * sin(a), ch, 11, 3) for a, ch in zip(lin(pi / 2, pi / 2 - tau, 10, endpoint=False), "ABCDEFGHIJ")]


@d("julioprofe")
def _():
    cam(1); rect(-1.35, -.8, 1.35, .8, 2, 1, 3, e=6); [tx(-1.2, .5 - .27 * k, s, 14, (3, 1, 3, 4)[k], ha="left") for k, s in enumerate(("x² − 5x + 6 = 0", "(x − 2)(x − 3) = 0", "x = 2", "x = 3"))]


@d("gaussianos")
def _():
    cam(1); ventana(c=2); x = lin(-1.2, 1.2, 300); ln(x, -.65 + .9 * exp(-x * x * 3), 3, 4); area(lambda x: -.65 + .9 * exp(-x * x * 3), -.4, .4, 3, .3); tx(-1.2, .5, "Gaussianos", 15, 7, ha="left")


@d("divulgamat")
def _():
    cam(1); rect(-1.45, -.45, 1.45, .45, 7, 1, 0); [(rect(-1.4 + .2 * k, .32, -1.3 + .2 * k, .4, 2, 1, 0), rect(-1.4 + .2 * k, -.4, -1.3 + .2 * k, -.32, 2, 1, 0)) for k in range(15)]
    [(rect(-1.25 + .85 * k, -.25, -.55 + .85 * k, .25, 6, .5, 1, e=2), tx(-.9 + .85 * k, 0, s, 22, (0, 3, 1)[k])) for k, s in enumerate(("π", "♪", "∞"))]


@d("michael-penn")
def _():
    cam(1); rect(-1.35, -.8, 1.35, .8, "#2a2f2a", 1, 3, e="#8a5a2b"); [tx(-1.2, .5 - .3 * k, s, 15, 2, ha="left") for k, s in enumerate(("Halla todos los n con", "n² + 1 | 2ⁿ + 1 …", "Y es un buen sitio para parar."))]


@d("tadashi-tokieda")
def _():
    cam(1); moneda(-.7, .2, .35, ""); ver(25, 20, .38, .65, .1); sur(lambda u, v: ((1 - v) * cos(u) * .8, (1 - v) * sin(u) * .8, v * 1.3 - .6), (0, tau), (0, 1), 1, malla=(12, 4)); cam(1)


@d("marta-macho-stadler")
def _():
    ver(30, 35, .65); sur(lambda u, v: ((1 + v / 2 * cos(u / 2)) * cos(u), (1 + v / 2 * cos(u / 2)) * sin(u), v / 2 * sin(u / 2)), (0, tau), (-.6, .6), 5, malla=(20, 4))


@d("pbs-infinite-series")
def _():
    cam(1); video(3); t = lin(0, tau, 400); ln(.8 * cos(t) / (1 + sin(t) ** 2), .8 * cos(t) * sin(t) / (1 + sin(t) ** 2) + .1, 0, 6); tx(0, -.5, "∑ 1/2ⁿ = 1", 16, 2)


@d("blackpenredpen")
def _():
    cam(1); rect(-1.35, -.8, 1.35, .8, 2, 1, 3, e=6); tx(-.35, .1, "∫", 60, 7); tx(.3, .1, "x eˣ dx", 22, 7); tx(.2, -.5, "= (x − 1)eˣ + C", 18, 1)


@d("jordan-ellenberg")
def _():
    cam(1); poly([(-1.3, .05), (-.2, .2), (.25, 1.0), (.5, 1.0), (.3, .2), (1.1, .2), (1.3, .45), (1.4, .45), (1.35, 0), (1.4, -.45), (1.3, -.45), (1.1, -.2), (.3, -.2), (.5, -1.0), (.25, -1.0), (-.2, -.2), (-1.3, -.05)], 6, .9, 2, 2)
    R = RNG(5); [dot(x, y, 1, 7) for x, y in R.uniform((-1.1, -.15), (1.2, .15), (14, 2))]; [dot(x, y, 1, 7) for x, y in R.uniform((.1, .3), (.4, .9), (6, 2))]


@d("keith-devlin")
def _():
    cam(1); rect(-.25, -.2, .25, .7, 6, 1, 2.5, e=2); [seg((-.2, .6 - .1 * k), (.2, .6 - .1 * k), c=2, w=1) for k in range(8)]; seg((0, -.2), (0, -.7), c=6, w=6); seg((-.35, -.75), (.35, -.75), c=6, w=6); [arc(0, .25, .5 + .25 * k, -.6, .6, 3, 2.5) for k in range(3)]; [arc(0, .25, .5 + .25 * k, pi - .6, pi + .6, 3, 2.5) for k in range(3)]


@d("alex-bellos")
def _():
    cam(1); M = [[5, 3, 0, 0], [6, 0, 0, 1], [0, 9, 8, 0], [0, 0, 0, 7]]; mat(M, lambda i, j, v: str(v) if v else "", .38, -.55, 0, cs=lambda i, j, v: 3 if v else 6, ts=18); tx(.85, .3, "?", 50, 0); tx(.85, -.45, "acertijo\nde los lunes", 12, 2)
