"""Probabilidad y estadística."""
from math import comb, factorial
from scipy import stats

from escenas import *
from algebra import CG, flecha
from discreta import nodo
from geometria2 import S
from numeros import ficha

RNG = np.random.default_rng
fi = stats.norm.pdf
T = lin(0, tau, 300)


def camp(x0=-3.6, x1=3.6, y1=.46, g=(1, .1), y0=-.02):
    V(x0, x1, y0, y1, g, None); seg((x0, 0), (x1, 0), c=2, w=2.5)


def dado(x, y, n, s=.28, c=2, p=7, a=0):
    """Cara de un dado con n puntos."""
    from matplotlib.patches import FancyBboxPatch
    L.ax.add_patch(FancyBboxPatch((x - s * .8, y - s * .8), 1.6 * s, 1.6 * s, boxstyle=f"round,pad={s * .2}", fc=col(c), ec=col(7), lw=2, zorder=4))
    Q = {1: [(0, 0)], 2: [(-1, 1), (1, -1)], 3: [(-1, 1), (0, 0), (1, -1)], 4: [(-1, 1), (1, 1), (-1, -1), (1, -1)], 5: [(-1, 1), (1, 1), (0, 0), (-1, -1), (1, -1)], 6: [(-1, 1), (1, 1), (-1, 0), (1, 0), (-1, -1), (1, -1)]}[n]
    [circ(x + .52 * s * i, y + .52 * s * j, .15 * s, p, 1, 0, z=5) for i, j in Q]


def carta(x, y, t, c=7, s=.24, g=0, f=2):
    R = np.array([[cos(g), sin(g)], [-sin(g), cos(g)]]); poly(np.array([(-s * .72, -s), (s * .72, -s), (s * .72, s), (-s * .72, s)]) @ R + (x, y), f, 1, 2.5, 7, z=4); tx(x, y, t, 105 * s, c, z=9, rot=np.degrees(g))


def moneda(x, y, r, t, c=0):
    circ(x, y, r, c, 1, 3, e=7, z=4); circ(x, y, r * .8, 7, 0, 2, .6, z=5); tx(x, y, t, 135 * r, 7, z=9)


def caminos(n, m, s=0, k=1.0):
    return np.cumsum(np.c_[np.zeros(n), RNG(s).normal(0, k / sqrt(m), (n, m))], 1)


# ------------------------------------------------------- distribuciones

@d("distribucion-normal")
def _():
    camp(y1=.5); area(fi, -3.6, 3.6, 0, .4); F(fi, w=6.5); seg((0, 0), (0, fi(0)), c=2, w=3, s="--"); [seg((x, 0), (x, fi(x)), c=1, w=3, s="--") for x in (-1, 1)]; arr((.06, .12), (.95, .12), 1, 3, hs=14); tx(.5, .15, "$\\sigma$", 28, 1); tx(0, .445, "$\\mu$", 28)


@d("regla-empirica")
def _():
    camp(); [area(fi, a, b, c, .75) for a, b, c in ((-3, -2, 5), (-2, -1, 3), (-1, 1, 0), (1, 2, 3), (2, 3, 5))]; F(fi, c=2, w=4.5); [seg((x, 0), (x, fi(x)), c=2, w=2) for x in (-3, -2, -1, 1, 2, 3)]; tx(0, .15, "68", 46, 7, b=True); [tx(1.45 * s, .045, "95", 22, 7, b=True) for s in (1,)]; tx(2.4, .075, "99,7", 22, 5)


@d("tipificacion")
def _():
    V(-5, 8, -.02, .46, (1, .1), None); seg((-5, 0), (8, 0), c=2, w=2.5); g = lambda x: fi(x, 4, 1.7); area(g, -2, 8, 3, .35); F(g, c=3, w=5); area(fi, -4, 4, 0, .35); F(fi, w=5.5); arr((3.3, .28), (1.2, .28), 2, 5, hs=24, cv=.3); tx(4, -.0 + .05, "$\\mu$", 26); tx(0, .05, "0", 26)


@d("distribucion-t-de-student")
def _():
    camp(-5, 5, .44); area(lambda x: stats.t.pdf(x, 1.5), -5, 5, 0, .3); F(fi, c=2, w=2.5, s="--"); [F(lambda x, v=v: stats.t.pdf(x, v), c=c, w=w) for v, c, w in ((5, 4, 4), (1.5, 0, 6))]


@d("distribucion-chi2")
def _():
    V(0, 12, -.01, .5, (1, .1), None); seg((0, 0), (12, 0), c=2, w=2.5); [(area(lambda x, k=k: stats.chi2.pdf(x, k), .02, 12, c, .18), F(lambda x, k=k: stats.chi2.pdf(x, k), .02, c=c, w=5)) for k, c in ((1, 1), (2, 5), (3, 3), (5, 4), (8, 0))]


@d("distribucion-gamma")
def _():
    V(0, 10, -.01, .42, (1, .1), None); seg((0, 0), (10, 0), c=2, w=2.5); [(area(lambda x, k=k, t=t: stats.gamma.pdf(x, k, scale=t), .01, 10, c, .22), F(lambda x, k=k, t=t: stats.gamma.pdf(x, k, scale=t), .01, c=c, w=5)) for k, t, c in ((2, 1, 1), (4, 1, 0), (9, .75, 3))]


@d("distribucion-beta")
def _():
    V(0, 1, -.05, 3.4, (.1, .5), None); [(area(lambda x, a=a, b=b: stats.beta.pdf(x, a, b), .003, .997, c, .16), F(lambda x, a=a, b=b: stats.beta.pdf(x, a, b), .003, .997, c=c, w=5)) for a, b, c in ((.5, .5, 1), (2, 5, 3), (5, 2, 4), (6, 6, 0), (1, 1, 2))]


@d("distribucion-de-cauchy")
def _():
    camp(-7, 7, .42); f = stats.cauchy.pdf; area(f, -7, 7, 0, .25); area(f, 2.5, 7, 1, .65); area(f, -7, -2.5, 1, .65); F(fi, c=2, w=2.5, s="--"); F(f, w=6)


@d("distribucion-de-pareto")
def _():
    V(0, 8, -.02, 1.3, (1, .2), None); seg((0, 0), (8, 0), c=2, w=2.5); f = lambda x: 1.16 / x ** 2.16; X = np.arange(1, 8, .42); [rect(x, 0, x + .37, f(x), 0 if x < 1.6 else 3, .85, 0) for x in X]; F(f, 1, 8, 1, 5)


