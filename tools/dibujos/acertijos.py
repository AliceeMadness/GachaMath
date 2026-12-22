"""Paradojas, problemas y acertijos.

Las cartas sin fórmula son altas (cam(1): x en [-1,3, 1,3], y en [-1,24, 1,24]); las demás,
apaisadas (x en [-1,6, 1,6], y en [-1, 1])."""
from escenas import *
from azar import RNG, dado, carta, moneda
from discreta import completo, dirig, nodo, tablero
from geometria2 import bola, cur
from numeros import ficha

T = lin(0, tau, 500)


def caja(x, y, w, h, c=6, f=.5, t=None, ts=22, tc=2, e=2):
    rect(x - w, y - h, x + w, y + h, c, f, 2.5, e=e, z=3)
    if t is not None:
        tx(x, y, t, ts, tc, z=9)


def persona(x, y, s=.12, c=3, e=2):
    circ(x, y + s * 1.25, s * .55, c, 1, 0, z=5)
    poly([(x - s * .9, y - s), (x + s * .9, y - s), (x + s * .6, y + s * .55), (x - s * .6, y + s * .55)], c, 1, 0, z=5)


def rio(y0=-.25, y1=.25):
    rect(-1.6, y0, 1.6, y1, 3, .45, 0, z=1)
    [ln(lin(-1.5, 1.5, 200), y0 + (y1 - y0) * k / 4 + .02 * sin(lin(0, 30, 200) + k), 2, 1.2, .35) for k in (1, 2, 3)]


def barca(x, y, s=.32, c=0):
    poly([(x - s, y), (x + s, y), (x + s * .7, y - s * .35), (x - s * .7, y - s * .35)], c, .9, 2.5, 2, z=6)


def balanza(x=0, y=0, t=.12, s=.9, c=2):
    seg((x, y - .75), (x, y + .3), c=c, w=5); poly([(x - .25, y - .75), (x + .25, y - .75), (x, y - .6)], c, 1, 0)
    a, b = (x - s * cos(t), y + .3 + s * sin(t)), (x + s * cos(t), y + .3 - s * sin(t)); seg(a, b, c=c, w=5); dot(x, y + .3, 0, 14)
    for p in (a, b):
        seg(p, (p[0] - .25, p[1] - .35), c=c, w=1.8); seg(p, (p[0] + .25, p[1] - .35), c=c, w=1.8); arc(p[0], p[1] - .35, .25, pi, tau, c, 4, .4)
    return a, b


# ---------------------------------------------------------------- paradojas

