"""Teoría de números y aritmética."""
from math import comb, factorial, gcd

from escenas import *
from algebra import CG, flecha, perm, tabla
from geometria2 import S, bola, cur, gran, impl3, pliega

T = lin(0, tau, 400)
A2 = lambda *a: np.array(a, float)
PR = primos(40000)
LP = np.nonzero(PR)[0]
col_ = lambda *c: (lambda k, i, j: c[k % len(c)])


def ficha(x, y, t, c=3, s=.2, ts=24, f=.9, tc=7, h=None, w=2.5):
    """Baldosa con texto."""
    h = h or s
    rect(x - s, y - h, x + s, y + h, c, f, w, e=2, z=4)
    tx(x, y, t, ts, tc, z=9)


def bolas(xs, y, ts, c=3, s=34, f=20, tc=7):
    for i, (x, t) in enumerate(zip(xs, ts)):
        dot(x, y, c[i % len(c)] if isinstance(c, (list, tuple)) else c, s, e=2)
        tx(x, y, str(t), f, tc)


def zeta(s):
    """Zeta de Riemann por el método de Borwein (vale de sobra para |Im s| < 60)."""
    s = np.asarray(s, complex)
    n = 70
    d_ = np.cumsum([n * factorial(n + i - 1) * 4 ** i / (factorial(n - i) * factorial(2 * i)) for i in range(n + 1)])
    r = sum((-1) ** k * (d_[k] - d_[n]) * exp(-s * np.log(k + 1)) for k in range(n))
    return -r / (d_[n] * (1 - 2 ** (1 - s)))


def ell(a, b, c=0, w=5.5):
    impl(lambda x, y: y * y - x ** 3 - a * x - b, c, w, n=700)


def escalera(ys, x0=-1.35, x1=1.35, y0=-.8, h=1.6, c=0, w=5):
    n = len(ys)
    m = max(ys)
    x = lin(x0, x1, n)
    L.ax.step(x, y0 + h * np.array(ys) / m, where="post", color=col(c), lw=w, zorder=3)
    seg((x0, y0), (x1 + .1, y0), c=2, w=2.5)
    seg((x0, y0), (x0, y0 + h * 1.05), c=2, w=2.5)
    return x, m


def poligonal(s, n, r, x=0, y=0, c=0, t=10, cs=None):
    """Número poligonal de s lados y orden n."""
    a = pi / 2 + (pi / s if s == 4 else 0)
    v = [A2(cos(a - tau * k / s), sin(a - tau * k / s)) for k in range(s)]
    P = {(0., 0.): 0}
    for m in range(1, n):
        Q = [(q - v[0]) * m for q in v]
        for k in range(s):
            for i in range(m):
                p = Q[k] + (Q[(k + 1) % s] - Q[k]) * i / m
                P.setdefault((round(p[0], 5), round(p[1], 5)), m)
    k = np.array(list(P))
    o = (k.max(0) + k.min(0)) / 2
    e = 2 * r / max(np.ptp(k, 0))
    for p, m in P.items():
        dot(x + (p[0] - o[0]) * e, y + (p[1] - o[1]) * e, cs[m % len(cs)] if cs else c, t)


# ---------------------------------------------------------------- zeta y primos

@d("hipotesis-de-riemann")
def _():
    from scipy.special import loggamma
    X, Y = pix(27, 3, 0); s = X + 1j * Y; s = np.where(np.abs(Y) < 1e-9, X + 1e-6j, s); m = X < .5; t = np.where(m, 1 - s, s); z = zeta(t)
    f = s * np.log(2 * pi) - np.log(pi) + loggamma(1 - s) + (np.log(sin(pi * s / 2 + 0j) + 1e-300))  # ecuación funcional a la izquierda
    ar = np.angle(z) + np.where(m, f.imag, 0); mo = np.log(np.abs(z) + 1e-300) + np.where(m, f.real, 0)
    img(rueda(ar % tau, (.36 + .12 * (mo / log(2) % 1))[..., None], .42) * .85, z=1); seg((.5, -30), (.5, 30), c=2, w=4.5)
    [dot(.5, k * y, 0, 16, e=7) for k in (1, -1) for y in (14.135, 21.022, 25.011)]; [dot(x, 0, 2, 9, e=7) for x in range(-38, -1, 2)]; dot(1, 0, 1, 12, e=2)


@d("funcion-zeta-de-riemann")
def _():
    ver(38, 30, .78, 0, -.22); f = lambda x, y: np.clip(np.abs(zeta(.5 + .9 * x * 1.0 + 1j * (14 + 14 * y))), 0, 3.6) * .3; sur(lambda u, v: (u, v, f(u, v)), (-1.15, 1.15), (-1.15, 1.15), porz((5, 3, 4, 0, 1), 0, .85), 420, 700, malla=(12, 24), gr=.03)


@d("hipotesis-de-lindelof")
def _():
    win(0, 60, -.6, 5.2); grid((5, 1)); seg((0, 0), (60, 0), c=2, w=2.5); t = lin(0.01, 60, 2500); z = np.abs(zeta(.5 + 1j * t)); ln(t, z, 0, 4.5); F(lambda t: .9 * (t + 2) ** .36, c=1, w=4, s="--")


@d("conjetura-de-hilbert-polya")
def _():
    cam(1); E = np.array([14.13, 21.02, 25.01, 30.42, 32.94, 37.59, 40.92, 43.33, 48.01, 49.77]); Y = -.85 + (E - 12) / 39 * 1.75; seg((-.95, -1), (-.95, 1), c=2, w=4); [dot(-.95, y, 0, 13) for y in Y]; [seg((.1, y), (1.35, y), c=0, w=4) for y in Y]; [seg((-.85, y), (0, y), c=3, w=1.8, s=":") for y in Y]; x = lin(.1, 1.35, 300); [ln(x, Y[k] + .07 * sin((k + 1) * pi * (x - .1) / 1.25), 1, 2.4) for k in range(10)]


@d("hipotesis-de-riemann-generalizada")
def _():
    cam(1); r = np.random.default_rng(5)
    for i, (x, c) in enumerate(((-1.02, 1), (0, 0), (1.02, 4))): rect(x - .34, -1.3, x + .34, .62, c, .2, 0); [seg((x + s * .34, -1.3), (x + s * .34, .62), c=c, w=2.5, s="--") for s in (1, -1)]; seg((x, -1.3), (x, .62), c=2, w=4); [dot(x, y, c, 15, e=2) for y in np.cumsum(r.uniform(.12, .34, 9)) - 1.1 if y < .55]; tx(x, .8, f"$L(s,\\chi_{i + 1})$", 24, c)


@d("funcion-l")
def _():
    cam(1.02); t = lin(0, 34, 6000); chi = {1: 1, 2: -1, 3: -1, 4: 1, 0: 0}; s = .5 + 1j * t; N = 3000; w = np.zeros(len(t), complex); n = np.arange(1, N + 1); co = np.array([chi[k % 5] for k in n]);
    for a in range(0, N, 500): k = n[a:a + 500]; w += (co[a:a + 500, None] * exp(-np.outer(np.log(k), s)) * np.exp(-(k[:, None] / 900.) ** 2)).sum(0)
    ejes(); ln(w.real * .5 - .35, w.imag * .5, 0, 2.8); dot(-.35, 0, 1, 15)


@d("serie-de-dirichlet")
def _():
    p = A2(0, 0); s = .62 + 6.2j; P = [p]
    for n in range(1, 60): p = p + A2((n ** -s).real, (n ** -s).imag); P.append(p)
    P = np.array(P); o = (P.max(0) + P.min(0)) / 2; h = np.ptp(P[:, 1]) / 2 * 1.12; cam(h, *o); [arr(a, b, CG[i % 5], 5 if i < 9 else 2.4, hs=18 if i < 9 else 9) for i, (a, b) in enumerate(zip(P, P[1:]))]; dot(*P[0], 2, 13)


@d("producto-de-euler")
def _():
    cam(1.02, 0, .0); P = (2, 3, 5, 7, 11, 13); x = lin(1.15, 4, 300); win(1, 4, .8, 4.6); grid((.5, .5)); y = np.ones_like(x)
    for p, c in zip(P, (3, 4, 5, 1, 6, 6)): y = y / (1 - p ** -x); ln(x, y, c, 2.8)
    ln(x, zeta(x).real, 0, 6); tx(3.1, 3.8, "$\\prod_p$", 46, 0)


@d("teorema-de-los-numeros-primos")
def _():
    win(0, 1000, 0, 190); grid((100, 25)); x = np.arange(0, 1001); L.ax.step(x, np.cumsum(PR[:1001]), where="post", color=col(0), lw=4.5, zorder=3); F(lambda x: x / np.log(x), 5, 1000, 1, 4, s="--")


@d("funcion-contador-de-primos")
def _():
    win(-3, 62, -2, 20); grid((5, 2)); x = np.arange(0, 62); y = np.cumsum(PR[:62]); L.ax.step(x, y, where="post", color=col(0), lw=6, zorder=3); seg((-3, 0), (62, 0), c=2, w=2.5); [dot(p, 0, 1, 10) for p in LP if p < 62]


@d("numero-primo")
def _():
    cam(1); cuad(13, 7, lambda k, i, j: 0 if PR[k + 1] else 6, .235, t=lambda k, i, j: str(k + 1) if PR[k + 1] else "", ts=14)


@d("infinitud-de-los-numeros-primos")
def _():
    cam(1.02); P = LP[:40]; x = 0
    for k in range(17): t = k / 16; a = 1 - .86 * t; X = -1.3 + 2.55 * (1 - (1 - t) ** 1.9); y = .0 + .62 * sin(5.0 * t) * a; dot(X, y, CG[k % 5], 62 * a ** 1.3 + 4, e=2); tx(X, y, str(P[k]), 34 * a ** 1.3 + 1, 7) if k < 11 else None
    tx(1.35, .55, "$\\infty$", 44, 0)


@d("criba-de-eratostenes")
def _():
    cam(1.02)
    def c(k, i, j):
        n = k + 1
        if n == 1: return None
        return next((q for p, q in ((2, 3), (3, 4), (5, 5), (7, 1)) if n % p == 0 and n > p), 0)
    cuad(12, 8, lambda k, i, j: c(k, i, j) if c(k, i, j) in (0, None) else mix(c(k, i, j), "#2a1230", .45), .235, forma="q", t=lambda k, i, j: str(k + 1), ts=13)
    for k in range(1, 96):
        if c(k, 0, 0) != 0: i, j = k % 12, k // 12; x, y = (i - 5.5) * .235, -(j - 3.5) * .235; seg((x - .08, y - .08), (x + .08, y + .08), c=2, w=2, a=.7, z=9)


@d("espiral-de-ulam")
def _():
    cam(1); nx, ny = 89, 57; I = np.zeros((ny, nx, 3)); I[:] = rgb(7) * 1.3; x = y = 0; dx, dy = 1, 0; n = 1; L_ = 1
    while L_ < 92:
        for _ in range(2):
            for _ in range(L_):
                a, b = x + nx // 2, ny // 2 - y
                if 0 <= a < nx and 0 <= b < ny and PR[n]: I[b, a] = mix(0, 1, min(1, np.hypot(x * .65, y) / 34))
                x += dx; y += dy; n += 1
            dx, dy = -dy, dx
        L_ += 1
    img(I, (-1.591, 1.591, -1.019, 1.019), smooth=False); dot(0, 0, 2, 9)


@d("conjetura-de-los-primos-gemelos")
def _():
    cam(1.04); P = lambda n: (.031 * 1.5 * sqrt(n) * cos(tau * sqrt(n)), .031 * sqrt(n) * sin(tau * sqrt(n))); [dot(*P(n), 6, 3, a=.55) for n in range(1, 1150)]
    [(ln(*zip(*[P(u) for u in lin(n, n + 2, 12)]), 2, 5), dot(*P(n), 0, 10), dot(*P(n + 2), 1, 10)) for n in range(3, 1120) if PR[n] and PR[n + 2]]


