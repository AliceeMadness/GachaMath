"""Álgebra: grupos, anillos, cuerpos, categorías y álgebra lineal."""
from itertools import permutations, product

from escenas import *
from geometria2 import S, bola, cur, pl

T = lin(0, tau, 400)
CG = [0, 3, 1, 4, 5, 2, mix(0, 1, .5), mix(3, 4, .5), mix(1, 5, .5), mix(3, 5, .6), mix(0, 4, .5), mix(1, 2, .5), 6]
A2 = lambda *a: np.array(a, float)
rot = lambda a: np.array([[cos(a), -sin(a)], [sin(a), cos(a)]])


def tabla(el, op, s=None, cx=0, cy=0, et=None, ts=18, cs=CG, hueco=.05):
    """Tabla de Cayley coloreada."""
    i = {e: k for k, e in enumerate(el)}
    M = [[i[op(a, b)] for b in el] for a in el]
    mat(M, (lambda a, b, v: et[v]) if et else (lambda *_: ""), s, cx, cy, lambda a, b, v: cs[v % len(cs)], ts, hueco, .92)


def lin2(M, n=8, p=.3, c=3, w=1.8, a=.6, base=1, cb=(1, 4), k=1.0):
    """Cuadrícula del plano transformada por M, con las imágenes de la base."""
    M = np.array(M, float)
    for i in range(-n, n + 1):
        for q in ((A2(i, -n), A2(i, n)), (A2(-n, i), A2(n, i))):
            seg(M @ q[0] * p, M @ q[1] * p, c=c, w=w * (1.7 if i == 0 else 1), a=a if i else min(1, a + .25), z=1.5)
    if base:
        for e, q in zip(np.eye(2), cb):
            arr((0, 0), M @ e * p * k, q, 6, hs=20)


def flecha(x0, x1, y=0, c=2, t=None, w=4, hs=18, dy=.16, ts=24):
    arr((x0, y), (x1, y), c, w, hs=hs)
    if t:
        tx((x0 + x1) / 2, y + dy, t, ts, c)


def perm(p, x0=-.9, x1=.9, y=(.6, -.6), c=CG, w=5, s=14, curva=1):
    """Permutación como cuerdas de una fila de puntos a otra."""
    n = len(p)
    X = lin(x0, x1, n)
    t = lin(0, 1, 80)
    for i, j in enumerate(p):
        q = t * t * (3 - 2 * t)
        ln(X[i] + (X[j] - X[i]) * q, y[0] + (y[1] - y[0]) * t, c[i % len(c)], w)
        dot(X[i], y[0], c[i % len(c)], s)
        dot(X[j], y[1], c[i % len(c)], s)


def raices(zs, r=.85, c=0, s=13, uni=1, eje=1):
    if eje:
        ejes()
    if uni:
        circ(0, 0, r, 3, .08, 3)
    for z in zs:
        dot(z.real * r, z.imag * r, c, s)


def recta2(a, b, c, col_=0, w=5):
    """Recta ax+by=c."""
    if abs(b) > 1e-9:
        F(lambda x: (c - a * x) / b, c=col_, w=w)
    else:
        seg((c / a, -9), (c / a, 9), c=col_, w=w)


# ---------------------------------------------------------------- números complejos y polinomios

@d("teorema-fundamental-del-algebra")
def _():
    z0 = (1 + .3j, -.9 + .7j, -.5 - .75j, .75 - .7j, .1 + .1j); dom(lambda z: np.prod([z - a for a in z0], 0), 1.25); [dot(a.real, a.imag, 2, 14, e=7) for a in z0]


@d("unidad-imaginaria")
def _():
    cam(1.1); grid(.25); ejes(); circ(0, 0, .75, 3, .08, 2.5); P = {"1": (.75, 0), "i": (0, .75), "-1": (-.75, 0), "-i": (0, -.75)}; [arc(0, 0, .75, a + .16, a + pi / 2 - .22, 0, 5) for a in (0, pi / 2, pi, 3 * pi / 2)]
    [arr((.75 * cos(a), .75 * sin(a)), (.75 * cos(a + .06), .75 * sin(a + .06)), 0, 5, hs=20) for a in (pi / 2 - .24, pi - .24, 3 * pi / 2 - .24, tau - .24)]; [dot(*p, 1 if k == "i" else 2, 17 if k == "i" else 13) for k, p in P.items()]; [tx(p[0] * 1.33 + (.0 if p[0] else .18), p[1] * 1.22 + (0 if p[1] else .16), f"${k}$", 28, 1 if k == "i" else 2) for k, p in P.items()]


@d("numero-complejo")
def _():
    cam(1, .35, .3); grid(.25); ejes(); z = (1.15, .8); seg((z[0], 0), z, c=4, w=4, s="--"); seg((0, z[1]), z, c=3, w=4, s="--"); arr((0, 0), z, 0, 6.5, hs=22); dot(*z, 1, 17); tx(z[0] + .2, z[1] + .15, "$a+bi$", 26); tx(z[0], -.16, "$a$", 26, 4); tx(-.17, z[1], "$bi$", 26, 3)


@d("conjugado-complejo")
def _():
    cam(1.05, .35); grid(.25); ejes(); z = A2(1.0, .65); seg(z, z * (1, -1), c=2, w=2.5, s="--"); arr((0, 0), z, 0, 6, hs=22); arr((0, 0), z * (1, -1), 1, 6, hs=22); ang((0, 0), (1, 0), z, .3, 0); ang((0, 0), z * (1, -1), (1, 0), .3, 1); tx(1.25, .72, "$z$", 34, 0); tx(1.25, -.68, "$\\bar z$", 34, 1)


@d("modulo-de-un-numero-complejo")
def _():
    cam(1.05, .1, .1); grid(.25); ejes(); z = A2(.82, .55); circ(0, 0, np.hypot(*z), 0, .12, 3); poly([(0, 0), (z[0], 0), z], 3, .3, 3); seg((0, 0), z, c=0, w=7); dot(*z, 1, 16); recto((z[0], 0), (0, 0), z, .1); tx(.3, .42, "$|z|$", 28, 0)


@d("forma-polar")
def _():
    cam(1.02, .25, .35); grid(.25); ejes(); a = .85; r = 1.25; arc(0, 0, .45, 0, a, 1, 5, .45); arr((0, 0), (r * cos(a), r * sin(a)), 0, 6.5, hs=22); arc(0, 0, r, -.4, 2.2, 3, 2.5, s="--"); dot(r * cos(a), r * sin(a), 1, 15); tx(.28, .62, "$r$", 32, 0); tx(.6, .24, "$\\theta$", 30, 1)


@d("raices-de-la-unidad")
def _():
    cam(1.08); ejes(); circ(0, 0, .88, 3, .06, 3); p = aro(12, .88, 0); poly(p, 0, .18, 4); [seg((0, 0), q, c=0, w=1.8, a=.6) for q in p]; [dot(*q, 1 if i == 0 else 2, 14) for i, q in enumerate(p)]