@d("paradoja-de-berry")
def _():
    cam(1); [ficha(-1.05 + .3 * (k % 8), .8 - .36 * (k // 8), str(k + 1), 3 if k < 13 else 6, .13, 17) for k in range(16)]
    tx(0, -.3, "el menor número que no se\npuede describir con menos\nde quince palabras", 15, 2); circ(0, -.95, .2, 1, .3, 4); tx(0, -.95, "?", 30, 1, b=True)


@d("paradoja-de-curry")
def _():
    cam(1); P = aro(3, .72, pi / 2, 0, -.05); L_ = ["C", "C → P", "P"]; [arr(P[i], P[(i + 1) % 3], (0, 4, 1)[i], 4, cv=-.3) for i in range(3)]
    [caja(*P[i], .3 if i == 1 else .17, .15, (5, 6, 1)[i], .8, L_[i], 21) for i in range(3)]


@d("paradoja-de-burali-forti")
def _():
    cam(1); xs = -1.45 + 2.6 * (1 - .82 ** np.arange(26)); [seg((x, -.15), (x, .15 + .25 * (k % 5 == 0)), c=3 if k < 25 else 0, w=3) for k, x in enumerate(xs)]; seg((-1.5, 0), (1.25, 0), c=2, w=2)
    [tx(xs[k], -.38, t, 18) for k, t in ((0, "0"), (1, "1"), (2, "2"), (12, "ω"), (25, "ω·2"))]; tx(1.42, 0, "Ω?", 28, 1, b=True)


@d("paradoja-de-skolem")
def _():
    cam(1); circ(0, 0, .9, 3, .15, 4); R = RNG(3); P = R.normal(0, .35, (60, 2)); [dot(*p, 0, 6) for p in P if np.hypot(*p) < .8]; conj(.2, -.1, .35, .25, 1, .35); tx(.2, -.1, "no\nnumerable", 13, 2); tx(-1.25, .8, "ℵ₀", 32, 0)


@d("paradoja-de-braess")
def _():
    cam(1); P = [(-1.3, 0), (0, .7), (0, -.7), (1.3, 0)]; grafo(P, [(0, 1, 3), (1, 3, 3), (0, 2, 3), (2, 3, 3)], s=24, w=6); seg(P[1], P[2], c=1, w=7); tx(.2, 0, "atajo", 16, 1, ha="left")
    [tx(*q, t, 16) for q, t in (((-.75, .52), "T/100"), ((.75, .52), "45"), ((-.75, -.52), "45"), ((.75, -.52), "T/100"))]


@d("paradoja-de-newcomb")
def _():
    cam(1); caja(-.6, -.2, .45, .45, 3, .25); [moneda(-.6 + .22 * (k % 3) - .22, -.4 + .2 * (k // 3), .1, "", 0) for k in range(6)]; caja(.6, -.2, .45, .45, 7, .95, "?", 50, 0); tx(-.6, .5, "1 000 €", 16); tx(.6, .5, "0 o 1 000 000 €", 14)
    circ(0, .95, .17, 5, .9, 0); dot(-.06, .98, 2, 5); dot(.06, .98, 2, 5)


@d("trompeta-de-gabriel")
def _():
    ver(-62, 18, .48, -.15, 0); sur(lambda u, v: ((v - 3.6) * .62, cos(u) / v, sin(u) / v), (0, tau), (1, 8), 0, malla=(18, 14), cm=2, a=.95); cur(np.c_[np.full(200, (1 - 3.6) * .62), cos(T[::2][:200]) * 1.01, sin(T[::2][:200]) * 1.01], .02, 1)


@d("paradoja-de-la-linea-de-costa")
def _():
    cam(1); R = RNG(7); P = np.array([[-1.5, -.1], [1.5, .1]])
    for k in range(9):
        Q = [P[0]]
        for a, b in zip(P[:-1], P[1:]):
            m = (a + b) / 2 + R.normal(0, .7 * .62 ** k) * np.array([-(b - a)[1], (b - a)[0]]); Q += [m, b]
        P = np.array(Q)
    ln(*P.T, 2, 2.5); poly(np.r_[P, [(1.6, -1), (-1.6, -1)]], 4, .25, 0); [ln(*P[::s].T, c, 3.5, .9) for s, c in ((128, 1), (32, 0), (8, 3))]


@d("problema-de-la-bella-durmiente")
def _():
    cam(1); moneda(0, .45, .32, "€"); caja(-.55, -.45, .4, .32, 3, .3); caja(.55, -.45, .4, .32, 5, .3); tx(-.55, -.3, "cara", 15); tx(.55, -.3, "cruz", 15); tx(-.55, -.55, "L", 24, 0); tx(.55, -.55, "L  M", 24, 0); tx(1.1, .7, "z z", 22, 2, rot=20)


@d("paradoja-de-olbers")
def _():
    cam(1); R = RNG(5)
    for k, r in enumerate((.25, .5, .75, 1.0, 1.25)):
        circ(0, 0, r, 2, 0, 1, .2); n = int(60 * r * r); a = R.uniform(0, tau, n); rr = r - R.uniform(0, .25, n); [dot(x, y, (0, 2, 3)[i % 3], 3 + 4 / (1 + r), a=.9) for i, (x, y) in enumerate(zip(rr * cos(a), rr * sin(a)))]
    dot(0, 0, 4, 12)


@d("paradoja-de-richard")
def _():
    cam(1); D_ = "31415926271828181414142136160339"; s = .26; mat([[int(D_[(i * 5 + j) % 32]) for j in range(6)] for i in range(6)], lambda i, j, v: str(v), s, cs=lambda i, j, v: 1 if i == j else 6, ts=17)
    tx(0, -1.0, "cambia la diagonal", 15, 1)


@d("paradoja-de-grelling-nelson")
def _():
    cam(1); tx(-.6, .6, "corto", 22, 4); tx(.45, .55, "l a r g o", 30, 3); tx(0, -.15, "heterológico", 30, 0, b=True); tx(0, -.7, "¿es heterológico?", 18, 1)


@d("paradoja-del-examen-sorpresa")
def _():
    cam(1); D_ = "LMXJV"; [caja(-1.0 + .5 * k, .2, .2, .25, 6, .6, D_[k], 26) for k in range(5)]
    [(seg((-1.0 + .5 * k - .16, -.05 + .45 - .0), (-1.0 + .5 * k + .16, .45), c=1, w=5)) for k in range(4, -1, -1)]; [arr((-1.0 + .5 * k, -.35), (-1.0 + .5 * (k - 1), -.35), 1, 3, cv=.5) for k in range(4, 0, -1)]; tx(0, -.85, "¡examen el miércoles!", 17, 0)


@d("paradoja-del-barbero")
def _():
    cam(1); P = aro(7, .85, pi / 2, 0, -.1); [persona(*p, .1, 3) for p in P]; persona(0, -.15, .16, 0)
    [arr((0, -.1), (p[0] * .78, p[1] * .8 - .05 * 0), 2, 2, hs=10) for p in P]; arc(0, .25, .2, -.3, pi + .3, 1, 4); tx(0, .62, "?", 36, 1, b=True)


@d("paradoja-de-galileo")
def _():
    cam(1); [(nodo(-1.3 + .52 * k, .5, str(k + 1), 3, 36, 18), nodo(-1.3 + .52 * k, -.5, str((k + 1) ** 2), 1, 40, 16), seg((-1.3 + .52 * k, .38), (-1.3 + .52 * k, -.38), c=2, w=2.5)) for k in range(6)]; tx(1.55, 0, "…", 30)


@d("paradoja-de-condorcet")
def _():
    cam(1); P = aro(3, .68, pi / 2, 0, -.05); [arr(P[i], P[(i + 1) % 3], c, 5, cv=.25) for i, c in zip(range(3), (0, 3, 1))]; [nodo(*P[i], "ABC"[i], (0, 3, 1)[i], 60, 26) for i in range(3)]


def tarta(x, y, r, ps, cs):
    a = pi / 2
    for p, c in zip(ps, cs):
        t = lin(a, a - tau * p, 60); poly(np.r_[[(x, y)], np.c_[x + r * cos(t), y + r * sin(t)]], c, .9, 2, 7); a -= tau * p


@d("paradoja-de-allais")
def _():
    cam(1); tarta(-.75, .4, .4, [1], [0]); tarta(.75, .4, .4, [.1, .89, .01], [1, 0, 6]); tarta(-.75, -.55, .35, [.11, .89], [0, 6]); tarta(.75, -.55, .35, [.1, .9], [1, 6]); tx(0, .4, "A  o  B", 15); tx(0, -.55, "C  o  D", 15)


@d("paradoja-de-ellsberg")
def _():
    cam(1)
    for x, q in ((-.65, 0), (.65, 1)):
        poly([(x - .45, .6), (x + .45, .6), (x + .38, -.75), (x - .38, -.75)], 2, .12, 3)
        [dot(x - .28 + .19 * (k % 4), -.55 + .2 * (k // 4), (1 if k % 2 else 7) if not q else 6, 20, e=2) for k in range(24)]
    tx(.65, -.1, "?", 60, 0, b=True); tx(-.65, .8, "50 / 50", 17); tx(.65, .8, "¿?", 17)


@d("paradoja-sorites")
def _():
    cam(1); R = RNG(4); n = 700; x = R.normal(0, .45, n); y = -.9 + R.uniform(0, 1, n) * (.85 - np.abs(x) * .9).clip(0); [dot(a, b, 0, 3.5, a=.9) for a, b in zip(x, y)]; dot(0, .7, 1, 8); arr((0, .62), (0, .12), 1, 2.5); tx(.9, .65, "+1", 22, 1)


@d("paradoja-del-cuervo")
def _():
    cam(1); poly([(-1.05, .05), (-.75, .25), (-.55, .55), (-.3, .45), (-.15, .25), (.15, .15), (-.15, -.05), (-.4, -.25), (-.8, -.3)], 7, 1, 2.5, 6); poly([(-.55, .55), (-.4, .62), (-.25, .52)], 6, 1, 0); dot(-.42, .48, 2, 5)
    circ(.75, -.05, .3, 4, .9, 0); seg((.75, .25), (.8, .45), c=0, w=3); tx(.75, -.55, "¿confirma?", 16)


@d("paradoja-de-yablo")
def _():
    cam(1); xs = -1.35 + .38 * np.arange(8); [caja(x, -.3, .14, .15, 6, .7, f"S{k + 1}", 13) for k, x in enumerate(xs)]
    for k in range(4):
        [arr((xs[k], -.13), (xs[j], -.13), (0, 1, 3, 4)[k], 1.6, cv=-.5, hs=8, a=.8) for j in range(k + 1, 8)]
    tx(1.55, -.3, "…", 26)


@d("paradoja-de-ross-littlewood")
def _():
    cam(1); poly([(-.55, .4), (.55, .4), (.45, -.8), (-.45, -.8)], 2, .12, 3); [nodo(-.33 + .22 * (k % 4), -.62 + .2 * (k // 4), str(k + 2), 3, 22, 9) for k in range(12)]
    arr((-1.3, .9), (-.4, .5), 4, 4); tx(-1.1, .55, "+10", 20, 4); arr((.3, .45), (1.2, .85), 1, 4); nodo(1.32, .9, "1", 1, 28, 12)


@d("lampara-de-thomson")
def _():
    cam(1); circ(0, .5, .32, 0, .9, 3); rect(-.13, .1, .13, .22, 6, 1, 0); xs = 1 - .5 ** np.arange(12); [rect(-1.4 + 2.8 * xs[k], -.6, -1.4 + 2.8 * xs[k + 1], -.4, 0 if k % 2 == 0 else 7, 1, 1.2, e=2) for k in range(11)]
    tx(-.7, -.75, "1/2", 14); tx(.0, -.75, "1/4", 13); tx(.35, -.75, "1/8", 12); tx(1.4, -.25, "?", 26, 1)


@d("paradoja-de-los-dos-sobres")
def _():
    cam(1)
    for x, t, c in ((-.7, "x", 3), (.7, "2x", 0)):
        poly([(x - .55, -.35), (x + .55, -.35), (x + .55, .35), (x - .55, .35)], c, .3, 3); seg((x - .55, .35), (x, -.05), (x + .55, .35), c=c, w=3); tx(x, -.15, t, 32, 2)


@d("paradoja-de-parrondo")
def _():
    cam(1); x = lin(-1.5, 1.5, 9); ln(x, .5 - .25 * (x + 1.5), 1, 4); ln(x, .3 - .2 * (x + 1.5), 3, 4)
    t = lin(-1.5, 1.5, 600); ln(t, -.7 + .35 * (t + 1.5) + .12 * ((t * 6) % 1), 4, 4.5); tx(1.15, .75, "A", 22, 1); tx(1.15, -.75, "B", 22, 3); tx(1.4, .45, "AABB…", 15, 4)


@d("paradoja-de-fermi")
def _():
    cam(1); R = RNG(2); n = 2400; a = R.uniform(0, 4 * pi, n); rr = .07 + a / (4 * pi) * 1.05 + R.normal(0, .06, n); b = a + (R.integers(0, 2, n)) * pi; [dot(x, y, (2, 3, 5)[i % 3], 2.4, a=.8) for i, (x, y) in enumerate(zip(rr * cos(b + rr * 2), rr * sin(b + rr * 2) * .7))]
    tx(0, -1.05, "¿dónde está todo el mundo?", 15, 0)


@d("paradoja-de-d-alembert")
def _():
    cam(1); X, Y = np.meshgrid(lin(-1.6, 1.6, 400), lin(-1, 1, 260)); R2 = X ** 2 + Y ** 2; Z = Y * (1 - .2 / np.maximum(R2, .2)); L.ax.contour(X, Y, np.where(R2 > .2, Z, np.nan), levels=lin(-.95, .95, 15), colors=PAL[3], linewidths=2.2, zorder=3); circ(0, 0, sqrt(.2), 0, .9, 3)


@d("paradoja-de-stein")
def _():
    cam(1); R = RNG(8); P = R.normal(0, .55, (14, 2)); dot(0, 0, 0, 16, e=2); [(dot(*p, 3, 10), arr(p, p * .7, 1, 2, hs=8)) for p in P if np.hypot(*p) < 1.4]


@d("paradoja-de-borel-kolmogorov")
def _():
    cam(1); ver(20, 22, .85); esf(1, 3, malla=(18, 10)); t = lin(0, tau, 300); cur(np.c_[cos(t), sin(t), 0 * t] * 1.01, .03, 0); cur(np.c_[cos(t), 0 * t, sin(t)] * 1.01, .03, 1)


@d("dados-no-transitivos")
def _():
    cam(1); P = [(-.75, .45), (.75, .45), (.75, -.5), (-.75, -.5)]; [arr(P[i], P[(i + 1) % 4], 2, 3.5) for i in range(4)]; [dado(*p, n, .2, c) for p, n, c in zip(P, (4, 3, 2, 5), (0, 1, 3, 4))]


@d("juego-de-penney")
def _():
    cam(1); [moneda(-1.0 + .42 * k, .45, .17, t, 0 if t == "C" else 6) for k, t in enumerate("CCX")]; [moneda(.15 + .42 * k, -.4, .17, t, 0 if t == "C" else 6) for k, t in enumerate("XCC")]; tx(1.25, .45, "1", 26, 1); tx(1.45, -.4, "3", 26, 4)


@d("paradoja-de-alabama")
def _():
    cam(1); v = [(4, 4), (4, 4), (2, 1)]; [(rect(-1.1 + .8 * i, -.8, -.8 + .8 * i, -.8 + .3 * a, 3, .8, 1.5, e=2), rect(-.75 + .8 * i, -.8, -.45 + .8 * i, -.8 + .3 * b, 0 if b >= a else 1, .8, 1.5, e=2)) for i, (a, b) in enumerate(v)]
    tx(-.6, .7, "299 → 300 escaños", 17); tx(1.1, -.35, "−1", 24, 1)


@d("rueda-de-aristoteles")
def _():
    cam(1); [(circ(x, .2, .55, 3, .15, 3), circ(x, .2, .28, 0, .2, 3), dot(x, .2, 2, 8)) for x in (-.85, .85)]; seg((-1.5, -.35), (1.5, -.35), c=3, w=3); seg((-1.5, -.08), (1.5, -.08), c=0, w=3, s="--"); arr((-.85, -.6), (.85, -.6), 2, 3); tx(0, -.78, "2πR", 16)


@d("paradoja-del-nino-o-la-nina")
def _():
    cam(1); [(caja(-.45 + .9 * (k % 2), .35 - .75 * (k // 2), .38, .3, 6 if k else 7, .5), tx(-.45 + .9 * (k % 2), .35 - .75 * (k // 2), t, 28, 3 if "N" == t[0] and t != "AA" else 1)) for k, t in enumerate(("AA", "NA", "AN", "NN"))]; seg((-.83, .65), (-.07, .05), c=1, w=4)


@d("falacia-del-jugador")
def _():
    cam(1); n = 18; [poly([(0, 0), (cos(a) * .95, sin(a) * .95), (cos(a + tau / n) * .95, sin(a + tau / n) * .95)], 1 if k % 2 else 7, 1, 1, 0) for k, a in enumerate(lin(0, tau, n, endpoint=False))]; circ(0, 0, .95, 0, 0, 4); circ(0, 0, .3, 4, 1, 0); dot(.6, .5, 2, 10)


@d("paradoja-de-la-amistad")
def _():
    cam(1); P = [(0, 0)] + aro(10, .85) + [(1.3, .9), (-1.3, -.9)]; E = [(0, k, 3) for k in range(1, 11)] + [(1, 11, 3), (6, 12, 3)]; grafo(P, E, s=16, w=2.5); dot(0, 0, 1, 34, e=2)


@d("paradoja-de-lindley")
def _():
    win(-3, 3, -.15, 1.1); x = lin(-3, 3, 400); F(lambda x: exp(-x * x / 2 / .09) * .9, -3, 3, 1, 4); F(lambda x: .16 + 0 * x, -3, 3, 3, 4); seg((.35, 0), (.35, 1), c=0, w=3, s="--"); seg((-3, 0), (3, 0), c=2, w=2)


@d("paradoja-del-cocodrilo")
def _():
    cam(1); z = lin(-1.1, .9, 14); poly([(-1.2, .05), (.9, .15), (1.1, .4), (.5, .55), (-1.2, .35)], 4, .9, 2.5, 7); poly([(-1.2, -.05), (.9, -.15), (1.1, -.4), (-1.2, -.3)], 4, .9, 2.5, 7)
    ln(z, .05 + .08 * (np.arange(14) % 2) + .005 * z, 2, 2); ln(z, -.05 - .08 * (np.arange(14) % 2), 2, 2); dot(.3, .45, 0, 10, e=7); tx(0, -.8, "¿qué voy a hacer?", 17)


@d("paradoja-del-abogado")
def _():
    cam(1); a, b = balanza(0, .05, .0); tx(a[0], a[1] - .2, "paga", 15, 0); tx(b[0], b[1] - .2, "no paga", 15, 1)


@d("paradoja-del-prefacio")
def _():
    cam(1); poly([(-1.2, -.8), (0, -.65), (0, .9), (-1.2, .75)], 2, .9, 2, 6); poly([(1.2, -.8), (0, -.65), (0, .9), (1.2, .75)], 2, .9, 2, 6)
    [(seg((-1.05, .5 - .2 * k), (-.35, .55 - .2 * k), c=6, w=2), tx(-.2, .53 - .2 * k, "✓", 14, 4)) for k in range(6)]; tx(.6, .45, "Prólogo", 15, 7); tx(.6, -.05, "hay\nerrores", 15, 1)


@d("paradoja-de-la-loteria")
def _():
    cam(1); [(caja(-1.15 + .46 * (k % 6), .5 - .5 * (k // 6), .19, .17, 0, .9, None), tx(-1.15 + .46 * (k % 6), .5 - .5 * (k // 6), "✗" if k != 9 else "?", 20, 1 if k != 9 else 7)) for k in range(18)]


@d("fenomeno-de-will-rogers")
def _():
    cam(1); A = [-1.15, -1.0, -.85, -.7, -.45]; B = [.1, .35, .5, .7, .9, 1.1]; [dot(x, .4, 3, 16) for x in A]; [dot(x, -.4, 1, 16) for x in B]; dot(-.5, .4, 0, 20, e=2); arr((-.5, .3), (-.15, -.32), 0, 3)
    for xs, y, c in ((A, .4, 3), (B, -.4, 1)):
        m = np.mean(xs); seg((m, y - .2), (m, y + .2), c=c, w=4); arr((m, y + .25), (m + .2, y + .25), c, 2.5, hs=9)


@d("paradoja-de-la-inspeccion")
def _():
    cam(1); xs = np.cumsum([0, .15, .1, .9, .2, .12, .7, .15, .25]) - 1.5; seg((-1.55, 0), (1.55, 0), c=2, w=3); [rect(x - .05, -.1, x + .05, .1, 0, 1, 0) for x in xs]; dot(-.75, .25, 1, 14); arr((-.75, .18), (-.75, .04), 1, 2); rect(xs[2], -.3, xs[3], -.22, 1, .6, 0)


@d("paradoja-de-hausdorff")
def _():
    cam(1); ver(25, 22, .88); sur(lambda u, v: (cos(u) * sin(v), sin(u) * sin(v), cos(v)), (0, tau), (0, pi), 0, n=900, m=500);
    for k, c in ((0, 1), (1, 3)):
        sur(lambda u, v: (cos(u) * sin(v) * 1.004, sin(u) * sin(v) * 1.004, cos(v) * 1.004), (tau * k / 3 + .02, tau * (k + 1) / 3 - .02), (.02, pi - .02), c, n=400, m=400)


@d("paradoja-de-pasadena")
def _():
    win(0, 30, -1.3, 1.3); n = np.arange(1, 31); s = np.cumsum((-1.0) ** (n - 1) * 2 / n); s = s - s.mean(); ln(n, s * 1.6, 0, 3.5); [dot(a, b * 1.6, 1, 7) for a, b in zip(n, s)]; seg((0, 0), (30, 0), c=2, w=1.5, a=.5)


@d("tarea-de-seleccion-de-wason")
def _():
    cam(1); [carta(-1.05 + .7 * k, 0, t, 7 if k % 2 else 1, .32) for k, t in enumerate("EK47")]


@d("caja-de-bertrand")
def _():
    cam(1)
    for k, cs in enumerate(((0, 0), (6, 6), (0, 6))):
        x = -1.0 + 1.0 * k; caja(x, 0, .35, .45, 7, .6); [circ(x, .2 - .4 * j, .14, c, 1, 2, e=2, z=5) for j, c in enumerate(cs)]


@d("paradoja-de-la-tarjeta-de-jourdain")
def _():
    cam(1); caja(-.65, 0, .5, .4, 2, .9, "lo de detrás\nes verdad", 14, 7); caja(.65, 0, .5, .4, 0, .9, "lo de detrás\nes falso", 14, 7); arr((-.4, .5), (.4, .5), 4, 3, cv=-.4); arr((.4, -.5), (-.4, -.5), 1, 3, cv=-.4)


@d("paradoja-de-tristram-shandy")
def _():
    cam(1); [rect(-1.2 + .12 * k, .35, -1.1 + .12 * k, .55, 3, .8, 0) for k in range(20)]; rect(-1.2, -.45, 1.2, -.25, 0, .8, 0); rect(-1.2, -.45, -1.08, -.25, 1, 1, 0); tx(-1.2, .75, "días vividos", 16, 3, ha="left"); tx(-1.2, -.65, "días escritos:\nuno por año", 16, 0, ha="left", va="top")

@d("problemas-de-hilbert")
def _():
    cam(1); H = {1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23}; S_ = {3, 7, 10, 17, 18, 19, 20, 21, 22, 13, 14, 1, 5, 2, 11, 15}
    [ficha(-.96 + .48 * (k % 5), .92 - .44 * (k // 5), str(k + 1), 4 if k + 1 in {3, 7, 10, 17, 18, 19, 20} else 0 if k + 1 in {8, 12, 16} else 3, .19, 20) for k in range(23)]


@d("decimo-problema-de-hilbert")
def _():
    win(-4.5, 4.5, -2.8, 2.8); [dot(i, j, 6, 4) for i in range(-4, 5) for j in range(-2, 3)]; impl(lambda x, y: x * x - 2 * y * y - 1, 0, 4); [dot(x, y, 1, 14, e=2) for x, y in ((1, 0), (-1, 0), (3, 2), (3, -2), (-3, 2), (-3, -2))]


@d("problema-de-la-aguja-de-kakeya")
def _():
    cam(1); P = lambda t: np.array((.45 * (2 * cos(t) + cos(2 * t)), .45 * (2 * sin(t) - sin(2 * t)))); para(lambda t: P(t), 0, tau, 0, 4.5)
    [seg(P(s), P(s + pi), c=c, w=3.5, a=.85) for s, c in zip(lin(.2, pi - .2, 5), (3, 4, 5, 2, 3))]; seg(P(1.2), P(1.2 + pi), c=1, w=6)


@d("problema-de-plateau")
def _():
    ver(30, 18, .7); sur(lambda u, v: (np.cosh(v) * cos(u) * .55, np.cosh(v) * sin(u) * .55, v * .85), (0, tau), (-1.1, 1.1), 3, a=.85, malla=(20, 10), cm=2); t = lin(0, tau, 300); [cur(np.c_[np.cosh(1.1) * cos(t) * .55, np.cosh(1.1) * sin(t) * .55, 0 * t + z], .035, 0) for z in (-.935, .935)]


@d("problema-de-waring")
def _():
    cam(1); x = -1.5
    for n, c in ((3, 3), (3, 4), (2, 0), (1, 1)):
        s = .2; [rect(x + s * i, -.6 + s * j, x + s * (i + 1), -.6 + s * (j + 1), c, .85, 1.2, e=7) for i in range(n) for j in range(n)]; x += s * n + .2
    tx(0, .7, "23 = 9 + 9 + 4 + 1", 22)


@d("problema-del-numero-de-besos")
def _():
    cam(1.25); circ(0, 0, .4, 0, .9, 3); [circ(.8 * cos(a), .8 * sin(a), .4, c, .7, 3) for a, c in zip(lin(0, tau, 6, endpoint=False), (3, 1, 4, 5, 3, 1))]

@d("problema-de-los-puntos")
def _():
    cam(1); dot(0, .85, 2, 16); P = {(): (0, .85)}
    for nv in range(1, 4):
        for k in range(2 ** nv):
            b = tuple((k >> (nv - 1 - i)) & 1 for i in range(nv)); x = -1.4 + 2.8 * (k + .5) / 2 ** nv; y = .85 - .6 * nv; P[b] = (x, y); seg(P[b[:-1]], (x, y), c=3 if b[-1] else 1, w=2.5); dot(x, y, 3 if b[-1] else 1, 12)
    tx(-1.4, .85, "6 – 5", 18, 0, ha="left")


@d("problema-de-apolonio")
def _():
    cam(1); r = .5; C = aro(3, 2 * r / sqrt(3), pi / 2, 0, -.05); [circ(*c, r, k, .25, 4) for c, k in zip(C, (3, 1, 4))]; circ(0, -.05, r * (2 / sqrt(3) - 1), 0, .8, 3); circ(0, -.05, r * (2 / sqrt(3) + 1), 0, 0, 4)


@d("tercer-problema-de-hilbert")
def _():
    ver(30, 22, .42); u = np.array((-.5, .866, 0)) * 1.75
    poliedro(np.array([(x, y, z) for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)]) * .9 - u, (3, 3, 0)); poliedro(np.array([(1, 1, 1), (1, -1, -1), (-1, 1, -1), (-1, -1, 1)]) * 1.1 + u, (1, 0, 5))

@d("problema-de-los-numeros-congruentes")
def _():
    cam(1, .1, 0); A, B, C = (-1.0, -.7), (1.25, -.7), (-1.0, .95); poly([A, B, C], 0, .4, 4); recto(A, B, C); tx(.1, -.88, "4", 22); tx(-1.15, .1, "3", 22); tx(.25, .25, "5", 22); tx(-.45, -.3, "6", 34, 1, b=True)


@d("problema-de-las-distancias-distintas-de-erdos")
def _():
    cam(1); P = [(i * .45 - .9, j * .45 - .45) for i in range(5) for j in range(3)]; [dot(*p, 2, 10) for p in P]; [seg(P[0], P[k], c=c, w=3.5) for k, c in ((1, 1), (2, 0), (3, 3), (4, 4), (5, 5), (8, 1))]


@d("problema-de-los-36-oficiales")
def _():
    cam(1); L_ = [[(i + j) % 6 for j in range(6)] for i in range(6)]; mat(L_, lambda i, j, v: "abcdef"[(2 * i + j) % 6] if (i, j) != (5, 5) else "?", .36, cs=lambda i, j, v: (0, 1, 3, 4, 5, 6)[v], ts=18)


@d("problema-de-thomson")
def _():
    ver(25, 20, .85); esf(1, "#2c4fa0", a=.55, malla=(14, 8)); g = (1 + sqrt(5)) / 2; V_ = np.array([(0, a, b * g) for a in (-1, 1) for b in (-1, 1)] + [(a, b * g, 0) for a in (-1, 1) for b in (-1, 1)] + [(b * g, 0, a) for a in (-1, 1) for b in (-1, 1)], float); V_ /= np.linalg.norm(V_[0]); [bola(v, .09, 0) for v in V_]


@d("problema-de-los-100-prisioneros")
def _():
    cam(1); p = [3, 6, 0, 7, 1, 2, 4, 5]; P = [(-1.4 + .4 * k, .0) for k in range(8)]; [caja(*P[k], .15, .2, 6, .6, str(p[k] + 1), 15) for k in range(8)]
    k = 0
    for _ in range(4):
        arr((P[k][0], .22), (P[p[k]][0], .22), 1, 2.5, cv=-.45); k = p[k]


@d("problema-de-las-colegialas-de-kirkman")
def _():
    cam(1); [persona(-.9 + .45 * (k % 5), .8 - .45 * (k // 5), .11, (0, 1, 3, 4, 5)[k % 5]) for k in range(15)]; [seg((-.9 + .45 * a, .8 - .45 * b - .15), (-.9 + .45 * a2, .8 - .45 * b2 - .15), c=2, w=1.5, a=.6) for a, b, a2, b2 in ((0, 0, 1, 1), (1, 1, 2, 2), (4, 0, 3, 1))]; tx(0, -.6, "15 alumnas, 7 días", 17)


@d("problema-de-los-bloques-apilados")
def _():
    cam(1, .3, 0); x = 0; h = .17; xs = []
    for k in range(1, 8):
        xs.append(x); x += .5 / k * .55
    xs = np.array(xs)
    for k, a in enumerate(xs[::-1]):
        rect(a - 1.25 + .0, -.85 + h * k, a - .25 + .0, -.85 + h * (k + 1), (0, 1, 3, 4, 5, 0, 1)[k], .85, 1.5, e=7)
    rect(-1.6, -1, -.25, -.85, 6, 1, 0); seg((-.25, -1), (-.25, .5), c=2, w=1.5, s="--")


@d("problema-de-malfatti")
def _():
    cam(1, 0, -.1); A, B, C = np.array((-1.2, -.9)), np.array((1.2, -.9)), np.array((0, 1.05)); poly([A, B, C], 2, .1, 4); [circ(*p, r, c, .7, 3) for p, r, c in (((-.55, -.55), .35, 3), ((.55, -.55), .35, 1), ((0, .18), .3, 4))]


@d("punto-de-fermat")
def _():
    cam(1, 0, .05); A, B, C = np.array((-1.2, -.7)), np.array((1.15, -.7)), np.array((-.35, .95)); poly([A, B, C], 3, .15, 4)
    from scipy.optimize import minimize
    P = minimize(lambda p: sum(np.hypot(*(p - q)) for q in (A, B, C)), (0, 0)).x; [seg(P, q, c=0, w=4) for q in (A, B, C)]; dot(*P, 1, 18, e=2); [ang(P, a, b, .15, 1) for a, b in ((A, B), (B, C), (C, A))]


@d("problema-del-cartero-chino")
def _():
    cam(1); P = [(-1, .8), (0, .9), (1, .8), (-1, -.1), (0, 0), (1, -.1), (-.5, -.9), (.6, -.9)]; E = [(0, 1), (1, 2), (0, 3), (1, 4), (2, 5), (3, 4), (4, 5), (3, 6), (4, 6), (5, 7), (4, 7), (6, 7)]
    grafo(P, [(i, j, 3) for i, j in E], s=16, w=4); [seg(np.array(P[i]) + (.05, .05), np.array(P[j]) + (.05, .05), c=1, w=2.5, s="--") for i, j in ((0, 3), (5, 2))]


@d("problema-de-las-tres-casas")
def _():
    cam(1); H = [(-1, .7), (0, .7), (1, .7)]; U = [(-1, -.7), (0, -.7), (1, -.7)]; [seg(h, u, c=2 if (i, j) != (2, 0) else 1, w=3) for i, h in enumerate(H) for j, u in enumerate(U)]
    [poly([(x - .2, y - .15), (x + .2, y - .15), (x + .2, y + .1), (x, y + .28), (x - .2, y + .1)], 0, 1, 0, z=5) for x, y in H]; [circ(*u, .17, c, 1, 0, z=5) for u, c in zip(U, (3, 1, 4))]


@d("problema-de-alhacen")
def _():
    cam(1); circ(0, 0, .8, 3, .15, 5); A, B = np.array((-.3, .35)), np.array((.45, .1)); from scipy.optimize import minimize_scalar
    t = minimize_scalar(lambda t: np.hypot(*(A - (.8 * cos(t), .8 * sin(t)))) + np.hypot(*(B - (.8 * cos(t), .8 * sin(t)))), bounds=(1.0, 2.6), method="bounded").x; P = np.array((.8 * cos(t), .8 * sin(t)))
    seg(A, P, c=0, w=4); arr(P, B, 0, 4); dot(*A, 0, 20, e=2); dot(*B, 1, 18, e=2); seg((0, 0), P * 1.2, c=2, w=1.5, s="--")


@d("problema-de-la-doble-burbuja")
def _():
    cam(1); r = .6; d_ = r; arc(-d_ / 2, 0, r, pi / 3, tau - pi / 3, 3, 4.5, .25); arc(d_ / 2, 0, r, -2 * pi / 3, 2 * pi / 3, 1, 4.5, .25); seg((0, -r * sin(pi / 3)), (0, r * sin(pi / 3)), c=2, w=4)


@d("cubo-del-principe-rupert")
def _():
    cam(1); H = aro(6, .95, pi / 2); poly(H, 3, .2, 4); [seg((0, 0), h, c=3, w=2, a=.6) for h in H[::2]]; s = 1.06 * .95 / sqrt(2) * .82; R_ = np.array([[cos(.26), -sin(.26)], [sin(.26), cos(.26)]]); poly(np.array([(-s, -s), (s, -s), (s, s), (-s, s)]) @ R_.T * .8, 0, .45, 4)


@d("hormiga-en-la-goma-elastica")
def _():
    cam(1); [(seg((-1.4, .75 - .5 * k), (-1.4 + .9 * (k + 1), .75 - .5 * k), c=1, w=6), dot(-1.4 + .9 * (k + 1) * (sum(1 / np.arange(1, k + 2)) / 3.2), .75 - .5 * k, 7, 12, e=2), dot(-1.4, .75 - .5 * k, 2, 8)) for k in range(4)]


@d("puzle-del-15")
def _():
    cam(1); n = list(range(1, 14)) + [15, 14, 0]; mat([n[4 * i:4 * i + 4] for i in range(4)], lambda i, j, v: str(v) if v else "", .42, cs=lambda i, j, v: None if not v else 1 if v in (14, 15) else 0, ts=20)


@d("problema-de-las-doce-monedas")
def _():
    cam(1.1, 0, .05); a, b = balanza(0, .1, .12); [moneda(a[0] - .15 + .15 * k, a[1] - .25, .07, "", 0) for k in range(3)]; [moneda(b[0] - .15 + .15 * k, b[1] - .25, .07, "", 0) for k in range(3)]; [moneda(-.9 + .3 * k, -.88, .11, "?" if k == 3 else "", 0 if k != 3 else 1) for k in range(7)]

@d("problema-de-los-ojos-azules")
def _():
    cam(1); blob = np.c_[1.1 * cos(T) * (1 + .08 * sin(5 * T)), .95 * sin(T) * (1 + .08 * cos(3 * T))]; poly(blob, 4, .3, 3); [(persona(-.7 + .35 * (k % 5), .45 - .45 * (k // 5), .1, 2), dot(-.7 + .35 * (k % 5), .45 - .45 * (k // 5) + .12, 3 if k % 3 else 6, 6)) for k in range(15)]


@d("nim")
def _():
    cam(1); [[(seg((-.9 + .3 * i, .6 - .55 * r), (-.9 + .3 * i, .9 - .55 * r), c=0, w=6), dot(-.9 + .3 * i, .9 - .55 * r, 1, 12)) for i in range(n)] for r, n in enumerate((3, 4, 5))]; tx(1.1, .3, "3 ⊕ 4 ⊕ 5 = 2", 15)


@d("hex")
def _():
    cam(1); n = 7; s = .17; R = RNG(9); col_ = {}
    for i in range(n):
        for j in range(n):
            x, y = (i - 3) * s * sqrt(3) + (j - 3) * s * sqrt(3) / 2, (j - 3) * s * 1.5; k = R.integers(0, 4); poly(aro(6, s * .98, pi / 6, x, y), 1 if k == 0 else 3 if k == 1 else 2, .9 if k < 2 else .15, 1.5, 7)


@d("problema-de-la-mochila")
def _():
    cam(1); poly([(-.6, -.8), (.6, -.8), (.75, .3), (-.75, .3)], 6, .35, 4); arc(0, .3, .35, 0, pi, 6, 5); [caja(x, y, w, h, c, .9, t, 15, 7) for x, y, w, h, c, t in ((-.3, -.5, .22, .22, 0, "4"), (.25, -.55, .25, .17, 1, "7"), (.05, -.1, .3, .15, 3, "5"))]; caja(1.2, .5, .2, .3, 4, .9, "9", 15, 7); tx(1.2, .05, "¿cabe?", 14)


@d("problema-de-tammes")
def _():
    ver(25, 20, .85); esf(1, "#1f4f7a", malla=None); V_ = np.array([(1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)], float); t = lin(0, tau, 120)
    for v in V_:
        a = np.cross(v, (.3, .5, .8)); a /= np.linalg.norm(a); b = np.cross(v, a); cur(np.array([cos(.7) * v + sin(.7) * (cos(s) * a + sin(s) * b) for s in t]) * 1.01, .025, 0)


@d("problema-de-znam")
def _():
    cam(1); ns = [2, 3, 11, 23, 31]; [ficha(-1.2 + .6 * k, .3, str(n), (0, 1, 3, 4, 5)[k], .22, 22) for k, n in enumerate(ns)]; tx(0, -.45, "cada uno divide al\nproducto de los otros más 1", 15)


@d("problema-de-los-cuatro-cuatros")
def _():
    cam(1); [ficha(-.9 + .6 * k, .45, "4", 0, .22, 34) for k in range(4)]; tx(0, -.45, "0 = 44 − 44   1 = 44 / 44", 16); tx(0, -.8, "2 = 4/4 + 4/4", 16)


@d("problema-de-lucas")
def _():
    cam(1); circ(0, 0, .55, 6, .6, 3); [persona(.85 * cos(a), .85 * sin(a) - .08, .1, 1 if k % 2 else 3) for k, a in enumerate(lin(0, tau, 10, endpoint=False))]


@d("problema-de-la-cabra-que-pasta")
def _():
    cam(1); circ(0, 0, .75, 4, .3, 4); circ(.75, 0, .75 * 1.1587, 0, .2, 3); seg((.75, 0), (.75 - .75 * 1.1587 * cos(.5), .75 * 1.1587 * sin(.5)), c=2, w=2.5); dot(.75, 0, 2, 14); circ(.75 - .75 * 1.1587 * cos(.5), .75 * 1.1587 * sin(.5), .07, 2, 1, 0)


@d("problema-de-langford")
def _():
    cam(1); s = [2, 3, 1, 2, 1, 3]; [ficha(-1.25 + .5 * k, -.2, str(v), (1, 3, 0)[v - 1], .2, 26) for k, v in enumerate(s)]
    for v in (1, 2, 3):
        i, j = [k for k in range(6) if s[k] == v]; arc((-1.25 + .5 * i + -1.25 + .5 * j) / 2, .05, .25 * (j - i), 0, pi, (1, 3, 0)[v - 1], 3)


@d("problema-de-langley")
def _():
    cam(1, 0, .1); A, B = np.array((-.8, -.8)), np.array((.8, -.8)); C = np.array((0, -.8 + .8 * tan(np.radians(80)) * .5)); C = np.array((0, .95)); poly([A, B, C], 3, .12, 4)
    D_ = A + (C - A) * .55; E = B + (C - B) * .38; seg(B, D_, c=0, w=3); seg(A, E, c=0, w=3); seg(D_, E, c=1, w=4); tx(-.05, .22, "x", 22, 1)


@d("problema-de-las-cerillas-de-banach")
def _():
    cam(1)
    for x, n in ((-.6, 5), (.6, 2)):
        rect(x - .42, -.5, x + .42, .2, 1, .8, 2.5, e=2); [(seg((x - .3 + .12 * k, .2), (x - .3 + .12 * k, .65), c=0, w=4), dot(x - .3 + .12 * k, .65, 1, 9)) for k in range(n)]


@d("siete-barajadas")
def _():
    cam(1); [carta(-.9 + .3 * k * 0 + .22 * k, .1 + .02 * k, "", (1, 7)[k % 2], .24, g=-.6 + .17 * k, f=2) for k in range(7)]; tx(0, -.8, "7 veces", 20)


@d("barajado-perfecto")
def _():
    cam(1); [rect(-1.4 + .1 * k, .4, -1.33 + .1 * k, .8, 1 if k < 13 else 3, .9, 0) for k in range(26)]; [rect(-1.4 + .1 * k, -.8, -1.33 + .1 * k, -.4, 1 if k % 2 == 0 else 3, .9, 0) for k in range(26)]; arr((0, .3), (0, -.3), 2, 3)


@d("problema-del-lobo-la-cabra-y-la-col")
def _():
    cam(1); rio(-.3, .3); barca(-.1, .12); dot(-.1, .3, 0, 16); circ(-1.0, .7, .15, 6, 1, 0); tx(-1.0, .95, "lobo", 13); circ(0, .75, .12, 2, 1, 0); tx(0, .95, "cabra", 13); circ(1.0, .7, .14, 4, 1, 0); tx(1.0, .95, "col", 13)


@d("problema-de-los-misioneros-y-canibales")
def _():
    cam(1); rio(-.25, .25); barca(.0, .08); [persona(-1.1 + .22 * k, .7, .09, 2 if k < 3 else 1) for k in range(6)]; tx(0, -.8, "3 + 3, barca de 2", 15)


@d("problema-del-puente-y-la-linterna")
def _():
    cam(1); arc(0, -1.2, 1.5, .55, pi - .55, 0, 5); [persona(-.9 + .45 * k, -.55, .1, (3, 4, 1, 5)[k]) for k in range(4)]; [tx(-.9 + .45 * k, -.85, t, 15) for k, t in enumerate("1 2 5 10".split())]; dot(0, .55, 0, 16, e=2); tx(0, .85, "17 minutos", 16)


@d("problema-de-las-jarras-de-agua")
def _():
    cam(1)
    for x, h, f in ((-.95, .5, .5), (0, .8, .6), (.95, 1.25, .0)):
        poly([(x - .25, -.8), (x + .25, -.8), (x + .25, -.8 + h), (x - .25, -.8 + h)], 2, .05, 3); rect(x - .24, -.8, x + .24, -.8 + h * f, 3, .7, 0)
    [tx(x, -.95, t, 15) for x, t in ((-.95, "3"), (0, "5"), (.95, "8"))]


@d("problema-de-los-sombreros")
def _():
    cam(1); [(persona(-1.0 + .5 * k, -.3, .14, 2), poly([(-1.0 + .5 * k - .12, .02), (-1.0 + .5 * k + .12, .02), (-1.0 + .5 * k, .32)], (1, 3, 3, 1, 3)[k], 1, 0, z=6)) for k in range(5)]; tx(0, -.85, "¿de qué color es el tuyo?", 15)


@d("problema-de-los-piratas")
def _():
    cam(1); [(persona(-1.0 + .5 * k, -.2, .13, 7), tx(-1.0 + .5 * k, -.6, t, 18, 0)) for k, t in enumerate(("98", "0", "1", "0", "1"))]; [poly([(-1.0 + .5 * k - .1, .02), (-1.0 + .5 * k + .1, .02), (-1.0 + .5 * k, .14)], 6, 1, 0, z=6) for k in range(5)]; [moneda(-.3 + .12 * k, .75, .08, "", 0) for k in range(6)]


@d("problema-de-los-tres-prisioneros")
def _():
    cam(1); [(caja(-.95 + .95 * k, 0, .38, .5, 6, .3, None), [seg((-.95 + .95 * k - .3 + .15 * i, -.5), (-.95 + .95 * k - .3 + .15 * i, .5), c=2, w=2.5) for i in range(5)], persona(-.95 + .95 * k, -.15, .13, (0, 3, 1)[k]), tx(-.95 + .95 * k, .72, "ABC"[k], 20)) for k in range(3)]


@d("granos-de-trigo-en-el-tablero")
def _():
    cam(1.05); p = tablero(8, .23)
    for k in range(20):
        i, j = k % 8, 7 - k // 8; x, y = p(i, j); n = min(2 ** k, 40); R = RNG(k); [dot(x + a, y + b, 0, 3, a=.95) for a, b in R.uniform(-.09, .09, (n, 2))]


@d("cuerda-alrededor-de-la-tierra")
def _():
    cam(1); circ(0, -2.6, 3.2, 3, .35, 0); arc(0, -2.6, 3.2, .9, pi - .9, 4, 4); arc(0, -2.6, 3.4, .9, pi - .9, 0, 4); seg((0, .6), (0, .8), c=1, w=3); tx(.35, .7, "16 cm", 16, 1)


@d("cuadrado-magico-de-durero")
def _():
    cam(1); M = [[16, 3, 2, 13], [5, 10, 11, 8], [9, 6, 7, 12], [4, 15, 14, 1]]; mat(M, lambda i, j, v: str(v), .4, cs=lambda i, j, v: 1 if i == 3 and j in (1, 2) else 0 if i == j else 6, ts=20)


@d("cuadrado-magico-de-la-sagrada-familia")
def _():
    cam(1); M = [[1, 14, 14, 4], [11, 7, 6, 9], [8, 10, 10, 5], [13, 2, 3, 15]]; mat(M, lambda i, j, v: str(v), .4, cs=lambda i, j, v: 1 if v in (14, 10) else 6, ts=20)


@d("tangram")
def _():
    cam(1); s = .95; P = lambda *q: [(a * s, b * s) for a, b in q]
    for q, c in ((P((-1, -1), (1, -1), (0, 0)), 1), (P((-1, -1), (0, 0), (-1, 1)), 3), (P((1, -1), (1, 0), (.5, -.5)), 4), (P((.5, -.5), (1, 0), (.5, .5), (0, 0)), 0), (P((0, 0), (.5, .5), (0, 1), (-.5, .5)), 5), (P((-.5, .5), (0, 1), (-1, 1)), 6), (P((1, 0), (1, 1), (0, 1)), 2)):
        poly(q, c, .85, 3, 7)


@d("problema-de-la-mosca-y-los-trenes")
def _():
    cam(1); y = lambda t: .8 - 1.6 * t; seg((-1.2, y(0)), (0, y(1)), c=1, w=6); seg((1.2, y(0)), (0, y(1)), c=3, w=6)
    x, t, d_, P = -1.2, 0.0, 1, [(-1.2, y(0))]
    for _ in range(9):
        t2 = (1.2 - x + 3 * t) / 4.2 if d_ > 0 else (x + 1.2 + 3 * t) / 4.2; x += d_ * 3 * (t2 - t); t = t2; P.append((x, y(t))); d_ = -d_
    ln(*np.array(P).T, 0, 3); dot(0, y(1), 2, 12); tx(-1.45, .8, "t", 18, 2)

@d("problema-de-josefo")
def _():
    cam(1); n = 12; P = aro(n, .78); [persona(*p, .08, 1 if k % 2 else 3 if k != 8 else 0) for k, p in enumerate(P)]; [seg((p[0] - .1, p[1] - .1), (p[0] + .1, p[1] + .1), c=1, w=3) for k, p in enumerate(P) if k % 2]


@d("problema-de-la-secretaria")
def _():
    cam(1); h = [.5, .9, .3, .7, .4, 1.1, .6, 1.3, .8, .45]; m = 0
    for k, v in enumerate(h):
        c = 6 if k < 4 else 0 if v > max(h[:4]) and m == 0 else 3; m = m or (k >= 4 and v > max(h[:4]))
        rect(-1.45 + .29 * k, -.8, -1.25 + .29 * k, -.8 + v * 1.2, c, .9, 1.5, e=2)
    seg((-1.45 + .29 * 4 - .05, -.9), (-1.45 + .29 * 4 - .05, .85), c=1, w=3, s="--"); tx(-1.0, .75, "37 %", 18, 1)