@d("primos-gemelos")
def _():
    cam(1); G = ((3, 5), (5, 7), (11, 13), (17, 19), (29, 31), (41, 43))
    for k, (a, b) in enumerate(G): x, y = (-1.0, 0, 1.0)[k % 3], (.45, -.45)[k // 3]; seg((x - .2, y), (x + .2, y), c=2, w=6); bolas((x - .2, x + .2), y, (a, b), (0, 3), 52, 26)


@d("teorema-de-zhang-sobre-huecos-entre-primos")
def _():
    cam(1); g = np.diff(LP[1:90]); X = lin(-1.45, 1.45, len(g)); [seg((x, -.75), (x, -.75 + h * .11), c=1 if h == 2 else 3, w=7) for x, h in zip(X, g)]; seg((-1.6, -.75), (1.6, -.75), c=2, w=2.5); seg((-1.6, -.53), (1.6, -.53), c=0, w=3.5, s="--")


@d("conjetura-de-cramer")
def _():
    win(0, 5000, 0, 78); grid((500, 10)); p = LP[LP < 5000]; g = np.diff(LP)[:len(p)]; [seg((a, 0), (a, b), c=3, w=1.4, a=.8) for a, b in zip(p, g)]; F(lambda x: np.log(x) ** 2, 3, 5000, 0, 5.5); [dot(a, b, 1, 9) for a, b in zip(p, g) if b > 24]


@d("conjetura-de-goldbach")
def _():
    cam(1.02, 0, -.02); P = [int(p) for p in LP if p < 30]; s = .118
    for i, p in enumerate(P):
        for j, q in enumerate(P[: len(P) - i]): x, y = (i - j) * s * 1.28, .88 - (i + j) * .205;
    for i in range(1, 8):
        for j in range(i): pass
    P = [2, 3, 5, 7, 11, 13, 17, 19]; n = len(P); s = .22; o = A2(-n * s / 2, .02)
    for i, p in enumerate(P):
        tx((i - n / 2 + .5) * .3, .84, str(p), 18, 3); tx(-1.35, .62 - i * .2, str(p), 18, 1)
        for j, q in enumerate(P): v = p + q; x, y = (i - n / 2 + .5) * .3, .62 - j * .2; rect(x - .14, y - .09, x + .14, y + .09, 0 if v % 2 == 0 else 6, .85 if v % 2 == 0 else .25, 0); tx(x, y, str(v), 14, 7 if v % 2 == 0 else 2)


@d("conjetura-debil-de-goldbach")
def _():
    cam(1); bolas((-1.15, -.3, .55), .0, (5, 7, 23), (0, 1, 3), 62, 32); [tx(x, 0, "+", 34) for x in (-.72, .12)]; tx(.97, 0, "=", 34); circ(1.32, 0, .2, 4, .9, 3, e=2); tx(1.32, 0, "35", 30, 7); [dot(x, y, 2, 4, a=.4) for x in lin(-1.5, 1.5, 24) for y in (.6, .72, .84, -.6, -.72, -.84)]


@d("teorema-de-chen")
def _():
    cam(1); circ(-1.05, 0, .34, 3, .9, 3, e=2); tx(-1.05, 0, "$2n$", 34, 7); tx(-.53, 0, "=", 38); dot(-.05, 0, 0, 62, e=2); tx(-.05, 0, "$p$", 34, 7); tx(.35, 0, "+", 38); conj(1.02, 0, .46, .3, 1, .3, 4); bolas((.82, 1.22), 0, ("$p_1$", "$p_2$"), 1, 46, 22)


@d("postulado-de-bertrand")
def _():
    cam(1, 0, .15); X = lambda v: -1.4 + 2.8 * log(v / 1.8) / log(70 / 1.8); seg((-1.6, -.35), (1.6, -.35), c=2, w=3)
    for k, n in enumerate((2, 4, 8, 16, 32)): a, b = X(n), X(2 * n); arc((a + b) / 2, -.35, (b - a) / 2, 0, pi, CG[k], 5.5, .25); tx(a, -.55, str(n), 20)
    tx(X(64), -.55, "64", 20); [dot(X(p), -.35, 0, 12) for p in LP if p < 64]


@d("conjetura-de-legendre")
def _():
    cam(1.02); s = .17
    for n in range(1, 9):
        for j in range(n * n, (n + 1) ** 2): i = j - n * n; x = -1.42 + i * s; y = .86 - (n - 1) * .245; c = 1 if i == 0 else 0 if PR[j] else 6; rect(x, y - .2, x + s * .88, y, c, .92 if c != 6 else .35, 0); tx(x + s * .44, y - .1, str(j), 11, 7 if c != 6 else 2)


@d("conjetura-de-buniakovski")
def _():
    win(-.5, 12.6, -10, 165); grid((1, 20)); F(lambda x: x * x + 1, c=3, w=4); [dot(n, n * n + 1, 0 if PR[n * n + 1] else 6, 16 if PR[n * n + 1] else 10, e=2 if PR[n * n + 1] else None) for n in range(1, 13)]


@d("conjetura-de-landau-sobre-n2-1")
def _():
    cam(1); s = .098
    for k, n in enumerate((2, 4, 6)):
        x0 = (-1.35, -.72, .25)[k]; [rect(x0 + i * s * 1.5, -.6 + j * s * 1.5, x0 + i * s * 1.5 + s * 1.35, -.6 + j * s * 1.5 + s * 1.35, 3, .85, 0) for i in range(n) for j in range(n)]; rect(x0, -.6 + n * s * 1.5 + .03, x0 + s * 1.35, -.6 + n * s * 1.5 + .03 + s * 1.35, 0, .95, 0); tx(x0 + n * s * .75, -.8, str(n * n + 1), 28, 0)


@d("teorema-de-green-tao")
def _():
    cam(1.02); s = .0; n0 = [199 + 210 * k for k in range(10)]; cuad(30, 14, lambda k, i, j: 6, .1, forma="o", g=.32); X = [(-1.28 + .284 * k, -.62 + .137 * k) for k in range(10)]; seg(X[0], X[-1], c=1, w=4); [(dot(*p, 0, 36, e=2), tx(*p, str(v), 11, 7)) for p, v in zip(X, n0)]


@d("teorema-de-dirichlet-sobre-progresiones")
def _():
    cam(1.05); n = 12;
    for k in range(1, 12 * 9 + 1): a = pi / 2 - tau * k / n; r = .2 + .0875 * ((k - 1) // n); p = PR[k]; dot(r * cos(a) * 1.0, r * sin(a), 0 if p else 6, 13 if p else 6, a=1 if p else .6)
    [seg((.14 * cos(a), .14 * sin(a)), (1.0 * cos(a), 1.0 * sin(a)), c=3, w=2, a=.8, z=1) for k in (1, 5, 7, 11) for a in [pi / 2 - tau * k / n]]


@d("conjetura-de-erdos-sobre-progresiones-aritmeticas")
def _():
    cam(1); A = [3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47]; X = lambda v: -1.45 + 2.9 * v / 50; [rect(X(v) - .02, -.6, X(v) + .02, -.6 + 3.2 / v, 3, .85, 0) for v in A]; seg((-1.6, -.6), (1.6, -.6), c=2, w=2.5); Q = (5, 17, 29, 41); [dot(X(v), -.6, 0, 15, e=2) for v in Q]; [arc(X(v + 6), -.6, X(12) - X(0) and (X(12) - X(0)) / 2, pi, tau, 0, 3.5) for v in Q[:-1]]


@d("conjetura-de-artin-sobre-raices-primitivas")
def _():
    cam(1.05); p = 29; P = aro(28, .9); x = 1; q = [1]; [q.append(q[-1] * 2 % p) for _ in range(28)]; [seg(P[(a - 1) % 28], P[(b - 1) % 28], c=(0, 1, 5, 3)[i // 7 % 4], w=2.4) for i, (a, b) in enumerate(zip(q, q[1:]))]; [dot(*u, 2, 9) for u in P]


@d("raiz-primitiva")
def _():
    cam(1.06); p = 11; P = aro(10, .82); q = [1]; [q.append(q[-1] * 2 % p) for _ in range(10)]; [arr(A2(*P[a - 1]) + .13 * (A2(*P[b - 1]) - P[a - 1]) / np.hypot(*(A2(*P[b - 1]) - P[a - 1])), A2(*P[b - 1]) - .13 * (A2(*P[b - 1]) - P[a - 1]) / np.hypot(*(A2(*P[b - 1]) - P[a - 1])), 0, 3.6, hs=14) for a, b in zip(q, q[1:])]; [(dot(*u, 1 if i == 0 else 3, 32, e=2), tx(*u, str(i + 1), 19, 7)) for i, u in enumerate(P)]


@d("conjetura-de-mertens")
def _():
    win(0, 3000, -62, 62); grid((300, 20)); n = 3000; mu = np.ones(n + 1, int)
    for p in LP[LP <= n]: mu[p::p] *= -1; mu[p * p::p * p] = 0
    seg((0, 0), (3000, 0), c=2, w=2); [F(lambda x: s * np.sqrt(x), c=1, w=4) for s in (1, -1)]; ln(np.arange(1, n + 1), np.cumsum(mu[1:]), 0, 2.6)


@d("funcion-de-mobius")
def _():
    cam(1.02); n = 96; mu = np.ones(n + 1, int)
    for p in LP[LP <= n]: mu[p::p] *= -1; mu[p * p::p * p] = 0
    cuad(12, 8, lambda k, i, j: {1: 0, 0: 6, -1: 1}[mu[k + 1]], .235, t=lambda k, i, j: {1: "+", 0: "0", -1: "−"}[mu[k + 1]], ts=17)


@d("formula-de-inversion-de-mobius")
def _():
    cam(1.04); from itertools import combinations; N = {1: (0, -.85), 2: (-.8, -.28), 3: (0, -.28), 5: (.8, -.28), 6: (-.8, .28), 10: (0, .28), 15: (.8, .28), 30: (0, .85)}; [seg(N[a], N[b], c=2, w=2.8) for a in N for b in N if b % a == 0 and PR[b // a]]; mu = {1: 1, 2: -1, 3: -1, 5: -1, 6: 1, 10: 1, 15: 1, 30: -1}; [(dot(*p, 0 if mu[k] > 0 else 1, 44, e=2), tx(*p, str(k), 22, 7)) for k, p in N.items()]


@d("funcion-de-von-mangoldt")
def _():
    win(0, 41, -.3, 4.2); grid((4, 1)); seg((0, 0), (41, 0), c=2, w=2.5)
    for n in range(2, 41):
        f = [p for p in LP if p <= n and n % p == 0]
        if len(f) == 1: seg((n, 0), (n, log(f[0])), c=0 if n == f[0] else 1, w=6); dot(n, log(f[0]), 2, 9)


@d("funcion-phi-de-euler")
def _():
    win(0, 500, 0, 520); grid((50, 50)); ph = np.arange(501)
    for p in LP[LP <= 500]: ph[p::p] -= ph[p::p] // p
    L.ax.scatter(np.arange(1, 501), ph[1:], s=26, color=[col(1 if PR[n] else 0 if n % 2 else 3) for n in range(1, 501)], lw=0, zorder=3)


@d("funcion-divisor")
def _():
    cam(1); D_ = (1, 2, 3, 4, 6, 12); s = .1; x = -1.3
    for i, d_ in enumerate(D_): rect(x, -.5 , x + .3, -.5 + d_ * .1, CG[i], .85, 2, e=2); tx(x + .15, -.7, str(d_), 24); x += .37
    tx(1.2, .0, "28", 46, 0); tx(1.2, .38, "$\\sigma(12)$", 24) ; [tx(-.965 + .37 * i, -.7, "+", 16) for i in range(5)]


@d("funcion-tau-de-ramanujan")
def _():
    N = 60; c = np.zeros(N + 2); c[0] = 1
    for n in range(1, N + 1):
        for _ in range(24): c[n:] -= c[:-n].copy() if n else 0
    cam(1); t = c[:N]; v = np.array([t[n - 1] / n ** 5.5 for n in range(1, N + 1)]); X = lin(-1.45, 1.45, N); [rect(x - .018, 0, x + .018, h * .5, 0 if h > 0 else 1, .9, 0) for x, h in zip(X, v)]; seg((-1.6, 0), (1.6, 0), c=2, w=2.5); [seg((-1.6, s * .95), (1.6, s * .95), c=3, w=3, s="--") for s in (1, -1)]


@d("numero-de-skewes")
def _():
    cam(1.02); tx(-.62, -.35, "e", 120, 0); tx(.05, .12, "e", 84, 1); tx(.52, .44, "e", 58, 4); tx(.95, .7, "79", 44, 3)


@d("conjetura-de-gilbreath")
def _():
    cam(1.02, .0, .0); r = [int(p) for p in LP[:13]]; n = 13; s = .215
    for i in range(8):
        for j, v in enumerate(r[:13 - i]): x, y = -1.3 + (j + i / 2) * s, .78 - i * .22; c = 3 if i == 0 else 0 if j == 0 else 6; circ(x, y, .092, c, .9 if c != 6 else .45, 0); tx(x, y, str(v), 14, 7 if c != 6 else 2)
        r = [abs(a - b) for a, b in zip(r, r[1:])]


@d("numero-compuesto")
def _():
    cam(1); cuad(5, 3, lambda k, i, j: CG[j], .42, -.2, 0, "q"); tx(-.2, -.82, "$15=3\\times5$", 28); tx(1.2, .0, "15", 60, 0)


@d("teorema-fundamental-de-la-aritmetica")
def _():
    cam(1.04, 0, .02); P = {"a": (0, .82, 360), "b": (-.65, .34, 8), "c": (.65, .34, 45), "d": (-.95, -.16, 2), "e": (-.4, -.16, 4), "f": (.4, -.16, 9), "g": (.95, -.16, 5), "h": (-.62, -.66, 2), "i": (-.2, -.66, 2), "j": (.2, -.66, 3), "k": (.62, -.66, 3)}; [seg(P[a][:2], P[b][:2], c=2, w=4) for a, b in ("ab", "ac", "bd", "be", "cf", "cg", "eh", "ei", "fj", "fk")]; [(dot(*p[:2], 0 if PR[p[2]] else 3, 42, e=2), tx(*p[:2], str(p[2]), 20, 7)) for p in P.values()]; tx(1.15, .8, "$2^3\\,3^2\\,5$", 26, 0)


@d("lema-de-euclides")
def _():
    cam(1); ficha(-.35, .35, "$6$", 3, .28, 40); ficha(.35, .35, "$35$", 1, .28, 40); tx(0, .35, "$\\cdot$", 60); dot(0, -.5, 0, 70, e=2); tx(0, -.5, "$5$", 40, 7); arr((.1, -.24), (.32, .02), 0, 5.5, hs=20); seg((-.1, -.24), (-.32, .02), c=6, w=3.5, s="--")


@d("primo-de-sophie-germain")
def _():
    cam(1); x = [-1.25, -.62, .02, .66, 1.25]; v = (2, 5, 11, 23, 47); bolas(x, 0, v, (0, 1, 4, 3, 5), 58, 28); [arr((a + .12, .28), (b - .12, .28), 2, 3.5, cv=-.45, hs=16) for a, b in zip(x, x[1:])]; tx(0, .74, "$2p+1$", 32)


@d("primos-de-mersenne")
def _():
    cam(1.02)
    for k, p in enumerate((2, 3, 5, 7, 13)): y = .72 - k * .36; [rect(-1.1 + i * .145, y - .12, -1.1 + i * .145 + .13, y + .12, 0, .9, 0) or tx(-1.035 + i * .145, y, "1", 15, 7) for i in range(p)]; tx(-1.35, y, f"$M_{{{p}}}$", 22); tx(-1.1 + p * .145 + .2 + .02 * len(str(2 ** p - 1)), y, str(2 ** p - 1), 18, 3) if p < 13 else None


@d("numero-de-fermat")
def _():
    cam(1.05)
    for n, r, c in ((3, .3, 1), (5, .52, 0), (17, .74, 3), (257, .96, 4)): p = aro(n, r); poly(p, c, .08, 4); [dot(*q, c, 10 if n < 20 else 0) for q in p] if n < 20 else None
    [tx(x, y, t, 22, c) for x, y, t, c in ((1.3, .75, "257", 4), (1.3, .42, "17", 3), (1.3, .09, "5", 0), (1.3, -.24, "3", 1))]


@d("numero-de-carmichael")
def _():
    cam(1); tx(0, .5, "561", 70, 0); bolas((-.75, 0, .75), -.4, (3, 11, 17), (1, 3, 4), 70, 34); [seg((0, .25), (x, -.15), c=2, w=4) for x in (-.75, 0, .75)]


@d("test-de-miller-rabin")
def _():
    cam(1); n = 221; a = 47; X = (-1.2, -.45, .3); v = [pow(174, 55, 221), pow(174, 110, 221)]; bolas((-1.1, -.2), .25, v, (3, 1), 70, 24); arr((-.82, .25), (-.48, .25), 2, 4, hs=18); tx(-.65, .5, "$x^2$", 24); arr((.1, .25), (.5, .25), 2, 4, hs=18); tx(1.0, .25, "$-1$", 44, 1); tx(0, -.5, "$174^{55}\\ \\mathrm{mod}\\ 221$", 30)


# ---------------------------------------------------------------- congruencias

def _reloj(n, r=.84, f=None, ts=20, s=32, y=0, ini=0):
    p = aro(n, r, y=y)
    for i, q in enumerate(p):
        dot(*q, f(i) if f else 3, s, e=2)
        tx(*q, str(i + ini), ts, 7)
    return p


@d("congruencia")
def _():
    cam(1.05); n = 7
    t = lin(0, 3 * n - .5, 900); r = .34 + .2 * t / n; ln(r * cos(pi / 2 - tau * t / n), r * sin(pi / 2 - tau * t / n), 2, 2.5, .6)
    for k in range(3 * n): r = .34 + .2 * k / n; a = pi / 2 - tau * k / n; dot(r * cos(a), r * sin(a), CG[k % n % 6] if k % n != 6 else mix(0, 1, .5), 26, e=2); tx(r * cos(a), r * sin(a), str(k), 15, 7)
    [seg((.1 * cos(a), .1 * sin(a)), (1.1 * cos(a), 1.1 * sin(a)), c=2, w=1.2, a=.4, z=1) for a in [pi / 2 - tau * k / n for k in range(n)]]


@d("teorema-chino-del-resto")
def _():
    cam(1); M = [[next(x for x in range(15) if x % 3 == i and x % 5 == j) for j in range(5)] for i in range(3)]; mat(M, None, .42, .12, -.1, lambda i, j, v: 0 if v == 8 else 3, 26); [tx(.12 + (j - 2) * .42, .72, str(j), 22, 1) for j in range(5)]; [tx(-1.15, -.1 + (1 - i) * .42, str(i), 22, 4) for i in range(3)]


@d("pequeno-teorema-de-fermat")
def _():
    cam(1.05); from itertools import product; P = aro(8, .82); p = 3; C = [(0, 0, 1), (0, 1, 1)]
    for k, co in enumerate(((1, 0, 0), (1, 1, 0))):
        x = (-.8, .8)[k]
        for j in range(3): a = pi / 2 - tau * j / 3; cx, cy = x + .48 * cos(a), .48 * sin(a); q = aro(3, .17, x=cx, y=cy); circ(cx, cy, .17, 2, 0, 3); [dot(*u, (3, 0)[co[(i + j) % 3]], 18, e=2) for i, u in enumerate(q)]; b = a - .62; arr((x + .48 * cos(b + .12), .48 * sin(b + .12)), (x + .48 * cos(b - .3), .48 * sin(b - .3)), 1, 3, hs=13)


@d("teorema-de-euler-sobre-congruencias")
def _():
    cam(1.05); p = _reloj(10, .84, lambda i: 0 if gcd(i, 10) == 1 else 6); q = [1, 3, 9, 7, 1]; [arr(A2(*p[a]) + .14 * (A2(*p[b]) - p[a]) / np.hypot(*(A2(*p[b]) - p[a])), A2(*p[b]) - .14 * (A2(*p[b]) - p[a]) / np.hypot(*(A2(*p[b]) - p[a])), 1, 5, hs=18) for a, b in zip(q, q[1:])]; tx(0, 0, "$3^4\\equiv1$", 30)


@d("teorema-de-wilson")
def _():
    cam(1.05); p = [A2(*u) for u in aro(10, .84)]; [(seg(p[a - 1], p[pow(a, -1, 11) - 1], c=CG[a % 6], w=5)) for a in range(2, 10) if a < pow(a, -1, 11)]; [(dot(*u, 1 if i in (0, 9) else 3, 34, e=2), tx(*u, str(i + 1), 20, 7)) for i, u in enumerate(p)]


@d("inverso-modular")
def _():
    cam(1.04); tabla(range(1, 7), lambda a, b: a * b % 7, .29, et=[str(i) for i in range(1, 7)], ts=20, cs=[0, 6, 6, 6, 6, 6])


@d("residuo-cuadratico")
def _():
    cam(1.05); p = 13; P = [A2(*u) for u in aro(12, .84)]; Q = {x * x % p for x in range(1, p)}; [arr(P[x - 1] * .87, P[x * x % p - 1] * .87, 2, 2.6, hs=12, a=.7) for x in range(2, 12) if x * x % p != x]; [(dot(*u, 0 if i + 1 in Q else 6, 32, e=2), tx(*u, str(i + 1), 18, 7 if i + 1 in Q else 2)) for i, u in enumerate(P)]


@d("simbolo-de-legendre")
def _():
    cam(1); p = 17; Q = {x * x % p for x in range(1, p)}; X = lin(-1.4, 1.4, 16); [(rect(x - .075, 0, x + .075, .42 if a in Q else -.42, 0 if a in Q else 1, .9, 0), tx(x, (.55 if a in Q else -.55), "+1" if a in Q else "−1", 12, 0 if a in Q else 1), tx(x, -.12 if a in Q else .12, str(a), 14)) for a, x in zip(range(1, 17), X)]; seg((-1.55, 0), (1.55, 0), c=2, w=2.5)


@d("ley-de-reciprocidad-cuadratica")
def _():
    cam(1.03); P = [int(p) for p in LP[1:13]]; J = lambda a, p: 1 if pow(a, (p - 1) // 2, p) == 1 else -1; M = [[0 if p == q else J(q, p) for q in P] for p in P]; s = .148; mat(M, lambda *_: "", s, .05, -.05, lambda i, j, v: 7 if v == 0 else (0 if v > 0 else 3) if M[i][j] == M[j][i] else (mix(0, 1, .75) if v > 0 else 5), al=.95); [(tx(.05 + (i - 5.5) * s, .94, str(p), 12), tx(-.95, -.05 + (5.5 - i) * s, str(p), 12)) for i, p in enumerate(P)]


@d("caracter-de-dirichlet")
def _():
    cam(1.05); circ(0, 0, .82, 3, .07, 3); ejes(); chi = {1: 0, 2: 1, 4: 2, 3: 3}; [(dot(.82 * cos(pi / 2 * k), .82 * sin(pi / 2 * k), CG[k], 46, e=2), tx(.82 * cos(pi / 2 * k), .82 * sin(pi / 2 * k), f"$\\chi({n})$", 17, 7)) for n, k in chi.items()]; [arc(0, 0, .55, pi / 2 * k + .25, pi / 2 * (k + 1) - .35, 0, 4) for k in range(4)]; [arr((.55 * cos(a), .55 * sin(a)), (.55 * cos(a + .06), .55 * sin(a + .06)), 0, 4, hs=16) for a in pi / 2 * np.arange(1, 5) - .37]


@d("criptografia-rsa")
def _():
    cam(1); rect(-.42, -.62, .42, .14, 0, .95, 4, e=2); arc(0, .14, .28, 0, pi, 2, 11); dot(0, -.18, 7, 20); seg((0, -.2), (0, -.42), c=7, w=7, z=7); bolas((-1.2, 1.2), -.2, ("$p$", "$q$"), (3, 1), 60, 32); [arr((s * 1.0, -.2), (s * .5, -.2), 2, 4.5, hs=18) for s in (1, -1)]; tx(0, .78, "$n=pq$", 32)


@d("identidad-de-bezout")
def _():
    cam(1, 0, .0); X = lambda v: -1.35 + 2.7 * v / 22; seg((-1.6, 0), (1.6, 0), c=2, w=2.5); [seg((X(k), -.05), (X(k), .05), c=2, w=2) for k in range(23)]; [arc(X(7 * k + 3.5), 0, X(3.5) - X(0), 0, pi, 0, 5, .2) for k in range(3)]; [arc(X(5 * k + 2.5), 0, X(2.5) - X(0), pi, tau, 1, 5, .2) for k in range(4)]; seg((X(20), 0), (X(21), 0), c=4, w=11, z=7); tx(X(10), .7, "$3\\cdot7-4\\cdot5=1$", 30); dot(X(0), 0, 2, 12)


@d("algoritmo-de-euclides")
def _():
    cam(1.0, 0, 0); a, b = 45, 28; W, H = 2.7, 2.7 * 28 / 45; x, y = -W / 2, -H / 2; s = W / 45; k = 0
    while b:
        while a >= b: rect(x, y, x + b * s, y + b * s, CG[k % 6], .8, 3, e=2); (tx(x + b * s / 2, y + b * s / 2, str(b), min(40, 8 + b * 2.2), 7) if b > 4 else None); x, y, a = (x + b * s, y, a - b) if k % 2 == 0 else (x, y + b * s, a - b)
        a, b = b, a; k += 1


@d("division-euclidea")
def _():
    cam(1); k = 0
    for g in range(4): x = -1.12 + .62 * g; rect(x - .26, -.62, x + .26, .62, 3, .2, 3.5); [dot(x + (i % 2 - .5) * .22, .42 - (i // 2) * .28 - (0 if i < 6 else .0), 0, 17) for i in range(5)]
    [dot(1.3, .42 - i * .28, 1, 17) for i in range(3)]; tx(1.3, -.5, "$r$", 32, 1); tx(-.2, -.82, "$23=5\\cdot4+3$", 28)


@d("divisibilidad")
def _():
    cam(1.04); N = {1: (0, -.85), 2: (-.6, -.35), 3: (.6, -.35), 4: (-.95, .2), 6: (0, .2), 9: (.95, .2), 12: (-.5, .72), 18: (.5, .72)}; N = {1: (0, -.85), 2: (-.5, -.4), 3: (.5, -.4), 4: (-1.0, .05), 6: (0, .05), 9: (1.0, .05), 12: (-.5, .45), 18: (.5, .45), 36: (0, .87)}; [seg(N[a], N[b], c=3 if b // a == 2 else 1, w=4) for a in N for b in N if b % a == 0 and PR[b // a]]; [(dot(*p, 0, 38, e=2), tx(*p, str(k), 19, 7)) for k, p in N.items()]


@d("maximo-comun-divisor")
def _():
    cam(1); conj(-.42, 0, .85, .72, 3, .3, 4.5); conj(.42, 0, .85, .72, 1, .3, 4.5); bolas((-.12, .12), 0, (2, 3), 0, 40, 26); bolas((-.85,), 0, (2,), 3, 40, 26); bolas((.85,), 0, (3,), 1, 40, 26); tx(-1.32, .72, "12", 36, 3); tx(1.32, .72, "18", 36, 1); tx(0, -.85, "$2\\cdot3=6$", 28, 0)


@d("minimo-comun-multiplo")
def _():
    cam(1); X = lambda v: -1.35 + 2.7 * v / 12; [rect(X(4 * k) + .015, .12, X(4 * k + 4) - .015, .48, 3, .85, 0) or tx(X(4 * k + 2), .3, "4", 30, 7) for k in range(3)]; [rect(X(6 * k) + .015, -.48, X(6 * k + 6) - .015, -.12, 1, .85, 0) or tx(X(6 * k + 3), -.3, "6", 30, 7) for k in range(2)]; [seg((X(v), -.62), (X(v), .62), c=0, w=4.5, s="--") for v in (0, 12)]; tx(X(12), -.8, "12", 32, 0)


@d("numeros-coprimos")
def _():
    cam(1); s = .0265; n = 110; X, Y = np.meshgrid(np.arange(1, n), np.arange(1, 70)); G = np.gcd(X, Y); I = np.zeros(G.shape + (3,)); I[:] = rgb(7); I[G == 1] = rgb(0); I[(G > 1)] = np.array([mix("#1b4a42", 3, .0)]); img(I[::-1], (-1.61, 1.61, -1.02, 1.02), smooth=False);


@d("criterio-de-divisibilidad-por-3-y-9")
def _():
    cam(1); D_ = (4, 7, 2, 5); X = (-.9, -.3, .3, .9); [ficha(x, .42, str(v), 3, .24, 40) for x, v in zip(X, D_)]; [seg((x, .14), (0, -.2), c=2, w=3) for x in X]; circ(0, -.48, .3, 0, .95, 3, e=2); tx(0, -.48, "18", 38, 7); tx(.85, -.48, "$9\\mid18$", 30, 0)


@d("criterio-de-divisibilidad-por-11")
def _():
    cam(1); D_ = (9, 1, 8, 2, 8); X = lin(-1.1, 1.1, 5); [(ficha(x, .15, str(v), (0, 1)[i % 2], .22, 38), tx(x, .6, "+" if i % 2 == 0 else "−", 38, (0, 1)[i % 2])) for i, (x, v) in enumerate(zip(X, D_))]; tx(0, -.55, "$9-1+8-2+8=22$", 32)


# ---------------------------------------------------------------- curvas elípticas, formas modulares

@d("curva-eliptica")
def _():
    V(-2.6, 3.0, -1.95, 1.95, (.5, .5)); a, b = -2, 1.2; ell(a, b, 0, 6); f = lambda x: x ** 3 + a * x + b; P = A2(-1.5, sqrt(f(-1.5))); Q = A2(.3, sqrt(f(.3))); m = (Q[1] - P[1]) / (Q[0] - P[0]); x = m * m - P[0] - Q[0]; R = A2(x, P[1] + m * (x - P[0])); u = (R - P) / np.hypot(*(R - P)); seg(P - u * 9, R + u * 9, c=3, w=3.5); seg(R, R * (1, -1), c=1, w=3.5, s="--"); [dot(*p, 2, 14) for p in (P, Q, R)]; dot(*(R * (1, -1)), 1, 17); tx(P[0] - .1, P[1] + .3, "$P$", 24); tx(Q[0] + .15, Q[1] + .3, "$Q$", 24); tx(R[0] + .55, -R[1] + .0, "$P+Q$", 24, 1)


@d("teorema-de-mordell-weil")
def _():
    from fractions import Fraction as Q_
    win(-2.6, 4.6, -5.0 / 2, 5.0 / 2); grid((.5, .5)); ejes(); a, b = Q_(-1), Q_(1) * 1; a, b = Q_(-4), Q_(4); win(-2.8, 5.2, -5.2, 5.2); ell(-4, 4, 3, 5)
    def suma(P, R):
        if P == R: m = (3 * P[0] ** 2 + a) / (2 * P[1])
        else: m = (R[1] - P[1]) / (R[0] - P[0])
        x = m * m - P[0] - R[0]; return x, m * (P[0] - x) - P[1]
    P = (Q_(0), Q_(2)); G = [P]; [G.append(suma(G[-1], P)) for _ in range(13)]; [[dot(float(p[0]), s * float(p[1]), 0 if k == 0 else 1, 16 if k == 0 else 12) for s in (1, -1)] for k, p in enumerate(G) if abs(p[0]) < 5.5 and abs(p[1]) < 5.5]


@d("teorema-de-mazur")
def _():
    cam(1.04)
    for k in range(11): n = (1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 12)[k]; x, y = (-1.2 + .48 * (k % 6), .55 - .62 * (k // 6)); p = aro(n, .17 if n > 1 else 0, x=x, y=y); poly(p, 0, .3, 2.5) if n > 2 else seg(p[0], p[-1], c=0, w=2.5); [dot(*q, 0, 7) for q in p]
    for k, m in enumerate((1, 2, 3, 4)): x, y = -1.05 + .62 * k + .15, -.7; [(lambda p: (poly(p, 3, .2, 2.5) if 2 * m > 2 else seg(p[0], p[1], c=3, w=2.5), [dot(*q, 3, 7) for q in p]))(aro(2 * m, r, x=x, y=y)) for r in (.2, .1)]


@d("conjetura-de-birch-y-swinnerton-dyer")
def _():
    win(.0, 7.0, 0, 6.2); grid((1, 1)); P = LP[LP < 1500]; cs = (3, 4, 0, 1)
    for (a, b), c in zip(((-1, 0), (0, -2), (-82, 0), (-7 * 1, 10)), cs):
        s, X, Y = 0, [], []
        for p in P[2:]:
            if (4 * a ** 3 + 27 * b * b) % p == 0: continue
            x = np.arange(p); q = (x ** 3 + a * x + b) % p; sq = np.zeros(p, int); np.add.at(sq, x * x % p, 1); N = sq[q].sum() + 1; s += log(N / p); X.append(log(log(p)) * 6.2 - 4.6); Y.append(s)
        ln(np.array(X), 1.2 + np.array(Y) * 1.15, c, 3.6)


@d("teorema-de-modularidad")
def _():
    win(-5.2, 5.2, -3.27, 3.27); (x0, x1), (y0, y1) = L.ax.get_xlim(), L.ax.get_ylim(); X, Y = np.meshgrid(lin(x0, x1, 500), lin(y0, y1, 500)); L.ax.contour(X, Y, Y ** 2 - ((X + 3.1) ** 3 - 2 * (X + 3.1) + 1.2), [0], colors=[col(0)], linewidths=6, zorder=3); win(x0, x1, y0, y1)
    X, Y = np.meshgrid(lin(-1, 1, 620), lin(1, -1, 620)); k = np.hypot(X, Y) < .99; q = np.where(k, X + 1j * Y, 0); F_ = q.copy()
    for n in range(1, 160): F_ = F_ * (1 - q ** n) ** 2 * (1 - q ** (11 * n)) ** 2
    m = np.log2(np.abs(F_) * np.maximum(-np.log(np.maximum(np.abs(q), 1e-9)), 1e-9) + 1e-300); img(np.dstack([rueda(np.angle(F_) % tau, (.36 + .16 * (m % 1))[..., None], .5) * .85, k * 1.0]), (.9, 4.9, -2, 2), z=2); circ(2.9, 0, 2, 2, 0, 4); arr((-.75, 0), (.65, 0), 2, 5, hs=20); arr((.65, 0), (-.75, 0), 2, 5, hs=20)


@d("forma-modular")
def _():
    X, Y = pix(1.04); z = X + 1j * Y; k = np.abs(z) < .995; q = np.where(k, z, 0); D_ = q.copy(); n = 1
    for n in range(1, 260): D_ = D_ * (1 - q ** n) ** 24
    r = np.abs(q); tz = np.log(np.maximum(r, 1e-9)) / -tau; m = np.log2(np.abs(D_) * np.maximum(tz, 1e-9) ** 6 + 1e-300); C = rueda(np.angle(D_) % tau, (.38 + .16 * (m % 1))[..., None], .55) * .9; img(np.dstack([C, k * 1.0]), z=1); circ(0, 0, 1, 2, 0, 4)


@d("invariante-j")
def _():
    X, Y = pix(1, 0, 1.0); z = X * 1.05 + 1j * np.maximum(Y * .9 + .1 + .03, .02); z = np.where(z.imag < .04, z.real + .04j, z)
    for _ in range(60): z = z - np.round(z.real); z = np.where(np.abs(z) < 1 - 1e-12, -1 / z, z)
    q = exp(2j * pi * z); E = 1 + 240 * sum((n ** 3) * q ** n / (1 - q ** n) for n in range(1, 12)); D_ = q * np.prod([(1 - q ** n) ** 24 for n in range(1, 12)], 0); j = E ** 3 / D_ / 1728; m = np.log2(np.abs(j) + 1e-300); C = rueda(np.angle(j) % tau, (.36 + .16 * (m % 1))[..., None], .52) * .88; img(C, z=1)


@d("curva-modular")
def _():
    cam(1, 0, .92); w = .95
    cols = (3, 5, 4); P = lambda g, z: (g[0] * z + g[1]) / (g[2] * z + g[3])
    b = np.r_[[(.5 + 1j * y) for y in lin(6, sqrt(3) / 2, 60)], exp(1j * lin(pi / 3, 2 * pi / 3, 40)), [(-.5 + 1j * y) for y in lin(sqrt(3) / 2, 6, 60)]]; G = {(1, 0, 0, 1)}; fr = list(G)
    for _ in range(9):
        nu = []
        for a_, b_, c_, d__ in fr:
            for h in ((a_, a_ + b_, c_, c_ + d__), (a_, b_ - a_, c_, d__ - c_), (b_, -a_, d__, -c_)):
                h = h if (h[2], h[3]) > (0, 0) or h[2] > 0 or (h[2] == 0 and h[3] > 0) else tuple(-x for x in h)
                if h not in G: G.add(h); nu.append(h)
        fr = nu
    for g in G:
        q = P(g, b); p = np.c_[q.real * w, q.imag * w]
        if np.ptp(p[:, 0]) > .012 and abs(p[:, 0].mean()) < 2.2: poly(p, 0 if g == (1, 0, 0, 1) else 3, .85 if g == (1, 0, 0, 1) else .22 + .25 * ((g[2] + g[3]) % 2), 1.8, 2)


@d("programa-de-langlands")
def _():
    cam(1); conj(-.95, 0, .5, .8, 3, .25, 4.5); conj(.95, 0, .5, .8, 0, .25, 4.5); p = aro(5, .3, x=-.95); [seg(p[i], p[(i + 2) % 5], c=3, w=3.5) for i in range(5)]; [dot(*q, 1, 13) for q in p]; x = lin(.6, 1.3, 200); [ln(x, y + .13 * sin(18 * x * k / 2), c, 3.5) for y, k, c in ((.35, 1, 0), (0, 2, 1), (-.35, 3, 4))]; [arr((a, y), (b, y), 2, 4.5, hs=20) for a, b, y in ((-.38, .38, .12), (.38, -.38, -.12))]; tx(-.95, -.93, "Galois", 20, 3); tx(.95, -.93, "automorfas", 20, 0)


@d("ultimo-teorema-de-fermat")
def _():
    win(-2.0, 2.0, -1.257, 1.257); grid(.25); ejes(); [impl(lambda x, y: np.abs(x) ** n + np.abs(y) ** n - 1, c, 4) for n, c in ((2, 2), (3, 0), (4, 1), (6, 4), (12, 5))]; [dot(x, y, 3, 14) for x, y in ((1, 0), (0, 1), (-1, 0), (0, -1))]


@d("teorema-de-faltings")
def _():
    ver(90, 38, .68); from geometria2 import bola; toro(.62, .3, 5, at=(.72, 0, 0), malla=(22, 10)); toro(.62, .3, 5, at=(-.72, 0, 0), malla=(22, 10)); [bola(A2(x + (.62 + .31 * cos(v)) * cos(u), (.62 + .31 * cos(v)) * sin(u), .31 * sin(v)), .075, 0) for x, u, v in ((.72, .4, 1.1), (.72, 1.9, .9), (.72, -1.2, 1.2), (-.72, 1.3, 1.0), (-.72, 3.4, 1.2), (-.72, 4.6, .8))]


@d("conjeturas-de-weil")
def _():
    cam(1.04); p = 23; s = 1.85 / p; pts_ = [(x, y) for x in range(p) for y in range(p) if (y * y - x ** 3 - 3 * x - 7) % p == 0]; o = -p * s / 2; [dot(o + (i + .5) * s, o + (j + .5) * s, 6, 4, a=.6) for i in range(p) for j in range(p)]; [dot(o + (x + .5) * s, o + (y + .5) * s, 0 if y > p / 2 else 3, 15) for x, y in pts_]; rect(o, o, -o, -o, 2, 0, 3)


@d("adeles")
def _():
    cam(1); seg((-1.5, .72), (1.5, .72), c=2, w=5); tx(1.38, .9, "$\\mathbb{R}$", 26)
    def r(x, y, R, p, n, c): circ(x, y, R, c, .22, 2.2); [r(*q, R / (1 + 1 / sin(pi / p)) * .98 if p > 2 else R * .48, p, n - 1, c) for q in [(x + (R - (R / (1 + 1 / sin(pi / p)) if p > 2 else R / 2)) * cos(pi / 2 + tau * k / p), y + (R - (R / (1 + 1 / sin(pi / p)) if p > 2 else R / 2)) * sin(pi / 2 + tau * k / p)) for k in range(p)]] if n else None
    [(r(x, -.12, .46, p, k, c), tx(x, -.8, f"$\\mathbb{{Q}}_{p}$", 26, c)) for x, p, k, c in ((-1.05, 2, 4, 3), (0, 3, 3, 0), (1.05, 5, 2, 1))]


@d("numeros-p-adicos")
def _():
    cam(1.05)
    def r(x, y, R, n, c):
        circ(x, y, R, c, .3, 2.5)
        if n: q = R / (1 + 2 / sqrt(3)); [r(x + (R - q) * cos(pi / 2 + tau * k / 3), y + (R - q) * sin(pi / 2 + tau * k / 3), q * .97, n - 1, (0, 1, 3, 4, 5)[(n + k) % 5]) for k in range(3)]
    r(0, 0, .98, 5, 3)


@d("espacio-perfectoide")
def _():
    cam(1.04); n = 7
    for k in range(n): r = .95 * .74 ** k; t = lin(0, tau, 900); q = r * (1 + .13 * cos(3 ** min(k + 1, 4) * t)); ln(q * cos(t), q * sin(t), CG[k % 5], 3.5 - .3 * k)
    dot(0, 0, 2, 12)


@d("lema-de-hensel")
def _():
    cam(1.05); circ(0, 0, .98, 3, .2, 3); x, y, R = 0, 0, .98
    for k, c in ((0, 4), (1, 0), (2, 1), (3, 5)): q = R / (1 + 1 / sin(pi / 5)) * 1.0; C = [(x + (R - q) * cos(pi / 2 + tau * i / 5), y + (R - q) * sin(pi / 2 + tau * i / 5)) for i in range(5)]; [circ(*p, q * .95, c, .65 if i == (1, 4, 2, 0)[k] else .15, 2.5) for i, p in enumerate(C)]; x, y = C[(1, 4, 2, 0)[k]]; R = q * .95
    tx(1.3, .0, "$a$", 40, 0); arr((1.2, -.0), (x + .06, y), 0, 3, cv=.2, hs=14)


# ---------------------------------------------------------------- diofánticas y aproximación

@d("ternas-pitagoricas")
def _():
    cam(1.02, .0, .0); win(0, 320, 0, 201); pt = [(a * k, b * k) for m in range(2, 22) for n in range(1, m) if (m - n) % 2 and gcd(m, n) == 1 for a, b in ((m * m - n * n, 2 * m * n), (2 * m * n, m * m - n * n)) for k in range(1, 60)]; q = np.array([p for p in set(pt) if p[0] < 320 and p[1] < 201]); L.ax.scatter(q[:, 0], q[:, 1], s=16, color=[col(0 if gcd(int(a), int(b)) == 1 else 3) for a, b in q], lw=0, zorder=3); [seg((0, 0), (a * 80, b * 80), c=1, w=2, a=.7) for a, b in ((3, 4), (4, 3), (5, 12), (12, 5), (15, 8), (8, 15))]


@d("ecuacion-diofantica")
def _():
    win(-5.2, 5.2, -3.27, 3.27); [dot(i, j, 6, 6) for i in range(-5, 6) for j in range(-3, 4)]; ejes(); F(lambda x: (1 - 2 * x) / 3, w=5.5); [dot(x, (1 - 2 * x) // 3, 1, 18, e=2) for x in (-4, -1, 2, 5)]


@d("ecuacion-de-pell")
def _():
    win(-.5, 20, -.6, 12.3); [dot(i, j, 6, 4) for i in range(21) for j in range(13)]; F(lambda x: np.sqrt(np.clip((x * x - 1) / 2, 0, None)), 1, 20, w=5); F(lambda x: x / sqrt(2), 0, 20, 2, 2, s="--"); [dot(a, b, 1, 18, e=2) for a, b in ((1, 0), (3, 2), (17, 12))]; [tx(a - 1.2, b + 1.1, f"$({a},{b})$", 22) for a, b in ((3, 2),)]; tx(14.2, 11.4, "$(17,12)$", 22)


@d("teorema-de-mihailescu")
def _():
    cam(1); [rect(-1.2 + i * .25, -.36 + j * .25, -1.2 + i * .25 + .23, -.36 + j * .25 + .23, 0 if (i, j) != (2, 2) else 1, .9, 0) for i in range(3) for j in range(3)]; tx(-.83, -.65, "$3^2$", 34, 0); tx(-.05, 0, "$-1=$", 34)
    v = np.array(solidos(6)); L.ax.set_zorder(1); ver(30, 22, .36, .95, .0); [poliedro(v * .48 * sqrt(3) * 1.15 * .58 + A2(a, b, c) * .5, (3,), rb=.022) for a in (-1, 1) for b in (-1, 1) for c in (-1, 1)]; tx(.95, -.75, "$2^3$", 34, 3)


@d("conjetura-abc")
def _():
    cam(1); bolas((-1.05, 0, 1.1), .35, ("1", "8", "9"), (3, 1, 0), 78, 40); tx(-.52, .35, "+", 40); tx(.55, .35, "=", 40); tx(0, -.45, "$\\mathrm{rad}(1\\cdot2^3\\cdot3^2)=2\\cdot3=6$", 26)


@d("conjetura-de-beal")
def _():
    cam(1); [ficha(x, 0, t, c, .3, 44) for x, t, c in ((-1.05, "$3^3$", 3), (0, "$6^3$", 1), (1.05, "$3^5$", 0))]; tx(-.52, 0, "+", 42); tx(.52, 0, "=", 42); [seg((x, -.34), (0, -.72), c=2, w=3) for x in (-1.05, 0, 1.05)]; dot(0, -.75, 4, 44, e=2); tx(0, -.75, "3", 28, 7)


@d("conjetura-de-fermat-catalan")
def _():
    cam(1.02); E = (("2^5", "7^2", "3^4"), ("7^3", "13^2", "2^9"), ("2^7", "17^3", "71^2"), ("3^5", "11^4", "122^2")); [(ficha(-.95, y, f"${a}$", 3, .3, 24, h=.17), ficha(-.05, y, f"${b}$", 1, .3, 24, h=.17), ficha(.95, y, f"${c}$", 0, .34, 24, h=.17), tx(-.5, y, "+", 28), tx(.42, y, "=", 28)) for (a, b, c), y in zip(E, (.7, .24, -.22, -.68))]


@d("conjetura-de-erdos-straus")
def _():
    cam(1); circ(-1.0, 0, .48, 3, .2, 3); arc(-1.0, 0, .48, pi / 2 - tau * 4 / 5, pi / 2, 0, 5, .8); tx(-1.0, -.72, "$\\frac{4}{5}$", 38, 0); tx(-.33, 0, "=", 40)
    a = pi / 2
    for v, c, t in ((1 / 2, 1, "\\frac{1}{2}"), (1 / 5, 4, "\\frac{1}{5}"), (1 / 10, 5, "\\frac{1}{10}")): arc(.4, 0, .48, a - tau * v, a, c, 5, .8); a -= tau * v
    circ(.4, 0, .48, 3, 0, 3); [tx(1.3, y, f"${t}$", 34, c) for y, t, c in ((.55, "\\frac{1}{2}", 1), (0, "\\frac{1}{5}", 4), (-.55, "\\frac{1}{10}", 5))]


@d("problema-de-brocard")
def _():
    cam(1); s = .032; n = 11; tx(-.95, .28, "$5!+1$", 40, 1); tx(-.95, -.28, "$=11^2$", 40, 0); k = 0
    for j in range(11):
        for i in range(11): x, y = .05 + i * .125, -.62 + j * .125; rect(x, y, x + .112, y + .112, 0 if (i, j) == (10, 10) else 1, .9, 0)


@d("teorema-de-los-cuatro-cuadrados-de-lagrange")
def _():
    cam(1); x = -1.5; s = .155
    for n, c in ((5, 3), (4, 0), (3, 1), (2, 4)): [rect(x + i * s, -.4 + j * s, x + i * s + s * .9, -.4 + j * s + s * .9, c, .9, 0) for i in range(n) for j in range(n)]; tx(x + n * s / 2, -.62, f"${n}^2$", 28, c); x += n * s + .12
    tx(1.2, .5, "54", 56)


@d("teorema-de-los-tres-cuadrados")
def _():
    cam(1.02); bad = {4 ** a * (8 * b + 7) for a in range(4) for b in range(20)}; cuad(12, 8, lambda k, i, j: 1 if k + 1 in bad else 3, .235, t=lambda k, i, j: str(k + 1), ts=14)


@d("teorema-de-los-dos-cuadrados-de-fermat")
def _():
    cam(1); s = .2; o = A2(-.5, -.8); [seg(o + (i * s, -1), o + (i * s, 3), c=6, w=1.2, a=.6) for i in range(-6, 14)]; [seg(o + (-2, j * s), o + (4, j * s), c=6, w=1.2, a=.6) for j in range(-2, 10)]; a, b = A2(5, 2) * s, A2(-2, 5) * s; poly([o, o + a, o + a + b, o + b], 0, .55, 5); poly([o, o + (5 * s, 0), o + a], 3, .4, 3); tx(*(o + (a + b) / 2), "$29$", 50); tx(*(o + (2.5 * s, -.12)), "5", 24, 3); tx(*(o + (5.4 * s, s)), "2", 24, 3)


@d("identidad-de-brahmagupta")
def _():
    cam(1.05, -.1, .35); ejes(); u, v = A2(2, 1) * .3, A2(1.2, 1) * .0 + A2(1, 2) * .28; z = (2 + 1j) * (1 + 1.0j); w = A2(1, 3) * .33; arr((0, 0), A2(2, 1) * .33, 3, 6, hs=20); arr((0, 0), A2(1, 1) * .33, 1, 6, hs=20); arr((0, 0), w, 0, 7.5, hs=24); [circ(0, 0, .33 * sqrt(n), c, 0, 2.2, .6) for n, c in ((5, 3), (2, 1), (10, 0))]; [dot(i * .33, j * .33, 6, 6) for i in range(-6, 6) for j in range(-3, 5)]; tx(.82, .38, "5", 28, 3); tx(.48, .2, "2", 28, 1); tx(.5, 1.05, "10", 28, 0)


@d("identidad-de-sophie-germain")
def _():
    cam(1.02); a, b = .95, .5; x = y = -.82; rect(x, y, x + a, y + a, 3, .7, 3, e=2); rect(x + a, y + a, x + a + b * 1.35, y + a + b * 1.35, 0, .7, 3, e=2); rect(x + a, y, x + a + b * 1.35, y + a, 6, .2, 2.5); rect(x, y + a, x + a, y + a + b * 1.35, 6, .2, 2.5); tx(x + a / 2, y + a / 2, "$a^4$", 36, 7); tx(x + a + b * .68, y + a + b * .68, "$4b^4$", 28, 7); tx(x + a + b * .68, y + a / 2, "$2a^2b^2$", 18); tx(x + a / 2, y + a + b * .68, "$2a^2b^2$", 20)


@d("cuboide-de-euler-perfecto")
def _():
    ver(32, 22, .92, 0, 0); v = np.array([(a * .55, b * .95, c * .55) for a in (-1, 1) for b in (-1, 1) for c in (-1, 1)]); [s3seg(p, q, .025, 2) for p in v for q in v if (p != q).sum() == 1 and tuple(p) < tuple(q)]; A = A2(.55, -.95, -.55); s3seg(A, (.55, .95, .55), .022, 3); s3seg(A, (-.55, .95, -.55), .022, 4); s3seg(A, (-.55, -.95, .55), .022, 5); s3seg(A, (-.55, .95, .55), .03, 1); tx(1.25, .7, "?", 54, 1)


@d("teorema-de-aproximacion-de-dirichlet")
def _():
    win(0, 13.5, 0, 8.5); [dot(i, j, 6, 7) for i in range(1, 14) for j in range(1, 9)]; a = (sqrt(5) - 1) / 2; seg((0, 0), (14, 14 * a), c=0, w=5); [(dot(q, p, 1, 17, e=2), tx(q + .1, p + .85, f"$\\frac{{{p}}}{{{q}}}$", 24)) for p, q in ((1, 2), (2, 3), (3, 5), (5, 8))]; dot(13, 8, 1, 17, e=2)


@d("teorema-de-roth")
def _():
    cam(1, 0, .3); X = lambda v: -1.5 + 3 * v; seg((-2, -.4), (2, -.4), c=2, w=2.5); [(circ(X(p / q), -.4 + 1.5 / q ** 2, 1.5 / q ** 2, CG[(q - 2) % 5], .6, 2)) for q in range(2, 26) for p in range(0, q + 1) if gcd(p, q) == 1]; a = sqrt(2) - 1; seg((X(a), -.4), (X(a), 1.6), c=1, w=4); tx(X(a) + .18, 1.05, "$\\alpha$", 32, 1)


@d("numero-de-liouville")
def _():
    cam(1); d_ = {1, 2, 6, 24}; s = .19
    for k in range(30): i, j = k % 10, k // 10; x, y = (i - 4.5) * .28, .42 - j * .42; o = (k + 1) in d_; rect(x - .12, y - .17, x + .12, y + .17, 0 if o else 6, .95 if o else .25, 0); tx(x, y, "1" if o else "0", 28, 7 if o else 2, a=1 if o else .6)


@d("fraccion-continua")
def _():
    cam(1); tx(-.95, .55, "1 +", 36, 0); P = [(-.35, .55, .9)]; X, Y = -.62, .55
    for k, c in enumerate((3, 1, 4)): x = -.55 + .5 * k; y = .5 - .42 * k; seg((x, y), (1.35, y), c=2, w=4); tx((x + 1.35) / 2, y + .14, "1", 30 - 2 * k); tx(x + .22, y - .2, "2 +", 32 - 3 * k, c)
    tx(1.2, -.68, "$\\ddots$", 34)


@d("teorema-de-lagrange-sobre-fracciones-continuas")
def _():
    cam(1.05); p = [A2(*q) for q in aro(4, .6, x=.35, y=0)]; v = (1, 1, 1, 4); bolas((-1.2,), 0, (2,), 0, 66, 34); arr((-.95, .05), (-.45, .0), 2, 4.5, hs=18); [arr(p[i] + .22 * (p[(i + 1) % 4] - p[i]), p[i] + .78 * (p[(i + 1) % 4] - p[i]), 0, 5, hs=18, cv=-.25) for i in range(4)]; [bolas((q[0],), q[1], (t,), 3 if t == 1 else 1, 60, 32) for q, t in zip([p[3], p[0], p[1], p[2]], v)]


@d("irracionalidad-de-la-raiz-de-2")
def _():
    cam(1.02); s = .95; x, y = -.95, -.72; rect(x, y, x + s, y + s, 3, .4, 5); seg((x, y), (x + s, y + s), c=0, w=6.5); tx(x + s / 2, y - .16, "1", 30); tx(x - .14, y + s / 2, "1", 30); arc(x, y, s * sqrt(2), 0, pi / 4, 0, 3, s="--"); seg((-1.6, y), (1.6, y), c=2, w=2.5); dot(x + s * sqrt(2), y, 1, 17); tx(x + s * sqrt(2) + .12, y + .22, "$\\sqrt{2}$", 34, 1)


@d("raiz-cuadrada")
def _():
    cam(1.05, .12, .1); p = A2(1, 0); k = .42
    for n in range(1, 17): q = p + A2(-p[1], p[0]) / np.hypot(*p); poly([(0, 0), p * .24, q * .24], mix((0, 1, 5, 3)[n // 5], (1, 5, 3, 4)[n // 5], (n % 5) / 5), .8, 2, 2); p = q


@d("numero-irracional")
def _():
    cam(1.04); t = (sqrt(5) - 1) / 2; p = [(.97 * sqrt(k / 520) * cos(tau * t * k), .97 * sqrt(k / 520) * sin(tau * t * k)) for k in range(1, 521)]; [dot(*q, CG[(k + 1) % 13 % 5], 5 + 4.5 * np.hypot(*q)) for k, q in enumerate(p)]


@d("numero-algebraico")
def _():
    V(-2, 2, -2.2, 2.2, (.5, .5)); F(lambda x: x ** 4 - 3 * x * x + 1, w=6); [dot(s * r, 0, 1, 17, e=2) for s in (1, -1) for r in ((sqrt(5) - 1) / 2, (sqrt(5) + 1) / 2)]


@d("numero-trascendente")
def _():
    cam(1.04); f = lambda t: exp(1j * t) + exp(1j * pi * t); t = lin(0, 46 * pi, 14000); z = f(t) * .49; n = len(t) // 8; [ln(z[i * n:(i + 1) * n + 1].real, z[i * n:(i + 1) * n + 1].imag, rgb_, 1.8, .9) for i in range(8) for rgb_ in [mix((3, 5, 1, 0)[i // 2], (5, 1, 0, 4)[i // 2], (i % 2) / 2)]]


@d("trascendencia-de-pi")
def _():
    cam(1.03); V_ = "3141592653589793238462643383279502884197169399375105820974944592307816406286208998628034825342117067"; p = aro(10, .9); a = [pi / 2 - tau * (int(c) + .5) / 10 for c in V_]; cs = (0, 1, 3, 4, 5, 2, mix(0, 1, .5), mix(3, 4, .5), mix(1, 5, .5), mix(3, 5, .5))
    for k, (u, v) in enumerate(zip(V_, V_[1:])): u, v = int(u), int(v); j = (k / 99 - .5) * .52; A, B = pi / 2 - tau * (u + .5) / 10 - j, pi / 2 - tau * (v + .5) / 10 - j; t = lin(0, 1, 40)[:, None]; P, Q = A2(cos(A), sin(A)) * .86, A2(cos(B), sin(B)) * .86; c = (1 - t) ** 2 * P + t ** 2 * Q; ln(c[:, 0], c[:, 1], cs[u], 1.7, .85)
    [arc(0, 0, .9, pi / 2 - tau * (k + 1) / 10 + .03, pi / 2 - tau * k / 10 - .03, cs[k], 9) for k in range(10)]


@d("normalidad-de-pi")
def _():
    cam(1); V_ = "14159265358979323846264338327950288419716939937510582097494459230781640628620899862803482534211706798214808651328230664709384460955058223172535940812848111745028410270193852110555964462294895493038196"; cs = (0, 1, 3, 4, 5, 2, mix(0, 1, .5), mix(3, 4, .5), mix(1, 5, .5), mix(3, 5, .5)); cuad(20, 10, lambda k, i, j: cs[int(V_[k])], .152, forma="q", t=lambda k, i, j: V_[k], ts=12, g=.05)


@d("numero-normal")
def _():
    cam(1); V_ = "".join(map(str, range(1, 200)))[:200]; cs = (0, 1, 3, 4, 5, 2, mix(0, 1, .5), mix(3, 4, .5), mix(1, 5, .5), mix(3, 5, .5)); c = [np.mean([int(x) == d_ for x in "".join(map(str, range(1, 10000)))]) for d_ in range(10)]; X = lin(-1.25, 1.25, 10); [(rect(x - .11, -.55, x + .11, -.55 + v * 10.2, cs[i], .9, 0), tx(x, -.72, str(i), 24)) for i, (x, v) in enumerate(zip(X, c))]; seg((-1.45, -.55 + 1.02), (1.45, -.55 + 1.02), c=2, w=3, s="--")


@d("irracionalidad-de-la-constante-de-euler")
def _():
    V(.6, 8.6, -.12, 1.15, (1, .25), (.6, 0)); [poly([(n, 1 / n)] + [(x, 1 / x) for x in lin(n, n + 1, 30)] + [(n + 1, 1 / n)], 1, .7, 2) for n in range(1, 9)]; F(lambda x: 1 / x, w=5); [seg((n, 0), (n, 1 / n), (n + 1, 1 / n), c=3, w=2.2) for n in range(1, 9)]; tx(5.2, .75, "$\\gamma$  ?", 54, 1)


@d("constante-de-apery")
def _():
    ver(34, 26, .74, 0, -.25); x = -.9
    for i in range(3):
        for j in range(3):
            for k in range(3): pass
    y = -1.25
    for n, c in ((1, 0), (2, 1), (3, 3), (4, 4), (5, 5), (6, 2)): h = 1 / n; v = np.array(solidos(6)) * sqrt(3) / 2 * h * .95; poliedro(v + A2(0, y + h * .475, h * .475), (c,), rb=.014); y += h * .95 + .1


@d("teorema-de-gelfond-schneider")
def _():
    V(-.5, 3.6, -1.1, 7.7, (.5, 1)); F(lambda x: 2 ** x * 1.0, w=6); a = sqrt(2); seg((a, 0), (a, 2 ** a), (0, 2 ** a), c=1, w=4, s="--"); dot(a, 2 ** a, 1, 17); tx(a, -.55, "$\\sqrt{2}$", 26, 1); tx(.75, 3.5, "$2^{\\sqrt{2}}$", 30, 1)


@d("conjetura-de-schanuel")
def _():
    cam(1.04); ejes(); t = lin(0, 1, 100); [ln(.36 * exp(a * t) * cos(b * t), .36 * exp(a * t) * sin(b * t), c, 4.5) for a, b, c in ((1, 0, 0), (0, pi, 1), (.8, 1.6, 4), (.7, -2.1, 5), (.95, 4.2, 3))]; [dot(.36 * exp(a) * cos(b), .36 * exp(a) * sin(b), c, 15) for a, b, c in ((1, 0, 0), (0, pi, 1), (.8, 1.6, 4), (.7, -2.1, 5), (.95, 4.2, 3))]; dot(.36, 0, 2, 13)


# ---------------------------------------------------------------- enteros algebraicos

@d("enteros-de-gauss")
def _():
    cam(1); s = .098; P = lambda a, b: (PR[a * a + b * b] if a and b else PR[abs(a + b)] and abs(a + b) % 4 == 3); [rect(i * s - s * .45, j * s - s * .45, i * s + s * .45, j * s + s * .45, 0 if P(i, j) else 3, .95 if P(i, j) else .16, 0) for i in range(-17, 18) for j in range(-11, 12)]; dot(0, 0, 1, 13)


@d("cuerpo-de-numeros")
def _():
    cam(1); u = A2(.36, 0); v = A2(-.18, .312); P = {(i, j): i * u + j * v for i in range(-7, 8) for j in range(-4, 5)}; [seg(P[a], P[b], c=3, w=1.6, a=.55) for a in P for b in ((a[0] + 1, a[1]), (a[0], a[1] + 1), (a[0] + 1, a[1] + 1)) if b in P]; [dot(*p, 0, 11) for p in P.values()]; arr((0, 0), u, 1, 6, hs=18); arr((0, 0), v, 4, 6, hs=18); tx(.2, -.15, "$1$", 26, 1); tx(-.28, .13, "$\\omega$", 28, 4)


@d("grupo-de-clases-de-ideales")
def _():
    cam(1); [(lambda u, v, x: [dot(x + (i * u + j * v)[0], (i * u + j * v)[1], 3 if x < 0 else 1, 10) for i in range(-6, 7) for j in range(-6, 7) if abs((i * u + j * v)[0]) < .62 and abs((i * u + j * v)[1]) < .7] and [arr((x, 0), A2(x, 0) + u, 0, 5, hs=17), arr((x, 0), A2(x, 0) + v, 0, 5, hs=17), poly([(x, 0), A2(x, 0) + u, A2(x, 0) + u + v, A2(x, 0) + v], 0, .3, 0)])(A2(*a) * .21, A2(*b) * .21, x) for a, b, x in (((1, 0), (0, sqrt(5)), -.8), ((2, 0), (1, sqrt(5)), .8))]; seg((0, -.8), (0, .85), c=2, w=2, s="--"); [tx(x, -.8, t, 22, c) for x, t, c in ((-.8, "$(1)$", 3), (.8, "$(2,1+\\sqrt{-5})$", 1))]


@d("teorema-de-las-unidades-de-dirichlet")
def _():
    win(-5.5, 5.5, -3.46, 3.46); ejes(); [F(lambda x: s / x, a, b, 3, 2.6, .8) for s in (1, -1) for a, b in ((-5.5, -.15), (.15, 5.5))]; e = 1 + sqrt(2); [dot(s * e ** k, s * (1 - sqrt(2)) ** k, 0, 17, e=2) for s in (1, -1) for k in (-1, 0, 1)]; [dot(a + b * sqrt(2), a - b * sqrt(2), 6, 6) for a in range(-7, 8) for b in range(-5, 6)]


@d("teorema-de-kronecker-weber")
def _():
    cam(1.06); p = aro(17, .9); circ(0, 0, .9, 3, .06, 3); Q = {x * x % 17 for x in range(1, 17)}; [dot(*q, 2 if i == 0 else 0 if i in Q else 1, 17) for i, q in enumerate(p)]; [poly([p[i] for i in sorted(s)], c, .12, 2.6) for s, c in ((Q, 0), (set(range(1, 17)) - Q, 1))]; tx(0, 0, "$\\sqrt{17}$", 36)


@d("teorema-de-minkowski")
def _():
    cam(1); s = .44; [dot(i * s, j * s, 3, 13) for i in range(-4, 5) for j in range(-2, 3)]; a = .5; q = np.c_[.95 * cos(T), .4 * sin(T)] @ np.array([[cos(a), sin(a)], [-sin(a), cos(a)]]); poly(q, 0, .35, 5); dot(0, 0, 2, 15); [dot(k * s, k * s, 1, 19, e=2) for k in (1, -1)]


@d("conjetura-del-corredor-solitario")
def _():
    cam(1.05); circ(0, 0, .82, 1, 0, 20, .35); circ(0, 0, .82, 2, 0, 2, .8); t = .28; [(lambda a, c: (dot(.82 * cos(a), .82 * sin(a), c, 26, e=2)))(pi / 2 - tau * v, c) for v, c in ((0, 0), (.3, 3), (.42, 1), (.55, 4), (.7, 5))]; arc(0, 0, .58, pi / 2 - tau * .19, pi / 2 + tau * .19, 0, 5); [seg((0, 0), (.95 * cos(a), .95 * sin(a)), c=0, w=2.5, s="--") for a in (pi / 2 - tau * .2, pi / 2 + tau * .2)]


# ---------------------------------------------------------------- figuras con números

@d("teorema-de-los-numeros-poligonales")
def _():
    cam(1); [(poligonal(3, n, r, x, -.05, c, 15), tx(x, -.75, str(n * (n + 1) // 2), 28, c)) for n, r, x, c in ((5, .5, -.95, 0), (4, .4, .2, 1), (3, .28, 1.08, 3))]; tx(-.3, -.05, "+", 34); tx(.7, -.05, "+", 34)


@d("numeros-triangulares")
def _():
    cam(1.03); n = 8; [dot((i - j / 2) * .25 * 1.0, .82 - j * .225, CG[j % 5], 22, e=2) for j in range(n) for i in range(j + 1) for k in [0]];


@d("numeros-triangulares")
def _():
    cam(1.03); [dot((i - j / 2) * .25, .82 - j * .228, CG[j % 5], 23) for j in range(8) for i in range(j + 1)]


@d("numeros-poligonales")
def _():
    cam(1); [poligonal(s, n, .4, x, .02, cs=cs, t=12) for s, n, x, cs in ((3, 5, -1.08, (0, 1)), (5, 4, 0, (3, 4)), (6, 4, 1.08, (5, 1)))]


@d("cuadrado-perfecto")
def _():
    cam(1); cuad(7, 7, lambda k, i, j: CG[max(i, 6 - j) % 6], .255)


@d("suma-de-los-primeros-impares")
def _():
    cam(1.02); s = .245; n = 7
    for i in range(n):
        for j in range(n): rect(-.86 + i * s, -.86 + j * s, -.86 + i * s + s * .9, -.86 + j * s + s * .9, (0, 3, 1, 4, 5, 2, 0)[max(i, j)], .9, 0)
    [tx(-.86 + (k + .45) * s, -.86 + (k + .45) * s, str(2 * k + 1), 20, 7) for k in range(n)]


@d("suma-de-gauss")
def _():
    cam(1); n = 7; s = .25; [rect(-1.0 + i * s, -.85 + j * s, -1.0 + i * s + s * .9, -.85 + j * s + s * .9, 0 if j <= i - 1 + 0 else 3, .9, 0) for i in range(n + 1) for j in range(n)]; tx(1.25, .0, "$n$", 34, 3)


@d("teorema-de-nicomaco")
def _():
    cam(1.02); s = .124; o = A2(-.93, -.93); P = np.cumsum([0, 1, 2, 3, 4, 5])
    for k in range(1, 6):
        a, b = P[k - 1], P[k]
        for i in range(b):
            for j in range(b):
                if max(i, j) >= a: rect(o[0] + i * s, o[1] + j * s, o[0] + i * s + s * .9, o[1] + j * s + s * .9, CG[k - 1], .9, 0)
    [tx(1.2, o[1] + (P[k - 1] + P[k]) / 2 * s, f"${k}^3$", 22, CG[k - 1]) for k in range(1, 6)]


@d("suma-de-los-primeros-cuadrados")
def _():
    ver(35, 28, .62, 0, -.15); u = .3; z = -.9
    for n, c in ((5, 3), (4, 4), (3, 0), (2, 1), (1, 5)): poliedro([(a * n * u, b * n * u, z + (u * 1.2 if t else 0)) for a in (-1, 1) for b in (-1, 1) for t in (0, 1)], (c,), rb=.014); [s3seg((n * u + .003, -n * u + 2 * u * k, z), (n * u + .003, -n * u + 2 * u * k, z + u * 1.2), .008, 7) or s3seg((-n * u + 2 * u * k, n * u + .003, z), (-n * u + 2 * u * k, n * u + .003, z + u * 1.2), .008, 7) for k in range(1, n)]; z += u * 1.2


@d("teorema-de-los-numeros-pentagonales")
def _():
    cam(1.0, 0, .0); [(poligonal(5, n, r, x, .05, c, 14), tx(x, -.68, str(n * (3 * n - 1) // 2), 30, c)) for n, r, x, c in ((2, .17, -1.25, 0), (3, .32, -.55, 1), (4, .48, .5, 3))]; tx(1.3, .05, "$\\cdots$", 34)


@d("particion-de-un-entero")
def _():
    cam(1.05); P = [(5,), (4, 1), (3, 2), (3, 1, 1), (2, 2, 1), (2, 1, 1, 1), (1,) * 5]
    for k, p in enumerate(P): x0, y0 = (-1.45 + .78 * k, .85) if k < 4 else (-1.1 + .85 * (k - 4), -.1); [rect(x0 + i * .125, y0 - j * .145 - .125, x0 + i * .125 + .115, y0 - j * .145, CG[j], .9, 0) for j, m in enumerate(p) for i in range(m)]


@d("sucesion-de-fibonacci")
def _():
    F_ = [1, 1, 2, 3, 5, 8, 13, 21]; W, H = 34, 21; s = 2.95 / 34; x0, y0, x1, y1 = 0, 0, 34, 21; cam(1); ox, oy = -W * s / 2, -H * s / 2; x, y, w, h = 0, 0, 34, 21
    for k, n in enumerate(F_[::-1]):
        q = k % 4
        if q == 0: p = (x, y); o = (x + n, y); a = pi / 2; x += n; w -= n
        elif q == 1: p = (x, y + h - n); o = (x, y + h - n); a = 0; h -= n
        elif q == 2: p = (x + w - n, y); o = (x + w - n, y + h); a = 3 * pi / 2; w -= n
        else: p = (x, y); o = (x + w, y + n); a = pi; y += n; h -= n
        rect(ox + p[0] * s, oy + p[1] * s, ox + (p[0] + n) * s, oy + (p[1] + n) * s, CG[k % 6], .75, 3, e=2); arc(ox + o[0] * s, oy + o[1] * s, n * s, a, a + pi / 2, 2, 5.5); (tx(ox + (p[0] + n / 2) * s, oy + (p[1] + n / 2) * s, str(n), 10 + n * 1.5, 7) if n > 1 else None)


@d("formula-de-binet")
def _():
    V(0, 8.4, -2, 24, (1, 3)); f = (1 + sqrt(5)) / 2; F(lambda x: f ** x / sqrt(5), w=5.5); [dot(n, v, 1, 16, e=2) for n, v in enumerate((0, 1, 1, 2, 3, 5, 8, 13, 21))]


@d("identidad-de-cassini")
def _():
    cam(1.02); s = .098
    def P(x, y, v, c): poly([((a + x) * s, (b + y) * s) for a, b in v], c, .75, 2.5, 2)
    for v, c in ((((0, 0), (5, 0), (5, 5), (0, 3)), 3), (((0, 3), (5, 5), (5, 8), (0, 8)), 4), (((5, 0), (8, 0), (8, 8)), 0), (((5, 0), (8, 8), (5, 8)), 1)): P(-14.4, -3.2, v, c)
    for v, c in ((((0, 0), (8, 3), (8, 0)), 1), (((8, 0), (13, 0), (13, 5), (8, 3)), 3), (((0, 0), (5, 2), (5, 5), (0, 5)), 4), (((5, 2), (13, 5), (5, 5)), 0)): P(.9, -1.7, v, c)
    tx(-10.4 * s, -5.4 * s, "64", 36); tx(7.4 * s, -5.4 * s, "65", 36, 1); tx(-2.7 * s, .8 * s, "?", 44)


@d("teorema-de-zeckendorf")
def _():
    cam(1); x = -1.45; s = 2.9 / 100
    for n, c in ((89, 3), (8, 0), (3, 1)): rect(x, -.2, x + n * s - .01, .2, c, .9, 2.5, e=2); tx(x + n * s / 2, 0 if n > 20 else .42 , str(n), 36 if n > 20 else 28, 7 if n > 20 else c); x += n * s
    F_ = (1, 2, 3, 5, 8, 13, 21, 34, 55, 89); bolas(lin(-1.3, 1.3, 10), -.68, F_, [1 if v == 3 else 0 if v == 8 else 3 if v == 89 else 6 for v in F_], 32, 15); tx(0, .72, "100", 46)


@d("numeros-de-lucas")
def _():
    cam(1.04); v = [2, 1, 3, 4, 7, 11, 18, 29]; n = len(v); p = aro(n, .8); [arr(A2(*p[i]) + .24 * (A2(*p[i + 1]) - p[i]), A2(*p[i]) + .76 * (A2(*p[i + 1]) - p[i]), 2, 3.5, hs=14) for i in range(n - 1)]; [(dot(*q, CG[i % 6], 30 + 3.2 * i, e=2), tx(*q, str(k), 22, 7)) for i, (q, k) in enumerate(zip(p, v))]; tx(0, 0, "$L_n$", 46, 0)


@d("teorema-de-lucas")
def _():
    cam(1.03, 0, 0); n = 48; s = 1.94 / n; cs = {1: 0, 2: 1}; r = [1]
    for i in range(n): [rect((k - i / 2) * s * 1.1 - s * .5, .97 - i * s - s * .92, (k - i / 2) * s * 1.1 + s * .5, .97 - i * s, cs[v % 3], .95, 0) for k, v in enumerate(r) if v % 3]; r = [1] + [(a + b) % 3 for a, b in zip(r, r[1:])] + [1]


@d("conjetura-de-singmaster")
def _():
    cam(1); q = aro(3, .72, y=-.03); [seg(p, (0, -.03), c=2, w=3.5) for p in aro(6, .78, ex=1.45)]; [(circ(*p, .23, CG[i % 5], .95, 3, z=4, e=2), tx(*p, f"$\\binom{{{a}}}{{{b}}}$", 20, 7, z=9)) for i, (p, (a, b)) in enumerate(zip(aro(6, .74, ex=1.5), ((78, 2), (15, 5), (14, 6), (3003, 1), (14, 8), (15, 10))))]; rect(-.36, -.2, .36, .16, 7, 1, 3, e=0, z=5); tx(0, -.02, "3003", 32, 0, z=9)


@d("numero-perfecto")
def _():
    cam(1); ficha(-1.0, .0, "6", 0, .34, 60); tx(-.42, 0, "=", 40); [(rect(x, -.34, x + .24, -.34 + n * .2266, c, .9, 2, e=2), tx(x + .12, -.52, str(n), 28, c)) for x, n, c in ((-.15, 1, 1), (.35, 2, 3), (.85, 3, 4))]; [tx(x, -.52, "+", 24) for x in (.22, .72)]


@d("existencia-de-perfectos-impares")
def _():
    cam(1); tx(0, .0, "?", 150, 1); P = (6, 28, 496, 8128); [(circ(x, y, .25, 0, .9, 3, e=2), tx(x, y, str(v), 24, 7)) for (x, y), v in zip(((-1.15, .45), (-1.15, -.45), (1.15, .45), (1.15, -.45)), P)]


@d("teorema-de-euclides-euler")
def _():
    cam(1.02); D_ = (1, 2, 4, 7, 14); x = -1.35; w = 2.7 / 28; rect(-1.35, .2, 1.35, .62, 0, .92, 3, e=2); tx(0, .41, "28", 40, 7)
    for i, k in enumerate(D_): rect(x, -.3, x + k * w - .012, .12, CG[i + 1], .92, 2, e=2); tx(x + k * w / 2, -.09, str(k), min(34, 14 + 3 * k), 7); x += k * w
    tx(0, -.65, "$2^2(2^3-1)$", 34)


@d("numeros-amigos")
def _():
    cam(1); circ(-.8, 0, .46, 3, .9, 4, e=2); circ(.8, 0, .46, 1, .9, 4, e=2); tx(-.8, 0, "220", 46, 7); tx(.8, 0, "284", 46, 7); arr((-.5, .42), (.5, .42), 0, 6, cv=-.4, hs=24); arr((.5, -.42), (-.5, -.42), 0, 6, cv=-.4, hs=24); tx(0, .85, "$\\sigma$", 30, 0)


@d("numero-abundante")
def _():
    cam(1.02); x = -1.35; w = 2.7 / 16; rect(-1.35, .12, -1.35 + 12 * w, .5, 3, .92, 3, e=2); tx(-1.35 + 6 * w, .31, "12", 38, 7)
    for i, k in enumerate((1, 2, 3, 4, 6)): rect(x, -.38, x + k * w - .012, .0, CG[i + 2], .92, 2, e=2); tx(x + k * w / 2, -.19, str(k), 28, 7); x += k * w
    seg((-1.35 + 12 * w, .6), (-1.35 + 12 * w, -.55), c=0, w=4, s="--"); tx(.72, .8, "16 > 12", 30, 0)


@d("numero-capicua")
def _():
    cam(1); X = lin(-1.1, 1.1, 5); [ficha(x, 0, v, c, .25, 50) for x, v, c in zip(X, "12321", (3, 4, 0, 4, 3))]; seg((0, -.85), (0, -.33), c=1, w=4, s="--"); seg((0, .33), (0, .85), c=1, w=4, s="--"); [arr((-a, .36), (a, .36), 2, 2.8, cv=-.35, hs=14) for a in (.55, 1.1)]


@d("problema-de-los-numeros-de-lychrel")
def _():
    cam(1.02); v = 196; y = .8
    for k in range(7): t = str(v); tx(0, y, " ".join(t), 34 - 1.5 * k, CG[k % 5]); r = int(t[::-1]); (arr((.95, y - .02), (.95, y - .2), 2, 3, hs=13) if k < 6 else None); v += r; y -= .265


@d("numero-de-hardy-ramanujan")
def _():
    cam(1); rect(-1.1, -.12, 1.1, .56, 0, .95, 6, e=2); rect(-1.04, -.06, 1.04, .5, 7, 0, 3); tx(0, .22, "1729", 70, 7); tx(-.62, -.52, "$1^3+12^3$", 30, 3); tx(.62, -.52, "$9^3+10^3$", 30, 1); tx(0, -.52, "=", 30)


@d("numeros-de-bernoulli")
def _():
    V(-1.3, 2.3, -.32, .36, (.25, .05)); from numpy.polynomial import polynomial as Po; B = [1, -.5, 1 / 6, 0, -1 / 30, 0, 1 / 42, 0, -1 / 30]
    for n, c in ((1, 2), (2, 0), (3, 1), (4, 3), (5, 4)): F(lambda x: sum(comb(n, k) * B[n - k] * x ** k for k in range(n + 1)), c=c, w=4.5)
    [seg((a, -1), (a, 1), c=2, w=2, s="--") for a in (0, 1)]


# ---------------------------------------------------------------- conjuntos numéricos y aritmética elemental

@d("cero")
def _():
    cam(1.04); ln(.5 * cos(T), .78 * sin(T), 0, 26); ln(.5 * cos(T), .78 * sin(T), 2, 3, .8); [seg((.82 * cos(a) * 1.1, 1.02 * sin(a)), (1.5 * cos(a) * 1.1, 1.5 * sin(a)), c=0, w=2, a=.35) for a in lin(0, tau, 33)]


@d("numero-natural")
def _():
    cam(1); [(bolas((-1.3 + .52 * i,), -.5, (i,), CG[i % 6], 46, 26), [dot(-1.3 + .52 * i, -.2 + .17 * k, CG[i % 6], 13) for k in range(i)]) for i in range(6)]; tx(1.45, -.5, "", 10)


@d("numero-entero")
def _():
    cam(1); X = lin(-1.3, 1.3, 9); arr((-1.45, 0), (1.55, 0), 2, 4, hs=18); arr((1.45, 0), (-1.55, 0), 2, 4, hs=18); [(dot(x, 0, 3 if n < 0 else 0 if n > 0 else 2, 22, e=7), tx(x, -.3, str(n).replace("-", "−"), 26, 3 if n < 0 else 0 if n > 0 else 2)) for n, x in zip(range(-4, 5), X)]


@d("numero-racional")
def _():
    cam(.5, 0, .5); seg((-2, 0), (2, 0), c=2, w=2.5)
    for q in range(1, 30):
        for p in range(-q, q + 1):
            if gcd(p, q) == 1: r = .5 / q ** 2; circ(p / q, r, r, CG[(q - 1) % 5], .75, 2)


@d("numero-real")
def _():
    cam(1); X = lambda v: v * .42; arr((-1.6, 0), (1.6, 0), 0, 8, hs=26); [(seg((X(n), -.07), (X(n), .07), c=2, w=3), tx(X(n), -.24, str(n).replace("-", "−"), 20)) for n in range(-3, 4)]; [(dot(X(v), 0, c, 16, e=2), seg((X(v), .06), (X(v), .38), c=c, w=2.5), tx(X(v), .56, t, 28, c)) for v, t, c in ((sqrt(2), "$\\sqrt{2}$", 3), (pi, "$\\pi$", 1), (-1.5, "$-\\frac{3}{2}$", 4), (.5772, "$\\gamma$", 5), (exp(1), "$e$", 2))]


@d("numeros-surreales")
def _():
    cam(1.05, 0, -.02)
    def r(v, x, n, w):
        if n < 5:
            for s in (-1, 1): u = 0; x2 = x + s * w; y, y2 = .85 - .36 * n, .85 - .36 * (n + 1); seg((x, y), (x2, y2), c=3 if s < 0 else 1, w=4.2 - .6 * n); r(0, x2, n + 1, w / 2)
        dot(x, .85 - .36 * n, (0, 4, 5, 2, 0, 1)[n], 22 - 3 * n)
    r(0, 0, 0, .74); [tx(x, y, t, 20) for x, y, t in ((.16, .9, "0"), (-.92, .52, "−1"), (.9, .52, "1"), (1.28, .16, "2"), (.25, .16, "½"))]


@d("numero-par-e-impar")
def _():
    cam(1); [dot(-.95 + (i % 2) * .3, .6 - (i // 2) * .3, 3, 30) for i in range(8)]; [dot(.65 + (i % 2) * .3, .6 - (i // 2) * .3, 1 if i == 8 else 0, 30) for i in range(9)]; tx(-.8, -.82, "$2k$", 32, 3); tx(.8, -.9 + .04, "$2k+1$", 32, 0); seg((0, -.9), (0, .85), c=2, w=2, s="--")


@d("fraccion")
def _():
    cam(1.03); n = 8; [poly([(-.55, 0)] + [(-.55 + .8 * cos(a), .8 * sin(a)) for a in lin(pi / 2 - tau * (k + 1) / n, pi / 2 - tau * k / n, 20)], 0 if k < 3 else 6, .9 if k < 3 else .28, 4, 2) for k in range(n)]; tx(.95, .3, "3", 60, 0); seg((.7, 0), (1.2, 0), c=2, w=6); tx(.95, -.32, "8", 60)


@d("porcentaje")
def _():
    cam(1.02); cuad(10, 10, lambda k, i, j: 0 if j * 10 + i < 35 else 6, .18, -.45, 0, "q"); tx(1.0, 0, "35 %", 44, 0)


@d("valor-absoluto")
def _():
    V(-2.4, 2.4, -.5, 2.5, (.5, .5)); F(abs, w=7); dot(0, 0, 1, 15); [seg((s * 1.5, 0), (s * 1.5, 1.5), c=3, w=4, s="--") for s in (1, -1)]; seg((-1.5, 1.5), (1.5, 1.5), c=3, w=3, s=":")


@d("decimal-periodico")
def _():
    cam(1.05); D_ = "142857"; p = [A2(*q) for q in aro(6, .74)]; [arr(p[i] + .23 * (p[(i + 1) % 6] - p[i]), p[i] + .77 * (p[(i + 1) % 6] - p[i]), 0, 5, hs=18) for i in range(6)]; [(dot(*q, CG[i + 1 if i < 5 else 1], 50, e=2), tx(*q, c, 30, 7)) for i, (q, c) in enumerate(zip(p, D_))]; tx(0, 0, "$\\frac{1}{7}$", 52)


@d("0-999")
def _():
    cam(1); x = -1.4; w = 2.8
    for k in range(6): a = w * .9 * (1 - .52 * 0) ; a = w * .62; rect(x, -.32, x + a - .01, .32, CG[k], .88, 2, e=2); tx(x + a / 2, 0, "9", max(5, 60 * .62 ** k), 7); x += a; w -= a
    tx(1.4, -.64, "1", 38, 0); seg((1.4, -.45), (1.4, .5), c=0, w=4); tx(-.2, .65, "0,999…", 40)


@d("potencia")
def _():
    cam(1.02, 0, .0)
    def r(x, y, n, w, c): (seg((x, y), (x + s * w, y - .45), c=CG[n], w=5 - n) or r(x + s * w, y - .45, n + 1, w / 2, c) for s in (-1, 1))
    X = [[0]]; w = .72
    for n in range(5):
        for x in X[-1]: dot(x, .82 - .41 * n, CG[n], 30 - 5 * n)
        if n < 4: nx = [x + s * w for x in X[-1] for s in (-1, 1)]; [seg((x, .82 - .41 * n), (x + s * w, .82 - .41 * (n + 1)), c=2, w=4 - .6 * n, a=.85) for x in X[-1] for s in (-1, 1)]; X.append(nx); w /= 2
    [tx(-1.5, .82 - .41 * n, f"$2^{n}$", 22, CG[n]) for n in range(4)]


@d("proporcion")
def _():
    cam(1); rect(-1.2, -.35, -.6, .05, 3, .85, 3, e=2); rect(-.2, -.35, .999, .45, 0, .85, 3, e=2); seg((-1.2, -.35), (.999 + .0, .45 + .0), c=1, w=0) ; seg((-1.2, -.35), (-.6, .05), c=1, w=3.5, s="--", z=5); seg((-.2, -.35), (1.0, .45), c=1, w=3.5, s="--", z=5); tx(-.9, -.55, "3", 30, 3); tx(-1.35, -.15, "2", 30, 3); tx(.4, -.55, "6", 30, 0); tx(1.16, .05, "4", 30, 0)


@d("notacion-cientifica")
def _():
    cam(1); X = lambda e: -1.35 + 2.7 * (e + 12) / 36; arr((-1.5, -.1), (1.55, -.1), 2, 4, hs=18); [(seg((X(e), -.17), (X(e), -.03), c=2, w=3), tx(X(e), -.36, f"$10^{{{e}}}$", 18)) for e in range(-12, 25, 6)]; [(dot(X(e), -.1, c, s, e=2), tx(X(e), .12 + s * .006, t, 18, c)) for e, t, c, s in ((-9.5, "átomo", 3, 8), (0.2, "persona", 4, 16), (7.1, "Tierra", 1, 26), (21, "Vía Láctea", 0, 42))]


@d("gugol")
def _():
    cam(1.02); cuad(20, 5, lambda k, i, j: CG[(i + j) % 5], .146, 0, -.2, t=lambda k, i, j: "0", ts=13); tx(0, .62, "$1$", 70, 0)


@d("media-aritmetica-geometrica-y-armonica")
def _():
    cam(1, 0, .42); a, b = 1.7, .8; r = (a + b) / 2; arc(0, 0, r, 0, pi, 3, 4.5, .12); seg((-r, 0), (r, 0), c=2, w=4); x = -r + a; h = sqrt(a * b); seg((0, 0), (0, r), c=0, w=6); seg((x, 0), (x, h), c=1, w=6); seg((0, 0), (x, h), c=2, w=2.5); u = A2(x, h) / r; k = A2(x, 0) @ u; seg(u * k, (x, h), c=4, w=6); seg((x, 0), u * k, c=2, w=2, s="--"); tx(-.15, .6, "$A$", 30, 0); tx(x + .14, .4, "$G$", 30, 1); tx(*(u * (k + r) / 2 + (-.13, .07)), "$H$", 30, 4); dot(0, 0, 2, 10)


@d("ley-de-benford")
def _():
    cam(1); v = [np.log10(1 + 1 / k) for k in range(1, 10)]; barras(v, lambda i: rampa(np.array([i / 8]), (0, 1, 5, 3))[0], y0=-.65, h=1.45); [tx(-1.35 + 2.7 * (i + .5) / 9, -.82, str(i + 1), 24) for i in range(9)]