@d("distribucion-exponencial")
def _():
    V(0, 5, -.03, 1.6, (.5, .2), None); seg((0, 0), (5, 0), c=2, w=2.5); [(area(lambda x, l=l: l * exp(-l * x), 0, 5, c, .2), F(lambda x, l=l: l * exp(-l * x), 0, 5, c, 5.5)) for l, c in ((.5, 3), (1, 4), (1.5, 0))]


@d("distribucion-uniforme")
def _():
    camp(-1, 5, 1.4, (.5, .2), -.05); rect(1, 0, 3.6, .9, 0, .5, 0); seg((-1, 0), (1, 0), c=0, w=6); seg((3.6, 0), (5, 0), c=0, w=6); seg((1, .9), (3.6, .9), c=0, w=6); [seg((x, 0), (x, .9), c=0, w=2.5, s="--") for x in (1, 3.6)]; tx(1, 1.08, "$a$", 30); tx(3.6, 1.08, "$b$", 30)


def discreta_(v, c=3, hl=None, **k):
    cam(1); barras(v, (lambda i: 0 if hl is not None and i in hl else c) if not callable(c) else c, y0=-.75, h=1.5, **k)


@d("distribucion-binomial")
def _():
    cam(1.02); n = 12; v = [comb(n, k) * .5 ** n for k in range(n + 1)]; barras(v, lambda i: (3, 3, 3, 4, 4, 0, 0, 0, 4, 4, 3, 3, 3)[i], y0=-.8, h=1.5); X = lin(0, n, 200); g = fi(X, n / 2, sqrt(n) / 2); ln(-1.35 + 2.7 * (X + .5) / (n + 1), -.8 + 1.5 * g / max(v), 1, 4)


@d("distribucion-de-poisson")
def _():
    cam(1.02); v = [3.6 ** k * exp(-3.6) / factorial(k) for k in range(12)]; barras(v, 0, y0=-.8, h=1.45); q = 2.7 / 12; ln([-1.35 + q * (k + .5) for k in range(12)], [-.8 + 1.45 * a / max(v) for a in v], 1, 3.5); [dot(-1.35 + q * (k + .5), -.8 + 1.45 * a / max(v), 1, 14, e=2) for k, a in enumerate(v)]


@d("distribucion-geometrica")
def _():
    cam(1.02); v = [.7 ** k for k in range(10)]; barras(v, lambda i: CG[0] if i else 1, y0=-.45, h=1.3); q = .27; [moneda(-1.35 + q * (k + .5), -.68, .105, "+" if k < 9 else "c", 6 if k < 9 else 0) for k in range(10)]


@d("distribucion-de-bernoulli")
def _():
    cam(1); rect(-1.15, -.7, -.55, -.7 + .55, 3, .85, 3); rect(-.25, -.7, .35, .55, 0, .85, 3); seg((-1.35, -.7), (.55, -.7), c=2, w=3); tx(-.85, -.86, "0", 26); tx(.05, -.86, "1", 26); tx(-.85, .0, "$1-p$", 28, 3); tx(.05, .72, "$p$", 34, 0); moneda(1.05, -.05, .38, "c", 0)