@d("polinomio-ciclotomico")
def _():
    from math import gcd
    cam(1.08); circ(0, 0, .88, 2, 0, 2); cs = {1: 2, 2: 1, 3: 4, 4: 5, 6: 3, 12: 0}; P = {k: (.88 * cos(tau * k / 12), .88 * sin(tau * k / 12)) for k in range(12)}
    for d_ in (12, 6, 4, 3, 2): K = [k for k in range(12) if 12 // gcd(k, 12) == d_]; poly([P[k] for k in K], cs[d_], .12, 3) if len(K) > 1 else seg((0, 0), P[K[0]], c=1, w=3)
    [dot(*P[k], cs[12 // gcd(k, 12)], 17) for k in P]


@d("clausura-algebraica")
def _():
    cam(1.1); P = set()
    for n, k in ((1, 14), (2, 9), (3, 5), (4, 3), (5, 2)):
        for co in product(range(-k, k + 1), repeat=n + 1):
            if co[0] > 0:
                P |= {(round(z.real, 4), round(abs(z.imag), 4), n) for z in np.roots(co) if abs(z.real) < 1.8 and abs(z.imag) < 1.15}
    cs, ta = {1: 1, 2: 0, 3: 4, 4: 3, 5: 5}, {1: 60, 2: 26, 3: 11, 4: 5, 5: 2.5}
    for n in cs: q = np.array([p for p in P if p[2] == n]); [L.ax.scatter(q[:, 0], s * q[:, 1], s=ta[n], color=col(cs[n]), alpha=.9, lw=0, zorder=9 - n) for s in (1, -1)]


@d("polinomio-irreducible")
def _():
    V(-1.9, 1.9, -.5, 3.6, (.5, .5)); F(lambda x: x * x + .65, w=6); dot(0, .65, 1, 14); seg((0, 0), (0, .65), c=1, w=3.5, s="--"); tx(1.05, .6, "$x^2+1$", 28, 0)


@d("polinomio")
def _():
    V(-2.35, 2.35, -2.6, 2.6, (.5, .65)); f = lambda x: .5 * (x + 2) * (x + .9) * (x - .4) * (x - 1.9); area(f, -2.35, 2.35, al=.15); F(f, w=6); [dot(a, 0, 1, 15) for a in (-2, -.9, .4, 1.9)]


@d("ecuacion")
def _():
    cam(1, 0, .0); seg((0, -.75), (0, .45), c=2, w=7); poly([(-.28, -.78), (.28, -.78), (0, -.55)], 2, 1, 0); seg((-1.0, .45), (1.0, .45), c=0, w=7); dot(0, .45, 1, 18)
    for x, t, c in ((-1.0, "$A$", 3), (1.0, "$B$", 1)): seg((x - .38, -.1), (x, .45), (x + .38, -.1), c=2, w=2.2); arc(x, -.1, .38, pi, tau, 0, 5, .5); rect(x - .21, -.1, x + .21, .28, c, .9, 2.5, e=2, z=4); tx(x, .09, t, 28, 7)


@d("formula-cuadratica")
def _():
    V(-2.4, 2.4, -1.5, 2.2, (.5, .5)); f = lambda x: 1.0 * x * x - .6 * x - 1.05; F(f, w=6); D_ = sqrt(.36 + 4.2); a, b = (.6 - D_) / 2, (.6 + D_) / 2; seg((.3, -2), (.3, 3), c=3, w=3, s="--"); arr((.3, .42), (b, .42), 1, 3.5, hs=14); arr((.3, .42), (a, .42), 1, 3.5, hs=14); dot(a, 0, 1, 16); dot(b, 0, 1, 16)


@d("discriminante")
def _():
    V(-2.9, 2.9, -1.2, 2.7, (.5, .5)); [F(lambda x: 1.7 * (x - a) ** 2 + k, a - 1.5, a + 1.5, c, 5.5) for a, k, c in ((-1.85, -.8, 4), (0, 0, 0), (1.85, .7, 1))]; [dot(-1.85 + s * sqrt(.8 / 1.7), 0, 2, 13) for s in (1, -1)]; dot(0, 0, 2, 13); [tx(x, 2.35, t, 20, c) for x, t, c in ((-1.85, "$\\Delta>0$", 4), (0, "$\\Delta=0$", 0), (1.85, "$\\Delta<0$", 1))]


@d("formulas-de-cardano-vieta")
def _():
    cam(1.02, .1, .1); a, b = 1.35, .8; x0, y0 = -1.25, -.55; rect(x0, y0, x0 + a, y0 + b, 3, .6, 4); tx(x0 + a / 2, y0 + b / 2, "$x_1x_2$", 30); seg((x0, y0 + b + .2), (x0 + a, y0 + b + .2), c=0, w=7); seg((x0 + a, y0 + b + .2), (x0 + a + b, y0 + b + .2), c=1, w=7); tx(x0 + a / 2, y0 + b + .38, "$x_1$", 26, 0); tx(x0 + a + b / 2, y0 + b + .38, "$x_2$", 26, 1); seg((x0 + a + .18, y0), (x0 + a + .18, y0 + b), c=1, w=7); seg((x0, y0 - .18), (x0 + a, y0 - .18), c=0, w=7)


@d("completar-el-cuadrado")
def _():
    cam(1.05); a, b = 1.05, .38; x, y = -.75, -.75; rect(x, y, x + a, y + a, 3, .65, 3.5, e=2); rect(x + a, y, x + a + b, y + a, 0, .65, 3.5, e=2); rect(x, y + a, x + a, y + a + b, 0, .65, 3.5, e=2); rect(x + a, y + a, x + a + b, y + a + b, 1, .35, 3.5); seg((x + a, y + a + b), (x + a + b, y + a + b), (x + a + b, y + a), c=1, w=4, s="--"); tx(x + a / 2, y + a / 2, "$x^2$", 36); tx(x + a + b / 2, y + a / 2, "$\\frac{b}{2}x$", 22); tx(x + a / 2, y + a + b / 2, "$\\frac{b}{2}x$", 22)


@d("identidades-notables")
def _():
    cam(1.02); a, b = 1.45, .55; x, y = -1.45, -.72; poly([(x, y), (x + a, y), (x + a, y + a - b), (x + a - b, y + a - b), (x + a - b, y + a), (x, y + a)], 3, .6, 4); rect(x + a - b, y + a - b, x + a, y + a, 1, .12, 3); tx(x + a - b / 2, y + a - b / 2, "$b^2$", 26, 1); tx(x + a / 2 - .12, y + a / 2 - .1, "$a^2-b^2$", 26); flecha(.12, .42); x = .62; rect(x, y, x + a - b, y + a, 3, .0, 0); rect(x, y - .0, x + .72, y + 1.45, 0, .6, 4); tx(x + .36, y + .72, "$a+b$", 22, rot=90); tx(x + .36, y + 1.6, "$a-b$", 20)


@d("teorema-del-binomio")
def _():
    cam(1.05, 0, -.02); from math import comb; s = .25
    for n in range(8):
        for k in range(n + 1): x, y = (k - n / 2) * s * 1.35, .84 - n * .24; poly(aro(6, .155, pi / 2, x, y), rgb(CG[k % 5]) if k <= n - k else rgb(CG[(n - k) % 5]), .9, 2, 2); tx(x, y, str(comb(n, k)), 14, 7)


@d("teorema-del-resto")
def _():
    V(-1.4, 3.2, -1.2, 3.1, (.5, .5)); f = lambda x: .45 * x ** 3 - .95 * x ** 2 + .1 * x + 1.5; F(f, w=6); a = 2.2; seg((a, 0), (a, f(a)), c=1, w=4.5, s="--"); seg((0, f(a)), (a, f(a)), c=1, w=3, s=":"); dot(a, f(a), 1, 16); tx(a, -.35, "$a$", 28); tx(-.6, f(a), "$p(a)$", 24, 1)


@d("regla-de-ruffini")
def _():
    cam(1); X = (-.55, .05, .65, 1.25); seg((-.9, .9), (-.9, -.28), c=2, w=4); seg((-.9, -.28), (1.6, -.28), c=2, w=4); [tx(x, .65, t, 34, 3) for x, t in zip(X, "1356")]; tx(-1.2, .0, "$2$", 34, 1); R = (1, 5, 15, 36); P = (None, 2, 10, 30)
    [tx(x, .05, str(p), 30, 2) for x, p in zip(X, P) if p]; [tx(x, -.6, str(r), 34, 0 if i < 3 else 4) for i, (x, r) in enumerate(zip(X, R))]; [arr((X[i] + .12, -.42), (X[i + 1] - .14, -.06), 1, 2.8, hs=12) for i in range(3)]; rect(1.02, -.84, 1.5, -.38, 4, .12, 3.5)


@d("teorema-de-las-raices-racionales")
def _():
    win(-3.3, 3.3, -2.07, 2.07); grid(1, .1); ejes(); f = lambda x: .32 * (2 * x + 1) * (x - 1) * (x + 2) * .9; F(f, c=3, w=4.5); C = [p / q * s for p in (1, 2) for q in (1, 2) for s in (1, -1)]; [dot(x, 0, 0 if abs(f(x)) < 1e-9 else 6, 17 if abs(f(x)) < 1e-9 else 11, e=2) for x in set(C)]; [tx(x, -.5 if x != 1 else -.5, t, 20, 0) for x, t in ((-2, "$-2$"), (-.5, "$-\\frac{1}{2}$"), (1, "$1$"))]


@d("regla-de-los-signos-de-descartes")
def _():
    V(-1.35, 3.25, -2.2, 6.2, (.5, 1)); f = lambda x: x ** 3 - 3 * x * x + .6 * x + 1.6; F(f, w=6); area(f, 0, 3.2, al=.2); q = np.roots([1, -3, .6, 1.6]); [dot(x.real, 0, 1 if x.real > 0 else 3, 16) for x in q]
    for i, (s, c) in enumerate((("+", 4), ("−", 1), ("+", 4), ("+", 4))): tx(.6 + .6 * i, 5.0, s, 34, c, b=True)


@d("formula-de-cardano")
def _():
    ver(38, 24, .78, 0, -.05); a = .95; b = .62; q = [(a, 0, 1), (b, 0, 3)]; k = a - b
    c = lambda x, y, z, X, Y, Z, co: poliedro([(x + i * X, y + j * Y, z + l * Z) for i in (0, 1) for j in (0, 1) for l in (0, 1)], (co,), rb=.014); o = -.8; g = .2; u, v = 1.0, .42
    c(o, o, o, u, u, u, 0); c(o + u + g, o + u + g, o + u + g, v, v, v, 1); [c(*p, *s_, co) for p, s_, co in (((o + u + g, o, o), (v, u, u), 3), ((o, o + u + g, o), (u, v, u), 4), ((o, o, o + u + g), (u, u, v), 5))]


@d("criterio-de-eisenstein")
def _():
    cam(1.02); co = [1, 10, 25, 30, 5]; X = lin(-1.2, 1.2, 5); tx(0, .62, "$x^4+10x^3+25x^2+30x+5$", 26)
    for i, (x, v) in enumerate(zip(X, co)): c = 6 if i == 0 else 0 if i == 4 else 3; rect(x - .22, -.42, x + .22, .02, c, .85, 3, e=2); tx(x, -.2, str(v), 24, 2 if c == 6 else 7)
    seg((X[1] - .25, -.58), (X[4] + .25, -.58), c=1, w=4); tx((X[1] + X[4]) / 2, -.77, "$p=5$", 28, 1)


@d("lema-de-gauss")
def _():
    cam(1); F_ = ((2, 3, 5), (3, 7, 4)); [mat([f], None, .42, x, .45, lambda i, j, v: c, 24) for f, x, c in zip(F_, (-.85, .85), (3, 1))]; tx(0, .45, "$\\times$", 34); p = np.polymul(*F_); arr((0, .16), (0, -.1), 2, 4, hs=18); mat([list(map(int, p))], None, .46, 0, -.45, lambda i, j, v: 0, 22); tx(0, -.84, "$\\mathrm{mcd}=1$", 22)


@d("anillo-de-polinomios")
def _():
    V(-1.5, 1.5, -1.5, 1.5, (.25, .25)); [F(lambda x: x ** n, c=c, w=4.5) for n, c in zip(range(6), (2, 3, 0, 1, 4, 5))]


@d("base-de-grobner")
def _():
    cam(1.08, .55, .38); s = .22; G = [(1, 5), (3, 3), (6, 1)]
    for i in range(10):
        for j in range(7): k = any(i >= a and j >= b for a, b in G); rect(i * s - .35, j * s - .35, i * s - .35 + s * .9, j * s - .35 + s * .9, 0 if (i, j) in G else 3 if k else 6, .95 if (i, j) in G else .6 if k else .18, 0)
    arr((-.4, -.4), (2.2, -.4), 2, 3.5); arr((-.4, -.4), (-.4, 1.4), 2, 3.5); tx(1.95, -.56, "$x^a$", 22); tx(-.65, 1.2, "$y^b$", 22)


@d("teorema-de-la-base-de-hilbert")
def _():
    cam(1.05); G = [(1.15, .0), (.62, .72), (-.62, .72), (-1.15, 0), (-.62, -.72), (.62, -.72)]; [seg((0, 0), g, c=3, w=3) for g in G]; r = np.random.default_rng(3)
    for k in range(90): a, q = r.uniform(0, tau), r.uniform(.42, .98) ** .5; dot(1.5 * q * cos(a), .98 * q * sin(a), 3, 5, a=.6)
    circ(0, 0, .33, 0, .95, 3, e=2); tx(0, 0, "$J$", 40, 7); [(circ(*g, .2, 1, .95, 3, z=4, e=2), tx(*g, f"$f_{i + 1}$", 22, 7)) for i, g in enumerate(G)]


@d("teorema-de-los-ceros-de-hilbert")
def _():
    cam(1); rect(-1.45, -.7, -.35, .7, 3, .15, 3); rect(.35, -.7, 1.45, .7, 0, .12, 3); win(*L.ax.get_xlim(), *L.ax.get_ylim()); t = lin(0, tau, 300); ln(-.9 + .42 * cos(t), .42 * sin(t), 1, 5); seg((-1.35, -.4), (-.45, .4), c=4, w=5); [dot(-.9 + s * .315, s * .28, 2, 12) for s in (1, -1)]; tx(.9, .35, "$x^2+y^2-1$", 20, 1); tx(.9, 0, "$y-x$", 22, 4); tx(.9, -.4, "$\\sqrt{J}$", 34, 0); arr((-.25, .12), (.25, .12), 2, 4); arr((.25, -.12), (-.25, -.12), 2, 4); tx(0, .3, "$I$", 24); tx(0, -.33, "$V$", 24)


@d("conjetura-jacobiana")
def _():
    win(-2.1, 2.1, -1.32, 1.32); n = 13; f = lambda x, y: (x + .42 * (y + .35 * x * x) ** 2 - .35, y + .35 * x * x - .3); s = lin(-1.7, 1.7, 200)
    for k in lin(-1.6, 1.6, n): ln(*f(s, 0 * s + k * .75), 3, 2.4); ln(*f(0 * s + k, s * .75), 0, 2.4)
    tx(1.6, -.95, "?", 60, 1)


# ---------------------------------------------------------------- grupos

@d("grupo")
def _():
    cam(1); tabla(range(6), lambda a, b: (a + b) % 6, .29, et=[str(i) for i in range(6)], ts=22)


@d("grupo-ciclico")
def _():
    cam(1.06); p = aro(10, .82); cs = [0] * 10; [arr(A2(*p[i]) * 1 + (A2(*p[(i + 1) % 10]) - p[i]) * .24, A2(*p[i]) + (A2(*p[(i + 1) % 10]) - p[i]) * .78, 0, 4.5, hs=15) for i in range(10)]; [(dot(*q, 1 if i == 0 else 3, 32, e=2), tx(*q, "$e$" if i == 0 else "$g$" if i == 1 else f"$g^{i}$", 18, 7)) for i, q in enumerate(p)]; tx(0, 0, "$\\langle g\\rangle$", 40, 0)


@d("orden-de-un-elemento")
def _():
    cam(1.06); p = aro(6, .78); [arc(0, 0, .78, pi / 2 - tau * i / 6 - .2, pi / 2 - tau * i / 6 - tau / 6 + .24, 0, 5) for i in range(6)]
    for i in range(6): a = pi / 2 - tau * (i + 1) / 6 + .26; arr((.78 * cos(a), .78 * sin(a)), (.78 * cos(a - .05), .78 * sin(a - .05)), 0, 5, hs=20); dot(*p[i], (1, 3, 3, 3, 3, 3)[i], 22, e=2)
    tx(0, 0, "$g^6=e$", 34); tx(0, .98, "$e$", 24, 1)


@d("grupo-simetrico")
def _():
    cam(1.05); P = list(permutations(range(3)))
    for k, p in enumerate(P): x, y = (-1.05, 0, 1.05)[k % 3], (.5, -.5)[k // 3]; X = [x - .28, x, x + .28]; [(seg((X[i], y + .28), (X[j], y - .28), c=(0, 1, 3)[i], w=5), dot(X[i], y + .28, (0, 1, 3)[i], 13), dot(X[j], y - .28, (0, 1, 3)[i], 13)) for i, j in enumerate(p)]


@d("teorema-de-cayley")
def _():
    cam(1); tabla(range(5), lambda a, b: (a + b) % 5, .24, -.85, 0); flecha(-.17, .13, 0, 2); p = [2, 3, 4, 0, 1]; perm(p, .35, 1.4, (.6, -.6), w=4.5)


@d("grupo-alternado")
def _():
    ver(12, 14, .9, 0, -.05); v = np.array(solidos(4)); poliedro(v, (0, 1, 3, 4), .62, rb=.03); ax = v[0]; s3seg(-ax * .75, ax * 1.35, .016, 2); m = (v[0] + v[1]) / 2; s3seg(-m * 2.1, m * 2.1, .016, 5); [bola(q, .07, 2) for q in v]


@d("grupo-diedrico")
def _():
    cam(1.06); n = 6; p = aro(n, .8, pi / 2); poly(p, 3, .35, 5.5)
    for k in range(n): a = pi / 2 + pi * k / n; seg((-1.02 * cos(a), -1.02 * sin(a)), (1.02 * cos(a), 1.02 * sin(a)), c=1 if k % 2 else 0, w=2.6, s="--")
    arc(0, 0, .3, .5, 5.2, 2, 5); arr((.3 * cos(5.2), .3 * sin(5.2)), (.3 * cos(5.45), .3 * sin(5.45)), 2, 5, hs=18); [dot(*q, 2, 13) for q in p]


@d("grupo-de-klein")
def _():
    cam(1); tabla(range(4), lambda a, b: a ^ b, .42, 0, 0, ["$e$", "$a$", "$b$", "$c$"], 30)


@d("grupo-cuaternio")
def _():
    cam(1.04); E = ["1", "i", "j", "k"]; M = {(0, x): (1, x) for x in range(4)};
    def mu(a, b):
        (s, x), (t, y) = a, b; r = {(1, 2): (1, 3), (2, 3): (1, 1), (3, 1): (1, 2), (2, 1): (-1, 3), (3, 2): (-1, 1), (1, 3): (-1, 2)}
        q = (1, y) if x == 0 else (1, x) if y == 0 else (-1, 0) if x == y else r[(x, y)]; return s * t * q[0], q[1]
    el = [(1, 0), (-1, 0), (1, 1), (-1, 1), (1, 2), (-1, 2), (1, 3), (-1, 3)]; tabla(el, mu, .228, et=[("" if s > 0 else "-") + E[x] if x == 0 else f"${'' if s > 0 else '-'}{E[x]}$" for s, x in el], ts=15, cs=[0, mix(0, 7, .45), 1, mix(1, 7, .45), 3, mix(3, 7, .45), 4, mix(4, 7, .45)])


@d("grupo-abeliano")
def _():
    cam(1); n = 7; k = .26; M = [[(i + j) for j in range(n)] for i in range(n)]; mat(M, lambda *_: "", k, cs=lambda i, j, v: (0, 3, 1, 4, 5, 2, 0)[v % 7], al=.9); seg((-n * k / 2 - .06, n * k / 2 + .06), (n * k / 2 + .06, -n * k / 2 - .06), c=2, w=4.5, s="--")


@d("propiedad-conmutativa")
def _():
    cam(1); cuad(5, 3, lambda *_: 0, .24, -.85, 0); cuad(3, 5, lambda *_: 3, .24, .85, 0); tx(.05, 0, "$=$", 44); tx(-.85, -.6, "$5\\times 3$", 24, 0); tx(.85, -.82, "$3\\times 5$", 24, 3)


@d("propiedad-asociativa")
def _():
    cam(1)
    for s, c in ((-1, 0), (1, 3)):
        x = .82 * s; L_ = [(x - .42, -.5), (x, -.5), (x + .42, -.5)]; a = ((L_[0][0] + L_[1][0]) / 2, 0) if s < 0 else ((L_[1][0] + L_[2][0]) / 2, 0); t = (x, .55); seg(L_[0 if s < 0 else 1], a, L_[1 if s < 0 else 2], c=c, w=5); seg(a, t, L_[2 if s < 0 else 0], c=c, w=5); [(dot(*p, 1, 34, e=2), tx(*p, f"${q}$", 22, 7)) for p, q in zip(L_, "abc")]; dot(*a, c, 18); dot(*t, c, 24)
    tx(0, 0, "$=$", 44)


@d("propiedad-distributiva")
def _():
    cam(1); rect(-1.2, -.5, .1, .5, 0, .65, 4, e=2); rect(.1, -.5, 1.15, .5, 1, .65, 4, e=2); tx(-.55, 0, "$ab$", 36); tx(.62, 0, "$ac$", 36); tx(-1.4, 0, "$a$", 32); tx(-.55, .68, "$b$", 32, 0); tx(.62, .68, "$c$", 32, 1)


@d("grupo-libre")
def _():
    cam(1.06)
    def r(p, a, l, n, c):
        q = p + l * np.array([cos(a), sin(a)]); seg(p, q, c=c, w=max(1, 6 - n)); dot(*q, 2, max(2, 11 - 1.8 * n))
        if n < 6: [r(q, a + t, l * .52, n + 1, c if t == 0 else (0 if c == 3 else 3)) for t in (0, pi / 2, -pi / 2)]
    [r(np.zeros(2), a, .5, 0, c) for a, c in ((0, 0), (pi / 2, 3), (pi, 0), (-pi / 2, 3))]; dot(0, 0, 1, 15)


@d("grafo-de-cayley")
def _():
    cam(1.06); P = {};
    for i in range(6): a = pi / 2 + tau * i / 6; P[(i, 0)] = .95 * A2(cos(a), sin(a)); P[(i, 1)] = .5 * A2(cos(a), sin(a))
    for i in range(6):
        for s in (0, 1): a, b = P[(i, s)], P[((i + (1 if s == 0 else -1)) % 6, s)]; arr(a + (b - a) * .14, b - (b - a) * .14, 0, 4.5, hs=16)
        seg(P[(i, 0)], P[(i, 1)], c=1, w=5)
    [dot(*p, 3 if k[1] == 0 else 4, 17) for k, p in P.items()]


@d("grupo-de-trenzas")
def _():
    cam(1); w = [1, -2, 1, -2, 1, -2]; n = 3; Y = [.55, 0, -.55]; po = [0, 1, 2]; x = -1.4; h = 2.8 / len(w); t = lin(0, 1, 60); q = t * t * (3 - 2 * t); cs = (0, 1, 3)
    for g in w:
        i = abs(g) - 1
        for k in range(3):
            if k not in (i, i + 1): ln(x + h * t, 0 * t + Y[k], cs[po[k]], 11)
        a, b = (i, i + 1) if g > 0 else (i + 1, i)
        for k, (u, v) in enumerate(((a, b), (b, a))): (ln(x + h * t, Y[u] + (Y[v] - Y[u]) * q, "#1b2468", 22, z=3 + k) if k else None); ln(x + h * t, Y[u] + (Y[v] - Y[u]) * q, cs[po[u]], 11, z=3.1 + k)
        po[i], po[i + 1] = po[i + 1], po[i]; x += h


@d("grupo-monstruo")
def _():
    cam(1.05); from math import gcd; r = np.random.default_rng(8); p = 71; zs = []
    for k in range(194): a = k * 2.399963; R = .97 * sqrt((k + .5) / 194); zs.append((1.0 * R * cos(a), R * sin(a)))
    [dot(x, y, (1, 0, 4, 3, 5)[int(np.hypot(x, y) * 4.99)], 4 + 9 * (1 - .6 * np.hypot(x, y))) for x, y in zs]; [seg(zs[i], zs[(i + q)], c=(1, 0, 4, 3, 5)[int(np.hypot(*zs[i]) * 4.99)], w=1.2, a=.5) for q in (13, 21) for i in range(194 - q)]


@d("clasificacion-de-los-grupos-finitos-simples")
def _():
    cam(1.05); X = [(0, 0, 0), ]; s = .155
    for j in range(7):
        for i in range(18):
            h = (j == 0 and i in (0, 17)) or (j in (1, 2) and (i < 2 or i > 11)) or j > 2
            if h: c = 3 if i < 2 else 0 if i > 15 else 4 if j > 2 else 5; rect(-1.42 + i * s, .78 - j * s - s, -1.42 + i * s + s * .9, .78 - j * s - s * .1, c, .85, 0)
    for k in range(26): i, j = k % 13, k // 13; rect(-1.42 + (i + 2.5) * s, -.58 - j * s - .05, -1.42 + (i + 2.5) * s + s * .9, -.58 - j * s + s * .9 - .05, 1, .95, 0)


@d("grupo-simple")
def _():
    cam(1); circ(0, 0, .8, 3, .25, 5); poly(aro(5, .48), 0, .95, 4, 2); tx(1.2, .55, "$G$", 36, 3); dot(0, 0, 1, 17)


@d("subgrupo")
def _():
    cam(1.05); p = aro(12, .85); [dot(*q, 3 if i % 3 else 0, 20, e=2) for i, q in enumerate(p)]; poly([p[i] for i in (0, 3, 6, 9)], 0, .3, 5); circ(0, 0, 1.0, 3, .1, 3); tx(0, 0, "$H$", 44, 0); tx(1.3, .65, "$G$", 36, 3)


@d("teorema-de-lagrange-sobre-grupos")
def _():
    cam(1); cuad(6, 4, lambda k, i, j: CG[i % 6], .3); [rect(-.9 + i * .3 + .01, -.64, -.6 + i * .3 - .01, .64, CG[i], .12, 2.6) for i in range(6)]; tx(-.75, .8, "$H$", 26, 0); tx(1.25, 0, "$|H|$", 24); tx(.1, -.82, "$[G:H]$", 24)


@d("clase-lateral")
def _():
    cam(1.05); p = aro(12, .85)
    for r, c in zip(range(3), (0, 1, 3)): poly([p[(r + 3 * k) % 12] for k in range(4)], c, .16, 4); [dot(*p[(r + 3 * k) % 12], c, 19) for k in range(4)]


@d("subgrupo-normal")
def _():
    cam(1); conj(0, 0, 1.45, .88, 3, .16, 4); conj(0, 0, .6, .42, 0, .6, 4); tx(0, 0, "$N$", 38, 7); tx(1.1, .3, "$G$", 30, 3); [arr((.95 * cos(a) * 1.15, .68 * sin(a)), (.95 * cos(a + .75) * 1.15, .68 * sin(a + .75)), 1, 4, cv=-.25, hs=16) for a in (.7, 2.27, 3.84, 5.41)]


@d("grupo-cociente")
def _():
    cam(1); cs = (0, 1, 3, 4); [(rect(-1.4 + i * .36, -.72, -1.4 + i * .36 + .32, .72, c, .3, 2.5), [dot(-1.4 + i * .36 + .16, y, c, 12) for y in lin(-.55, .55, 5)]) for i, c in enumerate(cs)]; flecha(.16, .62, 0, 2, "$\\pi$"); [dot(1.1, y, c, 30, e=2) for y, c in zip(lin(.66, -.66, 4), cs)]


@d("primer-teorema-de-isomorfia")
def _():
    cam(1); diag({"G": (-1, .6), "H": (1, .6), "G/\\ker\\varphi": (0, -.6)}, [("G", "H", "\\varphi", 0), ("G", "G/\\ker\\varphi", "\\pi", 3, -.18, -.1), ("G/\\ker\\varphi", "H", "\\cong", 1, .2, -.1)], 34, 26, w=4.5, r=.22)


@d("segundo-teorema-de-isomorfia")
def _():
    cam(1.05); N = {"HN": (0, .78), "H": (-.8, 0), "N": (.8, 0), "H\\cap N": (0, -.78)}; P = {k: A2(*v) for k, v in N.items()}
    for a, b, c in (("HN", "H", 3), ("HN", "N", 0), ("H", "H\\cap N", 0), ("N", "H\\cap N", 3)): u = P[b] - P[a]; seg(P[a] + .24 * u, P[b] - .24 * u, c=c, w=7)
    [tx(*v, f"${k}$", 30) for k, v in N.items()]


@d("teorema-de-jordan-holder")
def _():
    cam(1.05); Q = [[(0, -.82), (-.7, -.3), (-.7, .3), (0, .82)], [(0, -.82), (.7, -.3), (.7, .3), (0, .82)]]
    for q, cs in zip(Q, ((0, 0, 3), (3, 0, 0))): [seg(a, b, c=c, w=8) for a, b, c in zip(q, q[1:], cs)]; [dot(*p, 2, 17) for p in q]
    [tx(x, y, t, 20, c) for x, y, t, c in ((-.6, -.62, "2", 0), (-.88, 0, "2", 0), (-.6, .64, "3", 3), (.6, -.62, "3", 3), (.88, 0, "2", 0), (.6, .64, "2", 0))]


@d("grupo-resoluble")
def _():
    cam(1); [circ(0, -.0, r, c, .28, 4) for r, c in ((.92, 3), (.7, 4), (.48, 0), (.27, 1))]; dot(0, 0, 2, 13); [tx(0, -(r + .1), f"$G_{k}$", 18) for k, r in ((1, .27 - .0), (2, .49), (3, .71))]; tx(1.2, .6, "$G$", 34, 3)


@d("teorema-de-feit-thompson")
def _():
    cam(1.04); cs = (1, 0, 4, 3); [(lambda p, c: (poly(p, c, .0, 4.5), [dot(*q, c, 10) for q in p]))(aro(n, r), c) for n, r, c in ((3, .22, 1), (5, .45, 0), (7, .68, 4), (9, .92, 3))]; dot(0, 0, 2, 12)


@d("teorema-de-burnside")
def _():
    cam(1.02); P = [(i, j) for i in range(4) for j in range(3)]; X = {p: (-1.05 + (p[0] + p[1]) * .0 + p[0] * .7, -.65 + p[1] * .65) for p in P}; [seg(X[p], X[q], c=0 if p[0] != q[0] else 1, w=5) for p in P for q in P if (q[0] - p[0], q[1] - p[1]) in ((1, 0), (0, 1))]
    for (i, j), p in X.items(): dot(*p, 3, 34, e=2); tx(*p, str(2 ** i * 3 ** j), 18, 7)


@d("teorema-de-cauchy-sobre-grupos")
def _():
    cam(1.05); p = aro(12, .88); [dot(*q, 3, 15) for q in p]; [(poly([p[(k * s) % 12] for k in range(n)], c, .22, 5), [dot(*p[(k * s) % 12], c, 17) for k in range(n)]) for n, s, c in ((3, 4, 0),)]; seg(p[0], p[6], c=1, w=6); dot(*p[0], 2, 19); dot(*p[6], 1, 17); tx(1.35, .55, "$p=3$", 24, 0); tx(1.35, -.55, "$p=2$", 24, 1)


@d("teoremas-de-sylow")
def _():
    cam(1.04); circ(0, 0, .95, 3, .12, 4); [poly(np.c_[(lambda u, v: (u * cos(a) - v * sin(a), u * sin(a) + v * cos(a)))(.42 + .43 * cos(T), .2 * sin(T))], c, .5, 4) for a, c in zip(np.arange(4) * tau / 4 + pi / 4, (0, 1, 4, 5))]; [[dot(.42 * cos(a) + r * cos(a), .42 * sin(a) + r * sin(a), 2, 9) for r in (-.15, .08, .3)] for a in np.arange(4) * tau / 4 + pi / 4]; dot(0, 0, 2, 13); tx(1.35, .6, "$n_p=4$", 24)


@d("teorema-de-la-estructura-de-los-grupos-abelianos")
def _():
    cam(1)
    for x, n, c in ((-1.1, 3, 1), (-.25, 4, 4), (.75, 8, 0)): r = .22 + .025 * n; q = aro(n, r, x=x); poly(q, c, .2, 4); [dot(*p, c, 13) for p in q]; tx(x, 0, f"$\\mathbb{{Z}}_{n}$", 22)
    tx(-.7, 0, "$\\oplus$", 30); tx(.18, 0, "$\\oplus$", 30); seg((1.35, -.9), (1.35, .9), c=3, w=3); [dot(1.35, y, 3, 12) for y in np.arange(-3, 4) * .28]


@d("accion-de-un-grupo")
def _():
    cam(1.06); p = np.array([(.28, -.1), (.78, -.22), (.95, .05), (.6, .22), (.42, .1)]); [poly(p @ rot(-tau * k / 6), CG[k], .75, 3, 2) for k in range(6)]; [arc(0, 0, 1.0, tau * k / 6 + .25, tau * (k + 1) / 6 - .1, 2, 3) for k in range(6)]; [arr((cos(a), sin(a)), (cos(a + .04), sin(a + .04)), 2, 3, hs=14) for a in np.arange(6) * tau / 6 - .1]; dot(0, 0, 2, 12)


@d("teorema-de-la-orbita-y-el-estabilizador")
def _():
    cam(1.02); p = aro(6, .78); poly(p, 3, .15, 3.5); [dot(*q, 0, 19, e=2) for q in p]; dot(*p[0], 1, 27, e=2); arc(0, 1.0, .13, -1.0, 4.1, 1, 4); arr((.13 * cos(4.1), 1.0 + .13 * sin(4.1)), (.13 * cos(4.35), 1.0 + .13 * sin(4.35)), 1, 4, hs=13); [arr(A2(*p[0]) * .93, A2(*q) * .9, 0, 3, hs=13, cv=0) for q in p[1:]]; tx(1.15, .72, "$G\\cdot x$", 26, 0); tx(-.42, 1.0 - .07, "$G_x$", 24, 1)


@d("lema-de-burnside")
def _():
    cam(1.06); C = [(0, 0, 0, 0), (1, 0, 0, 0), (1, 1, 0, 0), (1, 0, 1, 0), (1, 1, 1, 0), (1, 1, 1, 1)]
    for k, co in enumerate(C): x, y = (-1.05, 0, 1.05)[k % 3], (.5, -.5)[k // 3]; q = aro(4, .33, pi / 4, x, y); circ(x, y, .33, 2, 0, 3.5); [dot(*p, (3, 0)[c], 25, e=2) for p, c in zip(q, co)]


@d("formula-de-las-clases")
def _():
    cam(1); cuenta = [(1, 0), (1, 0), (2, 1), (2, 3), (2, 4)]; x = -1.48
    for n, c in cuenta: w = .27 * n + (.1 if n > 1 else .06); rect(x, -.42, x + w, .42, c, .3, 3.5); [dot(x + w / 2 + (i - (n - 1) / 2) * .28, 0, c, 21) for i in range(n)]; x += w + .09
    tx(-1.1, .62, "$Z(G)$", 24, 0)


@d("clase-de-conjugacion")
def _():
    cam(1.02); S3 = [((0, 1, 2), 0), ((1, 0, 2), 1), ((0, 2, 1), 1), ((2, 1, 0), 1), ((1, 2, 0), 3), ((2, 0, 1), 3)]; pos = [(-1.15, 0), (-.28, .58), (-.28, 0), (-.28, -.58), (.95, .42), (.95, -.42)]; [conj(x, 0, a, b, c, .22, 3.5) for x, a, b, c in ((-1.15, .33, .33, 0), (-.28, .42, .92, 1), (.95, .48, .85, 3))]
    for (p, c), (x, y) in zip(S3, pos): X = (x - .16, x, x + .16); [(seg((X[i], y + .13), (X[j], y - .13), c=2, w=3), dot(X[i], y + .13, c, 8), dot(X[j], y - .13, c, 8)) for i, j in enumerate(p)]


@d("centro-de-un-grupo")
def _():
    cam(1.04); circ(0, 0, .92, 3, .15, 4); circ(0, 0, .34, 0, .75, 4, e=2); tx(0, 0, "$Z$", 36, 7); [(dot(.65 * cos(a), .65 * sin(a), 3, 16, e=2), seg((.36 * cos(a), .36 * sin(a)), (.58 * cos(a), .58 * sin(a)), c=2, w=2.5, s=":")) for a in np.arange(10) * tau / 10]


@d("conmutador")
def _():
    cam(1); o = A2(-1.0, -.6); a, b = A2(1.5, .12), A2(.2, 1.15); P = [o, o + a, o + a + b, o + b + (.12, .1), o + (.32, .2)]; [arr(p + (q - p) * .03, q - (q - p) * .03, c, 6, hs=20) for p, q, c in zip(P, P[1:], (0, 3, 0, 3))]; arr(P[0], P[4], 1, 6, hs=18); [dot(*p, 2, 12) for p in P]; [tx(*p, t, 26, c) for p, t, c in (((-.2, -.75), "$a$", 0), ((.85, .0), "$b$", 3), ((-.1, .83), "$a^{-1}$", 0), ((-1.05, .25), "$b^{-1}$", 3), ((-.38, -.28), "$[a,b]$", 1))]


@d("producto-semidirecto")
def _():
    cam(1.05); p = np.array([(.0, 0)]); n = 5
    for k in range(4):
        x, y = (-.95, -.32, .32, .95)[k], 0; q = aro(5, .27, pi / 2 + k * pi / 2 * .0, x, 0); r = [1, 2, 4, 3][k]; [arr(A2(*q[i]) + .17 * (A2(*q[(i + r) % 5]) - q[i]), A2(*q[i]) + .83 * (A2(*q[(i + r) % 5]) - q[i]), CG[k], 3.2, hs=11) for i in range(5)]; [dot(*a, CG[k], 11, e=2) for a in q]
    [arr((x - .16, .52), (x + .16, .52), 2, 3.5, cv=-.5, hs=14) for x in (-.63, 0, .63)]; tx(-.95, -.55, "$N$", 26, 0); tx(0, .82, "$H$", 26)


@d("homomorfismo")
def _():
    cam(1); conj(-.85, 0, .52, .82, 3, .2, 4); conj(.95, 0, .45, .72, 0, .2, 4); P = [(-1.05, .5), (-.65, .42), (-1.1, .05), (-.65, -.02), (-1.0, -.45), (-.65, -.5)]; Q = [(.95, .42), (.95, 0), (.95, -.42)]; [arr(p, A2(*Q[i // 2]) - (.09, 0), (1, 4, 5)[i // 2], 3, hs=13) for i, p in enumerate(P)]; [dot(*p, 3, 14) for p in P]; [dot(*q, (1, 4, 5)[i], 16) for i, q in enumerate(Q)]; tx(.1, .78, "$\\varphi$", 32)


@d("isomorfismo")
def _():
    cam(1.02); a = aro(5, .48, x=-.9); r = [0, 2, 4, 1, 3]; b = aro(5, .48, x=.9); E = [(i, (i + 1) % 5) for i in range(5)]; [seg(a[i], a[j], c=3, w=4.5) for i, j in E]; [seg(b[r[i]], b[r[j]], c=1, w=4.5) for i, j in E]; [dot(*a[i], CG[i], 20, e=2) for i in range(5)]; [dot(*b[r[i]], CG[i], 20, e=2) for i in range(5)]; tx(0, 0, "$\\cong$", 46)


@d("monoide")
def _():
    cam(1); X = lin(-1.25, 1.25, 6); [(dot(x, -.15, 0 if i == 0 else 3, 34, e=2), tx(x, -.15, str(i), 20, 7)) for i, x in enumerate(X)]; [arr((X[i] + .05, .06), (X[i + 1] - .05, .06), 1, 3.5, cv=-.6, hs=14) for i in range(5)]; tx(0, .6, "$+1$", 26, 1); tx(X[0], -.5, "$e$", 26, 0)


@d("elemento-neutro")
def _():
    cam(1); [circ(0, 0, r, 0, a, 0) for r, a in ((.55, .12), (.42, .2))]; dot(0, 0, 0, 62, e=2); tx(0, 0, "$e$", 40, 7)
    for s, c in ((-1, 3), (1, 1)): q = aro(5, .25, x=s * 1.05); poly(q, c, .7, 4, 2); arc(s * 1.05, 0, .4, .5 if s > 0 else pi + .5, (tau - .5) if s > 0 else 3 * pi - .5, c, 3.5)


@d("elemento-invertible")
def _():
    cam(1); n = 10; p = aro(10, .8, y=-.0); from math import gcd; [seg(p[a], p[b], c=1, w=5) for a, b in ((3, 7),)]; [arc(*(A2(*p[k]) * 1.17), .1, 0, tau, 1, 3.5) for k in (1, 9)]; [(dot(*q, 0 if gcd(i, 10) == 1 else 6, 34, e=2), tx(*q, str(i), 20, 7 if gcd(i, 10) == 1 else 2)) for i, q in enumerate(p)]; tx(0, .25, "$3\\cdot7\\equiv1$", 24, 1)


@d("divisor-de-cero")
def _():
    cam(1.02); tabla(range(6), lambda a, b: a * b % 6, .29, et=[str(i) for i in range(6)], ts=20, cs=[1, 3, 3, 3, 3, 3])


@d("dominio-de-integridad")
def _():
    cam(1.02); tabla(range(1, 7), lambda a, b: a * b % 7, .29, et=[str(i) for i in range(1, 7)], ts=20, cs=[0, 4, 4, 4, 4, 4])


@d("cuerpos-zp")
def _():
    cam(1.02); tabla(range(1, 11), lambda a, b: a * b % 11, .18, et=[str(i) for i in range(1, 11)], ts=13)


@d("anillos-zn")
def _():
    cam(1.06); n = 12; circ(0, 0, .95, 3, .18, 5); [(seg((.95 * cos(a), .95 * sin(a)), (.87 * cos(a), .87 * sin(a)), c=2, w=3.5), tx(.73 * cos(a), .73 * sin(a), str(k), 22)) for k in range(n) for a in [pi / 2 - tau * k / n]]; arr((0, 0), (.5 * cos(pi / 2 - tau * 5 / 12), .5 * sin(pi / 2 - tau * 5 / 12)), 0, 8, hs=20); arr((0, 0), (0, .56), 1, 5, hs=16); dot(0, 0, 2, 13)


@d("caracteristica-de-un-anillo")
def _():
    cam(1.05); p = aro(5, .78, y=-.04); [arr(A2(*p[i]) + .2 * (A2(*p[(i + 1) % 5]) - p[i]), A2(*p[i]) + .8 * (A2(*p[(i + 1) % 5]) - p[i]), 0, 5, hs=18) for i in range(5)]; [(dot(*q, 1 if i == 0 else 3, 38, e=2), tx(*q, str(i), 24, 7)) for i, q in enumerate(p)]; [tx(.83 * cos(a), .83 * sin(a) - .04, "+1", 16, 0) for a in pi / 2 - tau * (np.arange(5) + .5) / 5]


@d("anillo")
def _():
    cam(1); tabla(range(4), lambda a, b: (a + b) % 4, .3, -.78, -.05, list("0123"), 22); tabla(range(4), lambda a, b: a * b % 4, .3, .78, -.05, list("0123"), 22); tx(-.78, .78, "$+$", 36); tx(.78, .78, "$\\times$", 36)


@d("cuerpo")
def _():
    cam(1); tabla(range(5), lambda a, b: (a + b) % 5, .25, -.78, -.05, list("01234"), 19); tabla(range(1, 5), lambda a, b: a * b % 5, .31, .78, -.05, list("1234"), 22, CG[1:]); tx(-.78, .78, "$+$", 36); tx(.78, .78, "$\\times$", 36)


@d("cuerpo-finito")
def _():
    cam(1.02); mu = lambda a, b: (lambda r: (r ^ 0b1011 << 1 if r & 16 else r))((a if b & 1 else 0) ^ (a << 1 if b & 2 else 0) ^ (a << 2 if b & 4 else 0)); red = lambda r: r if r < 8 else red(r ^ (0b1011 << (r.bit_length() - 4))); tabla(range(8), lambda a, b: red((a if b & 1 else 0) ^ (a << 1 if b & 2 else 0) ^ (a << 2 if b & 4 else 0)), .228, cs=[7, 0, 3, 1, 4, 5, 2, mix(0, 1, .5)], et=list("01234567"), ts=16)


@d("ideal")
def _():
    cam(1); cuad(12, 7, lambda k, i, j: 0 if (k % 12 + 12 * (j) + 0) % 4 == 0 else 6, .235, t=lambda k, i, j: str(k) if k % 4 == 0 else "", ts=14)


@d("dominio-de-ideales-principales")
def _():
    cam(1); X = lambda k: k * .165; seg((-2, 0), (2, 0), c=2, w=3)
    for a, s, c in ((2, 1, 3), (3, -1, 0)): [(arc(X(k + a / 2), 0, X(a / 2), 0 if s > 0 else pi, pi if s > 0 else tau, c, 4)) for k in range(-12 + 0 * a, 12, a)]
    [dot(X(k), 0, 1 if k % 6 == 0 else 2, 17 if k % 6 == 0 else 8) for k in range(-10, 11)]; tx(0, .6, "$(2)$", 34, 3); tx(0, -.6, "$(3)$", 34, 0)


@d("dominio-de-factorizacion-unica")
def _():
    cam(1.05, 0, .05); P = {"a": (0, .85, 60), "b": (-.62, .3, 6), "c": (.62, .3, 10), "d": (-.95, -.4, 2), "e": (-.35, -.4, 3), "f": (.35, -.4, 2), "g": (.95, -.4, 5)}; [seg(P[a][:2], P[b][:2], c=2, w=4) for a, b in ("ab", "ac", "bd", "be", "cf", "cg")]; [(dot(*p[:2], 3 if p[2] > 5 else 0, 44, e=2), tx(*p[:2], str(p[2]), 24, 7)) for p in P.values()]; tx(0, -.8, "$2^2\\cdot3\\cdot5$", 26, 0)


@d("ideal-primo")
def _():
    cam(1.02); cuad(11, 7, lambda k, i, j: 0 if (i * j) % 5 == 0 else 6, .24, t=lambda k, i, j: str(i * j) if (i * j) % 5 == 0 else "", ts=12, forma="q")


@d("ideal-maximal")
def _():
    cam(1); conj(0, 0, 1.4, .92, 3, .2, 4.5); conj(0, -.1, 1.02, .68, 0, .4, 4.5); conj(-.35, -.22, .42, .3, 1, .4, 3); conj(.42, -.1, .4, .34, 4, .4, 3); tx(0, .4, "$\\mathfrak{m}$", 34, 0); tx(0, .75, "$R$", 28)


@d("teorema-de-krull")
def _():
    cam(1.03, 0, -.02); [conj(0, -.55 + r * .62, r * 1.45, r * .95, (1, 0, 4, 5, 3)[i], .18, 3.5) for i, r in enumerate((.2, .38, .56, .74, .93))]; arr((0, -.5), (0, .66), 2, 5, hs=20); tx(.17, .74, "$\\mathfrak{m}$", 28)


@d("anillo-noetheriano")
def _():
    cam(1); X, w = -1.35, .27; H = [.25, .5, .72, .95, 1.15, 1.15, 1.15, 1.15, 1.15, 1.15]; [rect(X + i * w + .02, -.65, X + (i + 1) * w - .02, -.65 + h, 3 if i < 4 else 0, .75, 0) for i, h in enumerate(H)]; seg((X + 4 * w, .5), (X + 10 * w, .5), c=1, w=5); seg((-1.45, -.65), (1.45, -.65), c=2, w=3); tx(.55, .72, "$I_n=I_{n+1}$", 24, 1)


@d("anillo-cociente")
def _():
    cam(1); cs = (0, 1, 3, 4); cuad(8, 8, lambda k, i, j: cs[(i % 2) + 2 * (j % 2)], .18, -.75, 0, "q"); flecha(.1, .5, 0, 2); cuad(2, 2, lambda k, i, j: cs[i + 2 * j], .42, 1.05, 0, "q")


@d("localizacion")
def _():
    cam(1, 0, .42); X = lambda v: v * 1.3; seg((-2, -.4), (2, -.4), c=2, w=3); from math import gcd
    for q in range(1, 13): [seg((X(p / q), -.4), (X(p / q), -.4 + 1.25 / q ** .75), c=(0, 3, 1, 4, 5)[(q - 1) % 5], w=max(1.5, 6 - .45 * q)) for p in range(-q * 2, 2 * q + 1) if gcd(p, q) == 1]


@d("modulo")
def _():
    cam(1); u, v = A2(.42, .08), A2(.12, .4); P = {(i, j): i * u + j * v for i in range(-5, 6) for j in range(-4, 5)}; [dot(*p, 3, 8) for p in P.values()]; s = [(i, j) for i, j in P if (i + j) % 2 == 0 and (i - j) % 4 == 0]; [dot(*P[k], 0, 14) for k in s]; a, b = P[(1, 1)], P[(2, -2)]; a, b = P[(2, 2)], P[(2, -2)]; arr((0, 0), a, 1, 6, hs=20); arr((0, 0), b, 4, 6, hs=20); dot(0, 0, 2, 13)


@d("lema-de-nakayama")
def _():
    cam(1); [conj(0, 0, 1.35 * k ** i, .88 * k ** i, (3, 5, 1, 0)[i % 4], .16, 4 * .9 ** i) for k in (.72,) for i in range(11)]; dot(0, 0, 2, 11); tx(1.2, .75, "$M$", 30, 3)


@d("teorema-pequeno-de-wedderburn")
def _():
    cam(1.02); P = aro(7, .8); [seg(P[i], P[(i + k) % 7], P[(i + k) % 7], c=c, w=3) for k, c in ((1, 0), (2, 3), (3, 1)) for i in range(7)]; [dot(*p, 2, 20) for p in P]; dot(0, 0, 4, 24, e=2)


@d("teorema-de-wedderburn-artin")
def _():
    cam(1.04); x = 0; s = .145; n = 13; mat(np.zeros((n, n), int), lambda *_: "", s, cs=lambda i, j, v: next((c for a, b, c in ((0, 5, 0), (5, 8, 1), (8, 12, 3), (12, 13, 4)) if a <= i < b and a <= j < b), 7), al=.85, paren=1)


# ---------------------------------------------------------------- Galois y cuerpos

@d("teorema-fundamental-de-la-teoria-de-galois")
def _():
    cam(1.04)
    for x, t, inv, c in ((-.85, ("L", "K_1", "K_2", "K_3", "K"), 0, 3), (.85, ("1", "H_1", "H_2", "H_3", "G"), 1, 0)):
        P = [(x, .78), (x - .42, .0), (x, 0), (x + .42, 0), (x, -.78)]; [seg(P[0], P[i], P[4], c=c, w=4) for i in (1, 2, 3)]; [(dot(*p, c, 34, e=2), tx(*p, f"${q}$", 17, 7)) for p, q in zip(P, t)]
    [arr((-.32, y), (.32, y), 1, 3, hs=14) if i % 2 else arr((.32, y), (-.32, y), 1, 3, hs=14) for i, y in enumerate((.78, 0, -.78))]


@d("grupo-de-galois")
def _():
    cam(1.06); ejes(); z = [.9 * exp(1j * (tau * k / 4 + pi / 4)) for k in range(4)]; circ(0, 0, .9, 3, .06, 2); P = [(q.real, q.imag) for q in z]; [dot(*p, 0, 20, e=2) for p in P]; [arr(A2(*P[i]) * .93, A2(*P[(i + 1) % 4]) * .93, 1, 4.5, cv=.25, hs=18) for i in range(4)]; [arr(A2(*P[a]) * .8, A2(*P[b]) * .8, 4, 3, hs=14) for a, b in ((0, 2), (2, 0))]


@d("teorema-de-abel-ruffini")
def _():
    cam(1.06); p = aro(5, .82, y=-.03); [seg(p[i], p[j], c=(0, 3)[(j - i) in (2, 3)], w=3.5) for i in range(5) for j in range(i)]; [dot(*q, CG[i], 25, e=2) for i, q in enumerate(p)]; seg((-1.3, -.75), (1.3, .8), c=1, w=9, a=.85, z=7)


@d("problema-inverso-de-galois")
def _():
    cam(1); circ(-.9, 0, .5, 0, .5, 5); tx(-.9, 0, "$G$", 48); seg((.95, -.68), (.95, .68), c=3, w=6); dot(.95, .68, 3, 24); dot(.95, -.68, 3, 24); tx(1.25, .68, "$K$", 32, 3); tx(1.25, -.68, "$\\mathbb{Q}$", 32, 3); arr((-.28, 0), (.65, 0), 1, 5, hs=22); tx(.18, .28, "?", 48, 1)


@d("extension-de-cuerpos")
def _():
    cam(1.05); [conj(0, y, a, b, c, .25, 4.5) for y, a, b, c in ((0, 1.45, .95, 3), (-.15, .98, .66, 4), (-.3, .52, .36, 0))]; tx(0, -.3, "$\\mathbb{Q}$", 32); tx(0, .24, "$\\mathbb{R}$", 30, 4); tx(0, .72, "$\\mathbb{C}$", 30, 3)


@d("teorema-del-elemento-primitivo")
def _():
    cam(1.05); P = {"L": (0, .75), "a": (-.95, 0), "b": (0, 0), "c": (.95, 0), "Q": (0, -.75)}; [seg(P["L"], P[k], P["Q"], c=3, w=4) for k in "abc"]
    for k, t, c, w in (("L", "$\\mathbb{Q}(\\sqrt{2}+\\sqrt{3})$", 0, .72), ("a", "$\\mathbb{Q}(\\sqrt{2})$", 3, .36), ("b", "$\\mathbb{Q}(\\sqrt{6})$", 3, .36), ("c", "$\\mathbb{Q}(\\sqrt{3})$", 3, .36), ("Q", "$\\mathbb{Q}$", 1, .2)): x, y = P[k]; rect(x - w, y - .15, x + w, y + .15, c, .95, 2.5, z=5, e=2); tx(x, y, t, 19, 7)


@d("teorema-de-luroth")
def _():
    cam(1.02); t = lin(-40, 40, 8000); ln(1.0 * (1 - t * t) / (1 + t * t) - .75, .75 * 2 * t / (1 + t * t) * 1.0, 0, 5.5); seg((1.05, -1.2), (1.05, 1.2), c=3, w=4.5)
    for q in (-.85, -.4, .0, .4, .85): O = A2(-1.75, 0); p = A2(1.05, q); d_ = p - O; k = -2 * ((O + (.75, 0)) @ (d_ * (1, 1 / .5625))) / (d_ @ (d_ * (1, 1 / .5625))); e = O + k * d_; seg(O, p, c=2, w=1.8, s="--"); dot(*e, 1, 12); dot(*p, 3, 12)
    dot(-1.75, 0, 2, 14)


# ---------------------------------------------------------------- álgebras, representaciones, Lie

@d("cuaterniones")
def _():
    ver(38, 22, .85, 0, -.12); [s3arr((0, 0, 0), v * 1.05, c, .04) for v, c in zip(np.eye(3), (1, 4, 3))]; [tx(*p3(*(v * 1.22)), f"${t}$", 30, c) for v, c, t in zip(np.eye(3), (1, 4, 3), "ijk")]
    for a, b, c in ((0, 1, 0), (1, 2, 0), (2, 0, 0)): q = [(cos(t) * np.eye(3)[a] + sin(t) * np.eye(3)[b]) * .72 for t in lin(.15, pi / 2 - .3, 50)]; cur(q, .022, c); s3arr(q[-2], q[-2] + (q[-1] - q[-2]) / np.linalg.norm(q[-1] - q[-2]) * .17, c, .026)


@d("octoniones")
def _():
    cam(1.06, 0, .22); p = [A2(*q) for q in aro(3, 1.0, y=0)]; m = [(p[i] + p[(i + 1) % 3]) / 2 for i in range(3)]; o = sum(p) / 3; [seg(p[i], p[(i + 1) % 3], c=3, w=5) for i in range(3)]; [seg(p[i], m[(i + 1) % 3], c=4, w=5) for i in range(3)]; circ(*o, .5, 0, 0, 5); Q = p + m + [o]; [(dot(*q, 1, 34, e=2), tx(*q, f"$e_{i + 1}$", 17, 7)) for i, q in enumerate(Q)]


@d("teorema-de-frobenius-sobre-algebras-de-division")
def _():
    cam(1); seg((-1.5, 0), (-.85, 0), c=3, w=5); dot(-1.18, 0, 2, 11); tx(-1.18, -.75, "$\\mathbb{R}$", 34, 3); rect(-.4, -.35, .3, .35, 0, .45, 4); seg((-.05, -.35), (-.05, .35), c=2, w=2.5); seg((-.4, 0), (.3, 0), c=2, w=2.5); tx(-.05, -.75, "$\\mathbb{C}$", 34, 0); q = np.array([(-.3, -.3), (.3, -.3), (.3, .3), (-.3, .3)]); a, b = q + (1.0, -.08), q + (1.22, .12); poly(a, 1, .3, 3.5); poly(b, 1, .3, 3.5); [seg(u, v, c=1, w=3.5) for u, v in zip(a, b)]; tx(1.1, -.75, "$\\mathbb{H}$", 34, 1)


def _roots(R, P=None, h=1.06, arr_=1, c=None):
    cam(h)
    for r in R: n = np.hypot(*r); arr((0, 0), r, c(r) if c else 0, 5.5, hs=20)
    dot(0, 0, 2, 13)


@d("sistema-de-raices")
def _():
    cam(1.08); [seg(-2 * A2(cos(a), sin(a)), 2 * A2(cos(a), sin(a)), c=3, w=1.5, a=.5, s="--") for a in np.arange(6) * pi / 6]; [arr((0, 0), r * A2(cos(a), sin(a)), c, 5.5, hs=18) for r, o, c in ((.95, pi / 6, 1), (.95 / sqrt(3), 0, 0)) for a in o + np.arange(6) * pi / 3]; dot(0, 0, 2, 13)


@d("diagrama-de-dynkin")
def _():
    cam(1.05); s = .34
    def linea(x, y, n, c, r=None):
        seg((x, y), (x + (n - 1) * s, y), c=2, w=4)
        if r is not None: seg((x + r * s, y), (x + r * s, y + s), c=2, w=4); dot(x + r * s, y + s, c, 20)
        [dot(x + i * s, y, c, 20) for i in range(n)]
    linea(-1.35, .62, 4, 3); tx(.02, .62, "$A_4$", 22); linea(-1.19, -.72, 7, 0, 4); tx(1.22, -.72, "$E_8$", 26, 0); linea(-1.35, .02, 3, 1); seg((-.67, .02), (-.35, .22), c=2, w=4); seg((-.67, .02), (-.35, -.18), c=2, w=4); dot(-.67, .02, 1, 20); dot(-.35, .22, 1, 20); dot(-.35, -.18, 1, 20); tx(-.02, .02, "$D_5$", 22, 1)
    [seg((.62, y), (.96, y), c=2, w=3) for y in (.56, .62, .68)]; dot(.62, .62, 4, 20); dot(.96, .62, 4, 20); tx(1.28, .62, "$G_2$", 22, 4); [seg((.62, y), (.96, y), c=2, w=3) for y in (-.01, .05)]; seg((.28, .02), (.62, .02), c=2, w=4); seg((.96, .02), (1.3, .02), c=2, w=4); [dot(x, .02, 5, 20) for x in (.28, .62, .96, 1.3)]


@d("grupo-e8")
def _():
    from geometria2 import D as G
    G["empaquetamiento-de-esferas-en-dimension-8"]()


@d("grupo-de-lie")
def _():
    ver(32, 30, .82); esf(.85, 5, malla=(18, 12)); p = S(pi / 2 * .62, .6, .86); u = A2(-sin(.6), cos(.6), 0); v = np.cross(p, u) / np.linalg.norm(p); pl(p * 1.01, u * .62, v * .62, 3, .5, (5, 5)); s3arr(p * 1.02, p * 1.02 + u * .55, 0, .03); cur([(lambda q: q / np.linalg.norm(q) * .875)(p * cos(t) + u * .86 * sin(t)) for t in lin(0, 1.5, 70)], .03, 0); bola(p * 1.02, .06, 1); tx(*(A2(*p3(*(p * 1.0 + u * .7 + v * .75))) + (.22, .02)), "$\\mathfrak{g}$", 32, 3)


@d("algebra-de-lie")
def _():
    ver(38, 20, .9, 0, -.15); a, b = A2(1.0, .0, .0), A2(.25, .95, 0); pl((a + b) / 2, a / 2, b / 2, 3, .5, (4, 4)); s3arr((0, 0, 0), a, 1, .035); s3arr((0, 0, 0), b, 4, .035); s3arr((0, 0, 0), (0, 0, .95), 0, .04); tx(*p3(*(a * 1.18)), "$x$", 28, 1); tx(*p3(*(b * 1.15)), "$y$", 28, 4); tx(*(A2(*p3(0, 0, .98)) + (.3, 0)), "$[x,y]$", 28, 0); t = lin(.0, 5.2, 60); cur([(.2 * cos(q), .2 * sin(q), .42) for q in t], .018, 2)


@d("cuaterniones-de-hurwitz")
def _():
    ver(30, 18, .72); V4 = [A2(*[(1 if i == k else 0) * s for i in range(4)]) for k in range(4) for s in (1, -1)] + [A2(*s) / 2 for s in product((1, -1), repeat=4)]; a = .5; R = np.eye(4); R[0, 0] = R[3, 3] = cos(a); R[0, 3] = -sin(a); R[3, 0] = sin(a); b = .35; Q = np.eye(4); Q[1, 1] = Q[3, 3] = cos(b); Q[1, 3] = -sin(b); Q[3, 1] = sin(b); V4 = np.array(V4); W = V4 @ R.T @ Q.T; P = W[:, :3] * (2.2 / (2.5 - W[:, 3]))[:, None]
    [s3seg(P[i], P[j], .013, 3 if (i < 8) == (j < 8) else 4) for i in range(24) for j in range(i) if abs(np.linalg.norm(V4[i] - V4[j]) - 1) < 1e-6]; [bola(p, .06, 0 if i < 8 else 1) for i, p in enumerate(P)]


@d("representacion-de-un-grupo")
def _():
    cam(1.02); p = [A2(*q) for q in aro(3, .42, x=-1.05)]; poly(p, 0, .4, 4.5); [dot(*q, 1, 14) for q in p]; arc(-1.05, 0, .6, .5, 1.9, 2, 4); arr((-1.05 + .6 * cos(1.9), .6 * sin(1.9)), (-1.05 + .6 * cos(2.05), .6 * sin(2.05)), 2, 4, hs=15); flecha(-.42, .08, 0, 2, "$\\rho$", ts=30); mat([["$0$", "$-1$"], ["$1$", "$-1$"]], None, .5, .9, 0, lambda i, j, v: (3, 1, 4, 5)[2 * i + j], 28, paren=1)


@d("lema-de-schur")
def _():
    cam(1); mat([["$\\lambda$" if i == j else "0" for j in range(5)] for i in range(5)], None, .33, 0, 0, lambda i, j, v: 0 if i == j else 6, 22, al=.75, paren=1)


@d("teorema-de-maschke")
def _():
    cam(1.04); B = [(0, 3, 0), (3, 5, 1), (5, 9, 3), (9, 10, 4)]; mat(np.zeros((10, 10), int), lambda *_: "", .18, cs=lambda i, j, v: next((c for a, b, c in B if a <= i < b and a <= j < b), 7), paren=1); [tx(1.25, .9 - .18 * (a + b) / 2, f"$V_{k + 1}$", 24, c) for k, (a, b, c) in enumerate(B)]


@d("caracter-de-un-grupo")
def _():
    cam(1); M = [["1", "1", "1"], ["1", "−1", "1"], ["2", "0", "−1"]]; mat(M, None, .42, .25, -.18, lambda i, j, v: 0 if j == 0 else 1 if v.startswith("−") else 6 if v == "0" else 3, 28); [tx(.25 + (j - 1) * .42, .65, t, 22) for j, t in enumerate(("$e$", "$(12)$", "$(123)$"))]; [tx(-.65, .24 - .42 * i, f"$\\chi_{i + 1}$", 28) for i in range(3)]


@d("algebra-de-clifford")
def _():
    ver(38, 24, .54, 0, -.02); a = np.radians(38); D3 = lambda y, z=0: A2(-sin(a) * y, cos(a) * y, z); o = D3(-2.0); bola(o, .13, 0); o = D3(-.95) - (0, 0, .25); [s3arr(o, o + .7 * v, c, .03) for v, c in zip(np.eye(3), (1, 4, 3))]; o = D3(.55) - (0, 0, .3); E = np.eye(3) * .72; [cara([o, o + E[i], o + E[i] + E[j], o + E[j]], c, .75, 2, .014) for i, j, c in ((0, 1, 1), (1, 2, 4), (0, 2, 3))]; poliedro(np.array(solidos(6)) * .62 + D3(2.1), (0,), rb=.018); [tx(p3(*D3(y))[0], -.78, t, 20) for y, t in ((-2.0, "1"), (-.85, "$e_i$"), (.65, "$e_ie_j$"), (2.1, "$e_1e_2e_3$"))]


@d("producto-exterior")
def _():
    cam(1, .1, .05); o, u, v = A2(-1.0, -.6), A2(1.5, .25), A2(.45, 1.05); poly([o, o + u, o + u + v, o + v], 0, .45, 0); seg(o + u, o + u + v, o + v, c=2, w=2.5, s="--"); arr(o, o + u, 1, 7, hs=22); arr(o, o + v, 3, 7, hs=22); c = o + (u + v) / 2; arc(*c, .25, -.2, 4.6, 2, 5); arr((c[0] + .25 * cos(4.6), c[1] + .25 * sin(4.6)), (c[0] + .25 * cos(4.9), c[1] + .25 * sin(4.9)), 2, 5, hs=18); tx(-.15, -.68, "$u$", 30, 1); tx(-1.0, .05, "$v$", 30, 3)


@d("producto-tensorial")
def _():
    cam(1.02); u, v = [.3, .6, 1, .5, .8], [1, .4, .7, .25]; s = .3; x0, y0 = -.45, .35
    for j, a in enumerate(u): rect(x0 + j * s, y0 + .12, x0 + j * s + s * .9, y0 + .12 + s * .9, 1, .2 + .75 * a, 0)
    for i, b in enumerate(v):
        rect(x0 - .12 - s * .9, y0 - (i + 1) * s, x0 - .12, y0 - i * s - s * .1, 3, .2 + .75 * b, 0)
        for j, a in enumerate(u): rect(x0 + j * s, y0 - (i + 1) * s, x0 + j * s + s * .9, y0 - i * s - s * .1, 0, .1 + .88 * a * b, 0)
    tx(x0 - .28, y0 + .26, "$\\otimes$", 26); tx(x0 + 2.5 * s, y0 + .58, "$v$", 26, 1); tx(x0 - .6, y0 - 2 * s, "$w$", 26, 3)


@d("tensor")
def _():
    ver(32, 24, .62); n = 3; s = .56; r = np.random.default_rng(2)
    for i in range(n):
        for j in range(n):
            for k in range(n): o = (A2(i, j, k) - 1) * s; poliedro(np.array(solidos(6)) * .36 + o, (mix(3, 1, r.uniform()) if r.uniform() < .6 else mix(0, 5, r.uniform()),), rb=.01)


# ---------------------------------------------------------------- categorías

@d("categoria")
def _():
    cam(1); diag({"A": (-1, -.5), "B": (0, .55), "C": (1, -.5)}, [("A", "B", "f", 0), ("B", "C", "g", 3), ("A", "C", "g\\circ f", 1, 0, -.2)], 42, 30, w=5, r=.2)


@d("funtor")
def _():
    cam(1.02); conj(-.88, 0, .58, .85, 3, .15, 3.5); conj(.88, 0, .58, .85, 0, .15, 3.5); P = [(-.88, .52), (-1.15, -.35), (-.6, -.35)]; Q = [(x + 1.76, y) for x, y in P]
    for R, c in ((P, 3), (Q, 0)): [arr(A2(*a) + .17 * (A2(*b) - a), A2(*b) - .17 * (A2(*b) - a), c, 4.5, hs=15) for a, b in ((R[0], R[1]), (R[1], R[2]), (R[0], R[2]))]; [dot(*p, 1, 16) for p in R]
    [arr(A2(*p) + (.12, 0), A2(*q) - (.12, 0), 2, 2.2, hs=12, a=.7) for p, q in zip(P, Q)]; tx(0, .72, "$F$", 36)


@d("transformacion-natural")
def _():
    cam(1.04); diag({"F(X)": (-.95, .6), "F(Y)": (.95, .6), "G(X)": (-.95, -.6), "G(Y)": (.95, -.6)}, [("F(X)", "F(Y)", "F(f)", 3), ("G(X)", "G(Y)", "G(f)", 3, 0, -.2), ("F(X)", "G(X)", "\\eta_X", 0, -.22, 0), ("F(Y)", "G(Y)", "\\eta_Y", 0, .22, 0)], 28, 24, w=4.5, r=.28)


@d("funtor-adjunto")
def _():
    cam(1); circ(-.95, 0, .42, 3, .35, 5); circ(.95, 0, .42, 0, .35, 5); tx(-.95, 0, "$\\mathcal{C}$", 44); tx(.95, 0, "$\\mathcal{D}$", 44); arr((-.6, .38), (.6, .38), 3, 5.5, cv=-.28, hs=22); arr((.6, -.38), (-.6, -.38), 0, 5.5, cv=-.28, hs=22); tx(0, .76, "$F$", 32, 3); tx(0, -.76, "$G$", 32, 0); tx(0, 0, "$\\dashv$", 40, 1)


@d("lema-de-yoneda")
def _():
    cam(1.06); dot(0, 0, 0, 46, e=2); tx(0, 0, "$A$", 30, 7); p = aro(7, .88); [arr(A2(*q) * .8, A2(*q) * .26, (3, 1, 4, 5)[i % 4], 4.5, hs=17) for i, q in enumerate(p)]; [dot(*q, (3, 1, 4, 5)[i % 4], 20) for i, q in enumerate(p)]; [arr(A2(*p[i]) + .2 * (A2(*p[(i + 1) % 7]) - p[i]), A2(*p[i]) + .8 * (A2(*p[(i + 1) % 7]) - p[i]), 2, 2, hs=11, a=.6) for i in range(7)]


@d("sucesion-exacta")
def _():
    cam(1); X = (-.95, 0, .95); B = ((.4, 3), (.75, 4), (.35, 0)); [conj(x, 0, .3, h, c, .3, 4) for x, (h, c) in zip(X, B)]; poly([(-.95, .4), (0, .4), (0, -.4), (-.95, -.4)], 3, .25, 0, z=1); conj(0, 0, .22, .4, 3, .65, 3); poly([(0, .75), (.95, .35), (.95, -.35), (0, -.75)], 0, .15, 0, z=1); seg((0, .4), (.95, 0), (0, -.4), c=2, w=2, s="--"); dot(.95, 0, 2, 13); [tx(x, -.92, f"${t}$", 28, c) for x, t, (h, c) in zip(X, "ABC", B)]; [tx(x, 0, "0", 28) for x in (-1.5, 1.5)]


# ---------------------------------------------------------------- álgebra lineal: vectores

@d("espacio-vectorial")
def _():
    cam(1, .3, .25); grid(.25); u, v = A2(1.1, .2), A2(.2, .8); poly([(0, 0), u, u + v, v], 5, .22, 0); seg(u, u + v, v, c=2, w=2.5, s="--"); arr((0, 0), u, 3, 6.5, hs=22); arr((0, 0), v, 1, 6.5, hs=22); arr((0, 0), u + v, 0, 7.5, hs=24); dot(0, 0, 2, 13)


@d("regla-del-paralelogramo")
def _():
    cam(1, .1, .0); o, u, v = A2(-1.05, -.6), A2(1.55, .2), A2(.6, .95); poly([o, o + u, o + u + v, o + v], 3, .2, 0); arr(o, o + u, 1, 6, hs=20); arr(o, o + v, 4, 6, hs=20); arr(o + v, o + u + v, 1, 3, hs=14, a=.6); arr(o + u, o + u + v, 4, 3, hs=14, a=.6); arr(o, o + u + v, 0, 8, hs=26); tx(*(o + u / 2 + (.05, -.18)), "$\\vec u$", 28, 1); tx(*(o + v / 2 + (-.2, .05)), "$\\vec v$", 28, 4); tx(*(o + u + v + (.16, .12)), "$C$", 24); tx(*(o - (.13, .08)), "$O$", 24)


@d("combinacion-lineal")
def _():
    cam(1, .45, .35); u, v = A2(.42, .12), A2(.1, .36); [(seg(u * k - 8 * v, u * k + 8 * v, c=3, w=1.5, a=.5), seg(v * k - 8 * u, v * k + 8 * u, c=3, w=1.5, a=.5)) for k in range(-8, 9)]; [arr(u * i, u * (i + 1), 1, 5.5, hs=17) for i in range(3)]; [arr(3 * u + v * i, 3 * u + v * (i + 1), 4, 5.5, hs=17) for i in range(2)]; arr((0, 0), 3 * u + 2 * v, 0, 7, hs=24); dot(0, 0, 2, 13); tx(.5, -.12, "$3v_1$", 24, 1); tx(1.58, .68, "$2v_2$", 24, 4)


@d("independencia-lineal")
def _():
    ver(36, 22, .8, 0, -.15); u, v, w = A2(1.1, .1, 0), A2(.2, 1.1, 0), A2(.25, .3, 1.0); sur(lambda a, b: (a, b, 0 * a), (-.55, 1.25), (-.55, 1.25), 3, 500, 500, .5, (6, 6)); [s3arr((0, 0, 0), q, c, .036) for q, c in ((u, 1), (v, 4), (w, 0))]; bola((0, 0, 0), .06, 2)


@d("base")
def _():
    ver(36, 22, .85, 0, -.18); from itertools import product as pr; E = np.array([(.95, .0, 0), (.15, .95, 0), (.2, .15, .95)]); V_ = {s: np.array(s) @ E for s in pr((0, 1), repeat=3)}; [s3seg(V_[a], V_[b], .012, 2) for a in V_ for b in V_ if sum(abs(i - j) for i, j in zip(a, b)) == 1 and a < b]; [s3arr((0, 0, 0), e, c, .036) for e, c in zip(E, (1, 4, 3))]; bola(E.sum(0), .07, 0); s3arr((0, 0, 0), E.sum(0) * .97, 0, .02)


@d("dimension")
def _():
    cam(1); dot(-1.38, 0, 0, 20); seg((-1.05, 0), (-.5, 0), c=1, w=7); rect(-.2, -.28, .36, .28, 3, .6, 5); q = np.array([(-.28, -.28), (.28, -.28), (.28, .28), (-.28, .28)]); a, b = q + (.98, -.08), q + (1.2, .14); poly(b, 4, .35, 4); [seg(u, v, c=4, w=4) for u, v in zip(a, b)]; poly(a, 4, .5, 4); [tx(x, -.65, t, 34) for x, t in ((-1.38, "0"), (-.78, "1"), (.08, "2"), (1.08, "3"))]


@d("subespacio-vectorial")
def _():
    ver(35, 22, .78); ejes3(1.15, .012, 0, neg=1); n = A2(-.35, .3, 1); n /= np.linalg.norm(n); u = np.cross(n, (0, 1, 0)); u /= np.linalg.norm(u); v = np.cross(n, u); pl((0, 0, 0), u * 1.1, v * 1.1, 0, .6, (8, 8)); s3arr((0, 0, 0), .8 * u + .1 * v, 1, .034); s3arr((0, 0, 0), .1 * u - .85 * v, 4, .034); bola((0, 0, 0), .07, 2)


@d("espacio-cociente")
def _():
    ver(35, 24, .8, 0, 0); [pl((0, 0, z), (1, 0, .0), (0, 1, .0), c, .55, (4, 4)) for z, c in ((-.72, 3), (-.24, 4), (.24, 0), (.72, 1))]; s3seg((0, 0, -1.1), (0, 0, 1.1), .02, 2); [bola((0, 0, z), .07, c) for z, c in ((-.72, 3), (-.24, 4), (.24, 0), (.72, 1))]


@d("suma-directa")
def _():
    ver(35, 22, .85, 0, -.15); pl((0, 0, 0), (1.05, 0, 0), (0, 1.05, 0), 3, .55, (6, 6)); s3seg((-.1, -.15, -.5), (.2, .3, 1.15), .03, 1); p = A2(.6, .5, 0); q = A2(.15, .225, .825); s3arr((0, 0, 0), p, 4, .03); s3arr((0, 0, 0), q, 1, .036); s3arr((0, 0, 0), p + q, 0, .036); s3seg(p, p + q, .01, 2); s3seg(q, p + q, .01, 2); tx(*p3(-1.1, 1.0, .12), "$U$", 28, 3); tx(*(A2(*p3(.2, .3, 1.15)) + (-.15, 0)), "$W$", 28, 1)


@d("ortogonalidad")
def _():
    cam(1, .1, .1); grid(.25); o = A2(-.5, -.45); u, v = A2(1.5, .4), A2(-.35, 1.3125) * .85; arr(o, o + u, 3, 7.5, hs=26); arr(o, o + v, 1, 7.5, hs=26); recto(o, o + u, o + v, .22, 0, 4); dot(*o, 2, 13); tx(*(o + u + (.13, .12)), "$u$", 32, 3); tx(*(o + v + (.16, .02)), "$v$", 32, 1)


@d("base-ortonormal")
def _():
    ver(38, 24, .85, 0, -.2); [s3arr((0, 0, 0), e * 1.1, c, .042) for e, c in zip(np.eye(3), (1, 4, 0))]; [cur([np.eye(3)[a] * .24 + np.eye(3)[b] * t for t in (0, .12, .24)] + [np.eye(3)[b] * .24 + np.eye(3)[a] * t for t in (.12, .0)], .012, 2) for a, b in ((0, 1), (1, 2), (0, 2))]; [tx(*p3(*(e * 1.28)), f"$e_{i + 1}$", 28, c) for i, (e, c) in enumerate(zip(np.eye(3), (1, 4, 0)))]; esf(1.0, 3, a=.16, malla=(16, 10))


@d("proceso-de-gram-schmidt")
def _():
    cam(1, .12, .12); grid(.25); o = A2(-.95, -.5); u, v = A2(1.85, 0), A2(1.15, 1.2); p = A2(1.15, 0); arr(o, o + u, 3, 6.5, hs=22); arr(o, o + v, 2, 5, hs=20, a=.8); arr(o, o + (0, 1.2), 0, 7, hs=24); seg(o + v, o + p, c=1, w=3.5, s="--"); seg(o + v, o + (0, 1.2), c=1, w=3.5, s="--"); recto(o, o + u, o + (0, 1), .16, 0, 3.5); tx(*(o + v + (.17, .05)), "$v_2$", 26); tx(*(o + u + (0, -.17)), "$u_1$", 26, 3); tx(*(o + (-.2, 1.1)), "$u_2$", 26, 0)


# ---------------------------------------------------------------- álgebra lineal: aplicaciones

@d("aplicacion-lineal")
def _():
    cam(1.02); lin2(np.eye(2), 9, .28, 6, 1.5, .45, 0); lin2([[1.3, .7], [.25, 1.15]], 9, .28, 3, 2.2, .85, 1, k=1.8)


@d("determinante")
def _():
    cam(1, .42, .35); grid(.25); u, v = A2(1.25, .3), A2(.45, 1.0); poly([(0, 0), u, u + v, v], 0, .55, 0); seg(u, u + v, v, c=2, w=3); arr((0, 0), u, 1, 6.5, hs=22); arr((0, 0), v, 4, 6.5, hs=22); tx(*((u + v) / 2), "$ad-bc$", 30); tx(1.5, .2, "$(a,b)$", 18, 1); tx(.3, 1.14, "$(c,d)$", 18, 4)


@d("determinante-de-un-producto")
def _():
    cam(1); P = (((1, 0), (0, 1), -1.35, 3, .5), ((1.25, .15), (.2, .85), -.5, 0, .55), ((1.5, .35), (.2, 1.35), .42, 1, .62)); [poly([(x, -.42), (x + a[0] * s, -.42 + a[1] * s), (x + (a[0] + b[0]) * s, -.42 + (a[1] + b[1]) * s), (x + b[0] * s, -.42 + b[1] * s)], c, .6, 4) for a, b, x, c, s in P]; arr((-.95, -.62), (-.4, -.62), 2, 3.5, cv=.4, hs=15); arr((.1, -.62), (.65, -.62), 2, 3.5, cv=.4, hs=15); tx(-.68, -.87, "$A$", 26); tx(.38, -.87, "$B$", 26)


@d("autovalores-y-autovectores")
def _():
    cam(1); M = np.array([[1.5, .5], [.5, 1.5]]); w = [(1, 1), (1, -1)]; [seg(-3 * A2(*q), 3 * A2(*q), c=c, w=2.5, s="--", a=.8) for q, c in zip(w, (0, 4))]
    for k in range(16): a = tau * k / 16; e = A2(cos(a), sin(a)) * .45; f = M @ e; c = 0 if k in (2, 10) else 4 if k in (6, 14) else 3; arr(e, f, c, 5 if c != 3 else 2.4, hs=18 if c != 3 else 11, a=1 if c != 3 else .8) if np.hypot(*(f - e)) > .02 else None
    circ(0, 0, .45, 2, 0, 2.5); q = np.array([M @ A2(cos(t), sin(t)) * .45 for t in T]); ln(q[:, 0], q[:, 1], 1, 4)


@d("teorema-espectral")
def _():
    cam(1.02); t = .5; R = rot(t); q = np.c_[1.35 * cos(T), .62 * sin(T)] @ R.T; poly(q, 3, .25, 5); [arr((0, 0), R @ A2(*v), c, 7, hs=24) for v, c in (((1.35, 0), 0), ((0, .62), 1))]; [seg((0, 0), -(R @ A2(*v)), c=c, w=2.5, s="--") for v, c in (((1.35, 0), 0), ((0, .62), 1))]; recto((0, 0), R @ A2(1, 0), R @ A2(0, 1), .13); tx(.75, .65, "$\\lambda_1$", 26, 0); tx(-.5, .45, "$\\lambda_2$", 26, 1)


@d("descomposicion-en-valores-singulares")
def _():
    cam(1.05); f = [np.eye(2), rot(.7), np.diag([1.45, .55]) @ rot(.7), rot(.5) @ np.diag([1.45, .55]) @ rot(.7)]
    for k, (M, x) in enumerate(zip(f, (-1.28, -.5, .33, 1.22))): s = .27; q = np.c_[cos(T), sin(T)] @ M.T * s; poly(q + (x, .0), 3, .3, 3.5); [arr((x, 0), A2(x, 0) + M @ e * s, c, 4.5, hs=14) for e, c in zip((rot(-.7) @ A2(1, 0), rot(-.7) @ A2(0, 1)), (0, 1))]
    [(arr((x - .12, .55), (x + .12, .55), 2, 3.5, hs=14), tx(x, .73, t, 24)) for x, t in ((-.89, "$V^*$"), (-.1, "$\\Sigma$"), (.8, "$U$"))]


@d("forma-canonica-de-jordan")
def _():
    cam(1.02); B = [(0, 3, 0), (3, 5, 1), (5, 6, 4)]; mat(np.zeros((6, 6), int), lambda i, j, v: f"$\\lambda_{next(k + 1 for k, (a, b, c) in enumerate(B) if a <= i < b)}$" if i == j else "1" if j == i + 1 and any(a <= i and j < b for a, b, c in B) else "", .29, cs=lambda i, j, v: next((c for a, b, c in B if a <= i < b and a <= j < b), 7), ts=20, al=.85, paren=1)


@d("forma-cuadratica")
def _():
    ver(35, 30, .72, 0, -.02); graf(lambda x, y: .55 * x * x - .45 * y * y + .3 * x * y, 1.15, malla=(14, 14))


@d("matriz-definida-positiva")
def _():
    ver(35, 30, .75, 0, -.28); f = lambda x, y: .5 * x * x + .85 * y * y + .35 * x * y; sur(lambda u, v: (lambda x, y: (x, y, 0 * u + v * v))(*(np.linalg.inv(np.linalg.cholesky([[.5, .175], [.175, .85]])).T @ np.stack([v * cos(u), v * sin(u)]).reshape(2, -1)).reshape(2, *u.shape)), (0, tau), (.001, 1.05), porz((5, 3, 4, 0, 1), 0, 1.1), 1000, 700, malla=(20, 7)); bola((0, 0, .02), .07, 2)


@d("ley-de-inercia-de-sylvester")
def _():
    ver(90, 26, .5, 0, 0)
    for y, (a, b), t, c in ((1.95, (1, 1), "$(2,0)$", 0), (0, (1, -1), "$(1,1)$", 4), (-1.95, (-1, -1), "$(0,2)$", 1)): z0 = -.45 if a + b > 0 else .45 if a + b < 0 else 0; sur(lambda u, v: (y + v * cos(u) * .75, v * sin(u) * .75, z0 + .8 * v * v * (a * cos(u) ** 2 + b * sin(u) ** 2)), (0, tau), (0, 1), c, 700, 400, malla=(16, 5)); tx(p3(y, 0, 0)[0], -.78, t, 22)


@d("teorema-de-los-circulos-de-gershgorin")
def _():
    cam(1.05); ejes(); [circ(x, 0, r, c, .25, 4) for x, r, c in ((-.85, .42, 3), (.1, .3, 4), (.85, .62, 0))]; [dot(x, 0, 2, 9) for x in (-.85, .1, .85)]; [dot(x, y, 1, 15) for x, y in ((-.72, .14), (.18, -.1), (.98, -.28))]


@d("teorema-de-perron-frobenius")
def _():
    cam(1, .6, .42); grid(.25); ejes(); M = np.array([[.8, .45], [.35, .7]]); ev = np.linalg.eig(M); v = np.abs(ev[1][:, 0]); poly([(0, 0), (3, 0), (3, 3), (0, 3)], 3, .1, 0); P = [A2(1, 0), A2(0, 1)]
    for k in range(5): poly([(0, 0), P[0] / np.hypot(*P[0]) * 3, P[1] / np.hypot(*P[1]) * 3], (3, 4, 5, 1, 0)[k], .22, 1.5); P = [M @ p for p in P]
    arr((0, 0), v / np.hypot(*v) * 1.35, 0, 8, hs=26); dot(0, 0, 2, 12)


@d("teorema-de-cayley-hamilton")
def _():
    cam(1); A = np.array([[2, 1], [1, 1]]); B = A @ A; [(mat(M, None, .27, x, 0, lambda i, j, v: c, 20, paren=1)) for M, x, c in ((B, -1.1, 0), (A, 0.04, 3), (np.eye(2, dtype=int), 1.08, 4))]; tx(-.55, 0, "$-3$", 26); tx(.56, 0, "$+$", 28); tx(1.05, .62, "$I$", 26, 4); tx(0, .62, "$A$", 26, 3); tx(-1.12, .62, "$A^2$", 26, 0); tx(0, -.72, "$=0$", 40, 1)


@d("polinomio-caracteristico")
def _():
    V(-1.2, 4.2, -2.3, 2.6, (.5, .5)); f = lambda x: .8 * (x + .4) * (x - 1.3) * (x - 3.3); F(f, w=6); [dot(x, 0, 1, 17) for x in (-.4, 1.3, 3.3)]; [tx(x + dx, .5, f"$\\lambda_{i + 1}$", 26, 1) for i, (x, dx) in enumerate(((-.4, -.35), (1.3, .35), (3.3, -.3)))]


@d("polinomio-minimo")
def _():
    cam(1); N = [["$\\lambda$" if i == j else "" for j in range(4)] for i in range(4)]; mat(N, None, .34, -.75, 0, lambda i, j, v: 0 if i == j else 6, 24, al=.7, paren=1); flecha(.1, .55, 0, 2); tx(1.05, 0, "$x-\\lambda$", 36, 1)


@d("teorema-rango-nulidad")
def _():
    cam(1); conj(-.8, 0, .58, .85, 3, .2, 4); conj(-.8, -.38, .4, .3, 1, .6, 3); conj(.9, 0, .48, .78, 0, .12, 3.5); conj(.9, .1, .34, .5, 0, .6, 3); poly([(-.8, .85), (.9, .6), (.9, -.4), (-.8, -.1)], 4, .16, 0, z=1); poly([(-.8, -.08), (.9, -.6), (-.8, -.68)], 1, .2, 0, z=1); dot(.9, -.6, 1, 14); tx(-.8, -.38, "$\\ker$", 24, 7); tx(.9, .1, "im", 24, 7); tx(.05, .82, "$T$", 30)


@d("nucleo-de-una-aplicacion-lineal")
def _():
    cam(1); conj(-.8, 0, .58, .85, 3, .2, 4); conj(-.8, 0, .28, .55, 1, .65, 3); conj(.9, 0, .48, .78, 0, .18, 4); [arr((-.8 + dx, y), (.82, y * .04), 1, 2.8, hs=13) for dx, y in ((.1, .42), (.18, .2), (.2, 0), (.18, -.2), (.1, -.42))]; [dot(-.8 + dx, y, 2, 11) for dx, y in ((.1, .42), (.18, .2), (.2, 0), (.18, -.2), (.1, -.42))]; dot(.9, 0, 2, 17); tx(1.05, -.17, "$0$", 28)


@d("rango-de-una-matriz")
def _():
    cam(1.02); r = np.random.default_rng(4); n, m = 6, 8; mat(np.zeros((n, m), int), lambda i, j, v: "1" if (i, j) in ((0, 0), (1, 2), (2, 3), (3, 6)) else "", .27, cs=lambda i, j, v: 0 if (i, j) in ((0, 0), (1, 2), (2, 3), (3, 6)) else 3 if i < 4 and j > (0, 2, 3, 6)[i] else 7, ts=20, paren=1); tx(1.42, .2, "4", 44, 0)


@d("matriz-de-cambio-de-base")
def _():
    cam(1.0, .2, .15); lin2(np.eye(2), 9, .4, 6, 1.6, .5, 1, (3, 3), 1.0); lin2([[1.1, -.45], [.45, .95]], 9, .4, 0, 1.6, .5, 1, (0, 0), 1.0); p = np.array([[1.1, -.45], [.45, .95]]) @ A2(1.5, 1) * .4; p = A2(.95, .62); dot(*p, 1, 17); tx(1.1, .75, "$v$", 28, 1); dot(0, 0, 2, 12)


@d("matriz-ortogonal")
def _():
    cam(1.02); circ(0, 0, .75, 2, 0, 2, .6); lin2(np.eye(2), 9, .3, 6, 1.4, .4, 0); lin2(rot(.6), 9, .3, 3, 2.0, .75, 1, k=2.5); recto((0, 0), rot(.6) @ A2(1, 0), rot(.6) @ A2(0, 1), .16, 0, 3.5); arc(0, 0, .4, 0, .6, 0, 4)


@d("matriz-diagonalizable")
def _():
    cam(1); r = np.random.default_rng(5); mat(r.integers(1, 9, (4, 4)), lambda *_: "", .28, -.88, 0, lambda i, j, v: (3, 4, 5, 1)[v % 4], al=.75, paren=1); flecha(-.17, .17, 0, 2); mat([[f"$\\lambda_{i + 1}$" if i == j else "" for j in range(4)] for i in range(4)], None, .28, .9, 0, lambda i, j, v: 0 if i == j else 7, 20, paren=1)


@d("exponencial-de-una-matriz")
def _():
    cam(1.02); campo(lambda x, y: .15 * x - y, lambda x, y: x + .15 * y, 3, .9, 1.4); t = lin(-9, 1.0, 600); [ln(exp(.15 * t) * cos(t + a) * .95, exp(.15 * t) * sin(t + a) * .95, c, 5) for a, c in ((0, 0), (pi, 1))]; dot(0, 0, 2, 12)


@d("matriz")
def _():
    cam(1); mat([["a", "b", "c", "d"], ["e", "f", "g", "h"], ["i", "j", "k", "l"]], lambda i, j, v: f"${v}$", .46, cs=lambda i, j, v: CG[(i + j) % 5], ts=28, paren=1)


@d("matriz-identidad")
def _():
    cam(1); mat(np.eye(5, dtype=int), None, .33, cs=lambda i, j, v: 0 if v else 7, ts=24, paren=1)


@d("traza")
def _():
    cam(1); mat([["" for j in range(5)] for i in range(5)], lambda i, j, v: f"$a_{{{i + 1}{i + 1}}}$" if i == j else "", .32, -.35, 0, lambda i, j, v: 0 if i == j else 6, 18, al=.75, paren=1); tx(1.15, 0, "$\\sum$", 54, 0); seg((-1.2, .86), (.52, -.86), c=1, w=3, s="--", a=.9)


@d("matriz-inversa")
def _():
    cam(1.02); P = (((2, 1), (1, 1)), ((1, -1), (-1, 2)), ((1, 0), (0, 1))); [mat(np.array(M), None, .36, x, 0, lambda i, j, v: c, 26, paren=1) for M, x, c in zip(P, (-1.08, 0, 1.12), (3, 1, 0))]; tx(.57, 0, "$=$", 36); [tx(x, .64, t, 26, c) for x, t, c in ((-1.08, "$A$", 3), (0.02, "$A^{-1}$", 1), (1.12, "$I$", 0))]


@d("matriz-traspuesta")
def _():
    cam(1); M = np.arange(1, 7).reshape(2, 3); cs = CG[:6]; mat(M, None, .38, -.82, 0, lambda i, j, v: cs[v - 1], 26, paren=1); mat(M.T, None, .38, .95, 0, lambda i, j, v: cs[v - 1], 26, paren=1); flecha(-.02, .38, 0, 2, "$\\top$")


def _sim(cf, tf=None, n=6, s=.29):
    cam(1.02); mat(np.zeros((n, n), int), tf or (lambda *_: ""), s, cs=cf, ts=16, paren=1)


@d("matriz-simetrica")
def _():
    _sim(lambda i, j, v: 2 if i == j else CG[(min(i, j) * 3 + max(i, j) * 2) % 5]); seg((-.95, .95), (.95, -.95), c=2, w=3.5, s="--")


@d("matriz-hermitica")
def _():
    v = {(0, 1): "1+i", (0, 2): "2i", (1, 2): "3-i"}; co = {"1+i": "1-i", "2i": "-2i", "3-i": "3+i"}; cam(1); mat(np.zeros((3, 3), int), lambda i, j, _: f"${v[(i, j)] if i < j else co[v[(j, i)]]}$" if i != j else str((2, 5, 1)[i]), .54, cs=lambda i, j, _: 2 if i == j else 0 if i < j else 3, ts=26, paren=1)


@d("matriz-triangular")
def _():
    _sim(lambda i, j, v: 0 if i == j else 3 if j > i else 7, lambda i, j, v: "0" if j < i else "")


@d("matriz-nilpotente")
def _():
    cam(1); [mat(np.zeros((4, 4), int), lambda *_: "", .14, x, 0, lambda i, j, v: c if j - i >= k else 7, al=.9, paren=1) for k, (x, c) in enumerate(((-1.16, 0), (-.39, 1), (.39, 5), (1.16, 3)), 1)]; [tx(x, -.55, t, 24) for x, t in ((-1.16, "$N$"), (-.39, "$N^2$"), (.39, "$N^3$"), (1.16, "$N^4=0$"))]


@d("matriz-de-vandermonde")
def _():
    cam(1.02); X = (1, 2, 3, 4); mat([[x ** k for k in range(4)] for x in X], None, .42, cs=lambda i, j, v: CG[j], ts=26, paren=1)


@d("producto-de-matrices")
def _():
    cam(1.12, -.02, .12); s = .3; x, y = -.42, .0
    for i in range(4):
        for k in range(3): rect(x - .16 - (3 - k) * s, y - (i - .5) * s + .0, x - .16 - (3 - k) * s + s * .9, y - (i - .5) * s + s * .9, 3, .95 if i == 1 else .35, 0)
        for j in range(4): rect(x + j * s, y - (i - .5) * s, x + j * s + s * .9, y - (i - .5) * s + s * .9, 0 if (i, j) == (1, 2) else 6, .95 if (i, j) == (1, 2) else .45, 0)
    for k in range(3):
        for j in range(4): rect(x + j * s, y + 1.6 * s + (2 - k) * s * .66 + .02, x + j * s + s * .9, y + 1.6 * s + (2 - k) * s * .66 + s * .58, 1, .95 if j == 2 else .35, 0)


@d("desarrollo-de-laplace")
def _():
    cam(1.02); mat(np.zeros((4, 4), int), lambda i, j, v: "$a_{12}$" if (i, j) == (0, 1) else "", .42, cs=lambda i, j, v: 0 if (i, j) == (0, 1) else 6 if i == 0 or j == 1 else 3, ts=24, al=.85, paren=1); seg((-.84, .63), (.84, .63), c=1, w=3.5, s="--", a=.7, z=1.9); seg((-.21, .84), (-.21, -.84), c=1, w=3.5, s="--", a=.7, z=1.9); tx(1.25, 0, "$M_{12}$", 28, 3)


@d("regla-de-sarrus")
def _():
    cam(1.02); X, Y = lin(-.95, .95, 5), (.52, 0, -.52); [seg((X[k], Y[0]), (X[k + 2], Y[2]), c=4, w=7, a=.85) for k in range(3)]; [seg((X[k + 2], Y[0]), (X[k], Y[2]), c=1, w=4, a=.85, s="--") for k in range(3)]; [(dot(X[j], Y[i], 2 if j < 3 else 6, 34, e=7), tx(X[j], Y[i], f"${'abcdefghi'[3 * i + j % 3]}$", 22, 7 if j < 3 else 2)) for i in range(3) for j in range(5)]


@d("regla-de-cramer")
def _():
    cam(1.02, .55, .42); grid(.25); u, v = A2(1.0, .2), A2(.25, .75); x, y = 1.35, .85; b = x * u + y * v; poly([(0, 0), u, u + v, v], 3, .55, 3); poly([(0, 0), b, b + v, v], 0, .3, 3); arr((0, 0), u, 1, 6, hs=20); arr((0, 0), v, 4, 6, hs=20); arr((0, 0), b, 0, 6, hs=20); tx(*(b + (.0, -.17)), "$b$", 28, 0)


@d("sistema-de-ecuaciones-lineales")
def _():
    ver(35, 20, .78); sur(lambda u, v: (u, v, .25 * u - .2 * v), (-1, 1), (-1, 1), 3, 500, 500, .6, (6, 6)); sur(lambda u, v: (u, .25 * u + .1 * v, v), (-1, 1), (-1, 1), 0, 500, 500, .6, (6, 6)); sur(lambda u, v: (-.3 * u + .1 * v, u, v), (-1, 1), (-1, 1), 4, 500, 500, .6, (6, 6)); bola((0, 0, 0), .1, 1)


@d("teorema-de-rouche-frobenius")
def _():
    cam(1.02); A_ = lambda x, p, q, c: seg((x + p[0], p[1]), (x + q[0], q[1]), c=c, w=5.5); A_(-1.05, (-.38, -.4), (.38, .5), 3); A_(-1.05, (-.38, .4), (.38, -.35), 0); dot(-1.05 - .01, .04, 1, 15); A_(0, (-.38, -.15), (.38, .6), 3); A_(0, (-.38, -.55), (.38, .2), 0); A_(1.05, (-.38, -.4), (.38, .5), 3); seg((.67, -.4), (1.43, .5), c=0, w=3, s="--"); [tx(x, -.8, t, 34, 2) for x, t in ((-1.05, "1"), (0, "0"), (1.05, "$\\infty$"))]


@d("conjetura-de-kothe")
def _():
    cam(1); conj(-.45, 0, .78, .62, 3, .35, 4.5); conj(.45, 0, .78, .62, 0, .35, 4.5); tx(-.75, 0, "$I$", 40); tx(.75, 0, "$J$", 40); tx(0, 0, "?", 60, 1); tx(0, -.85, "$I+J$", 28)


@d("grupo-lineal-general")
def _():
    cam(1.04)
    for k, (M, c) in enumerate((([[1, 0], [0, 1]], 2), ([[1, .6], [0, 1]], 3), ([[1.3, 0], [.2, .7]], 0), ([[0, 1], [1, .2]], 1), ([[.8, -.6], [.6, .8]], 4), ([[-1, .3], [.1, .8]], 5))):
        M = np.array(M) @ A2((1, 0), (0, 1)) * .4; x, y = (-1.05, 0, 1.05)[k % 3], (.5, -.5)[k // 3]; u, v = M[:, 0], M[:, 1]; o = A2(x, y) - (u + v) / 2; poly([o, o + u, o + u + v, o + v], c, .45, 3); arr(o, o + u, 1, 4.5, hs=14); arr(o, o + v, 4, 4.5, hs=14)


@d("grupo-ortogonal")
def _():
    ver(35, 22, .88, 0, -.02); esf(1, 3, a=.25, malla=(16, 10)); from scipy.spatial.transform import Rotation as Ro
    for k, a in enumerate((0, .5, 1.0)): R = Ro.from_rotvec(a * A2(.35, .25, .9)).as_matrix(); [s3arr((0, 0, 0), R[:, i] * .98, mix(c, 7, .28 * (2 - k)), .03 if k == 2 else .02) for i, c in enumerate((1, 4, 0))]
    bola((0, 0, 0), .06, 2)
