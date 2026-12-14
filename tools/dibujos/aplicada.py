"""Matemática aplicada, análisis numérico, física y sistemas dinámicos."""
from scipy.integrate import solve_ivp

from escenas import *
from algebra import CG, flecha
from azar import RNG, carta, nube
from discreta import dirig, lado, nodo
from numeros import bolas, ficha

T = lin(0, tau, 400)


def sol(f, y0, t, **k):
    """Solución de y' = f(t, y) en los tiempos t (columnas = componentes)."""
    return solve_ivp(f, (t[0], t[-1]), y0, t_eval=t, rtol=1e-8, atol=1e-9, **k).y


def degr(x, y, cs=(3, 5, 1, 0), w=2, n=220, a=1):
    """Curva con degradado de color a lo largo."""
    N = len(x); k = max(1, N // n); C = rampa(lin(0, 1, N // k + 1), cs)
    for i in range(0, N - 1, k): ln(x[i:i + k + 1], y[i:i + k + 1], C[i // k], w, a)


def tela(f, cs=(3, 4, 0, 1), lo=-1, hi=1, n=1300, m=700, r=1.45, q=1.0, **k):
    graf(f, -r, r, -q, q, porz(cs, lo, hi), **k)


# ---------------------------------------------------------------- física

@d("existencia-de-yang-mills-y-salto-de-masa")
def _():
    cam(1.02); seg((-1.35, -.75), (1.35, -.75), c=2, w=6); rect(-1.35, -.74, 1.35, -.02, 1, .16, 0); [seg((-1.35, y), (1.35, y), c=c, w=w) for y, c, w in ((0, 0, 7), (.28, 3, 4), (.48, 3, 3.4), (.62, 3, 3), (.73, 3, 2.5), (.81, 3, 2.2), (.87, 3, 2))]; arr((-.35, -.7), (-.35, -.06), 1, 5, hs=22); arr((-.35, -.1), (-.35, -.7), 1, 5, hs=22); tx(.3, -.38, "$\\Delta>0$", 46, 1)


@d("ecuaciones-de-navier-stokes")
def _():
    X, Y = pix(1); z = X + 1j * Y; w = np.zeros(X.shape); U = np.full(X.shape, 1.0); V_ = np.zeros(X.shape)
    for k in range(7): a, b, s = -1.05 + .48 * k, .2 * (-1) ** k, (-1) ** k; r2 = (X - a) ** 2 + (Y - b) ** 2; g = exp(-r2 / .028) * s * (1 - .07 * k); w += g; f = .42 * s * (1 - exp(-r2 / .03)) / (r2 + 1e-4); U += f * (Y - b) * .5; V_ -= f * (X - a) * .5
    c = np.clip(.5 + .62 * w, 0, 1); img(rampa(c, (3, "#16224d", "#0d1330", "#4a1b3c", 1)), z=1); xs = X[::9, ::9]; L.ax.streamplot(X[0, ::9], Y[::-9, 0], U[::-9, ::9], V_[::-9, ::9], color=col(2), linewidth=1.1, density=1.5, arrowsize=.01, zorder=3); L.ax.set_xlim(-1.591, 1.591); L.ax.set_ylim(-1, 1); circ(-1.38, 0, .15, 2, 1, 3, z=6)


@d("teorema-de-noether")
def _():
    ver(38, 34, .8, 0, -.1); sur(lambda r, t: (r * cos(t), r * sin(t), .8 * (r * r - 1) ** 2 - .25), (0, 1.42), (0, tau), porz((3, 5, 1), -.25, .5), malla=(8, 24), cm=2, a=1); t = lin(.2, tau - .5, 200); tubo(cos(t), sin(t), 0 * t - .2, .035, 0); s3arr((cos(t[-2]), sin(t[-2]), -.2), (cos(t[-1] + .28), sin(t[-1] + .28), -.2), 0, .035); bola_ = esf(.11, 2, (cos(.2), sin(.2), -.12))


@d("ecuacion-de-schrodinger")
def _():
    X, Y = pix(1.0); r = np.hypot(X, Y) * 15 + 1e-9; c = Y * 15 / r; psi = r ** 2 * (1 - r / 18) * exp(-r / 4.6) * (3 * c * c - 1) / 2; d = np.abs(psi) ** .9; d /= d.max(); I = rampa(np.clip(d * 1.25, 0, 1), ("#070a1c", "#1d2a78", 5, 1, 0, 2)); img(I, z=1); tx(1.2, .75, "$\\Psi$", 60)


@d("ecuaciones-de-maxwell")
def _():
    ver(-62, 22, .62); z = lin(-2.5, 2.4, 60); Z = lin(-2.5, 2.4, 500); s3arr((-2.6, 0, 0), (2.7, 0, 0), 2, .018); [s3seg((q, 0, 0), (q, 0, .95 * sin(2.6 * q)), .012, 1) for q in z]; [s3seg((q, 0, 0), (q, .95 * sin(2.6 * q), 0), .012, 3) for q in z]; tubo(Z, 0 * Z, .95 * sin(2.6 * Z), .035, 1); tubo(Z, .95 * sin(2.6 * Z), 0 * Z, .035, 3); tx(-1.15, .78, "$E$", 44, 1); tx(1.2, -.7, "$B$", 44, 3)


@d("ecuaciones-de-campo-de-einstein")
def _():
    ver(40, 30, .74, 0, .18); f = lambda x, y: -.95 / np.sqrt(1 + 7 * (x * x + y * y)) + .1; n = 25; u = lin(-1.7, 1.7, n); t = lin(-1.7, 1.7, 120); sur(lambda a, b: (a, b, f(a, b)), (-1.7, 1.7), (-1.7, 1.7), "#24367d", malla=(22, 22), cm=3); esf(.34, 0, (0, 0, -.42)); a = lin(0, 5.2, 160); tubo(.98 * cos(a), .98 * sin(a), f(.98, 0) + .06 + 0 * a, .018, 2); esf(.1, 1, (.98 * cos(5.2), .98 * sin(5.2), f(.98, 0) + .1))


@d("ecuacion-del-calor")
def _():
    ver(-58, 30, .78, 0, -.12); sur(lambda x, t: (x, t * 1.1, 1.15 * (.32 / np.sqrt(.1 + .5 * (t + 1))) * exp(-x * x / (.1 + .5 * (t + 1)) / .9) - .35), (-1.5, 1.5), (-1, 1), porz((3, 5, 1, 0, 2), -.35, .75), malla=(22, 14), cm=2)


@d("ecuacion-de-ondas")
def _():
    ver(30, 38, .78, 0, .0); sur(lambda r, t: (r * cos(t), r * sin(t), .3 * cos(11 * r) * exp(-.9 * r)), (0, 1.75), (0, tau), porz((3, 4, 2), -.2, .25), n=1400, m=900, malla=(1, 1))


@d("analisis-dimensional")
def _():
    cam(1); [(circ(x, 0, .36, c, .85, 4, e=2), tx(x, 0, t, 60, 7, b=True)) for x, t, c in ((-1.0, "M", 1), (0, "L", 0), (1.0, "T", 3))]; [tx(x, -.58, t, 26, c) for x, t, c in ((-1.0, "kg", 1), (0, "m", 0), (1.0, "s", 3))]; [tx(x, 0, "·", 60) for x in (-.5, .5)]


@d("transporte-optimo")
def _():
    from scipy.optimize import linear_sum_assignment; cam(1.02); r = RNG(5); n = 36; A = np.c_[r.normal(-.95, .22, n), r.normal(0, .36, n)]; t = r.uniform(0, tau, n); B = np.c_[.85 + .42 * cos(t) + r.normal(0, .05, n), .62 * sin(t) + r.normal(0, .05, n)]; C = ((A[:, None] - B[None]) ** 2).sum(2); i, j = linear_sum_assignment(C); [seg(A[a], B[b], c=2, w=1.6, a=.55) for a, b in zip(i, j)]; [dot(*p, 3, 13, e=2) for p in A]; [dot(*p, 0, 13, e=2) for p in B]


# ---------------------------------------------------------------- juegos y economía

def tabla2(P, cols=(3, 1), hl=(), s=.62):
    """Matriz 2x2 de pagos (a, b)."""
    for i in range(2):
        for j in range(2):
            x, y = (j - .5) * 2 * s * .8 + .12, (.5 - i) * s * 1.18 - .12; h = (i, j) in hl; a, b = P[i][j]
            rect(x - s * .77, y - s * .55, x + s * .77, y + s * .55, 0 if h else 6, .55 if h else .18, 4 if h else 2, e=0 if h else 6)
            poly([(x - s * .77, y - s * .55), (x + s * .77, y + s * .55), (x - s * .77, y + s * .55)], 7, .45, 0); tx(x - s * .36, y - s * .24, str(a), 44, cols[0], z=9); tx(x + s * .36, y + s * .24, str(b), 44, cols[1], z=9)


@d("dilema-del-prisionero")
def _():
    cam(1.02); tabla2([[(3, 3), (0, 5)], [(5, 0), (1, 1)]], hl=((1, 1),)); [tx(x, .82, t, 24, 1) for x, t in ((-.38, "callar"), (.62, "delatar"))]; [tx(-1.22, y, t, 21, 3) for y, t in ((.25, "callar"), (-.48, "delatar"))]


@d("equilibrio-de-nash")
def _():
    cam(1.02); t = lin(0, 1, 200); rect(-.85, -.85, .85, .85, 6, .12, 2.5); f = lambda x: 1.7 * (1 / (1 + exp(8 * (x - .45)))) - .85; g = lambda y: 1.7 * (1 / (1 + exp(-8 * (y - .55)))) - .85; ln(1.7 * t - .85, f(t), 3, 6); ln(g(t), 1.7 * t - .85, 1, 6); from scipy.optimize import brentq; x = brentq(lambda x: (g((f((x + .85) / 1.7) + .85) / 1.7)) - x, -.85, .85); y = f((x + .85) / 1.7); dot(x, y, 0, 34, e=2); tx(1.12, -.75, "$s_1$", 34); tx(-1.1, .72, "$s_2$", 34)


@d("teorema-de-nash")
def _():
    ver(35, 30, .74, 0, -.05); f = lambda x, y: .55 * (x * x - y * y); sur(lambda x, y: (x, y, f(x, y)), (-1.25, 1.25), (-1.25, 1.25), porz((3, 5, 1), -.8, .8), malla=(14, 14), cm=2); t = lin(-1.25, 1.25, 100); tubo(t, 0 * t, f(t, 0) + .02, .03, 2); tubo(0 * t, t, f(0, t) + .02, .03, 2); esf(.12, 0, (0, 0, .06))


@d("teorema-minimax")
def _():
    M = [[4, 1, 3], [2, 0, 5], [6, 3, 4]]; cam(1.02); mat(M, None, .44, -.2, .1, lambda i, j, v: 0 if (i, j) == (2, 1) else 3 if j == 1 else 5 if i == 2 else 6, 36); [tx(.75, .54 - .44 * i, str(min(r)), 34, 1) for i, r in enumerate(M)]; [tx(-.64 + .44 * j, -.82, str(max(r[j] for r in M)), 34, 4) for j in range(3)]; tx(1.2, .1, "mín", 24, 1); tx(1.1, -.8, "máx", 24, 4); circ(.75, -.34, .13, 0, 0, 4); circ(-.2, -.82, .13, 0, 0, 4)


@d("optimo-de-pareto")
def _():
    cam(1.0); arr((-1.3, -.8), (1.4, -.8), 2, 4, hs=20); arr((-1.3, -.8), (-1.3, .92), 2, 4, hs=20); r = RNG(4); t = lin(.02, pi / 2 - .02, 100); X, Y = -1.3 + 2.3 * sin(t), -.8 + 1.5 * cos(t); ln(X, Y, 0, 6); n = 0
    while n < 60:
        a, b = r.uniform(size=2)
        if a * a + b * b < .86: dot(-1.3 + 2.3 * a, -.8 + 1.5 * b, 3, 9, a=.8); n += 1
    [dot(X[i], Y[i], 0, 18, e=2) for i in (6, 20, 35, 50, 64, 78, 93)]


@d("valor-de-shapley")
def _():
    cam(1.04); P = {"": (0, -.88), "1": (-.85, -.35), "2": (0, -.35), "3": (.85, -.35), "12": (-.85, .3), "13": (0, .3), "23": (.85, .3), "123": (0, .85)}; [seg(P[a], P[b], c=6, w=2) for a in P for b in P if len(b) == len(a) + 1 and set(a) < set(b)]
    [arr(*lado(P[a], P[b], .14), 0, 5.5, hs=20) for a, b in (("", "1"), ("2", "12"), ("3", "13"), ("23", "123"))]; [(circ(*p, .155, 7, 1, 3, e=2, z=5), [dot(p[0] + (i - (len(s) - 1) / 2) * .095, p[1], (0, 3, 1)[int(q) - 1], 13, z=8) for i, q in enumerate(s)]) for s, p in P.items()]


@d("teorema-de-imposibilidad-de-arrow")
def _():
    cam(1.02); P = {"A": (0, .62), "B": (.72, -.5), "C": (-.72, -.5)}; [arr(*lado(P[a], P[b], .27), c, 8, hs=32, cv=-.18) for a, b, c in (("A", "B", 0), ("B", "C", 3), ("C", "A", 1))]; [nodo(*p, k, 2, 66, 38) for k, p in P.items()]; [tx(x, y, t, 22, c) for x, y, t, c in ((1.15, .4, "A>B>C", 0), (-1.15, .4, "C>A>B", 1), (0, -.86, "B>C>A", 3))]


@d("modelo-de-black-scholes")
def _():
    from scipy.stats import norm; K, r, s = 1., .05, .35
    def C(S, t): d = (log(S / K) + (r + s * s / 2) * t) / (s * np.sqrt(t)); return S * norm.cdf(d) - K * exp(-r * t) * norm.cdf(d - s * np.sqrt(t))
    ver(-125, 24, .84, 0, -.28); sur(lambda S, t: ((S - 1) * 1.5, (t - 1) * 1.1, 1.15 * C(S, t) - .1), (.1, 1.95), (.004, 2), porz((3, 4, 0, 1), -.1, 1.0), malla=(16, 12), cm=2)


@d("interes-compuesto")
def _():
    cam(1.02); v = [1.28 ** k for k in range(10)]; barras(v, 0, y0=-.8, h=1.55); q = .27; [rect(-1.35 + q * k + .016, -.8, -1.35 + q * (k + 1) - .016, -.8 + 1.55 / max(v), 3, .95, 0, z=4) for k in range(10)]; X = lin(0, 9, 100); ln(-1.35 + q * (X + .5), -.8 + 1.55 * 1.28 ** X / max(v), 1, 5)


# ---------------------------------------------------------------- información

@d("teorema-de-muestreo-de-nyquist-shannon")
def _():
    V(0, 6.4, -1.5, 1.5, (.4, .25), None); seg((0, 0), (6.4, 0), c=2, w=2.5); f = lambda x: sin(2 * x) + .4 * cos(3.7 * x); F(f, c=3, w=5); X = np.arange(.2, 6.4, .4); [(seg((x, 0), (x, f(x)), c=0, w=3), dot(x, f(x), 0, 15, e=2)) for x in X]


@d("teorema-de-codificacion-de-canal-de-shannon")
def _():
    cam(1); P = [(-.9, .5), (-.9, -.5)]; Q = [(.9, .5), (.9, -.5)]; [arr(*lado(P[i], Q[j], .22), 0 if i == j else 1, 6 if i == j else 3, hs=22) for i in (0, 1) for j in (0, 1)]; [nodo(*p, t, 3, 66, 36) for p, t in zip(P, "01")]; [nodo(*p, t, 4, 66, 36) for p, t in zip(Q, "01")]; tx(0, .68, "$1-p$", 28, 0); tx(0, -.68, "$1-p$", 28, 0); tx(.0, .22, "$p$", 30, 1)


@d("entropia-de-shannon")
def _():
    V(0, 1, -.08, 1.15, (.1, .1), None); h = lambda p: -(p * np.log2(p + 1e-12) + (1 - p) * np.log2(1 - p + 1e-12)); area(h, 0, 1, 0, .3); F(h, w=6.5); seg((0, 0), (1, 0), c=2, w=2.5); seg((.5, 0), (.5, 1), c=2, w=3, s="--"); dot(.5, 1, 1, 22, e=2); tx(.5, .42, "1 bit", 34)


@d("red-neuronal")
def _():
    cam(1.02); N = (3, 5, 5, 2); X = (-1.25, -.42, .42, 1.25); P = [[(x, (i - (n - 1) / 2) * .37) for i in range(n)] for x, n in zip(X, N)]; r = RNG(3); [seg(p, q, c=0 if (u := r.normal()) > 0 else 3, w=.8 + 1.9 * abs(u), a=.75) for A, B in zip(P, P[1:]) for p in A for q in B]; [dot(*p, CG[(3, 1, 1, 0)[k] if k else 1], 29, e=2) for k, A in enumerate(P) for p in A]


@d("teorema-de-aproximacion-universal")
def _():
    V(-3, 3, -1.6, 1.7, (.5, .25), None); f = lambda x: sin(1.7 * x) + .35 * cos(4 * x); k = lin(-3, 3, 13); s = lambda x: 1 / (1 + exp(-9 * x)); g = lambda x: f(k[0]) + sum((f(b) - f(a)) * s(x - (a + b) / 2) for a, b in zip(k, k[1:])); [F(lambda x, a=a, b=b: (f(b) - f(a)) * s(x - (a + b) / 2), c=CG[i % 5], w=1.6, al=.6) for i, (a, b) in enumerate(zip(k, k[1:]))]; F(f, c=3, w=8, al=.6); F(g, w=4.5)


@d("codigo-corrector-de-errores")
def _():
    cam(1.02); X, Y = pix(1.02); C = ((-.75, .42, 3), (.75, .42, 0), (0, -.48, 1)); [circ(x, y, .5, c, .22, 4) for x, y, c in C]; r = RNG(2); [dot(x + q * cos(a), y + q * sin(a), c, 8, a=.85) for x, y, c in C for q, n in ((.2, 6), (.38, 11)) for a in np.arange(n) * tau / n]; [dot(x, y, c, 30, e=2) for x, y, c in C]; dot(.48, .13, 2, 18, e=1); arr((.53, .18), (.67, .33), 2, 4.5, hs=18)


@d("funcion-hash")
def _():
    import hashlib; cam(1.0)
    for k, (m, y) in enumerate((("GachaMath", .45), ("GachaMatz", -.45))):
        h = hashlib.sha256(m.encode()).digest(); b = np.unpackbits(np.frombuffer(h, np.uint8)); rect(-1.48, y - .17, -.62, y + .17, 3, .85, 3, e=2); tx(-1.05, y, m, 17, 7); arr((-.58, y), (-.28, y), 2, 5, hs=20); [rect(-.2 + .0505 * (i % 32), y + .2 - .0505 * (i // 32), -.2 + .0505 * (i % 32) + .046, y + .2 - .0505 * (i // 32) + .046, (0, 1)[k] if v else 7, .95, 0) for i, v in enumerate(b)]


@d("criptografia-de-curva-eliptica")
def _():
    p = 61; a, b = 2, 3; cam(1.02); s = 1.86 / p; P = [(x, y) for x in range(p) for y in range(p) if (y * y - x ** 3 - a * x - b) % p == 0]; q = lambda P: ((P[0] - p / 2) * s * 1.5, (P[1] - p / 2) * s)
    def mas(A, B):
        if A == B: m = (3 * A[0] ** 2 + a) * pow(2 * A[1], -1, p)
        else: m = (B[1] - A[1]) * pow(B[0] - A[0], -1, p)
        x = (m * m - A[0] - B[0]) % p; return x, (m * (A[0] - x) - A[1]) % p
    G = [P[8]]
    for _ in range(7): G.append(mas(G[-1], P[8]))
    [seg((-1.45, y), (1.45, y), c=6, w=.6, a=.4) for y in lin(-.93, .93, 11)]; seg((-1.45, 0), (1.45, 0), c=2, w=1.5, s="--", a=.6); [dot(*q(v), 3, 8) for v in P]; [arr(q(u), q(v), 0, 3, hs=14) for u, v in zip(G, G[1:])]; dot(*q(G[0]), 4, 18, e=2); dot(*q(G[-1]), 1, 20, e=2)


@d("intercambio-de-diffie-hellman")
def _():
    cam(1.02); mz = lambda a, b: mix(a, b, .5); g = "#ffd24a"; a, b = "#ff5f4d", "#4aa8ff"
    def bote(x, y, c, t=""): rect(x - .15, y - .19, x + .15, y + .08, c, 1, 3, e=2); conj(x, y + .08, .15, .045, c, 1, 3); L.ax.patches[-1].set_edgecolor(col(2)); tx(x, y - .07, t, 22, 7, z=9)
    bote(0, .72, g, "$g$"); bote(-1.2, .55, a, "$a$"); bote(1.2, .55, b, "$b$"); bote(-.85, -.02, mz(g, a), "$g^a$"); bote(.85, -.02, mz(g, b), "$g^b$"); arr((-.65, -.0), (.62, -.5), 2, 4, hs=18); arr((.65, -.0), (-.62, -.5), 2, 4, hs=18); k = mix(mz(g, a), b, .4); bote(-.85, -.7, k, "$g^{ab}$"); bote(.85, -.7, k, "$g^{ab}$"); [arr((s * .85, -.24), (s * .85, -.54), 2, 4, hs=16) for s in (1, -1)]; [arr((s * .2, .62), (s * .66, .16), 2, 3, hs=14) for s in (1, -1)]; [arr((s * 1.15, .33), (s * .98, .14), 2, 3, hs=14) for s in (1, -1)]


@d("sistema-binario")
def _():
    cam(1.02); b = "1011"; X = lin(-1.05, 1.05, 4)
    for x, q, v in zip(X, b, (8, 4, 2, 1)): on = q == "1"; circ(x, .2, .23, 0 if on else 6, 1 if on else .25, 4, e=2); [seg((x + .28 * cos(a), .2 + .28 * sin(a)), (x + .36 * cos(a), .2 + .36 * sin(a)), c=0, w=3.5) for a in np.arange(12) * tau / 12 if on]; tx(x, .2, q, 40, 7 if on else 2); tx(x, -.42, str(v), 34, 0 if on else 6)
    tx(0, -.8, "8 + 2 + 1 = 11", 30)


@d("coma-flotante")
def _():
    import struct; cam(1.0); w = .135; b = f"{struct.unpack('>I', struct.pack('>f', .1))[0]:032b}"
    for i, q in enumerate(b): c = 1 if i == 0 else 4 if i < 9 else 3; x, y = -1.4 + .176 * (i % 16), (.38, .08)[i // 16]; rect(x, y, x + .165, y + .25, c, .9 if q == "1" else .25, 1.5); tx(x + .082, y + .12, q, 20, 7 if q == "1" else 2)
    tx(0, -.33, "0,1 + 0,2", 34); tx(0, -.7, "0,30000000000000004", 32, 0)


@d("algoritmo")
def _():
    cam(1.04); [arr(p, q, 2, 4.5, hs=18) for p, q in (((-.35, .68), (-.35, .42)), ((-.35, -.2), (-.35, -.52)), ((.12, .1), (.62, .1)))]; seg((1.0, .3), (1.0, .82), c=2, w=4.5); arr((1.0, .82), (-.02, .82), 2, 4.5, hs=18); conj(-.35, .82, .33, .14, 4, .95, 3); poly([(-.35, .42), (.12, .1), (-.35, -.22), (-.82, .1)], 0, .95, 3, 2); rect(.64, -.08, 1.36, .28, 3, .95, 3, e=2); conj(-.35, -.68, .33, .14, 1, .95, 3); tx(-.35, .1, "¿?", 34, 7); tx(.33, .24, "no", 20); tx(-.2, -.36, "sí", 20); tx(1.0, .1, "paso", 24, 7)


@d("notacion-o-grande")
def _():
    V(0, 10, 0, 10, (1, 1), None); g = lambda x: .075 * x ** 2 + .6; f = lambda x: .05 * x ** 2 + .9 + .55 * sin(1.9 * x) * exp(-.1 * x) + .3 * cos(x * 3.1); L.ax.fill_between(lin(3, 10, 100), g(lin(3, 10, 100)), 0, color=col(3), alpha=.18, lw=0); F(g, c=3, w=6); F(f, w=5); seg((3, 0), (3, 10), c=2, w=2.5, s="--"); tx(8.0, 7.2, "$C\\,g(n)$", 30, 3); tx(8.7, 2.9, "$f(n)$", 30, 0); tx(3.55, .7, "$n_0$", 26)


@d("transformada-rapida-de-fourier")
def _():
    cam(1.02); X = lin(-1.2, 1.2, 4); Y = lin(.82, -.82, 8)
    for s in range(3):
        for i in range(8): j = i ^ (4 >> s); seg((X[s], Y[i]), (X[s + 1], Y[i]), c=CG[s], w=3.2); seg((X[s], Y[i]), (X[s + 1], Y[j]), c=CG[s], w=3.2)
    [dot(x, y, 2 if k in (1, 2) else 3 if k == 0 else 1, 15, e=7) for k, x in enumerate(X) for y in Y]


@d("ondicula")
def _():
    V(-5, 5, -1.1, 1.35, (.5, .25), None); f = lambda t: (1 - t * t) * exp(-t * t / 2); seg((-5, 0), (5, 0), c=2, w=2); F(lambda t: .62 * f((t + 2.9) * 2.2), -5, -.6, c=3, w=4); F(lambda t: .62 * f((t - 3.3) * 4), 1.6, 5, c=1, w=4); area(f, -5, 5, 0, .25); F(f, w=6.5)


# ---------------------------------------------------------------- numérico

fz = lambda x: .32 * x ** 3 - .9 * x + .55 * x ** 2 - 1.2


@d("metodo-de-newton")
def _():
    f = lambda x: .42 * x * x - 1.1; V(-.4, 5.2, -1.8, 8.6, (.5, 1), None); seg((-.4, 0), (5.2, 0), c=2, w=3); F(f, c=3, w=6); x = 4.4
    for c in (0, 1, 4): m = .84 * x; y = x - f(x) / m; seg((x, 0), (x, f(x)), c=c, w=2.5, s="--"); seg((y, 0), (x + .25, f(x) + .25 * m), c=c, w=4.5); dot(x, f(x), c, 16, e=2); dot(y, 0, c, 16, e=2); x = y


@d("metodo-de-la-secante")
def _():
    f = lambda x: .42 * x * x - 1.1; V(-.4, 5.2, -1.8, 8.6, (.5, 1), None); seg((-.4, 0), (5.2, 0), c=2, w=3); F(f, c=3, w=6); a, b = 4.6, 3.7; a, b = .35, 4.3
    for c in (0, 1, 4): y = b - f(b) * (b - a) / (f(b) - f(a)); seg((a, f(a)), (b, f(b)), c=c, w=4.5); [dot(q, f(q), c, 15, e=2) for q in (a, b)]; seg((y, 0), (y, f(y)), c=c, w=2.5, s="--"); dot(y, 0, c, 15, e=2); a, b = b, y


@d("metodo-de-biseccion")
def _():
    f = lambda x: .9 * (x - 1.9) * (1 + .12 * (x - 1.9) ** 2); V(-.3, 4.5, -5.2, 3.4, (.5, .5), None); seg((-.3, 0), (4.5, 0), c=2, w=3); F(f, c=3, w=6); a, b = .2, 4.1
    for k in range(5): y = -2.6 - .55 * k; seg((a, y), (b, y), c=CG[k], w=7); [seg((q, y), (q, 0), c=CG[k], w=1.3, s=":", a=.8) for q in (a, b)]; [dot(q, y, CG[k], 12, e=2) for q in (a, b)]; m = (a + b) / 2; a, b = (m, b) if f(m) < 0 else (a, m)
    dot(1.9, 0, 0, 20, e=2)


@d("iteracion-de-punto-fijo")
def _():
    cam(1.0, .0, .0); g = lambda x: .95 * cos(1.25 * x) - .12; t = lin(-1.6, 1.6, 300); grid((.2, .2)); ln(t, t, 2, 3.5); ln(t, g(t), 3, 6); x = -.35; P = [(x, -1)]
    for _ in range(14): P += [(x, g(x)), (g(x), g(x))]; x = g(x)
    ln(*zip(*P), 0, 3.5); dot(x, x, 1, 22, e=2)


@d("metodo-de-jacobi")
def _():
    cam(1.02); a, b = lin(-1.6, 1.6, 2), 0; f, g = lambda x: .45 * x + .12, lambda y: -.4 * y - .05; t = lin(-1.6, 1.6, 2); grid((.2, .2)); ln(t, -.55 * t + .1, 3, 5); ln(-.45 * t + .1, t, 4, 5); P = [np.array([1.25, .82])]
    for _ in range(9): x, y = P[-1]; P.append(np.array([-.45 * y + .1, -.55 * x + .1]))
    [arr(p, q, 0, 4, hs=15) for p, q in zip(P[:5], P[1:])]; [dot(*p, 1, 14, e=2) for p in P[:6]]; dot(*P[-1], 2, 20, e=7)


@d("metodo-de-las-potencias")
def _():
    cam(1); A = np.array([[1.25, .45], [.45, .55]]); w, U = np.linalg.eigh(A); u = U[:, 1] * np.sign(U[0, 1]); grid((.2, .2)); seg(-1.8 * u, 1.8 * u, c=1, w=4, s="--"); circ(0, 0, .86, 2, 0, 2.5, .6); v = np.array([-.45, .9]); v /= np.hypot(*v)
    for k in range(6): arr((0, 0), .86 * v, 0 if k == 5 else rampa(np.array([k / 5]), (3, 5, 0))[0], 5.5, hs=22); v = A @ v; v /= np.hypot(*v)


@d("error-absoluto-y-relativo")
def _():
    cam(1); [(rect(-1.3, y, -1.3 + l * .92, y + .34, 3, .85, 0), rect(-1.3 + l * .92, y, -1.3 + l * .92 + .18, y + .34, 1, .95, 0)) for y, l in ((.2, 2.5), (-.5, .55))]; seg((-1.3, -.7), (-1.3, .72), c=2, w=3.5); tx(1.12, .72, "7 %", 34, 1); tx(-.2, -.33, "26 %", 34, 1)


def nodos_(x, f, c=1): [dot(a, f(a), c, 17, e=2) for a in x]


def inter(x, f):
    from scipy.interpolate import BarycentricInterpolator; return BarycentricInterpolator(x, f(x))


@d("efecto-runge")
def _():
    V(-1.06, 1.06, -.55, 2.1, (.2, .25), None); f = lambda x: 1 / (1 + 25 * x * x); x = lin(-1, 1, 11); F(f, c=3, w=5.5); F(inter(x, f), -1, 1, 0, 5.5); nodos_(x, f)


@d("nodos-de-chebyshev")
def _():
    cam(1.02, 0, .3); n = 9; x = cos((2 * np.arange(1, n + 1) - 1) * pi / 2 / n); t = lin(0, pi, 200); R = 1.2; ln(R * cos(t), R * sin(t) * .9 - .4, 3, 5.5); seg((-1.45, -.4), (1.45, -.4), c=2, w=3.5); [(seg((R * a, -.4), (R * a, R * .9 * sqrt(1 - a * a) - .4), c=0, w=2.5, s="--"), dot(R * a, R * .9 * sqrt(1 - a * a) - .4, 0, 15, e=2), dot(R * a, -.4, 1, 18, e=2)) for a in x]


@d("interpolacion-de-lagrange")
def _():
    V(-.4, 5.4, -1.6, 4.2, (.5, .5), None); seg((-.4, 0), (5.4, 0), c=2, w=2.5); X = np.array([0, 1.1, 2.4, 3.5, 5]); Y = np.array([1, 3.1, .9, 2.6, 2.2]); k = 0; l = lambda j: (lambda x: Y[j] * np.prod([(x - X[m]) / (X[j] - X[m]) for m in range(5) if m != j], 0)); [F(l(j), c=CG[1 + j % 4], w=2, al=.75) for j in range(5)]; F(lambda x: sum(l(j)(x) for j in range(5)), w=6.5); [dot(a, b, 1, 20, e=2) for a, b in zip(X, Y)]


@d("spline-cubico")
def _():
    from scipy.interpolate import CubicSpline; cam(1); x = np.array([-1.35, -.85, -.3, .25, .8, 1.35]); y = np.array([-.4, .45, -.1, .6, -.35, .3]); s = CubicSpline(x, y, bc_type="natural"); [ln(t := lin(a, b, 80), s(t), CG[k], 7) for k, (a, b) in enumerate(zip(x, x[1:]))]; [seg((a, -1), (a, 1), c=6, w=1.5, s=":") for a in x]; [dot(a, b, 2, 21, e=7) for a, b in zip(x, y)]


@d("curva-de-bezier")
def _():
    cam(1); P = np.array([(-1.25, -.65), (-.85, .75), (.75, .8), (1.2, -.6)]); poli = lambda t: sum(c * (1 - t) ** (3 - i) * t ** i * P[i][:, None] for i, c in enumerate((1, 3, 3, 1))); seg(*P, c=6, w=3.5); t = .55; Q = P; k = 1
    while len(Q) > 1: Q = (1 - t) * Q[:-1] + t * Q[1:]; (seg(*Q, c=(3, 4)[k - 1], w=3.5) if len(Q) > 1 else None); [dot(*q, (3, 4, 1)[k - 1], 13) for q in Q]; k += 1
    ln(*poli(lin(0, 1, 200)), 0, 7.5); dot(*Q[0], 1, 21, e=2); [dot(*p, 2, 21, e=7) for p in P]


def campo_euler(ch=4):
    V(-.1, 3.1, -.3, 4.6, (.25, .5), None); flechas(lambda x, y: 1., lambda x, y: .72 * y, 13, 6, 1.6, .55)


@d("metodo-de-euler-explicito")
def _():
    campo_euler(); f = lambda x: .6 * exp(.72 * x); F(f, c=3, w=5.5); y = .6; h = .6; P = [(0, y)]
    for k in range(5): y += h * .72 * y; P.append((h * (k + 1), y))
    ln(*zip(*P), 0, 5.5); [dot(*p, 1, 17, e=2) for p in P]


@d("metodo-de-euler-implicito")
def _():
    campo_euler(); f = lambda x: .45 * exp(.72 * x); F(f, c=3, w=5.5); y = .45; h = .5; P = [(0, y)]
    for k in range(6): y /= 1 - h * .72; P.append((h * (k + 1), y))
    ln(*zip(*P), 0, 5.5); [dot(*p, 1, 17, e=2) for p in P]; [seg((a - .18, b - .18 * .72 * b), (a + .18, b + .18 * .72 * b), c=4, w=4) for a, b in P[1:5]]


@d("metodos-de-runge-kutta")
def _():
    V(-.25, 2.25, -.1, 5.0, (.25, .5), None); g = lambda x, y: 1.15 * y * (1 - .06 * x); from scipy.integrate import quad; F(lambda x: .62 * exp(1.15 * (x - .03 * x * x)), c=2, w=5.5); y0, h = .62, 1.8; k1 = g(0, y0); k2 = g(h / 2, y0 + h / 2 * k1); k3 = g(h / 2, y0 + h / 2 * k2); k4 = g(h, y0 + h * k3); P = [(0, y0, k1, 3), (h / 2, y0 + h / 2 * k1, k2, 4), (h / 2, y0 + h / 2 * k2, k3, 0), (h, y0 + h * k3, k4, 1)]; [seg((0, y0), (x, y), c=c, w=2, s="--", a=.9) for x, y, k, c in P]; [(arr((x, y), (x + .3, y + .3 * k), c, 5, hs=20), dot(x, y, c, 18, e=2), tx(x + (.13 if i != 2 else -.12), y + (-.28 if i != 2 else .28), f"$k_{i + 1}$", 26, c)) for i, (x, y, k, c) in enumerate(P)]


@d("problema-rigido")
def _():
    V(0, 3.2, -1.6, 1.8, (.2, .2), None); l = 22; F(cos, c=3, w=5.5); [F(lambda t, y=y, s=s: cos(t) + (y - cos(s)) * exp(-l * np.maximum(t - s, 0)), s, 3.2, 6, 2) for s, y in ((.0, 1.7), (.0, -.6), (.6, 1.6), (.6, -.9), (1.3, 1.3), (1.3, -1.4), (2.1, .9), (2.1, -1.5))]; h = .0915; y = 1.35; P = [(0, y)]
    for k in range(34): t = k * h; y += h * -l * (y - cos(t)); P.append((t + h, y))
    ln(*zip(*P), 1, 3.5); [dot(*p, 1, 7) for p in P]


@d("metodo-multipaso")
def _():
    V(-.2, 4.3, -.2, 4.2, (.5, .5), None); f = lambda x: 1.2 + 1.1 * sin(.9 * x) + .35 * x; F(f, c=3, w=4, al=.7); X = np.arange(0, 4.2, .8); [dot(x, f(x), 0, 21, e=2) for x in X[:4]]; dot(X[4], f(X[4]) + .05, 1, 26, e=2); [arr((x, f(x) + .18), (X[4] - .12, f(X[4]) + .22), (3, 4, 5, 0)[k], 3.5, cv=-.3, hs=16) for k, x in enumerate(X[1:4])]; [seg((x - .25, f(x) - .25 * (.99 * cos(.9 * x) + .35)), (x + .25, f(x) + .25 * (.99 * cos(.9 * x) + .35)), c=4, w=4) for x in X[:4]]


def molde(P, E, niv, ys=(-.55, .35)):
    [seg((-1.4, y), (1.4, y), c=6, w=1.8) for y in (-.6, 0, .6)]; [seg((x, -.85), (x, .85), c=6, w=1.8) for x in (-1.1, -.55, 0, .55, 1.1)]; [dot(x, y, 6, 8) for x in (-1.1, -.55, 0, .55, 1.1) for y in (-.6, 0, .6)]


@d("metodo-de-crank-nicolson")
def _():
    cam(1); molde(0, 0, 0); A = [(x, y) for y in (-.3, .3) for x in (-.55, 0, .55)]; A = [(x, y) for y in (0, .6) for x in (-.55, 0, .55)]; seg(*A[:3], c=3, w=7); seg(*A[3:], c=0, w=7); seg((0, 0), (0, .6), c=2, w=7); [dot(*p, 3 if p[1] == 0 else 0, 30, e=2) for p in A]; circ(0, .3, .06, 1, 1, 2, z=8); tx(1.35, 0.0 + .12, "$n$", 28, 3); tx(1.3, .74, "$n{+}1$", 28, 0)


@d("diferencias-finitas")
def _():
    cam(1); P = {(i, j): (.5 * i, .5 * j) for i in range(-3, 4) for j in range(-2, 3)}; [seg((-1.6, .5 * j), (1.6, .5 * j), c=6, w=1.8) for j in range(-2, 3)]; [seg((.5 * i, -1), (.5 * i, 1), c=6, w=1.8) for i in range(-3, 4)]; [seg((0, 0), (.5 * a, .5 * b), c=0, w=8) for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))]; [nodo(.5 * a, .5 * b, "1", 3, 46, 26) for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))]; nodo(0, 0, "−4", 1, 54, 26)


@d("metodo-de-los-elementos-finitos")
def _():
    from scipy.spatial import Delaunay; cam(1.0); n = 30; t = np.arange(n) * tau / n; B = np.c_[1.4 * cos(t), .86 * sin(t)]; h = np.arange(14) * tau / 14; H = np.c_[-.35 + .3 * cos(h), .05 + .3 * sin(h)]; r = RNG(3); I = [(x + .07 * r.uniform(-1, 1), y + .07 * r.uniform(-1, 1)) for x in np.arange(-1.3, 1.31, .21) for y in np.arange(-.8, .81, .2)]; I = [p for p in I if (p[0] / 1.28) ** 2 + (p[1] / .76) ** 2 < 1 and np.hypot(p[0] + .35, p[1] - .05) > .4]; P = np.r_[B, H, I]
    for s in Delaunay(P).simplices:
        c = P[s].mean(0)
        if np.hypot(c[0] + .35, c[1] - .05) > .29: v = np.clip(.16 / (np.hypot(c[0] + .35, c[1] - .05) ** 2) * (1 + .9 * cos(2 * np.arctan2(c[1] - .05, c[0] + .35))) ** 1 * .45 + .1, 0, 1); poly(P[s], rampa(np.array([v]), (3, 4, 0, 1))[0], .9, 1.6, 7)


@d("condicion-cfl")
def _():
    cam(1); X = lin(-1.4, 1.4, 9); Y = (-.75, -.25, .25, .75); poly([(0, .75), (1.05, -.75), (-1.05, -.75)], 3, .25, 0); poly([(0, .75), (.62, -.75), (-.62, -.75)], 0, .5, 5); [seg((-1.5, y), (1.5, y), c=6, w=1.6) for y in Y]; [seg((x, -.85), (x, .85), c=6, w=1.6) for x in X]; [seg((0, .75), (s * 1.05, -.75), c=3, w=5) for s in (1, -1)]; [dot(x, y, 2, 8) for x in X for y in Y]; dot(0, .75, 1, 24, e=2)


gq = lambda x: 1.1 + .55 * sin(1.6 * x + .5) + .28 * x


@d("cuadratura-de-gauss")
def _():
    V(-1.15, 1.15, -.08, 2.2, (.2, .25), None); x, w = np.polynomial.legendre.leggauss(5); seg((-1.15, 0), (1.15, 0), c=2, w=2.5); a = -1
    for q, v, c in zip(x, w, CG): rect(a, 0, a + v, gq(q), c, .5, 2); a += v; dot(q, gq(q), c, 18, e=2); seg((q, 0), (q, gq(q)), c=2, w=2, s="--")
    F(gq, -1, 1, 2, 5)


@d("regla-del-trapecio")
def _():
    V(-1.15, 1.15, -.08, 2.2, (.2, .25), None); seg((-1.15, 0), (1.15, 0), c=2, w=2.5); X = lin(-1, 1, 6); [poly([(a, 0), (b, 0), (b, gq(b)), (a, gq(a))], CG[k], .5, 3) for k, (a, b) in enumerate(zip(X, X[1:]))]; F(gq, -1, 1, 2, 5); nodos_(X, gq)


@d("regla-de-simpson")
def _():
    V(-1.15, 1.15, -.08, 2.4, (.2, .25), None); g = lambda x: 1.15 + .62 * sin(3.2 * x + .4) + .25 * x; seg((-1.15, 0), (1.15, 0), c=2, w=2.5); X = lin(-1, 1, 5); F(g, -1.1, 1.1, 2, 5)
    for k, c in ((0, 0), (2, 3)): p = np.polyfit(X[k:k + 3], g(X[k:k + 3]), 2); q = lambda x, p=p: np.polyval(p, x); area(q, X[k], X[k + 2], c, .45); F(q, X[k], X[k + 2], c, 4.5); [seg((a, 0), (a, g(a)), c=c, w=3) for a in X[k:k + 3]]
    nodos_(X, g)


def triang(M, f, s=.2, cx=0, cy=0): n = len(M); mat(M, lambda *_: "", s, cx, cy, cs=f, hueco=.05)


@d("descomposicion-lu")
def _():
    cam(1.02); M = np.ones((5, 5), int); s = .17; triang(M, lambda i, j, v: 5, s, -1.05); tx(-.5, 0, "=", 44); triang(M, lambda i, j, v: 0 if i > j else 2 if i == j else 7, s, .05); triang(M, lambda i, j, v: 3 if i <= j else 7, s, 1.05); [tx(x, -.65, t, 36, c) for x, t, c in ((-1.05, "$A$", 5), (.05, "$L$", 0), (1.05, "$U$", 3))]


@d("descomposicion-de-cholesky")
def _():
    cam(1.02); M = np.ones((5, 5), int); s = .17; triang(M, lambda i, j, v: (1, mix(1, 5, .35), mix(1, 5, .7), 5, 5)[abs(i - j)], s, -1.05); tx(-.5, 0, "=", 44); triang(M, lambda i, j, v: 0 if i >= j else 7, s, .05); triang(M, lambda i, j, v: 0 if i <= j else 7, s, 1.05); [tx(x, -.65, t, 36, c) for x, t, c in ((-1.05, "$A$", 5), (.05, "$L$", 0), (1.05, "$L^{\\top}$", 0))]


@d("descomposicion-qr")
def _():
    cam(1.02); s = .17; M = np.ones((5, 5), int); triang(M, lambda i, j, v: 5, s, -1.05); tx(-.5, 0, "=", 44); triang(M, lambda i, j, v: CG[j], s, .05); triang(M, lambda i, j, v: 3 if i <= j else 7, s, 1.05); [tx(x, -.65, t, 36, c) for x, t, c in ((-1.05, "$A$", 5), (.05, "$Q$", 0), (1.05, "$R$", 3))]


@d("numero-de-condicion")
def _():
    cam(1); ln(-.95 + .42 * cos(T), .42 * sin(T), 3, 5); L.ax.fill(-.95 + .42 * cos(T), .42 * sin(T), color=col(3), alpha=.2, lw=0); flecha(-.42, -.02, 0, 2); g = .45; x, y = .85 * cos(T), .13 * sin(T); X, Y = .78 + x * cos(g) - y * sin(g), x * sin(g) + y * cos(g); L.ax.fill(X, Y, color=col(0), alpha=.35, lw=0); ln(X, Y, 0, 5); arr((.78, 0), (.78 + .85 * cos(g), .85 * sin(g)), 1, 5, hs=20); seg((.78, 0), (.78 - .13 * sin(g), .13 * cos(g)), c=4, w=6); [arr((-.95, 0), (-.95 + .42 * cos(a), .42 * sin(a)), c, 5, hs=18) for a, c in ((.5, 1), (.5 + pi / 2, 4))]


@d("gradiente-conjugado", "descenso-por-gradiente")
def _():
    cam(1); A = np.array([[1, .45], [.45, 2.6]]); niveles(lambda x, y: np.sqrt(A[0, 0] * x * x + 2 * A[0, 1] * x * y + A[1, 1] * y * y), 9, w=1.6, relleno=.28); x = np.array([-1.35, .7]); r = -A @ x; p = r; P = [x]
    for _ in range(2): a = r @ r / (p @ A @ p); x = x + a * p; q = r - a * A @ p; p = q + (q @ q) / (r @ r) * p; r = q; P.append(x)
    x = P[0]; G = [x]
    for _ in range(10): g = A @ x; x = x - g * (g @ g) / (g @ A @ g); G.append(x)
    ln(*zip(*G), 2, 2.5, .8, "--"); [arr(a, b, 1, 7, hs=26) for a, b in zip(P, P[1:])]; [dot(*q, 2, 17, e=7) for q in P]


@d("descenso-por-gradiente")
def _():
    f = lambda x, y: .34 * (x * x + 1.4 * y * y) - .35 * exp(-3 * ((x - .6) ** 2 + (y - .2) ** 2)) + .12 * cos(3 * x) * sin(3 * y); ver(-55, 46, .76, 0, -.18); sur(lambda x, y: (x, y, 1.1 * f(x, y)), (-1.35, 1.35), (-1.35, 1.35), porz((3, 4, 0, 1), -.3, 1.0), malla=(14, 14), cm=2); p = np.array([-1.15, -1.1]); P = [p]; e = 1e-4
    for _ in range(60): g = np.array([(f(p[0] + e, p[1]) - f(p[0] - e, p[1])) / 2 / e, (f(p[0], p[1] + e) - f(p[0], p[1] - e)) / 2 / e]); p = p - .1 * g; P.append(p)
    P = np.array(P); z = 1.1 * f(P[:, 0], P[:, 1]) + .05; tubo(P[:, 0], P[:, 1], z, .028, 2); [esf(.06, 1, (*P[i], z[i])) for i in (0, 3, 7, 12, 19, 60)]


@d("programacion-lineal")
def _():
    cam(1.0); P = np.array([(-1.15, -.75), (.75, -.75), (1.1, -.15), (.55, .62), (-.5, .75), (-1.15, .25)]); [seg((x - 1.2, -1.2 + .0), (x + 1.2 - 1.8, 1.2), c=6, w=2, s="--", a=.8) for x in (-.6, 0, .6, 1.2, 1.8)]; poly(P, 3, .35, 5); dot(*P[2], 0, 28, e=2); [dot(*p, 2, 13) for i, p in enumerate(P) if i != 2]; arr((-.35, -.25), (.2, -.0), 0, 6, hs=26); tx(-.45, .02, "$c$", 38, 0)


@d("metodo-simplex")
def _():
    ver(28, 20, .72); g = (1 + sqrt(5)) / 2; vs = np.array(solidos(12)) * 1.12; poliedro(vs, (3,), a=.35, borde=2, rb=.02); D_ = np.linalg.norm(vs[:, None] - vs[None], axis=2); m = D_[D_ > 1e-6].min(); i = int(vs[:, 2].argmin()); C = [i]
    while True:
        j = max((k for k in range(len(vs)) if 1e-6 < D_[C[-1], k] < m * 1.05), key=lambda k: vs[k, 2] + .15 * vs[k, 0])
        if vs[j, 2] + .15 * vs[j, 0] <= vs[C[-1], 2] + .15 * vs[C[-1], 0]: break
        C.append(j)
    [s3seg(vs[a], vs[b], .05, 0) for a, b in zip(C, C[1:])]; [esf(.08, 1, vs[k]) for k in C]; esf(.13, 0, vs[C[-1]])


@d("multiplicadores-de-lagrange")
def _():
    cam(1); f = lambda x, y: x * .8 + y * 1.1 + .25 * x * x; niveles(lambda x, y: (x - 1.1) ** 2 + 1.5 * (y - .75) ** 2, 10, w=2, relleno=.22); R = .62; c0 = (-.35, -.2); from scipy.optimize import minimize_scalar; t = minimize_scalar(lambda t: (c0[0] + 1.35 * R * cos(t) - 1.1) ** 2 + 1.5 * (c0[1] + R * sin(t) - .75) ** 2, bounds=(0, 1.5), method="bounded").x; ln(c0[0] + 1.35 * R * cos(T), c0[1] + R * sin(T), 2, 6.5); p = np.array([c0[0] + 1.35 * R * cos(t), c0[1] + R * sin(t)]); n = np.array([cos(t) / 1.35, sin(t)]); n /= np.hypot(*n); arr(p, p + .62 * n, 0, 7, hs=26); arr(p, p + .34 * n, 1, 7, hs=24); dot(*p, 2, 20, e=7)


@d("condiciones-de-karush-kuhn-tucker")
def _():
    cam(1); niveles(lambda x, y: (x - 1.0) ** 2 + 1.5 * (y - .75) ** 2, 10, w=2, relleno=.22); poly([(-1.35, -.85), (.75, -.85), (.45, .0), (-.4, .45), (-1.35, .4)], 3, .45, 5); p = np.array([.45, .0]); g = np.array([.55, 2.2 * .75 / 2]); arr(p, p + (.36, .127) / np.hypot(.36, .127) * .5, 1, 6, hs=22); arr(p, p + np.array((.45, .85)) / np.hypot(.45, .85) * .5, 1, 6, hs=22); arr(p, p + np.array((.83, 1.12)) * .4, 0, 7, hs=26); dot(*p, 2, 22, e=7)


@d("programacion-dinamica")
def _():
    cam(1.02); r = RNG(4); n, m = 5, 8; C = r.integers(1, 10, (n, m)); C_ = C.astype(float); D_ = np.full((n, m), 1e9); D_[0, 0] = C[0, 0]
    for i in range(n):
        for j in range(m):
            if i + j: D_[i, j] = C[i, j] + min(D_[i - 1, j] if i else 1e9, D_[i, j - 1] if j else 1e9)
    R = [(n - 1, m - 1)]
    while R[-1] != (0, 0): i, j = R[-1]; R.append((i - 1, j) if i and (not j or D_[i - 1, j] < D_[i, j - 1]) else (i, j - 1))
    mat(D_.astype(int), None, .34, cs=lambda i, j, v: 0 if (i, j) in R else 3, ts=21, al=.85)


@d("algoritmo-de-dijkstra")
def _():
    import networkx as nx; cam(1.03); P = {0: (-1.35, 0), 1: (-.65, .65), 2: (-.6, -.6), 3: (.1, .1), 4: (.5, .75), 5: (.55, -.65), 6: (1.35, .05)}; E = [(0, 1, 4), (0, 2, 2), (1, 3, 3), (2, 3, 2), (1, 4, 7), (3, 4, 4), (3, 5, 1), (2, 5, 6), (4, 6, 2), (5, 6, 5)]; G = nx.Graph(); G.add_weighted_edges_from(E); c = nx.dijkstra_path(G, 0, 6); d_ = nx.single_source_dijkstra_path_length(G, 0); on = {frozenset(x) for x in zip(c, c[1:])}; [seg(P[a], P[b], c=0 if frozenset((a, b)) in on else 6, w=9 if frozenset((a, b)) in on else 3.5) for a, b, w in E]; [(dot(*((np.array(P[a]) + P[b]) / 2), 7, 22, z=6), tx(*((np.array(P[a]) + P[b]) / 2), str(w), 18, 2, z=9)) for a, b, w in E]; [nodo(*p, str(d_[k]), 1 if k in (0, 6) else 3, 44, 24) for k, p in P.items()]


@d("minimos-cuadrados")
def _():
    cam(1); grid((.2, .2)); x = np.array([-1.15, -.75, -.3, .15, .5, .95]); y = np.array([-.75, -.1, -.45, .35, .0, .62]); b, a = np.polyfit(x, y, 1); seg((-1.6, a - 1.6 * b), (1.6, a + 1.6 * b), c=0, w=6.5); [(rect(u, min(v, a + b * u), u + abs(v - a - b * u) * (1 if v > a + b * u or 1 else -1), max(v, a + b * u), 1, .4, 2.5), dot(u, v, 3, 19, e=2)) for u, v in zip(x, y)]


@d("eliminacion-de-gauss")
def _():
    cam(1.02); s = .2; A = np.ones((4, 5), int); [mat(A, lambda *_: "", .17, x, 0, f, hueco=.06) for x, f in ((-1.07, lambda i, j, v: 1 if j == 4 else 3), (0.0, lambda i, j, v: 7 if j < i else 1 if j == 4 else 3), (1.07, lambda i, j, v: 1 if j == 4 else 0 if i == j else 7))]; [arr((x - .07, 0), (x + .09, 0), 2, 4.5, hs=18) for x in (-.54, .53)]


@d("metodo-de-montecarlo")
def _():
    cam(1.02); s = .9; r = RNG(1); P = r.uniform(-1, 1, (1500, 2)); m = np.hypot(*P.T) < 1; [L.ax.plot(*(P[q] * s).T, ".", color=col(c), ms=5, zorder=3) for q, c in ((m, 0), (~m, 3))]; rect(-s, -s, s, s, 2, 0, 4); circ(0, 0, s, 2, 0, 4)


# ---------------------------------------------------------------- dinámica: fractales

def escape(X, Y, c=None, it=220):
    """Tiempo de escape suavizado; NaN dentro."""
    z = X + 1j * Y; c = z.copy() if c is None else np.full(z.shape, c); z = z.copy() if c.flat[0] != z.flat[0] else np.zeros_like(z); o = np.full(z.shape, np.nan); v = np.ones(z.shape, bool)
    for k in range(it):
        z[v] = z[v] ** 2 + c[v]; e = v & (np.abs(z) > 30); o[e] = k + 1 - np.log2(np.log(np.abs(z[e])) / log(30)); v &= ~e
    return o


def fuego(o, cs=("#0b1030", "#2b3f9e", 3, 2, 0, 1, "#4a1030"), k=.28, g=.5):
    I = rampa((k * np.nan_to_num(np.maximum(o, 0)) ** g) % 1.0, cs); I[np.isnan(o)] = rgb("#05060f"); return I


@d("conjunto-de-mandelbrot")
def _(): X, Y = pix(1.18, -.62); img(fuego(escape(X, Y), k=.16, g=.55))


@d("conjunto-de-julia")
def _(): X, Y = pix(.98); img(fuego(escape(X, Y, -.7269 + .1889j, 400), ("#12082a", "#6b2fb3", 1, 0, 2, 4, "#0e3a4a"), .085, .62))


@d("fractal")
def _():
    X, Y = pix(.0052, -.7453, .1127); img(fuego(escape(X, Y, None, 900), k=.05, g=.75))


@d("triangulo-de-sierpinski")
def _():
    cam(1.02, 0, .0); V_ = np.array([(0, .92), (1.06, -.92), (-1.06, -.92)])
    def r(t, n, c):
        if n == 0: return poly(t, c, .95, 0)
        m = (t + np.roll(t, -1, 0)) / 2; r(np.array([t[0], m[0], m[2]]), n - 1, 0 if n == 6 else c); r(np.array([m[0], t[1], m[1]]), n - 1, 1 if n == 6 else c); r(np.array([m[2], m[1], t[2]]), n - 1, 3 if n == 6 else c)
    r(V_, 6, 0)


@d("curva-de-koch")
def _():
    cam(1.06); z = np.array([np.exp(1j * (pi / 2 - tau * k / 3)) for k in range(4)]) * .98
    for _ in range(5): a, b = z[:-1], z[1:]; d_ = (b - a) / 3; z = np.append(np.stack([a, a + d_, a + d_ + d_ * np.exp(1j * pi / 3), a + 2 * d_], 1).ravel(), z[-1])
    poly(np.c_[z.real, z.imag], 3, .35, 3, 2)


@d("conjunto-de-cantor")
def _():
    cam(1.02); S_ = [(-1.4, 2.8)]
    for k in range(7): y = .78 - .255 * k; [rect(a, y - .17, a + l, y, CG[k % 5], .95, 0) for a, l in S_]; S_ = [q for a, l in S_ for q in ((a, l / 3), (a + 2 * l / 3, l / 3))]


@d("dimension-de-hausdorff")
def _():
    cam(1.02)
    z = np.array([-1.45 - .55j, 1.45 - .55j])
    for _ in range(5): a, b = z[:-1], z[1:]; d_ = (b - a) / 3; z = np.append(np.stack([a, a + d_, a + d_ + d_ * np.exp(1j * pi / 3), a + 2 * d_], 1).ravel(), z[-1])
    from scipy.interpolate import interp1d; t = lin(0, 1, 28); q = z[(t * (len(z) - 1)).astype(int)]; [circ(a.real, a.imag, .115, CG[k % 5], .3, 2.5) for k, a in enumerate(q)]; ln(z.real, z.imag, 2, 3)


# ---------------------------------------------------------------- dinámica: caos y mapas

def lorenz(T_=45, n=14000, y0=(1, 1, 1.05)):
    return sol(lambda t, v: (10 * (v[1] - v[0]), v[0] * (28 - v[2]) - v[1], v[0] * v[1] - 8 / 3 * v[2]), y0, lin(0, T_, n))


@d("atractor-de-lorenz")
def _():
    cam(1); x, y, z = lorenz(); X, Y = (x * .85 + y * .2) / 17, (z - 25) / 24; degr(X, Y, (3, 5, 1, 0), 1.5, 240, .9)


@d("caos")
def _():
    V(0, 24, -23, 23, (2, 5), None); t = lin(0, 24, 3000); [ln(t, lorenz(24, 3000, (1 + e, 1, 20))[0], c, 3.6) for e, c in ((0, 0), (2e-5, 3))]


@d("efecto-mariposa")
def _():
    cam(1.0); t = lin(0, 24 * pi, 16000); r = exp(sin(t)) - 2 * cos(4 * t) + np.sin((2 * t - pi) / 24) ** 5; x, y = r * cos(t + 0) , r * sin(t); x, y = sin(t) * (exp(cos(t)) - 2 * cos(4 * t) - sin(t / 12) ** 5), cos(t) * (exp(cos(t)) - 2 * cos(4 * t) - sin(t / 12) ** 5); degr(x * .4, (y - .45) * .29, (3, 5, 1, 0, 1, 5, 3), 1.5, 300, .9)


@d("conjetura-de-collatz")
def _():
    cam(1.0); P = {}; r = []
    for n in range(2, 1500):
        s = [n]
        while s[-1] != 1: s.append(s[-1] // 2 if s[-1] % 2 == 0 else 3 * s[-1] + 1)
        s = s[::-1]; z = [0j]; a = .35
        for u in s[1:]: a += -.145 if u % 2 == 0 else .25; z.append(z[-1] + np.exp(1j * a) / log(u + 2) ** .25)
        r.append(np.array(z))
    A = np.concatenate(r); c = complex((A.real.max() + A.real.min()) / 2, (A.imag.max() + A.imag.min()) / 2); k = min(2.95 / np.ptp(A.real), 1.85 / np.ptp(A.imag)); from matplotlib.collections import LineCollection
    L.ax.add_collection(LineCollection([np.c_[(z - c).real * k, (z - c).imag * k] for z in r], colors=[rampa(np.array([i / len(r)]), (3, 4, 0, 1, 5))[0] for i in range(len(r))], linewidths=1.6, alpha=.5, zorder=3))


def logis(r0, r1, w=1120, h=700, x0=0, x1=1, it=900, cs=(3, 4, 0, 1)):
    r = lin(r0, r1, w); x = np.full(w, .5); H = np.zeros((h, w)); i = np.arange(w)
    for _ in range(700): x = r * x * (1 - x)
    for _ in range(it): x = r * x * (1 - x); j = ((x - x0) / (x1 - x0) * h).astype(int); m = (j >= 0) & (j < h); H[j[m], i[m]] += 1
    from scipy.ndimage import maximum_filter; H = maximum_filter(H, (3, 2)); H = (H / np.quantile(H, .995, 0).clip(8)) ** .42; C = rampa(np.broadcast_to(lin(0, 1, w), (h, w)), cs); win(0, 1, 0, 1); img(np.dstack([C, np.clip(H, 0, 1)])[::-1], (0, 1, .02, .98), z=3)


@d("aplicacion-logistica")
def _(): logis(2.75, 4)


@d("constante-de-feigenbaum")
def _():
    logis(2.9, 3.6, x0=.28, x1=.95); B = [(q - 2.9) / .7 for q in (3, 3.449, 3.544, 3.5644)]; [seg((b, .0), (b, 1), c=2, w=2, s="--", a=.8) for b in B[:3]]; [arr((a + .004, .1), (b - .004, .1), c, 4, hs=14) for a, b, c in ((B[0], B[1], 0), (B[1], B[2], 1))]; tx((B[0] + B[1]) / 2, .17, "$\\delta$", 34, 0); tx(B[1] + .065, .17, "$1$", 28, 1)


@d("periodo-tres-implica-caos")
def _(): logis(3.81, 3.87, x0=.1, x1=1.0)


@d("teorema-de-sharkovski")
def _():
    cam(1.02); R = (("3", "5", "7", "9", "…"), ("6", "10", "14", "18", "…"), ("12", "20", "28", "36", "…"), ("…", "8", "4", "2", "1")); [(dot(-1.1 + .55 * j, .7 - .46 * i, CG[i], 46, e=2) if t != "…" else None, tx(-1.1 + .55 * j, .7 - .46 * i, t, 23 if t != "…" else 32, 7 if t != "…" else 2)) for i, r in enumerate(R) for j, t in enumerate(r)]; [arr((-1.1 + .55 * j + .165, .7 - .46 * i), (-1.1 + .55 * j + .37, .7 - .46 * i), 2, 2.5, hs=12) for i in range(4) for j in range(4)]


@d("punto-fijo")
def _():
    cam(1.02); s = .9; f = lambda x: .62 * cos(1.6 * x + .3) + .05; t = lin(-s, s, 200); rect(-s, -s, s, s, 2, .05, 3); ln(t, t, 2, 4, s="--"); ln(t, f(t), 3, 6.5); from scipy.optimize import brentq; x = brentq(lambda x: f(x) - x, -.9, .9); seg((x, -s), (x, x), (-s, x), c=0, w=2.5, s=":"); dot(x, x, 0, 30, e=2)


@d("orbita")
def _():
    cam(1); n = 13; P = [(-1.35 + .205 * k, .55 * sin(1.15 * k + .4) * (1 - .02 * k)) for k in range(n)]; [arr(*lado(p, q, .07), CG[k % 5], 3.8, cv=-.25, hs=15) for k, (p, q) in enumerate(zip(P, P[1:]))]; [dot(*p, 0 if k == 0 else 2, 20 if k == 0 else 14, e=7) for k, p in enumerate(P)]; tx(P[0][0] - .1, P[0][1] + .22, "$x$", 30, 0); tx(P[1][0] + .1, P[1][1] + .16, "$f(x)$", 24)


@d("atractor")
def _():
    n = 1400000; a, b, c, e = -1.4, 1.6, 1.0, .7; x = np.zeros(2000) + RNG(0).uniform(-1, 1, 2000); y = RNG(1).uniform(-1, 1, 2000); H = np.zeros((704, 1120))
    for k in range(900):
        x, y = sin(a * y) + c * cos(a * x), sin(b * x) + e * cos(b * y)
        if k > 20: h, _, _ = np.histogram2d(y, x, (704, 1120), ((-1.85, 1.85), (-2.05, 2.05))); H += h
    H = np.log1p(H); H /= H.max(); cam(1); img(np.dstack([rampa(H, ("#1a2a6e", 5, 1, 0, 2)), np.clip(H * 2.6, 0, 1)])[::-1], (-1.5, 1.5, -.97, .97), z=3)


@d("gato-de-arnold")
def _():
    n = 240; y, x = np.mgrid[0:n, 0:n] / n * 2 - 1; y = -y; C = np.zeros((n, n, 3)) + rgb(3) * np.array(.8); cab = np.hypot(x, (y + .08) * 1.05) < .62; ore = ((np.abs(x) - .4) * 1.1 + np.abs(y - .55) * .0 < .24) & (np.abs(x) > .12) & (y > .2) & (y < .9 - 1.5 * np.abs(np.abs(x) - .42)) ; G = cab | ore; C[G] = rgb(0); C[(np.abs(np.abs(x) - .42) < .1) & (y > .42) & (y < .72 - 1.5 * np.abs(np.abs(x) - .42))] = rgb(1); C[np.hypot((np.abs(x) - .24), (y - .06) * .8) < .1] = rgb(7); C[np.hypot((np.abs(x) - .22), (y - .09)) < .035] = rgb(2); C[(np.abs(x) < .07 + .6 * (y + .18)) & (y > -.28) & (y < -.16)] = rgb(1); C[G & (np.abs(np.abs(x) - .07) < .07) & (np.abs(np.hypot(np.abs(x) - .07, y + .3) - .07) < .018) & (y < -.3)] = rgb(7)
    for s in (-.02, -.14, -.26): C[(np.abs(y + .2 - (s + .14) * (np.abs(x) - .2) * 1.4 - .0) < .012) & (np.abs(x) > .34) & (np.abs(x) < .88)] = rgb(2)
    i, j = np.mgrid[0:n, 0:n]; A = C[(j + i) % n, (2 * j + i) % n]; B = A[(j + i) % n, (2 * j + i) % n]; cam(1.02)
    for k, (M, X) in enumerate(((C, -1.05), (A, 0), (B, 1.05))): img(M, (X - .46, X + .46, -.46, .46), z=3, smooth=False); rect(X - .46, -.46, X + .46, .46, 2, 0, 3, z=4)
    [arr((X - .2, .68), (X + .2, .68), 2, 5, cv=-.3, hs=24) for X in (-.525, .525)]


@d("herradura-de-smale")
def _():
    cam(1.02); s = .62; rect(-s, -s, s, s, 3, .3, 4); t = lin(0, pi, 80); w = .14; a = .34; P = np.r_[[(-a - w, -.85)], np.c_[(a + w) * cos(t[::-1]), .42 + (a + w) * sin(t[::-1]) * .9], [(a + w, -.85), (a - w, -.85)], np.c_[(a - w) * cos(t), .42 + (a - w) * sin(t) * .9], [(-a + w, -.85)]]; poly(P, 0, .45, 5); [rect(x - w, -s, x + w, s, 1, .65, 0, z=4) for x in (-a, a)]; tx(-1.0, 0, "$S$", 46, 3); tx(1.05, .3, "$f(S)$", 42, 0)


@d("automata-celular")
def _():
    n, m = 64, 102; g = np.zeros((n, m + 2 * n), int); g[0, n + m // 2] = 1
    for k in range(1, n): l, c, r = np.roll(g[k - 1], 1), g[k - 1], np.roll(g[k - 1], -1); g[k] = l ^ (c | r)
    g = g[:, n:n + m]; C = rampa(np.broadcast_to(lin(0, 1, n)[:, None], (n, m)), (0, 1, 5, 3)); cam(1); img(np.where(g[..., None] > 0, C, rgb(7)), (-1.591, 1.591, -1, 1), smooth=False)


@d("juego-de-la-vida")
def _():
    cam(1); F_ = ["........................O...........", "......................O.O...........", "............OO......OO............OO", "...........O...O....OO............OO", "OO........O.....O...OO..............", "OO........O...O.OO....O.O...........", "..........O.....O.......O...........", "...........O...O....................", "............OO......................"]; g = np.zeros((25, 40), int)
    for i, r in enumerate(F_):
        for j, q in enumerate(r): g[i + 2, j + 2] = q == "O"
    from scipy.signal import convolve2d; e = np.zeros_like(g) + 99
    for k in range(75): v = convolve2d(g, np.ones((3, 3)), "same") - g; e = np.where(g, 0, e + 1); g = ((v == 3) | (g & (v == 2))).astype(int)
    s = 1.98 / 25; [seg((-1.59, -.99 + s * k), (1.59, -.99 + s * k), c=6, w=.5, a=.4) for k in range(26)]; [seg((-1.58 + s * k, -1), (-1.58 + s * k, 1), c=6, w=.5, a=.4) for k in range(41)]; [rect(-1.58 + s * j + .005, .99 - s * i - s + .005, -1.58 + s * j + s - .005, .99 - s * i - .005, 0 if g[i, j] else 3, .95 if g[i, j] else .45 * .75 ** e[i, j], 0) for i in range(25) for j in range(40) if g[i, j] or e[i, j] < 8]


# ---------------------------------------------------------------- dinámica: flujos

def traz(f, ps, t=12, c=3, w=2.5, fl=1, a=.95, lim=8):
    """Trayectorias de un campo plano con punta de flecha a media altura."""
    g = lambda s, v: np.clip(f(*v), -60, 60)
    for k, p in enumerate(ps):
        for q in ((0, t),) if t > 0 else ((0, t),):
            e = lambda s, v: abs(v[0]) + abs(v[1]) - lim
            e.terminal = True; y = solve_ivp(g, q, p, max_step=abs(t) / 400, events=e).y; cc = c[k % len(c)] if isinstance(c, (list, tuple)) else c; ln(y[0], y[1], cc, w, a)
            if fl and len(y[0]) > 12: (x0, x1), (y0, y1) = L.ax.get_xlim(), L.ax.get_ylim(); m = (y[0] > x0) & (y[0] < x1) & (y[1] > y0) & (y[1] < y1); L_ = np.cumsum(np.r_[0, np.hypot(*np.diff(y))]) * 1.; i = int(np.searchsorted(L_, L_[m][-1] * .45)) if m.any() else 5; i = min(max(i, 1), len(y[0]) - 2); arr(y[:, i - 1], y[:, i + 1], cc, w, hs=18)


def anillo(r, n, x=0, y=0, ex=1, t=.2): return [(x + ex * r * cos(t + tau * k / n), y + r * sin(t + tau * k / n)) for k in range(n)]


@d("teorema-de-hartman-grobman")
def _():
    cam(1.0); f = lambda x, y: (x + .0 * y, -y + 1.1 * x * x); g = lambda x, y: (x, -y)
    for X, h, c in ((-.82, f, 3), (.82, g, 0)):
        for a, b in [(.04, .72), (-.04, .72), (.16, .72), (-.16, .72), (.04, -.72), (-.04, -.72), (.16, -.72), (-.16, -.72), (.35, .72), (-.35, -.72), (-.35, .72), (.35, -.72)]: y = solve_ivp(lambda s, v: h(*v), (0, 4), (a, b), max_step=.02).y; m = (np.abs(y[0]) < .66) & (np.abs(y[1]) < .76); ln(X + y[0][m], y[1][m], c, 2.5)
        t = lin(-.66, .66, 60); k = .3667 * t * t if h is f else 0 * t; ln(X + t, k, 1, 5); seg((X, -.76), (X, .76), c=4, w=5); dot(X, 0, 2, 17, e=7)
    tx(0, 0, "$\\sim$", 60)


@d("teorema-de-liouville-sobre-el-espacio-de-fases")
def _():
    V(-3.4, 3.4, -2.15, 2.15, 0, None); niveles(lambda q, p: p * p / 2 - cos(q), 10, w=1.4, relleno=.15); a = lin(0, tau, 400)
    for k, c in zip((0, 1.3, 2.6, 4.2), (0, 1, 5, 4)): q, p = -1.35 + .33 * cos(a), .95 + .33 * sin(a); s = 130; h = k / s;
    for k, c in zip((0, 1.2, 2.5, 4.2), (0, 1, 4, 3)):
        q, p = -1.5 + .36 * cos(a), .75 + .36 * sin(a); h = k / 200
        for _ in range(200): p = p - h / 2 * sin(q); q = q + h * p; p = p - h / 2 * sin(q)
        poly(np.c_[q, p], c, .7, 3, 2)


@d("problema-16-de-hilbert")
def _():
    cam(1.0); f = lambda x, y: (y, -x - 2.2 * (8 * x ** 5 * 1.0 - 9.2 * x ** 3 + 1.95 * x) * 1.0); X = 1.35; c = lambda R: 1
    for k, (r, q) in enumerate(((.28, 1), (.54, 3), (.8, 0))): ln(1.45 * r * cos(T) * (1 + .06 * cos(3 * T)), r * sin(T) * (1 + .06 * sin(2 * T)), q, 6.5); [arr((1.45 * r * cos(a) * (1 + .06 * cos(3 * a)), r * sin(a) * (1 + .06 * sin(2 * a))), (1.45 * r * cos(a + .03) * (1 + .06 * cos(3 * a + .09)), r * sin(a + .03) * (1 + .06 * sin(2 * a + .06))), q, 6, hs=24) for a in (.9, .9 + pi)]
    R = lambda s: .0; [ln(1.45 * (g := r0 + (r1 - r0) / (1 + exp(-(s := lin(0, 16, 700)) + 8))) * cos(s * (1) + u), g * sin(s + u), 2, 1.6, .6) for r0, r1, u in ((.52, .3, 0), (.56, .79, 1.5), (.95, .82, 3), (.04, .27, 2))]; dot(0, 0, 2, 13)


@d("teorema-de-poincare-bendixson")
def _():
    cam(1.0); f = lambda x, y: (y * 1.4, -x / 1.4 * 1.0 + 0 * y); s = lin(0, 22, 1500); [ln(1.4 * (g := .62 + (r - .62) * exp(-.22 * s)) * cos(s + u), g * sin(s + u), c, 2.5) for r, u, c in ((.12, 0, 3), (1.05, 1, 4))]; conj(0, 0, 1.45, .93, 2, 0, 2.5); circ(0, 0, .1, 2, .2, 2.5); ln(1.4 * .62 * cos(T), .62 * sin(T), 0, 8); arr((1.4 * .62 * cos(.75), .62 * sin(.75)), (1.4 * .62 * cos(.8), .62 * sin(.8)), 0, 8, hs=32)


@d("teorema-de-recurrencia-de-poincare")
def _():
    cam(1.0); s = .9; r = RNG(3); rect(-1.45, -s, 1.45, s, 3, .1, 3); p = np.array([-.55, .2]); v = np.array([.8, .37]); A = np.array([-.6, .25]); P = [p]
    for k in range(20000):
        p = p + v * .01
        for i, h in enumerate((1.45, s)):
            if abs(p[i]) > h: v[i] *= -1; p[i] = np.clip(p[i], -h, h)
        P.append(p)
        if k > 1800 and np.hypot(*(p - A)) < .12: break
    P = np.array(P); ln(*P.T, 2, 1.6, .75); circ(*A, .24, 0, .45, 4.5, z=5); tx(*(A + (0, .37)), "$A$", 34, 0); dot(*P[0], 1, 15, e=2, z=8); dot(*P[-1], 4, 15, e=2, z=8)


@d("teorema-ergodico-de-birkhoff")
def _():
    V(0, 300, 0, 1, (25, .1), None); x = .2345; X = []
    for k in range(300): x = 3.99 * x * (1 - x); X.append(x)
    X = np.array(X); [dot(k, v, 3, 5, a=.75) for k, v in enumerate(X)]; ln(np.arange(300), np.cumsum(X) / np.arange(1, 301), 0, 6); seg((0, .5), (300, .5), c=1, w=3, s="--")


@d("ergodicidad")
def _():
    X, Y = pix(1); cam(1); s = .88; rect(-1.45, -s, 1.45, s, 2, 0, 3.5); n = 620; x = (np.arange(n) * .7548776662) % 1; y = (np.arange(n) * .5698402910) % 1; C = rampa(lin(0, 1, n), (3, 5, 1, 0)); [dot(-1.45 + 2.9 * a, -s + 2 * s * b, C[k], 7) for k, (a, b) in enumerate(zip(x, y))]


@d("teorema-kam")
def _():
    n = 700; cam(1); r = RNG(2); K = .97; Q = []; q = r.uniform(0, tau, 420); p = r.uniform(0, tau, 420); C = rampa((p / tau), (3, 4, 0, 1, 5, 3)); H = []
    for _ in range(1300): p = (p + K * sin(q)) % tau; q = (q + p) % tau; H.append((q, p))
    H = np.array(H); X = (H[:, 0] / tau - .5) * 3.18; Y = (H[:, 1] / tau - .5) * 2; [L.ax.plot(X[:, k], Y[:, k], ",", color=C[k], zorder=3, ms=1) for k in range(420)]


@d("seccion-de-poincare")
def _():
    ver(-60, 24, .74); t = lin(0, 13 * tau / 1.0, 2400); R = lambda u: 1.15 + (.5 * exp(-.028 * u) + .08) * cos(.382 * u); x, y, z = R(t) * cos(t), R(t) * sin(t), (.5 * exp(-.028 * t) + .08) * sin(.382 * t); cara([(.35, 0, -.75), (2.0, 0, -.75), (2.0, 0, .75), (.35, 0, .75)], 3, .4, 2, .015); tubo(x, y, z, .016, 0); [esf(.055, 1, (R(u), 0, (.5 * exp(-.028 * u) + .08) * sin(.382 * u))) for u in tau * np.arange(13)]


@d("diagrama-de-fases")
def _():
    cam(1.0); X, Y = pix(1.0); campo(lambda x, y: 1.8 * y, lambda x, y: 1.6 * x - 2.2 * x ** 3 * 1.0 - .35 * y, 3, 1.5, 2); [dot(x, 0, c, 22, e=2) for x, c in ((-.853, 0), (0, 1), (.853, 0))]


@d("punto-de-equilibrio")
def _():
    cam(1); t = lin(-1.6, 1.6, 400); f = lambda x: .55 * cos(2.6 * x + pi) * exp(-.02 * x * x) - .15 - .12 * x; f = lambda x: -.5 * cos(2.5 * (x + .65)) - .2; ln(t, f(t), 3, 7); L.ax.fill_between(t, f(t), -1.2, color=col(3), alpha=.2, lw=0); x1, x2 = -.65, -.65 + pi / 2.5; circ(x1, f(x1) + .15, .13, 4, 1, 3, e=2); circ(x2, f(x2) + .15, .13, 1, 1, 3, e=2); [arr((x2 + s * .2, f(x2) + .12), (x2 + s * .46, f(x2) - .06), 1, 4, hs=18) for s in (1, -1)]; [arr((x1 + s * .55, f(x1) + .52), (x1 + s * .28, f(x1) + .25), 4, 4, hs=18) for s in (1, -1)]


@d("estabilidad-de-liapunov")
def _():
    cam(1.0); circ(0, 0, .88, 3, .15, 5); circ(0, 0, .42, 0, .25, 5); s = lin(0, 30, 2500); g = lambda s: .3 + .42 * np.sin(.23 * s) ** 2 * exp(-.02 * s); ln(g(s) * cos(s + .6), g(s) * sin(s + .6) * .95, 2, 2.2); dot(.3 * cos(.6), .3 * sin(.6) * .95, 1, 17, e=2); dot(0, 0, 2, 13); tx(1.15, .55, "$\\varepsilon$", 42, 3); tx(-.62, -.28, "$\\delta$", 36, 0)


@d("funcion-de-liapunov")
def _():
    ver(-50, 34, .76, 0, -.42); h = lambda x, y: .62 * (x * x + y * y); sur(lambda r, t: (r * cos(t), r * sin(t), .62 * r * r), (0, 1.35), (0, tau), porz((3, 4, 0, 1), 0, 1.13), malla=(9, 24), cm=2); s = lin(0, 15, 700); r = 1.28 * exp(-.14 * s); tubo(r * cos(s + 3.6), r * sin(s + 3.6), .62 * r * r + .04, .03, 2); esf(.09, 1, (r[0] * cos(3.6), r[0] * sin(3.6), .62 * r[0] ** 2 + .06))


@d("nodo-foco-y-silla")
def _():
    cam(1.02)
    for X, M, c, P in ((-1.05, ((-1, 0), (0, -2)), 3, anillo(.46, 12)), (0, ((-.35, -2), (2, -.35)), 0, anillo(.46, 4)), (1.05, ((1, 0), (0, -1)), 1, [(a, s * .46) for s in (1, -1) for a in (-.2, -.1, -.03, .03, .1, .2)])):
        rect(X - .48, -.48, X + .48, .48, c, .1, 2.5); M = np.array(M)
        for p in P: y = solve_ivp(lambda s, v: M @ v, (0, 9), p, max_step=.02).y; m = np.cumprod((np.abs(y[0]) < .47) & (np.abs(y[1]) < .47)).astype(bool); ln(X + y[0][m], y[1][m], c, 2.8)
        dot(X, 0, 2, 13, e=7)
    [tx(x, -.72, t, 26, c) for x, t, c in ((-1.05, "nodo", 3), (0, "foco", 0), (1.05, "silla", 1))]


@d("ciclo-limite")
def _():
    cam(1.0); s = lin(0, 20, 1500); [ln(1.15 * (g := .7 + (r - .7) * exp(-.28 * s)) * cos(s + u), g * sin(s + u), 3 if r < .7 else 4, 2.3, .9) for r, u in ((.05, 0), (.05, pi), (1.4, 1), (1.4, 1 + pi))]; ln(1.15 * .7 * cos(T), .7 * sin(T), 0, 9); [arr((1.15 * .7 * cos(a), .7 * sin(a)), (1.15 * .7 * cos(a + .05), .7 * sin(a + .05)), 0, 8, hs=32) for a in (.7, .7 + pi)]; dot(0, 0, 1, 16, e=2)


@d("bifurcacion")
def _():
    V(-1.2, 3, -2, 2, (.4, .4), None); seg((-1.2, 0), (3, 0), c=2, w=2.5); F(np.sqrt, 0, 3, 0, 7); F(lambda x: -np.sqrt(x), 0, 3, 1, 6, s="--"); [arr((x, y), (x, z), 3, 3, hs=15) for x, y, z in ((.8, 1.8, 1.05), (.8, -.6, .6), (.8, -1.15, -1.85), (2, 1.95, 1.6), (2, -1.15, 1.15), (2, -1.6, -1.97), (-.6, 1.6, .7), (-.6, -.4, -1.4))]; dot(0, 0, 2, 22, e=7)


@d("bifurcacion-de-hopf")
def _():
    ver(-68, 20, .62, -.05, 0); t = lin(0, tau, 200); sur(lambda m, a: (m * 2.2 - .6, np.sqrt(m) * .95 * cos(a), np.sqrt(m) * .95 * sin(a)), (0, 1.25), (0, tau), 0, malla=(8, 20), cm=2, a=.5); s3seg((-2.2, 0, 0), (-.6, 0, 0), .04, 4); s3arr((-.6, 0, 0), (2.5, 0, 0), 1, .03); [tubo(m * 2.2 - .6 + 0 * t, sqrt(m) * .95 * cos(t), sqrt(m) * .95 * sin(t), .025, 2) for m in (.3, .75, 1.22)]; s = lin(0, 18, 500); tubo(-1.7 + 0 * s, .7 * exp(-.14 * s) * cos(s), .7 * exp(-.14 * s) * sin(s), .015, 3)


@d("exponente-de-liapunov")
def _():
    cam(1.0); t = lin(-1.4, 1.3, 300); u = (t + 1.4) / 2.7; f = -.45 + .5 * u + .1 * sin(6 * u); d_ = .03 * exp(3.4 * u); ln(t, f, 3, 6); ln(t, f + d_, 0, 6); L.ax.fill_between(t, f, f + d_, color=col(1), alpha=.3, lw=0); [seg((t[i], f[i]), (t[i], f[i] + d_[i]), c=1, w=3.5) for i in (0, 90, 170, 235, 299)]; tx(1.45, .5, "$\\delta$", 36, 1); tx(-1.42, -.2, "$\\delta_0$", 28, 1)


@d("oscilador-de-van-der-pol")
def _():
    V(-3.4, 3.4, -4.4, 4.4, (.5, .5), None); f = lambda t, v: (v[1], 1.5 * (1 - v[0] ** 2) * v[1] - v[0]); t = lin(0, 25, 3000); [ln(*sol(f, p, t), c, 2.4) for p, c in (((.05, 0), 3), ((3.2, 4), 4), ((-3.2, -4), 4), ((-3.2, 3.5), 5))]; y = sol(f, (2, 0), lin(0, 30, 6000)); ln(*y[:, 3500:], 0, 8)


@d("ecuaciones-de-lotka-volterra")
def _():
    t = lin(0, 22, 1500); y = sol(lambda t, v: (1.1 * v[0] - .4 * v[0] * v[1], .1 * v[0] * v[1] - .4 * v[1]), (9, 4), t); V(0, 22, -.5, 13.5, (2, 1), None); [area(lambda q, k=k: np.interp(q, t, y[k]), 0, 22, c, .22) for k, c in ((0, 4), (1, 1))]; ln(t, y[0], 4, 6); ln(t, y[1], 1, 6)


@d("modelo-sir")
def _():
    t = lin(0, 60, 800); y = sol(lambda t, v: (-.45 * v[0] * v[1], .45 * v[0] * v[1] - .14 * v[1], .14 * v[1]), (.99, .01, 0), t); V(0, 60, -.03, 1.08, (5, .1), None); area(lambda q: np.interp(q, t, y[1]), 0, 60, 1, .35); [ln(t, y[k], c, 6) for k, c in ((0, 3), (2, 4), (1, 1))]; [tx(x, v, s, 36, c) for x, v, s, c in ((4, .86, "$S$", 3), (17.5, .13, "$I$", 2), (54, .78, "$R$", 4))]


@d("sistema-hamiltoniano")
def _():
    V(-4.6, 4.6, -2.9, 2.9, 0, None); niveles(lambda q, p: p * p / 2 - cos(q), w=2.4, relleno=.3, lv=[-1.01, -.8, -.45, 0, .5, 1, 1.6, 2.4, 3.4, 4.6]); impl(lambda q, p: p * p / 2 - cos(q) - 1, 2, 5); [dot(x, 0, c, 19, e=2) for x, c in ((0, 4), (pi, 1), (-pi, 1))]


@d("pendulo-simple")
def _():
    cam(1.02, 0, -.0); o = np.array([0, .8]); l = 1.45; rect(-.5, .8, .5, .9, 6, .9, 0); a = lin(-.78, .78, 80); ln(o[0] + l * sin(a), o[1] - l * cos(a), 2, 3, .7, "--")
    for q, al in ((-.78, .25), (-.5, .35), (-.2, .45), (.15, .6)): p = o + l * np.array([sin(q), -cos(q)]); seg(o, p, c=2, w=2, a=al); circ(*p, .13, 0, al * .6, 0)
    p = o + l * np.array([sin(.55), -cos(.55)]); seg(o, p, c=2, w=5); circ(*p, .17, 0, 1, 4, e=2, z=6); seg(o, o - (0, 1.2), c=3, w=2.5, s=":"); arc(*o, .55, -pi / 2, -pi / 2 + .55, 1, 5); tx(.2, .1, "$\\theta$", 34, 1); dot(*o, 2, 14, e=7)


@d("pendulo-doble")
def _():
    def f(t, v): a, w, b, u = v; d_ = a - b; q = 3 - cos(2 * d_); return w, (-3 * 9.8 * sin(a) - 9.8 * sin(a - 2 * b) - 2 * sin(d_) * (u * u + w * w * cos(d_))) / q, u, (2 * sin(d_) * (2 * w * w + 2 * 9.8 * cos(a) + u * u * cos(d_))) / q
    cam(1.02, 0, .0); t = lin(0, 11, 5000); y = sol(f, (2.3, 0, 2.6, 0), t); l = .47; x1, y1 = l * sin(y[0]), .05 - l * cos(y[0]); x2, y2 = x1 + l * sin(y[2]), y1 - l * cos(y[2]); degr(x2, y2, ("#24307a", 5, 1, 0), 2, 240, .95); seg((0, .05), (x1[-1], y1[-1]), (x2[-1], y2[-1]), c=2, w=6); dot(0, .05, 2, 15, e=7); dot(x1[-1], y1[-1], 3, 26, e=2); dot(x2[-1], y2[-1], 0, 30, e=2)


@d("oscilador-armonico")
def _():
    cam(1.0); rect(-1.55, -.5, -1.42, .5, 6, .9, 0); n = 13; x = np.r_[-1.42, -1.32, np.interp(np.arange(n), (0, n - 1), (-1.28, -.42)), -.36, -.28]; y = np.r_[0, 0, [(.14 if k % 2 else -.14) for k in range(n)], 0, 0]; ln(x, y, 2, 4.5); rect(-.28, -.2, .12, .2, 0, .95, 4, e=2, z=5); seg((-1.55, -.21), (.35, -.21), c=6, w=2.5); t = lin(.3, 1.55, 200); ln(t, .5 * cos((t - .3) * 10), 3, 6); seg((.3, 0), (1.55, 0), c=2, w=2); arr((-.08, .42), (.22, .42), 1, 5, hs=20); arr((-.08, .42), (-.38, .42), 1, 5, hs=20)


@d("curva-logistica")
def _():
    V(-6, 6, -.06, 1.18, (1, .1), None); seg((-6, 0), (6, 0), c=2, w=2.5); seg((-6, 1), (6, 1), c=1, w=4, s="--"); f = lambda x: 1 / (1 + exp(-x)); area(f, -6, 6, 0, .25); [F(lambda x, a=a: 1 / (1 + exp(-(x - a))), c=3, w=1.8, al=.6) for a in (-4, -2, 2, 4)]; F(f, w=7); dot(0, .5, 2, 20, e=7); tx(-5.2, 1.08, "$K$", 32, 1)