@d("distribucion-hipergeometrica")
def _():
    cam(1); r = RNG(3); poly([(-1.35, .55), (-.15, .55), (-.28, -.8), (-1.22, -.8)], 6, .25, 5, 2); k = 0
    for j in range(5):
        for i in range(5 if j % 2 == 0 else 4): dot(-1.13 + .19 * i + (.095 if j % 2 else 0), -.66 + .2 * j, 1 if (i * 5 + j * 3) % 7 in (1, 4) else 3, 30, e=2)
    arr((-.05, .5), (.4, .25), 2, 5, cv=-.4, hs=22); [dot(.55 + .24 * (i % 3), .2 - .27 * (i // 3), 1 if i in (0, 3) else 3, 36, e=2) for i in range(5)]; conj(.79, .06, .48, .42, 0, .15, 4)


# ------------------------------------------------------- teoremas límite

@d("teorema-central-del-limite")
def _():
    cam(1.04); n = 10; r = RNG(8); [dot(-.0 + (i - j / 2) * .2, .9 - j * .085, 2, 7) for j in range(n) for i in range(j + 1)]; v = [comb(n, k) / 2 ** n for k in range(n + 1)]
    for k, a in enumerate(v): x = (k - n / 2) * .2; m = int(round(a * 52)); [dot(x, -.88 + .062 * i, 0, 12, e=None) for i in range(m)]; seg((x - .1, -.95), (x - .1, -.1), c=6, w=1.5, z=2)
    X = lin(-1.1, 1.1, 200); ln(X, -.88 + .062 * 52 * fi(X / .2, 0, sqrt(n) / 2), 1, 5)


@d("ley-de-los-grandes-numeros")
def _():
    V(0, 600, 0, 1, (50, .1), None); r = RNG(2); [ln(range(1, 601), np.cumsum(r.uniform(size=600) < .5) / np.arange(1, 601), CG[k] if k else 1, 3, .9) for k in (0, 2, 3, 4, 1)]; seg((0, .5), (600, .5), c=0, w=5, s="--")


@d("teorema-de-glivenko-cantelli")
def _():
    V(-3, 3, -.03, 1.05, (.5, .1), None); x = np.sort(RNG(5).normal(size=28)); xs = np.r_[-3, np.repeat(x, 2), 3]; y = np.repeat(np.arange(29) / 28, 2); L.ax.fill_between(xs, y, stats.norm.cdf(xs), color=col(1), alpha=.3, lw=0); ln(xs, y, 3, 4.5); F(stats.norm.cdf, w=5.5)


@d("convergencia-en-distribucion")
def _():
    camp(-3.6, 3.6, .62); [F(lambda x, n=n: stats.gamma.pdf(x * sqrt(n) + n, n) * sqrt(n), c=c, w=w, al=.95) for n, c, w in ((2, 1, 3.5), (5, 5, 3.5), (15, 3, 3.5), (60, 4, 3.5))]; area(fi, -3.6, 3.6, 0, .25); F(fi, w=6)


@d("convergencia-en-probabilidad")
def _():
    V(0, 10, -1.25, 1.25, (1, .25), None); rect(0, -.3, 10, .3, 0, .25, 0); [seg((0, s * .3), (10, s * .3), c=0, w=3, s="--") for s in (1, -1)]; r = RNG(1)
    for n in range(1, 20): y = r.normal(0, 1.0 / sqrt(n * .9), 34); [dot(n * .5, v, 3 if abs(v) < .3 else 1, 6.5) for v in y if abs(v) < 1.2]
    seg((0, 0), (10, 0), c=2, w=3)


@d("convergencia-casi-segura")
def _():
    V(0, 400, -1.2, 1.2, (40, .2), None); r = RNG(11); t = np.arange(1, 401); [ln(t, np.cumsum(r.normal(0, 1, 400)) / t, rampa(np.array([k / 13]), (3, 4, 5, 1))[0], 2.2, .9) for k in range(14)]; seg((0, 0), (400, 0), c=0, w=5)


@d("ley-del-logaritmo-iterado")
def _():
    N = 6000; V(0, N, -230, 230, (500, 50), None); t = np.arange(16, N); b = np.sqrt(2 * t * log(log(t))); r = RNG(21); L.ax.fill_between(t, -b, b, color=col(0), alpha=.12, lw=0); [ln(range(N), np.cumsum(r.choice([-1, 1], N)), CG[k + 1], 1.8, .9) for k in range(5)]; [ln(t, s * b, 0, 5) for s in (1, -1)]


@d("lema-de-borel-cantelli")
def _():
    cam(1.02); r = RNG(3); n = 9; X = lin(-1.3, 1.35, n); rect(-1.5, -.7, 1.5, .7, 3, .1, 3); [circ(x, r.uniform(-.2, .2), .42 * .72 ** k, CG[k % 5], .4, 3) for k, x in enumerate(-1.0 + 2.2 * (1 - .72 ** np.arange(n)))]; [dot(1.32 - .05 * k, 0, 2, 5) for k in range(3)]


@d("ley-cero-uno-de-kolmogorov")
def _():
    cam(1); rect(-1.3, -.09, 1.3, .09, 6, .35, 3); circ(-1.05, 0, .42, 3, 1, 5, e=2, z=4); circ(1.05, 0, .42, 0, 1, 5, e=2, z=4); tx(-1.05, 0, "0", 76, 7, b=True); tx(1.05, 0, "1", 76, 7, b=True); [seg((x - .07, -.07), (x + .07, .07), c=1, w=4) or seg((x - .07, .07), (x + .07, -.07), c=1, w=4) for x in (-.35, 0, .35)]


@d("teorema-de-los-monos-infinitos")
def _():
    cam(1.02); r = RNG(6); s = "".join(r.choice(list("abcdefghijklmnñopqrstuvwxyz"), 160)); n = 20; W = "hamlet"; s = s[:87] + W + s[93:]
    for k, q in enumerate(s): x, y = -1.43 + .15 * (k % n), .82 - .235 * (k // n); h = 87 <= k < 93; (rect(x - .072, y - .1, x + .072, y + .1, 0, 1, 0) if h else None); tx(x, y, q, 24 if h else 20, 7 if h else 6, z=9)


# ------------------------------------------------------- desigualdades

@d("desigualdad-de-markov")
def _():
    V(0, 8, -.01, .42, (1, .05), None); f = lambda x: stats.gamma.pdf(x, 2); seg((0, 0), (8, 0), c=2, w=2.5); area(f, 0, 4, 3, .3); area(f, 4, 8, 1, .85); F(f, c=3, w=5.5); seg((4, 0), (4, .3), c=0, w=4); tx(4.0, .34, "$a$", 34, 0); arr((5.6, .18), (4.9, .03), 1, 4, hs=18)


@d("desigualdad-de-chebyshev")
def _():
    camp(); area(fi, -3.6, 3.6, 3, .25); area(fi, 1.6, 3.6, 1, .85); area(fi, -3.6, -1.6, 1, .85); F(fi, c=3, w=5.5); [seg((x, 0), (x, .3), c=0, w=4) for x in (-1.6, 1.6)]; arr((.08, .25), (1.52, .25), 0, 4, hs=18); arr((-.08, .25), (-1.52, .25), 0, 4, hs=18); tx(.75, .29, "$k\\sigma$", 26, 0)


@d("desigualdad-de-chernoff")
def _():
    V(0, 5, -8, .6, (.5, 1), None); F(lambda x: np.log10(stats.norm.sf(x)), c=3, w=5.5); F(lambda x: -x * x / 2 / log(10), c=0, w=5.5); F(lambda x: np.log10(np.minimum(1, 1 / np.maximum(x, .01) ** 2)), c=1, w=4, s="--"); L.ax.fill_between(lin(0, 5, 200), -lin(0, 5, 200) ** 2 / 2 / log(10), -9, color=col(0), alpha=.18, lw=0)


# ------------------------------------------------------- procesos

@d("movimiento-browniano")
def _():
    cam(1); r = RNG(12); n = 30000; P = np.cumsum(r.normal(0, 1, (n, 2)), 0); P -= (P.max(0) + P.min(0)) / 2; P /= max(np.ptp(P[:, 0]) / 2.8, np.ptp(P[:, 1]) / 1.75); [ln(P[a:a + 151, 0], P[a:a + 151, 1], rampa(np.array([a / n]), (3, 5, 1, 0))[0], 1.1) for a in range(0, n, 150)]; dot(*P[0], 3, 15, e=2); dot(*P[-1], 0, 15, e=2)


@d("paseo-aleatorio")
def _():
    V(0, 50, -11, 13, (5, 2), None); r = RNG(17); seg((0, 0), (50, 0), c=2, w=2.5)
    for k in range(5): y = np.r_[0, np.cumsum(r.choice([-1, 1], 50))]; ln(range(51), y, CG[k if k < 5 else 0], 3.6); dot(50, y[-1], CG[k], 12)


@d("proceso-estocastico")
def _():
    V(0, 1, -2.2, 2.9, (.1, .5), None); P = caminos(26, 500, 4); t = lin(0, 1, 501); [ln(t, p, 3, 1.2, .4) for p in P]; ln(t, P[3], 0, 4); ln(t, P[8], 1, 4); X = lin(-2.6, 2.6, 100)


@d("martingala")
def _():
    V(0, 10, -3.1, 3.1, (1, .5), None); r = RNG(6); n = 5; y = [0, 1, .3, 1.2, .7]; ln(range(5), y, 0, 6); [dot(i, v, 0, 14, e=2) for i, v in enumerate(y)]; seg((4, .7), (10, .7), c=2, w=4, s="--"); t = lin(4, 10, 60); L.ax.fill_between(t, .7 - .85 * np.sqrt(t - 4), .7 + .85 * np.sqrt(t - 4), color=col(3), alpha=.25, lw=0)
    for k in range(6): p = .7 + np.r_[0, np.cumsum(r.normal(0, .45, 12))]; ln(4 + .5 * np.arange(13), p, 3, 2, .75)


@d("cadena-de-markov")
def _():
    cam(1.02); P = {"A": (-.95, .3), "B": (.95, .3), "C": (0, -.6)}
    for a, b, t, c, cv, o in (("A", "B", ",6", 0, -.25, (0, .68)), ("B", "A", ",3", 3, -.25, (0, .06)), ("B", "C", ",5", 1, -.25, (.78, -.36)), ("C", "A", ",7", 4, -.25, (-.78, -.36))): p, q = np.array(P[a]), np.array(P[b]); u = (q - p) / np.hypot(*(q - p)); arr(p + .26 * u, q - .26 * u, c, 5, cv=cv, hs=22); tx(*o, t, 26, c)
    arc(-1.15, .62, .16, -.35, 3.9, 5, 5); arr((-1.26, .50), (-1.2, .46), 5, 5, hs=18); tx(-1.42, .75, ",4", 24, 5); [nodo(*p, k, c, 62, 32) for (k, p), c in zip(P.items(), (0, 3, 1))]


@d("proceso-de-poisson")
def _():
    V(0, 10, -.9, 9.5, (1, 1), None); t = np.array([0, .9, 1.5, 3.1, 3.8, 5.2, 5.6, 7.5, 8.9]); xs = np.r_[np.repeat(t, 2)[1:], 10]; ys = np.repeat(np.arange(len(t)), 2); F(lambda x: x / 1.15, c=2, w=2.5, s="--"); ln(xs, ys, 0, 6); [(seg((x, -.45), (x, i), c=3, w=1.5, s=":"), dot(x, -.45, 1, 14, e=2)) for i, x in enumerate(t) if i]; seg((0, -.45), (10, -.45), c=2, w=2.5)


@d("ecuacion-diferencial-estocastica")
def _():
    n = 500; t = lin(0, 1, n + 1); W = caminos(12, n, 9); V(0, 1, 0, 4.2, (.1, .5), None); [ln(t, exp(.8 * t + .45 * w - .1 * t), 3, 1.8, .55) for w in W]; ln(t, exp(.8 * t + .45 * W[4] - .1 * t), 1, 4); ln(t, exp(.8 * t), 0, 6)


@d("integral-de-ito")
def _():
    n = 26; V(0, 1, -.75, 1.35, (.1, .25), None); f = caminos(1, 1040, 31)[0] * .62; t = lin(0, 1, 1041); k = 40
    for i in range(n): rect(i / n, 0, (i + 1) / n, f[i * k], 0 if f[i * k] > 0 else 1, .5, 1.5)
    seg((0, 0), (1, 0), c=2, w=2.5); ln(t, f, 3, 2.6); [dot(i / n, f[i * k], 2, 7) for i in range(n)]


@d("lema-de-ito")
def _():
    V(-2.2, 2.2, -.9, 3.2, (.4, .4), None); f = lambda x: .58 * x * x + .35; F(f, w=6); w = caminos(1, 900, 3)[0]; w = (w - w.min()) / np.ptp(w) * 3.6 - 1.7; ln(w, -.8 + .9 * np.arange(901) / 900, 3, 2.2); r = w[::45]; [seg((x, -.8 + .9 * k * 45 / 900), (x, f(x)), c=3, w=1.2, a=.55) for k, x in enumerate(r)]; [dot(x, f(x), 1, 12, e=2) for x in r]


@d("teorema-de-parada-opcional")
def _():
    V(0, 1, -1.3, 1.6, (.1, .2), None); t = lin(0, 1, 801); P = caminos(40, 800, 15) * 1.5; k = 0; [seg((0, y), (1, y), c=0, w=4.5) for y in (1, -1)]
    for p in P:
        h = np.argmax(np.abs(p) >= 1)
        if h and k < 5: ln(t[:h + 1], p[:h + 1], CG[(1, 3, 4, 5, 2)[k]], 2.6); dot(t[h], np.sign(p[h]), CG[(1, 3, 4, 5, 2)[k]], 18, e=2); k += 1


@d("ruina-del-jugador")
def _():
    V(0, 60, -1, 13.5, (5, 2), None); seg((0, 0), (60, 0), c=1, w=6); seg((0, 12), (60, 12), c=4, w=5); r = RNG(8); k = 0
    while k < 4:
        y = [6]
        while 0 < y[-1] < 12 and len(y) < 60: y.append(y[-1] + r.choice([-1, 1]))
        if y[-1] in (0, 12): c = (0, 3, 5, 2)[k]; ln(range(len(y)), y, c, 3.5); dot(len(y) - 1, y[-1], c, 18, e=7); k += 1
    dot(0, 6, 2, 18, e=7)


@d("teorema-del-votante")
def _():
    v = [1, 1, -1, 1, 1, -1, 1, 1, -1, -1, 1, 1, -1, 1, 1, 1, -1, 1]; y = np.r_[0, np.cumsum(v)]; V(0, 18, -2, 7.5, (1, 1), None); L.ax.fill_between(range(19), y, 0, color=col(0), alpha=.25, lw=0); seg((0, 0), (18, 0), c=2, w=3); [seg((i, y[i]), (i + 1, y[i + 1]), c=0 if q > 0 else 3, w=6) for i, q in enumerate(v)]; [dot(i, q, 2, 9) for i, q in enumerate(y)]; [rect(i + .12, -1.5, i + .88, -.7, 0 if q > 0 else 3, .9, 0) for i, q in enumerate(v)]


@d("percolacion")
def _():
    from scipy.ndimage import label
    for s in range(200):
        M = RNG(s).uniform(size=(44, 70)) < .588; l, k = label(M); c = (set(l[:, 0]) & set(l[:, -1]) & set(l[0]) & set(l[-1])) - {0}
        if c: break
    I = np.full(M.shape + (3,), 0.) + rgb(7); I[M] = rgb(3); I[M] = I[M] * .75; I[l == max(c, key=lambda q: (l == q).sum())] = rgb(0); cam(1); img(I, (-1.591, 1.591, -1, 1), smooth=False)


@d("matriz-aleatoria")
def _():
    cam(1.02); n = 900; A = RNG(1).normal(size=(n, n)); e = np.linalg.eigvalsh((A + A.T) / sqrt(2 * n)); h, b = np.histogram(e, 34, (-2, 2)); k = 1.35 / h.max(); [rect(a * .68, -.65, c * .68 - .008, -.65 + v * k, 3, .8, 0) for v, a, c in zip(h, b, b[1:])]; X = lin(-2, 2, 300); ln(X * .68, -.65 + 1.3 * np.sqrt(np.maximum(0, 1 - X * X / 4)), 0, 6.5); seg((-1.5, -.65), (1.5, -.65), c=2, w=3)


# ------------------------------------------------------- estadística

@d("contraste-de-hipotesis")
def _():
    camp(-3.5, 6.5); g = lambda x: fi(x, 3, 1); area(fi, -3.5, 3.5, 3, .4); area(g, -.5, 6.5, 0, .4); F(fi, c=3, w=5); F(g, c=0, w=5); seg((1.6, 0), (1.6, .44), c=1, w=4, s="--"); tx(0, .15, "$H_0$", 34); tx(3.1, .15, "$H_1$", 34)


@d("errores-de-tipo-i-y-ii")
def _():
    camp(-3.5, 6.5); g = lambda x: fi(x, 3, 1); area(fi, -3.5, 1.5, 3, .15); area(g, 1.5, 6.5, 0, .15); area(fi, 1.5, 4, 1, .9); area(g, -1, 1.5, 5, .9); F(fi, c=3, w=4.5); F(g, c=0, w=4.5); seg((1.5, 0), (1.5, .44), c=2, w=4); tx(2.15, .2, "$\\alpha$", 34, 1); tx(.85, .2, "$\\beta$", 34, 5)


@d("p-valor")
def _():
    camp(); area(fi, -3.6, 1.5, 3, .25); area(fi, 1.5, 3.6, 1, .9); F(fi, c=3, w=5.5); seg((1.5, 0), (1.5, .28), c=0, w=4.5); dot(1.5, 0, 0, 18, e=2); tx(2.5, .17, "$p$", 48, 1); tx(1.5, .33, "$t$", 34, 0)


@d("intervalo-de-confianza")
def _():
    V(-1.3, 1.3, -.5, 19.5, (.2, 2), None); r = RNG(14); seg((0, -.5), (0, 19.5), c=0, w=5)
    for k in range(20): m = r.normal(0, .27); ok = abs(m) < .5; seg((m - .5, k), (m + .5, k), c=3 if ok else 1, w=4.5); dot(m, k, 2 if ok else 1, 9)


@d("maxima-verosimilitud")
def _():
    camp(-4, 5, .5); x = np.array([.4, .9, 1.1, 1.4, 2.0, .7]); m = x.mean(); [F(lambda q, u=u: fi(q, u, .95), c=6, w=2.5, al=.7) for u in (-1.6, -.4, 2.9)]; g = lambda q: fi(q, m, .95); area(g, -4, 5, 0, .3); F(g, w=6); [(seg((v, 0), (v, g(v)), c=3, w=3), dot(v, 0, 1, 14, e=2), dot(v, g(v), 3, 8)) for v in x]


@d("inferencia-bayesiana")
def _():
    V(0, 1, -.05, 5.2, (.1, .5), None); seg((0, 0), (1, 0), c=2, w=2.5); [(area(lambda x, a=a, b=b: stats.beta.pdf(x, a, b), 0, 1, c, .3), F(lambda x, a=a, b=b: stats.beta.pdf(x, a, b), c=c, w=w)) for a, b, c, w in ((2, 3, 3, 4), (5, 5, 5, 4), (14, 9, 1, 4), (21, 13, 0, 6))]


def nube(n, rho, s, k=.55):
    x = RNG(s).normal(size=(n, 2)); return k * np.c_[x[:, 0], rho * x[:, 0] + sqrt(1 - rho * rho) * x[:, 1]]


@d("regresion-lineal")
def _():
    cam(1); grid((.2, .2)); x = lin(-1.25, 1.25, 16); y = .48 * x + RNG(5).normal(0, .2, 16); b, a = np.polyfit(x, y, 1); [seg((u, v), (u, a + b * u), c=1, w=3) for u, v in zip(x, y)]; seg((-1.5, a - 1.5 * b), (1.5, a + 1.5 * b), c=0, w=6.5); [dot(u, v, 3, 16, e=2) for u, v in zip(x, y)]


@d("teorema-de-gauss-markov")
def _():
    cam(1); grid((.2, .2)); r = RNG(2); x = lin(-1.3, 1.3, 14)
    for k in range(24): b, a = np.polyfit(x, .45 * x + r.normal(0, .25, 14), 1); seg((-1.6, a - 1.6 * b), (1.6, a + 1.6 * b), c=3, w=1.6, a=.6)
    seg((-1.6, -.72), (1.6, .72), c=0, w=6.5); y = .45 * x + r.normal(0, .25, 14); [dot(u, v, 1, 13, e=2) for u, v in zip(x, y)]


@d("analisis-de-componentes-principales")
def _():
    cam(1); grid((.2, .2)); P = nube(230, .0, 3, 1) * (.62, .19); g = .5; R = np.array([[cos(g), sin(g)], [-sin(g), cos(g)]]); P = P @ R; [dot(*p, 3, 6, a=.8) for p in P]; [ln(*(np.c_[k * .62 * cos(T), k * .19 * sin(T)] @ R).T, 2, 2, .6, "--") for k in (1, 2)]; arr((0, 0), (1.2 * cos(g), 1.2 * sin(g)), 0, 7, hs=28); arr((0, 0), (-.5 * sin(g), .5 * cos(g)), 1, 7, hs=26)


@d("correlacion")
def _():
    cam(1.02)
    for x, r, c in ((-1.05, .95, 0), (0, 0, 3), (1.05, -.8, 1)): P = np.clip(nube(90, r, 7, .17), -.44, .44); rect(x - .47, -.47, x + .47, .47, c, .08, 3); [dot(x + a, b, c, 6) for a, b in P]
    [tx(x, -.7, t, 30, c) for x, t, c in ((-1.05, "+0,95", 0), (0, "0", 3), (1.05, "−0,8", 1))]


@d("covarianza")
def _():
    cam(1); P = nube(26, .72, 9, .5); P -= P.mean(0); seg((-1.6, 0), (1.6, 0), c=2, w=2.5); seg((0, -1), (0, 1), c=2, w=2.5); [(rect(min(0, a), min(0, b), max(0, a), max(0, b), 0 if a * b > 0 else 1, .12, .8), dot(a, b, 0 if a * b > 0 else 1, 13, e=2)) for a, b in P]


@d("media-mediana-y-moda")
def _():
    f = lambda x: stats.gamma.pdf(x, 2.4, scale=1.1); V(0, 9, -.01, .36, (1, .05), None); seg((0, 0), (9, 0), c=2, w=2.5); area(f, 0, 9, 3, .35); F(f, c=3, w=5.5); [seg((x, 0), (x, f(x)), c=c, w=6) for x, c in ((1.54, 1), (2.28, 4), (2.64, 0))]; [(dot(x, f(x), c, 17, e=2)) for x, c in ((1.54, 1), (2.28, 4), (2.64, 0))]; [(dot(5.6, y, c, 16), tx(5.9, y, t, 24, c, ha="left")) for y, t, c in ((.3, "moda", 1), (.25, "mediana", 4), (.2, "media", 0))]


@d("varianza")
def _():
    cam(1.02); x = np.array([-1.1, -.35, .2, .55, .95]); m = x.mean(); seg((-1.5, -.25), (1.5, -.25), c=2, w=3); s = .62
    for k, v in enumerate(x): l = v - m; a, b = sorted((m, v)); rect(a, -.25, b, -.25 + abs(l) if k % 2 == 0 else -.25 - abs(l), CG[k], .5, 3)
    seg((m, -.95), (m, .95), c=0, w=3.5, s="--"); [dot(v, -.25, 2, 18, e=7) for v in x]


@d("desviacion-tipica")
def _():
    camp(-6, 6, .85); [(area(lambda x, s=s: fi(x, 0, s), -6, 6, c, .22), F(lambda x, s=s: fi(x, 0, s), c=c, w=5), arr((0, y), (s, y), c, 4, hs=16), arr((0, y), (-s, y), c, 4, hs=16)) for s, c, y in ((.5, 1, .48), (1, 0, .242), (2.2, 3, .11))]


@d("cuasivarianza-muestral")
def _():
    cam(1.02); X = RNG(5).normal(0, .42, 9); m = X.mean(); g = lambda x: fi(x, 0, .42); t = lin(-1.5, 1.5, 300); L.ax.fill_between(t, -.5, -.5 + g(t), color=col(3), alpha=.25, lw=0); ln(t, -.5 + g(t), 3, 4); seg((-1.5, -.5), (1.5, -.5), c=2, w=3); [(dot(x, -.5, 1, 16, e=2)) for x in X]; seg((m, -.5), (m, .6), c=0, w=5); s = X.std(ddof=1); arr((m, -.75), (m + s, -.75), 0, 4.5, hs=18); arr((m, -.75), (m - s, -.75), 0, 4.5, hs=18)


@d("estimador-insesgado")
def _():
    cam(1.02)
    for x, o, c, s in ((-.8, (0, 0), 4, 1), (.8, (.24, .2), 1, 2)): [circ(x, 0, r, 2 if k % 2 else 3, .22, 3) for k, r in enumerate((.66, .46, .26))]; P = RNG(s).normal(0, .13, (16, 2)); P -= P.mean(0); [dot(x + o[0] + a, o[1] + b, c, 9, e=7) for a, b in P]; dot(x, 0, 0, 15, e=7)


@d("cota-de-cramer-rao")
def _():
    V(0, 10, 0, 1.3, (1, .1), None); f = lambda x: 1 / (x + .6); L.ax.fill_between(lin(0, 10, 300), f(lin(0, 10, 300)), 0, color=col(1), alpha=.3, lw=0); F(f, c=1, w=6); [F(lambda x, a=a, b=b: f(x) + a * exp(-b * x) + .02 + a * .12, c=c, w=4) for a, b, c in ((.55, .2, 3), (.95, .16, 5), (.22, .3, 0))]


@d("cuartiles")
def _():
    cam(1); seg((-1.35, 0), (-.5, 0), c=2, w=4); seg((.65, 0), (1.4, 0), c=2, w=4); [seg((x, -.22), (x, .22), c=2, w=4) for x in (-1.35, 1.4)]; rect(-.5, -.42, .05, .42, 3, .7, 4, e=2); rect(.05, -.42, .65, .42, 0, .7, 4, e=2); seg((.05, -.42), (.05, .42), c=1, w=8); [tx(x, .6, f"$Q_{k}$", 30) for k, x in ((1, -.5), (2, .05), (3, .65))]; [dot(x, -.68, 4, 9, a=.85) for x in (-1.35, -1.05, -.8, -.62, -.5, -.35, -.2, -.08, .05, .16, .3, .45, .65, .8, 1.0, 1.2, 1.4)]


@d("histograma")
def _():
    cam(1); r = RNG(4).normal(size=700); h, b = np.histogram(r, 15, (-3, 3)); barras(h, lambda i: CG[0] if 5 <= i <= 9 else 3, y0=-.75, h=1.5, g=.05)


# ------------------------------------------------------- nociones y paradojas

@d("probabilidad")
def _():
    ver(35, 25, .62); s = .95; C = np.array([(i, j, k) for i in (-1, 1) for j in (-1, 1) for k in (-1, 1)]) * s; V_ = {"z": [(-1, -1, 1), (1, -1, 1), (1, 1, 1), (-1, 1, 1)], "x": [(1, -1, -1), (1, 1, -1), (1, 1, 1), (1, -1, 1)], "y": [(-1, 1, -1), (1, 1, -1), (1, 1, 1), (-1, 1, 1)], "y-": [(-1, -1, -1), (1, -1, -1), (1, -1, 1), (-1, -1, 1)], "x-": [(-1, -1, -1), (-1, 1, -1), (-1, 1, 1), (-1, -1, 1)]}; [cara(np.array(v) * s, c, 1, 1, .035) for v, c in zip(V_.values(), (2, 2, 2, 2, 2))]
    Q = {1: [(0, 0)], 2: [(-1, 1), (1, -1)], 3: [(-1, 1), (0, 0), (1, -1)]}; e = np.eye(3)
    for (a, u, v), n in zip(((2, 0, 1), (0, 1, 2), (1, 0, 2)), (1, 2, 3)):
        for sg in ((1,) if a == 2 else (1, -1)):
            for i, j in Q[n]:
                t = lin(0, tau, 40); P = [(sg * s * 1.01 * e[a] + (.5 * s * i + .17 * s * cos(q)) * e[u] + (.5 * s * j + .17 * s * sin(q)) * e[v]) for q in t]; cara(P, 1 if n == 1 else 7, 1, None)


@d("espacio-muestral")
def _():
    cam(1); conj(0, 0, 1.45, .88, 3, .15, 4); [dado(-.8 + .8 * (k % 3), .36 - .72 * (k // 3), k + 1, .25) for k in range(6)]


@d("espacio-de-probabilidad")
def _():
    cam(1.02); rect(-1.35, -.82, 1.35, .82, 3, .12, 5); conj(-.45, .1, .6, .48, 0, .5, 4); conj(.4, -.2, .55, .42, 1, .5, 4); tx(-.65, .15, "$A$", 40); tx(.6, -.22, "$B$", 40); tx(1.1, .6, "$\\Omega$", 42, 3); dot(.0, .0, 2, 14, e=7)


@d("variable-aleatoria")
def _():
    cam(1.02); P = {1: (-1.1, .5), 2: (-.4, .62), 3: (.3, .5), 4: (-.75, -.02), 5: (.0, -.05), 6: (.75, .05)}; arr((-1.5, -.75), (1.5, -.75), 2, 4, hs=20); X = {k: -1.35 + .42 * k - .12 for k in P}
    for k, p in P.items(): arr((p[0], p[1] - .24), (X[k], -.68), CG[k % 5], 3, hs=14); dado(*p, k, .19)
    [(dot(X[k], -.75, CG[k % 5], 15, e=2), tx(X[k], -.92, str(k), 20)) for k in P]


@d("esperanza-matematica")
def _():
    cam(1.02); p = [.1, .2, .4, .2, .06, .04]; p = [.08, .15, .3, .25, .14, .08]; m = sum((i + 1) * a for i, a in enumerate(p)); X = lambda v: -1.35 + .45 * (v - .5); [rect(X(i + 1) - .17, -.3, X(i + 1) + .17, -.3 + 3.4 * a, CG[i % 5], .9, 3, e=2) for i, a in enumerate(p)]; seg((-1.4, -.33), (1.4, -.33), c=2, w=9); poly([(X(m), -.38), (X(m) - .2, -.78), (X(m) + .2, -.78)], 0, 1, 3, 2)


@d("esperanza-condicionada")
def _():
    cam(1.02); r = RNG(3); P = []
    for k in range(6): x = -1.25 + .5 * k; m = .5 * sin(k * 1.05) - .0; y = m + r.normal(0, .16, 24); [dot(x + r.uniform(-.14, .14), v, 3, 6, a=.75) for v in y]; P.append((x, y.mean())); rect(x - .22, -.95, x + .22, .95, CG[k % 5], .1, 0)
    ln(*zip(*P), 0, 4); [seg((x - .2, y), (x + .2, y), c=0, w=8) for x, y in P]


@d("linealidad-de-la-esperanza")
def _():
    cam(1); dado(-1.05, .2, 3, .32, 3); dado(0, .2, 5, .32, 0); tx(-.53, .2, "+", 54); tx(.55, .2, "=", 46); tx(1.05, .2, "7", 100, 2, b=True); tx(-1.05, -.5, "3,5", 36, 3); tx(0, -.5, "3,5", 36, 0); tx(-.53, -.5, "+", 34)


@d("probabilidad-condicionada")
def _():
    X, Y = pix(1); A, B = np.hypot(X + .42, Y) < .72, np.hypot(X - .42, Y) < .72; C = np.where((A & B)[..., None], rgb(0), rgb(3)); img(np.dstack([C, (B * 1.0) * .88]), z=1); ln(-.42 + .72 * cos(T), .72 * sin(T), 2, 3.5, .7, "--"); ln(.42 + .72 * cos(T), .72 * sin(T), 2, 5); tx(-.8, 0, "$A$", 42, 6); tx(.75, 0, "$B$", 42, 7); tx(0, 0, "$A\\cap B$", 24, 7)


@d("independencia-de-sucesos")
def _():
    cam(1.02); s = .88; rect(-s, -s, s, s, 3, .12, 4); rect(-s, -s, -.25, s, 1, .5, 0); rect(-s, .1, s, s, 3, .5, 0); rect(-s, .1, -.25, s, 0, .9, 3); seg((-.25, -s), (-.25, s), c=2, w=3); seg((-s, .1), (s, .1), c=2, w=3); tx(-.565, -s - .0 + .22, "$A$", 34); tx(.32, .49, "$B$", 34); tx(-.565, .49, "$A\\cap B$", 22, 7)


@d("teorema-de-bayes")
def _():
    cam(1.02); s = .9; rect(-s, -s, -.35, s, 3, .25, 0); rect(-.35, -s, s, s, 1, .25, 0); rect(-s, -s, -.35, .55, 3, .9, 0); rect(-.35, -s, s, -.45, 1, .9, 0); rect(-s, -s, s, s, 2, 0, 4); seg((-.35, -s), (-.35, s), c=2, w=4); tx(-1.2, -.2, "$B$", 40, 2); tx(-.625, -.2, "$A$", 42, 7); tx(.28, -.67, "$\\bar A$", 36, 7); seg((-1.02, -s), (-1.02, .55), c=2, w=3)


@d("teorema-de-la-probabilidad-total")
def _():
    X, Y = pix(1.02); b = [-1.45, -.75, -.1, .6, 1.45]; m = (np.abs(X) < 1.45) & (np.abs(Y) < .85); k = np.clip(np.searchsorted(b, X + .05 * sin(5 * Y)) - 1, 0, 3); A = (X / 1.15) ** 2 + (Y / .5) ** 2 < 1; C = np.array([rgb(c) for c in (0, 1, 3, 4)])[k]; img(np.dstack([C, m * np.where(A, .98, .22)]), z=1); ln(1.15 * cos(T), .5 * sin(T), 2, 5); y = lin(-.85, .85, 60); [ln(q - .05 * sin(5 * y), y, 2, 2.5) for q in b[1:4]]; rect(-1.45, -.85, 1.45, .85, 2, 0, 3.5); [tx((b[i] + b[i + 1]) / 2, -.68, f"$B_{i + 1}$", 28) for i in range(4)]; tx(.25, .02, "$A$", 40, 7)


@d("funcion-de-densidad")
def _():
    f = lambda x: .6 * fi(x, -1, .8) + .4 * fi(x, 1.7, .6); camp(-4, 4, .42); area(f, -4, 4, 3, .18); area(f, -.6, 1.6, 0, .75); F(f, c=3, w=6); [seg((x, 0), (x, f(x)), c=2, w=3.5) for x in (-.6, 1.6)]; tx(-.6, .36, "$a$", 30); tx(1.6, .36, "$b$", 30)


@d("funcion-de-distribucion")
def _():
    V(-3.5, 3.5, -.06, 1.12, (.5, .1), None); G = stats.norm.cdf; seg((-3.5, 0), (3.5, 0), c=2, w=2.5); seg((-3.5, 1), (3.5, 1), c=2, w=2.5, s="--"); area(fi, -3.5, .7, 3, .5); F(fi, c=3, w=3.5); F(G, w=6.5); seg((.7, 0), (.7, G(.7)), (-3.5, G(.7)), c=1, w=3, s="--"); dot(.7, G(.7), 1, 18, e=2)


@d("funcion-caracteristica")
def _():
    ver(-62, 22, .62, 0, 0); t = lin(-9, 9, 900); z = np.array([np.mean(exp(1j * q * np.array([.6, .9, 1.2, 1.5, 1.1]))) for q in t]); s3arr((-2.1, 0, 0), (2.1, 0, 0), 2, .014); tubo(t / 4.6, z.real, z.imag, .035, 0); ln(*p3(t / 4.6, z.real, -1 + 0 * t), 3, 3, .6); dot(*p3(0, 1, 0), 1, 18, e=2)


@d("problema-del-coleccionista-de-cupones")
def _():
    cam(1.02); r = RNG(5); g = r.choice(12, 9, replace=False)
    for k in range(12): x, y = -1.2 + .48 * (k % 6), (.42, -.42)[k // 6]; h = k in (4, 9); rect(x - .19, y - .3, x + .19, y + .3, 6 if h else CG[k % 5], .12 if h else .9, 3, e=2 if not h else 6); tx(x, y, "?" if h else str(k + 1), 34, 6 if h else 7)


@d("paradoja-del-cumpleanos")
def _():
    V(0, 60, 0, 1.06, (5, .1), None); n = np.arange(0, 61); p = 1 - np.cumprod(np.r_[1, 1 - np.arange(0, 60) / 365]); area(lambda x: np.interp(x, n, p), 0, 60, 3, .2); ln(n, p, 3, 6); seg((23, 0), (23, p[23]), (0, p[23]), c=0, w=3.5, s="--"); dot(23, p[23], 0, 22, e=2); tx(27.5, .42, "23", 44, 0)


@d("problema-de-monty-hall")
def _():
    cam(1.02)
    for k, x in enumerate((-1.0, 0, 1.0)):
        rect(x - .36, -.72, x + .36, .62, "#a5633a", 1, 4, e=2)
        if k == 2: rect(x - .31, -.72, x + .31, .57, 7, 1, 2, e=7); conj(x, -.32, .17, .12, 2, 1, 2); circ(x + .15, -.14, .075, 2, 1, 2, z=6); [seg((x + dx, -.42), (x + dx, -.62), c=2, w=5, z=6) for dx in (-.1, .1)]; seg((x + .13, -.08), (x + .06, .04), c=2, w=3.5, z=6); seg((x + .18, -.08), (x + .14, .05), c=2, w=3.5, z=6); dot(x + .17, -.13, 7, 3, z=8); poly([(x + .12, -.2), (x + .18, -.2), (x + .14, -.3)], 2, 1, 1, z=6)
        else: [rect(x - .26, y0, x + .26, y1, "#7d4526", 1, 2, e="#d9945f") for y0, y1 in ((-.58, -.1), (.02, .5))]; dot(x + .28, -.06, 0, 10, z=6); tx(x, .26, str(k + 1), 40, 2)
    arr((-.95, .74), (-.05, .74), 0, 6, cv=-.28, hs=24)


@d("aguja-de-buffon")
def _():
    cam(1); r = RNG(8); L_ = (-.9, -.3, .3, .9); [seg((-1.6, y), (1.6, y), c=2, w=3) for y in L_]
    for k in range(34): x, y, a = r.uniform(-1.45, 1.45), r.uniform(-.9, .9), r.uniform(0, pi); u, v = .24 * cos(a), .24 * sin(a); seg((x - u, y - v), (x + u, y + v), c=1 if any((y - v - q) * (y + v - q) < 0 for q in L_) else 4, w=5)


@d("paradoja-de-san-petersburgo")
def _():
    cam(1.02); X = -1.42
    for k in range(6): n = 2 ** k; h = min(n, 16) ; c = n // 16 + (1 if n < 16 else 0); c = max(1, n // 16); x = -1.38 + .42 * k; [[conj(x + .17 * q, -.8 + .088 * i, .088 if c > 1 else .15, .045, 0, 1, 1.5) or L.ax.patches[-1].set_edgecolor(col(7)) for i in range(min(n, 16))] for q in range(c)]; tx(x + (.085 if c > 1 else 0), -.68 + .088 * min(n, 16) + .04, str(n), 22)


@d("paradoja-de-simpson")
def _():
    cam(1); r = RNG(7)
    for x0, y0, c in ((-.75, .35, 0), (0, 0, 3), (.75, -.35, 1)): x = r.normal(0, .17, 26); y = .9 * x + r.normal(0, .06, 26); [dot(x0 + a, y0 + b, c, 9) for a, b in zip(x, y)]; seg((x0 - .34, y0 - .31), (x0 + .34, y0 + .31), c=c, w=5)
    arr((-1.4, .68), (1.4, -.66), 2, 5, hs=24)


@d("paradoja-de-bertrand")
def _():
    cam(1.04); r = RNG(5); circ(0, 0, .95, 2, 0, 4); poly(aro(3, .95), 0, .3, 5)
    for k in range(46): a, b = r.uniform(0, tau, 2); p, q = (.95 * cos(a), .95 * sin(a)), (.95 * cos(b), .95 * sin(b)); l = np.hypot(p[0] - q[0], p[1] - q[1]); seg(p, q, c=1 if l > .95 * sqrt(3) else 3, w=2, a=.85)
