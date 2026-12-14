"""Análisis (segunda parte): series, funciones especiales, varias variables y ecuaciones."""
from escenas import *
from scipy import special as sp

T = lin(0, tau, 300)
bump = lambda x: np.where(abs(x) < 1, exp(1 - 1 / np.maximum(1 - x * x, 1e-9)), 0)


# Variantes de cartas parecidas, para que no repitan dibujo.
@d("teorema-de-aproximacion-de-weierstrass")
def _():
    from math import comb
    V(0, 1, -.1, 1.2, (.1, .2)); f = lambda x: .5 + .45 * sin(7 * x) * exp(-x); B = lambda n: (lambda x: sum(comb(n, k) * x ** k * (1 - x) ** (n - k) * f(k / n) for k in range(n + 1)))
    [F(B(n), c=c, w=3) for n, c in ((4, 5), (10, 3), (30, 1))]; F(f, w=5.5)


@d("singularidad-esencial")
def _():
    dom(lambda z: sin(1 / z), .5); dot(0, 0, 2, 7)


@d("principio-del-argumento")
def _():
    win(-2, 2, -1.256, 1.256); ln(-1.05 + .75 * cos(T), .75 * sin(T), 3, 5); arr((-1.0, .75), (-1.1, .75), 3, 5, hs=20); [dot(x, y, 0, 13) for x, y in ((-1.3, .2), (-.85, -.3))]; dot(-.75, .25, 1, 13)
    z = exp(1j * T); w = (z - .3) ** 2 * (1 + .25 * z); w = z ** 2 * (.45 + .3 * cos(T)); ln(1.05 + w.real, w.imag, 1, 4.5); dot(1.05, 0, 2, 12); arr((-.15, .6), (.35, .6), 2, 4, cv=-.3); tx(.1, .92, "$f$", 28)


@d("desigualdad-de-bessel")
def _():
    win(0, 10, -.2, 1.45); grid((1, .2)); s = 0
    for k in range(9): h = .52 * .58 ** k; rect(k + .55, s, k + 1.35, s + h, (3, 4, 5, 1)[k % 4], .85, 0); s += h; seg((k + .55, s), (k + 2.35, s), c=2, w=1.5, a=.6)
    ln([0, 10], [1.3, 1.3], 0, 4, s="--"); tx(1.2, 1.13, "$\\|x\\|^2$", 24, 0)


@d("proyeccion-ortogonal")
def _():
    cam(1.1); grid(.5); ejes(); u = np.array([cos(.45), sin(.45)]); seg(-u * 3, u * 3, c=3, w=5)
    for p in ((-.75, .75), (.1, .9), (.7, -.65), (-.5, -.95), (1.2, -.15)): p = np.array(p); q = u * (u @ p); seg(p, q, c=2, w=2.5, s=":"); dot(*p, 0, 13); dot(*q, 1, 11)


@d("teorema-de-convolucion")
def _():
    win(0, 3, -.7, 1.3); f = lambda a, b: (lambda x: exp(-x * x * a) * (1 + .5 * cos(b * x)) / 1.5)
    for k, (g, c) in enumerate(((f(6, 14), 3), (f(14, 0), 1), (f(4, 5), 0))): x = lin(-.42, .42, 300); ln(x + .5 + k, g(x * 1.3), c, 4.5); L.ax.fill_between(x + .5 + k, 0, g(x * 1.3), color=PAL[c], alpha=.4)
    tx(1, .45, "$\\ast$", 38); tx(2, .45, "$=$", 34); tx(.5, -.35, "$\\hat f$", 26, 3); tx(1.5, -.35, "$\\hat g$", 26, 1); tx(2.5, -.35, "$\\hat f\\cdot\\hat g$", 26, 0)


@d("continuacion-analitica")
def _():
    ver(-62, 30, .6); z = lambda x, y: np.clip(np.abs(sp.gamma(x + 1j * y)), 0, 2.6) * .5 - .5; h = lambda U, V, x, y, q: rueda(np.angle(sp.gamma(x + 1j * y)) % tau, .6, .7)
    sur(lambda u, v: (u * .42, v * .75, z(u, v)), (-3.4, 3.2), (-1.5, 1.5), h, 1300, 800, malla=(26, 10))


@d("teorema-de-picard-lindelof")
def _():
    V(-2, 2, -1.5, 1.5); f = [lambda x: 0 * x + .6, lambda x: .6 + .6 * x - .3 * x * x, lambda x: .6 * exp(x * .8) - .35 * x * x]; [F(g, c=c, w=3) for g, c in zip(f, (5, 3, 4))]; F(lambda x: .6 * exp(.9 * x) - .4 * x * x, w=5.5); rect(-1, -.5, 1, 1.35, 2, .07, 2.5); dot(0, .6, 1, 15)


@d("teorema-de-weierstrass")
def _():
    ver(40, 30, .7); f = lambda x, y: .42 * sin(2.2 * x + .4) * cos(1.8 * y) + .1 * x; graf(f, 1.2); X, Y = np.meshgrid(lin(-1.2, 1.2, 300), lin(-1.2, 1.2, 300)); Z = f(X, Y)
    for k, c in ((Z.argmax(), 1), (Z.argmin(), 0)): esf(.1, c, (X.flat[k], Y.flat[k], Z.flat[k] + .05))


@d("principio-de-identidad")
def _():
    V(-3.2, 3.2, -1.6, 1.6); F(lambda x: sin(2 * x) * exp(-.1 * x * x), w=8, c=3); F(lambda x: sin(2 * x) * exp(-.1 * x * x), w=3); [dot(1.6 * .72 ** k, float(sin(3.2 * .72 ** k) * exp(-.1 * (1.6 * .72 ** k) ** 2)), 1, 12 - .5 * k) for k in range(14)]; tx(-2, 1.1, "$f\\equiv g$", 28)


# ------------------------------------------------ continuidad, sucesiones y series

@d("continuidad")
def _():
    V(-2, 2, -1.5, 1.5); f = lambda x: .8 * sin(1.6 * x) + .25 * x; F(f, w=6); [(arr((.5 + s * .9, f(.5 + s * .9) + .35), (.5 + s * .18, f(.5 + s * .18) + .28), 3, 3.5)) for s in (1, -1)]; dot(.5, f(.5), 1, 16)


@d("continuidad-uniforme")
def _():
    V(-3, 3, -1.5, 1.5); f = lambda x: 1.0 * sin(1.2 * x)
    for a in (-2.2, -.9, .4, 1.9): rect(a - .25, f(a) - .32, a + .25, f(a) + .32, 3, .35, 2.5)
    F(f)


@d("sucesion-de-cauchy")
def _():
    V(0, 24, -1.5, 1.5, (2, .5)); n = np.arange(1, 24); y = .3 + 1.3 * (-.82) ** n; [rect(a, .3 - 1.3 * .82 ** a, 24, .3 + 1.3 * .82 ** a, 3, .16, 1.5) for a in (3, 7, 12)]; [dot(a, b, 0, 11) for a, b in zip(n, y)]


@d("sucesion")
def _():
    V(0, 12.5, -.2, 2.4, (1, .5)); n = np.arange(1, 13); ln([0, 13], [1, 1], 1, 3, s="--"); [(seg((k, 0), (k, 1 + 1 / k * 1.1), c=3, w=3, a=.7), dot(k, 1 + 1.1 / k, 0, 13)) for k in n]


@d("teorema-de-la-convergencia-monotona-de-sucesiones")
def _():
    V(0, 12.5, -.2, 1.7, (1, .25)); ln([0, 13], [1.4, 1.4], 1, 4, s="--"); f = lambda k: 1.4 - 1.25 * .72 ** k; [dot(k, f(k), 0, 13) for k in range(1, 13)]; [arr((k + .15, f(k) + .02), (k + .85, f(k + 1) - .02), 3, 2, hs=9) for k in range(1, 5)]; tx(11.5, 1.53, "$\\sup$", 20, 1)


@d("limite-superior-e-inferior")
def _():
    V(0, 40, -1.7, 1.7, (5, .4)); n = np.arange(1, 40); y = (1 + 1.6 / n) * sin(1.3 * n) * .9; ln(n, 1 * .9 + 1.6 / n, 1, 4); ln(n, -.9 - 1.6 / n, 3, 4); [dot(a, b, 0, 8) for a, b in zip(n, y)]; tx(35, 1.28, "$\\limsup$", 20, 1); tx(35, -1.3, "$\\liminf$", 20, 3)


@d("supremo", "infimo")
def _(): pass


def _ext(s, c, t):
    cam(1); X = recta(0, 10, None, range(11), -.05); r = np.random.default_rng(5)
    xs = [7.6 - 5.2 * .72 ** k if s > 0 else 2.4 + 5.2 * .72 ** k for k in range(14)]; [dot(X(x), -.05, 0, 12) for x in xs]
    e = 7.6 if s > 0 else 2.4; seg((X(e), -.55), (X(e), .6), c=c, w=5); rect(X(e), -.3, 1.45 * s + (0 if s > 0 else 0), .2, c, .25, 0) if s > 0 else rect(-1.45, -.3, X(e), .2, c, .25, 0); tx(X(e), .78, t, 26, c)


D["supremo"] = lambda: _ext(1, 1, "$\\sup A$")
D["infimo"] = lambda: _ext(-1, 3, "$\\inf A$")


@d("suma-de-una-serie-geometrica")
def _():
    cam(1.0); x, y, w, h = -1.3, -.8, 2.6, 1.6
    for k in range(9):
        c = (0, 1, 3, 4, 5)[k % 5]
        if k % 2 == 0: rect(x, y, x + w / 2, y + h, c, .75, 1.5, e=2); k < 5 and tx(x + w / 4, y + h / 2, f"$\\frac{{1}}{{{2 ** (k + 1)}}}$", 34 - 6 * k, 7); x += w / 2; w /= 2
        else: rect(x, y, x + w, y + h / 2, c, .75, 1.5, e=2); k < 5 and tx(x + w / 2, y + h / 4, f"$\\frac{{1}}{{{2 ** (k + 1)}}}$", 32 - 5 * k, 7); y += h / 2; h /= 2


@d("divergencia-de-la-serie-armonica")
def _():
    V(0, 26, -.2, 4.3, (2, .5)); s = 0
    for n in range(1, 26): rect(n - .5, s, n + .5, s + 1 / n, (0, 1, 3, 4, 5)[n % 5], .9, 0); rect(n - .5, 0, n + .5, s, 3, .15, 0); s += 1 / n
    F(lambda x: log(np.maximum(x, .3)) + .577, .6, 26, c=2, w=3.5, s="--")


@d("constante-de-euler-mascheroni")
def _():
    V(.6, 7, -.1, 1.15, (.5, .25)); f = lambda x: 1 / x; X = lin(1, 7, 900)
    for n in range(1, 7): rect(n, 0, n + 1, 1 / n, 3, .25, 1.8); x = lin(n, n + 1, 60); L.ax.fill_between(x, f(x), 1 / n, color=PAL[0], alpha=.85, lw=0)
    F(f, c=1); tx(4.6, .8, "$\\gamma$", 54, 0)


@d("criterio-integral")
def _():
    V(.5, 9, -.1, 1.15, (.5, .25)); f = lambda x: x ** -1.2; [rect(n, 0, n + 1, f(n + 1), 3, .5, 2) for n in range(1, 9)]; area(f, 1, 9, 0, .25); F(f, .9, 9)


@d("serie-de-potencias")
def _():
    V(-1.6, 1.6, -1, 4.5); rect(-1, -1, 1, 4.5, 3, .18, 0); [seg((s, -1), (s, 4.5), c=3, w=2.5, s="--") for s in (-1, 1)]; [F(lambda x: sum(x ** k for k in range(n)), c=c, w=2.6) for n, c in ((2, 5), (4, 4), (8, 1))]; F(lambda x: 1 / (1 - x), -1.6, .99, w=5.5)


@d("radio-de-convergencia")
def _():
    cam(1.15); grid(.5); ejes(); circ(0, 0, .85, 4, .25, 4.5); r = np.random.default_rng(1); arr((0, 0), (.85 * cos(.7), .85 * sin(.7)), 0, 5); tx(.22, .42, "$R$", 30, 0); dot(0, 0, 2, 12); [dot(*p, 1, 12) for p in ((0, .85), (0, -.85))]


@d("serie-de-laurent")
def _():
    X, Y = pix(1.2); R = np.hypot(X, Y); z = X + 1j * Y; w = z ** 2 + .4 / z; C = rueda(np.angle(w) % tau, .52, .65); m = (R > .38) & (R < .98); img(np.dstack([C, np.where(m, .95, 0)]), z=1); circ(0, 0, .38, 2, 0, 4.5); circ(0, 0, .98, 2, 0, 4.5); dot(0, 0, 1, 13); arr((0, 0), (-.27, -.27), 2, 2.5); arr((0, 0), (.69, .69), 2, 2.5); tx(.95, .9, "$R$", 24)


@d("serie-numerica")
def _():
    V(0, 10.5, -.2, 2.3, (1, .25)); s = 0
    for k in range(10): h = .6 ** k * .8; rect(k + .2, s, k + 1, s + h, 0, .9, 0); rect(k + .2, 0, k + 1, s, 3, .45, 0); s += h
    ln([0, 11], [2, 2], 1, 3.5, s="--"); tx(1.8, 1.65, "$\\sum a_n$", 32)


@d("convergencia-absoluta")
def _():
    V(0, 14, -1.0, 1.5, (1, .25)); n = np.arange(1, 14); a = (-1.0) ** (n + 1) * .95 / n ** .9
    for k, v in zip(n, a): rect(k - .35, 0, k + .35, abs(v), 3, .35, 1.8); rect(k - .35, 0, k + .35, v, 0 if v > 0 else 1, .85, 0)
    tx(9, .95, "$\\sum|a_n|<\\infty$", 26)


@d("criterio-del-cociente")
def _():
    V(0, 10, -.1, 1.45, (1, .25)); [rect(k + .15, 0, k + .85, 1.2 * .66 ** k, 0, .85, 0) for k in range(10)]; [arr((k + .6, 1.2 * .66 ** k + .04), (k + 1.45, 1.2 * .66 ** (k + 1) + .04), 1, 2.6, cv=-.45, hs=11) for k in range(4)]; tx(6, .95, "$\\left|\\frac{a_{n+1}}{a_n}\\right|<1$", 28)


@d("criterio-de-la-raiz")
def _():
    V(0, 10, -.1, 1.45, (1, .25)); f = lambda x: 1.25 * .7 ** x; F(f, c=1, w=3.5, s="--"); r = [1, .7, .95, .6, .9, .75, .85, .8, .9, .7]; [rect(k + .15, 0, k + .85, f(k + .5) * r[k], 3, .85, 0) for k in range(10)]; tx(6, .98, "$\\sqrt[n]{|a_n|}$", 32)


@d("criterio-de-leibniz")
def _():
    V(0, 16, -.1, 1.35, (2, .25)); n = np.arange(1, 17); S = np.cumsum((-1.0) ** (n + 1) / n); ln([0, 17], [log(2)] * 2, 1, 3.5, s="--"); ln(n - .5, S, 3, 2.5); [dot(a - .5, b, 0 if k % 2 == 0 else 4, 12) for k, (a, b) in enumerate(zip(n, S))]


@d("criterio-de-comparacion")
def _():
    V(0, 10, -.1, 1.45, (1, .25)); b = lambda k: 1.3 * .72 ** k; r = [.7, .5, .8, .45, .7, .6, .8, .5, .6, .7]; [(rect(k + .12, 0, k + .88, b(k), 1, .3, 2.5), rect(k + .25, 0, k + .75, b(k) * r[k], 0, .9, 0)) for k in range(10)]; tx(6, .95, "$a_n\\leq b_n$", 30)


@d("serie-de-leibniz-para-pi")
def _():
    V(0, 20, 2.3, 4.2, (2, .25), None); n = np.arange(0, 20); S = 4 * np.cumsum((-1.0) ** n / (2 * n + 1)); ln([0, 20], [pi, pi], 0, 4.5); ln(n + .5, S, 3, 2.5); [dot(a + .5, b, 1, 11) for a, b in zip(n, S)]; tx(18.5, 3.65, "$\\pi$", 50, 0)


@d("producto-de-wallis")
def _():
    cam(1.02); x, y, w, h = 0, 0, .52, .52; R = []
    for k in range(1, 22): pass
    a, b = 0.0, 0.0; rect(0, 0, .3, .3, 0, .8, 1.5, e=2); W, H = .3, .3
    for n in range(1, 11):
        if n % 2: nW = W * (n + 1) / n; rect(W, 0, nW, H, (1, 3, 4, 5)[n % 4], .75, 1.5, e=2); rect(-nW, -H, -W, 0, (1, 3, 4, 5)[n % 4], .0, 0); W = nW
        else: nH = H * (n + 1) / n; rect(0, H, W, nH, (1, 3, 4, 5)[n % 4], .75, 1.5, e=2); H = nH
    cam(H * .62, W * .5, H * .5); tx(-.0, .0, "", 1); arc(0, 0, H * 1.0, 0, pi / 2, 2, 3, s="--")


@d("progresion-aritmetica")
def _():
    cam(1); [rect(-1.35 + i * .34, -.75, -1.35 + i * .34 + .27, -.75 + .18 * (i + 1), 3 if j == i else 3, .0, 0) for i in range(8) for j in [i]]; [circ(-1.22 + i * .35, -.72 + j * .2, .085, 1 if j == i else 3, .95, 0) for i in range(8) for j in range(i + 1)]; tx(-.6, .62, "$+d$", 36, 1)


@d("progresion-geometrica")
def _():
    cam(1); x = -1.4
    for k, n in enumerate((1, 2, 4, 8, 16, 32)):
        m = int(np.ceil(sqrt(n))) if n != 2 else 1; m = {1: 1, 2: 1, 4: 2, 8: 2, 16: 4, 32: 4}[n]; s = .125; [rect(x + (i % m) * s, -.75 + (i // m) * s, x + (i % m) * s + s * .88, -.75 + (i // m) * s + s * .88, (0, 1, 3, 4, 5, 0)[k], .9, 0) for i in range(n)]; x += m * s + .13
    tx(-.7, .55, "$\\times 2$", 38)


@d("propiedad-arquimediana")
def _():
    cam(1); X = recta(0, 10, None, [0], -.3); [arc(X(k * .9 + .45), -.3, X(.45) - X(0), 0, pi, (0, 3)[k % 2], 4) for k in range(10)]; dot(X(8.4), -.3, 1, 16); tx(X(8.4), -.55, "$x$", 28, 1); tx(-.2, .35, "$n\\varepsilon>x$", 36)


@d("teorema-de-los-intervalos-encajados")
def _():
    cam(1); [(seg((.12 - .95 ** 1 * 1.35 * .62 ** k, .8 - .23 * k), (.12 + 1.15 * .62 ** k, .8 - .23 * k), c=(3, 4, 0, 1, 5, 3, 0, 1)[k], w=8), seg((.12 - 1.2825 * .62 ** k, .8 - .23 * k - .07), (.12 - 1.2825 * .62 ** k, .8 - .23 * k + .07), w=3), seg((.12 + 1.15 * .62 ** k, .8 - .23 * k - .07), (.12 + 1.15 * .62 ** k, .8 - .23 * k + .07), w=3)) for k in range(7)]; seg((.12, 1), (.12, -.85), c=2, w=2, s=":"); dot(.12, -.85, 1, 14)


@d("densidad-de-los-racionales")
def _():
    V(0, 1, -.04, .58, 0, (None, 0)); from math import gcd
    for q in range(2, 42):
        for p in range(1, q):
            if gcd(p, q) == 1: seg((p / q, 0), (p / q, 1 / q), c=(0, 1, 3, 4, 5)[q % 5], w=max(.8, 5 - q * .25), a=.9)


@d("funcion-de-thomae")
def _():
    V(0, 1, -.04, .58, (.1, .1), (None, 0)); from math import gcd
    for q in range(2, 60):
        for p in range(1, q):
            if gcd(p, q) == 1: dot(p / q, 1 / q, (0, 1, 3, 4, 5)[q % 5], max(2.2, 13 - 1.1 * q))


@d("funcion-de-dirichlet")
def _():
    V(0, 1, -.3, 1.4, (.1, .2)); r = np.random.default_rng(2); [dot(x, 1, 0, 4) for x in r.random(220)]; [dot(x, 0, 3, 4) for x in r.random(420)]; tx(.5, 1.22, "$\\mathbb{Q}$", 30, 0); tx(.5, .25, "$\\mathbb{R}\\setminus\\mathbb{Q}$", 26, 3)


# ------------------------------------------------ funciones elementales

def _apli(E, n, m, c=0):
    win(-2, 2, -1.256, 1.256); conj(-1.05, 0, .55, 1.0, 3); conj(1.05, 0, .55, 1.0, 1); A = [(-1.05, .75 - 1.5 * i / max(1, n - 1)) for i in range(n)]; B = [(1.05, .75 - 1.5 * i / max(1, m - 1)) for i in range(m)]
    for i, j in E: arr((A[i][0] + .12, A[i][1]), (B[j][0] - .12, B[j][1]), c, 3.5)
    [dot(*p, 3, 14, e=2) for p in A]; [dot(*p, 1 if any(j == k for _, j in E) else 6, 14, e=2) for k, p in enumerate(B)]


D["funcion-inyectiva"] = lambda: _apli([(0, 1), (1, 0), (2, 3)], 3, 5)
D["funcion-sobreyectiva"] = lambda: _apli([(0, 0), (1, 0), (2, 1), (3, 2), (4, 2)], 5, 3)
D["funcion-biyectiva"] = lambda: _apli([(0, 2), (1, 0), (2, 3), (3, 1)], 4, 4)


@d("funcion")
def _():
    cam(1); rect(-.5, -.5, .5, .5, 5, .45, 5, e=0); tx(0, 0, "$f$", 64); arr((-1.35, 0), (-.6, 0), 3, 6, hs=22); arr((.6, 0), (1.35, 0), 1, 6, hs=22); tx(-1.1, .25, "$x$", 34, 3); tx(1.05, .25, "$f(x)$", 30, 1)


@d("composicion-de-funciones")
def _():
    win(-2, 2, -1.256, 1.256); P = (-1.4, 0, 1.4)
    for x, c, t in zip(P, (3, 0, 1), "ABC"): conj(x, -.05, .36, .62, c, t=f"${t}$", ty=-.88)
    arr((-1.02, .1), (-.4, .1), 3, 4.5); arr((.4, .1), (1.02, .1), 0, 4.5); arr((-1.35, .6), (1.35, .6), 4, 4.5, cv=-.32); tx(-.7, .3, "$f$", 26); tx(.7, .3, "$g$", 26); tx(0, 1.13, "$g\\circ f$", 26, 4); [dot(x, .1, c, 13) for x, c in zip(P, (3, 0, 1))]


@d("funcion-exponencial")
def _():
    V(-3, 3, -.5, 5); [F(lambda x: b ** x, c=c, w=3) for b, c in ((1.5, 5), (2, 3), (4, 4), (.5, 1))]; F(exp, w=5.5); dot(0, 1, 2, 13)


@d("logaritmo")
def _():
    V(-.6, 6, -2.5, 2.5, (1, .5)); [F(lambda x: log(x) / log(b), .01, 6, c=c, w=3) for b, c in ((10, 5), (4, 3), (1.6, 1))]; F(log, .01, 6, w=5.5); dot(1, 0, 2, 13)


@d("funciones-hiperbolicas")
def _():
    V(-2.4, 2.4, -2.4, 3); F(np.cosh, w=5); F(np.sinh, c=3, w=5); F(np.tanh, c=1, w=5); tx(-1.75, 2.1, "$\\cosh$", 22, 0); tx(1.0, 2.5, "$\\sinh$", 22, 3); tx(2.0, .62, "$\\tanh$", 20, 1)


@d("asintota")
def _():
    V(-3.2, 3.2, -3, 3); f = lambda x: .5 * x + .5 / x; F(f, .06, 3.2, w=5.5); F(f, -3.2, -.06, w=5.5); F(lambda x: .5 * x, c=1, w=3.5, s="--"); seg((0, -3), (0, 3), c=1, w=3.5, s="--")


@d("punto-de-inflexion")
def _():
    V(-2, 2, -2, 2); f = lambda x: .5 * x ** 3 - x * .4; F(f, -2, 0, c=3, w=6); F(f, 0, 2, c=1, w=6); tg(f, 0, 1.2, 2, 3); dot(0, 0, 0, 18); tx(-1.1, .95, "$f''<0$", 22, 3); tx(1.1, -.95, "$f''>0$", 22, 1)


@d("funcion-escalon-de-heaviside")
def _():
    V(-2, 2, -.5, 1.6); ln([-2, 0], [0, 0], 0, 6.5); ln([0, 2], [1, 1], 0, 6.5); seg((0, 0), (0, 1), c=1, w=3, s=":"); dot(0, 0, 7, 15, e=0); dot(0, 1, 0, 16)


@d("funcion-periodica")
def _():
    f = lambda x: .7 * sin(x) + .35 * sin(2 * x + .6); V(-2, 15, -1.5, 1.9, (1, .5)); [rect(a, -1.5, a + tau, 1.25, c, .2, 2) for a, c in ((0, 3), (tau, 1))]; F(f, w=5); arr((.1, 1.45), (tau - .1, 1.45), 2, 3.5); arr((tau - .1, 1.45), (.1, 1.45), 2, 3.5); tx(pi, 1.7, "$T$", 26)


@d("funcion-par-e-impar")
def _():
    V(-2, 2, -1.8, 1.8); F(lambda x: .6 * x ** 2 - .3, w=5.5); F(lambda x: .55 * x ** 3 - .3 * x, c=3, w=5.5); [dot(s * 1.3, .6 * 1.69 - .3, 0, 13) for s in (1, -1)]; [dot(s * 1.15, s * (.55 * 1.521 - .345), 1, 13) for s in (1, -1)]; seg((-1.3, .714), (1.3, .714), c=0, w=2, s=":"); seg((-1.15, -.49), (1.15, .49), c=1, w=2, s=":")


@d("parte-entera")
def _():
    V(-3, 4, -3.4, 3.8, (1, 1)); [(ln([k, k + 1], [k, k], 0, 6.5), dot(k, k, 0, 13), dot(k + 1, k, 7, 11, e=0)) for k in range(-3, 4)]; F(lambda x: x, c=3, w=2, s=":")


@d("funcion-suave")
def _():
    V(-1.8, 1.8, -1.5, 1.6); f = lambda x: 1.2 * bump(x); e = .01; F(lambda x: (f(x + e) - f(x - e)) / 2 / e * .4, c=3, w=3); F(lambda x: (f(x + e) - 2 * f(x) + f(x - e)) / e / e * .08, c=1, w=2.6); F(f, w=5.5); area(f, -1, 1, 0, .2)


@d("funcion-error")
def _():
    V(-3, 3, -1.4, 1.5); F(lambda x: 1.1 * exp(-x * x), c=3, w=2.5, s="--"); area(lambda x: 1.1 * exp(-x * x), 0, 1, 3, .5); F(sp.erf, w=5.5); dot(1, sp.erf(1), 1, 14); [ln([-3, 3], [s, s], 2, 1.6, .5, "--") for s in (1, -1)]


@d("infinitesimo")
def _():
    V(-.3, 2.6, -.2, 2); f = lambda x: .35 * x ** 2 + .3; F(f); dot(1.3, f(1.3), 1, 11); L.ax.plot([1.3], [f(1.3)], "o", ms=26, mfc="none", mec=PAL[2], mew=2.5); L.ax.plot([.75], [1.42], "o", ms=92, mfc=PAL[7], mec=PAL[2], mew=4, alpha=.95, zorder=5); seg((1.2, f(1.3) + .13), (1.08, 1.15), c=2, w=2.5); seg((.48, 1.2), (1.02, 1.62), c=0, w=5, z=7); seg((.52, 1.23), (.95, 1.23), c=3, w=3.5, z=7); seg((.95, 1.23), (.95, 1.56), c=1, w=3.5, z=7); tx(.76, 1.13, "$dx$", 15, 3, z=9)


@d("funcion-lipschitziana")
def _():
    V(-3, 3, -1.8, 1.8); f = lambda x: .8 * sin(1.1 * x) + .25 * sin(2 * x); a = .6; x = lin(-3, 3, 400); [L.ax.fill_between(x, f(a) + 1.3 * (x - a), f(a) - 1.3 * (x - a), color=PAL[3], alpha=.22, lw=0)]; [F(lambda x: f(a) + s * 1.3 * (x - a), c=3, w=3) for s in (1, -1)]; F(f, w=5.5); dot(a, f(a), 1, 16)


@d("funcion-de-variacion-acotada")
def _():
    V(0, 5, -.2, 2.4); X = [0, .8, 1.7, 2.6, 3.5, 4.3, 5]; f = lambda x: 1.1 + .75 * sin(2.4 * x) * exp(-.12 * x); F(f); e = [(pi / 2 + k * pi) / 2.4 for k in range(4)]; p = [0] + e + [5]; [(seg((b, f(a)), (b, f(b)), c=1 if f(b) < f(a) else 4, w=6), seg((a, f(a)), (b, f(a)), c=2, w=1.6, s=":")) for a, b in zip(p, p[1:])]; [dot(q, f(q), 0, 11) for q in p]


@d("funcion-absolutamente-continua")
def _():
    V(0, 4, -.2, 2.3); f = lambda x: .25 + .35 * x + .3 * sin(2 * x); F(f, w=5.5)
    for a, b in ((.3, .7), (1.2, 1.45), (2, 2.6), (3.1, 3.4)): rect(a, 0, b, f(b), 3, .35, 0); rect(0, f(a), b, f(b), 1, .35, 0)


@d("escalera-del-diablo")
def _():
    V(0, 1, -.06, 1.08, (.1, .2))
    def c(x):
        y, s = np.zeros_like(x), .5; x = x.copy(); fin = np.zeros(x.shape, bool)
        for _ in range(14):
            x = x * 3; q = np.minimum(np.floor(x), 2); m = ~fin; y = np.where(m & (q >= 1), y + s, y); fin |= q == 1; x = x - q; s /= 2
        return y
    area(c, 0, 1, 3, .3); F(c, w=5, n=6000)


# ------------------------------------------------ desigualdades y reglas

@d("teorema-del-emparedado")
def _():
    V(-.9, .9, -.75, .75, (.1, .15)); x = lin(-.9, .9, 8000); ln(x, x * x, 1, 4.5); ln(x, -x * x, 3, 4.5); ln(x, x * x * sin(1 / (x + 1e-9) * 1.5), 0, 3); tx(-.45, .5, "$x^2$", 26, 1); tx(-.45, -.5, "$-x^2$", 26, 3)


@d("desigualdad-aritmetico-geometrica")
def _():
    cam(1, 0, .4); a, b = 1.6, .8; r = (a + b) / 2; x = -r + a; arc(0, -.35, r, 0, pi, 3, 4.5, .18); seg((-r, -.35), (r, -.35), c=2, w=4); h = sqrt(a * b); seg((x, -.35), (x, -.35 + h), c=1, w=6); seg((0, -.35), (0, -.35 + r), c=0, w=6); seg((-r, -.35), (x, -.35 + h), (r, -.35), c=2, w=2, a=.7); tx(-.22, .25, "$\\frac{a+b}{2}$", 24, 0); tx(x + .27, .1, "$\\sqrt{ab}$", 20, 1); tx(-.4, -.5, "$a$", 22); tx(.85, -.5, "$b$", 22)


@d("desigualdad-de-bernoulli")
def _():
    V(-1.2, 2, -1, 5); f = lambda x: (1 + x) ** 3; area(f, -1, 2, 0, .25, lambda x: 1 + 3 * x); F(f, w=5.5); F(lambda x: 1 + 3 * x, c=3, w=4.5); dot(0, 1, 1, 15); tx(.3, 4.1, "$(1+x)^n$", 22, 0); tx(1.4, 3.1, "$1+nx$", 20, 3)


@d("regla-de-la-cadena")
def _():
    cam(1); [(circ(x, y, r, c, .3, 4), [seg((x + r * cos(a), y + r * sin(a)), (x + (r + .09) * cos(a), y + (r + .09) * sin(a)), c=c, w=7) for a in lin(0, tau, n + 1)[:-1] + o], dot(x, y, 2, 12)) for x, y, r, c, n, o in ((-.85, 0, .5, 3, 16, 0), (.0, .12, .27, 0, 9, .2), (.78, 0, .42, 1, 14, .12))]; tx(-.85, -.75, "$x$", 28, 3); tx(0, -.45, "$u$", 28, 0); tx(.78, -.7, "$y$", 28, 1)


@d("regla-del-producto")
def _():
    cam(1, .05, .05); u, v, a, b = 1.5, 1.0, .3, .26; o = (-.95, -.7); rect(o[0], o[1], o[0] + u, o[1] + v, 3, .5, 3); rect(o[0] + u, o[1], o[0] + u + a, o[1] + v, 0, .75, 3); rect(o[0], o[1] + v, o[0] + u, o[1] + v + b, 1, .75, 3); rect(o[0] + u, o[1] + v, o[0] + u + a, o[1] + v + b, 2, .3, 2); tx(-.2, -.2, "$uv$", 38); tx(.7, -.2, "$v\\,du$", 18, 7); tx(-.2, .43, "$u\\,dv$", 22, 7); tx(-.2, -.85, "$u$", 24, 3); tx(-1.1, -.2, "$v$", 24, 3)


@d("regla-del-cociente")
def _():
    V(-3, 3, -1.5, 1.6); u, v = sin, lambda x: 1 + .35 * x * x; F(u, c=3, w=3, al=.85); F(lambda x: v(x) * .35, c=1, w=3, al=.85); q = lambda x: u(x) / v(x); F(q, w=5.5); tg(q, .6, .9, 2, 3); tx(-2.2, 1.2, "$\\frac{u}{v}$", 38, 0)


@d("integracion-por-partes")
def _():
    V(0, 2.3, -.12, 2, (.25, .25)); f = lambda x: .45 * x ** 1.7; a, b = .8, 1.95; y = lin(f(a), f(b), 200); area(f, a, b, 3, .65); L.ax.fill_betweenx(y, 0, (y / .45) ** (1 / 1.7), color=PAL[1], alpha=.6, lw=0); F(f, w=5); rect(0, 0, a, f(a), 2, .12, 2); rect(0, 0, b, f(b), 2, 0, 3); tx(1.45, .38, "$\\int v\\,du$", 24); tx(.62, .95, "$\\int u\\,dv$", 24)


@d("primitiva")
def _():
    V(-2.2, 2.2, -2, 2.2); [F(lambda x: .35 * x ** 3 - .8 * x + c, c=(3, 4, 5, 1)[i % 4], w=2.8) for i, c in enumerate((-1.6, -1.1, -.55, .55, 1.1, 1.6))]; F(lambda x: .35 * x ** 3 - .8 * x, w=5.5); tx(-1.5, 1.85, "$+C$", 32)


@d("integral-impropia")
def _():
    V(.3, 8, -.12, 1.4, (1, .25)); f = lambda x: 1.2 / x ** 1.4; area(f, 1, 8, 3, .5); F(f); seg((1, 0), (1, f(1)), c=1, w=4); arr((5.5, .55), (7.6, .55), 0, 5, hs=20); tx(6.5, .8, "$\\infty$", 44, 0)


@d("integral-de-gauss")
def _():
    ver(40, 26, .72); sur(lambda u, v: (v * cos(u), v * sin(u), 1.05 * exp(-3.2 * v * v) - .4), (0, tau), (.001, 1.5), porz((5, 3, 4, 0, 1), -.4, .65), 1100, 800, malla=(24, 9)); tx(-1.15, .68, "$\\sqrt{\\pi}$", 36, 0)


@d("integral-doble")
def _():
    ver(40, 30, .72, 0, -.1); f = lambda x, y: .6 + .3 * sin(1.8 * x) + .2 * cos(2 * y); n = 8; h = 2 / n
    for i in range(n):
        for j in range(n):
            x, y = -1 + i * h, -1 + j * h; z = f(x + h / 2, y + h / 2); c = mix(3, 0, (z - .1) / 1.0); g = h * .94
            cara([(x, y, z - .4), (x + g, y, z - .4), (x + g, y + g, z - .4), (x, y + g, z - .4)], c, borde=None, n=70); cara([(x + g, y, -.4), (x + g, y + g, -.4), (x + g, y + g, z - .4), (x + g, y, z - .4)], c, borde=None, n=110); cara([(x, y + g, -.4), (x + g, y + g, -.4), (x + g, y + g, z - .4), (x, y + g, z - .4)], c, borde=None, n=110)


@d("teorema-de-schwarz")
def _():
    ver(38, 34, .7); f = lambda x, y: .4 * sin(1.7 * x) * cos(1.4 * y) + .15 * x * y; graf(f, 1.2, malla=(14, 14)); t = lin(-.75, .45, 100); o = (-.75, -.6); tubo(t, 0 * t - .6, f(t, -.6) + .02, .035, 0); q = lin(-.6, .6, 100); tubo(0 * q + .45, q, f(.45, q) + .02, .035, 0); tubo(0 * q - .75, q, f(-.75, q) + .02, .035, 1); tubo(t, 0 * t + .6, f(t, .6) + .02, .035, 1); [esf(.07, 2, (a, b, f(a, b) + .02)) for a, b in (o, (.45, .6))]


# ------------------------------------------------ varias variables

@d("gradiente")
def _():
    win(-2, 2, -1.256, 1.256); f = lambda x, y: exp(-((x - .5) ** 2 + (y - .2) ** 2) * .9) - .6 * exp(-((x + 1) ** 2 + (y + .5) ** 2) * 1.6); niveles(f, 11, (5, 3, 4, 0), 2, .45); e = 1e-3; flechas(lambda x, y: (f(x + e, y) - f(x - e, y)), lambda x, y: (f(x, y + e) - f(x, y - e)), 11, 2, 2.4, .75)


@d("laplaciano")
def _():
    cam(1.05); grid(.35, .2); ejes(None, None); P = [(.7, 0), (-.7, 0), (0, .7), (0, -.7)]; [seg((0, 0), p, c=2, w=4) for p in P]; [(dot(*p, 3, 44), tx(*p, "$+1$", 20, 7)) for p in P]; dot(0, 0, 1, 52); tx(0, 0, "$-4$", 24, 7)


@d("divergencia")
def _():
    win(-2, 2, -1.256, 1.256); X, Y = np.meshgrid(lin(-2, 2, 200), lin(-1.2, 1.2, 100)); flechas(lambda x, y: (x + .95) / ((x + .95) ** 2 + y * y + .1) - (x - .95) / ((x - .95) ** 2 + y * y + .1), lambda x, y: y / ((x + .95) ** 2 + y * y + .1) - y / ((x - .95) ** 2 + y * y + .1), 15, 3, 2.2); dot(-.95, 0, 0, 24); dot(.95, 0, 1, 24); tx(-.95, 0, "$+$", 24, 7); tx(.95, .02, "$-$", 24, 7)


@d("rotacional")
def _():
    win(-2, 2, -1.256, 1.256); campo(lambda x, y: -y - .4 * sin(2 * x), lambda x, y: x, dens=1.2, w=2.2, color=(3, 4, 0)); arc(0, 0, .28, .4, 5.6, 1, 6, z=7); arr((.28 * cos(5.5), .28 * sin(5.5)), (.28 * cos(5.95), .28 * sin(5.95)), 1, 6, z=7, hs=20)


@d("campo-vectorial")
def _():
    win(-3, 3, -1.884, 1.884); flechas(lambda x, y: sin(y) + .3, lambda x, y: cos(x), 16, lambda x, y: mix(3, 0, (1 + sin(x + y)) / 2), 2.8)


@d("campo-conservativo")
def _():
    win(-2, 2, -1.256, 1.256); niveles(lambda x, y: x * x * .6 + y * y, 8, (3, 5), 2.2, .25); flechas(lambda x, y: -1.2 * x, lambda x, y: -2 * y, 12, 4, 2); a, b = (-1.55, -.75), (1.4, .75); dot(*a, 1, 15); dot(*b, 1, 15); t = lin(0, 1, 100); p = np.outer(1 - t, a) + np.outer(t, b); [ln(p[:, 0] + s * .25 * sin(pi * t), p[:, 1] - s * .6 * sin(pi * t), c, 5, z=5) for s, c in ((1, 0), (-1, 2))]


@d("derivada-parcial")
def _():
    ver(38, 28, .72); f = lambda x, y: .85 - .38 * (x * x + y * y) - .5; graf(f, 1.15, a=.75); t = lin(-1.15, 1.15, 200); tubo(t, 0 * t + .45, f(t, .45) + .01, .035, 0); m = -.76 * .45; s3seg((-.1, .45, f(.45, .45) - m * .55 + .02), (1.0, .45, f(.45, .45) + m * .55 + .02), .035, 1); esf(.065, 2, (.45, .45, f(.45, .45) + .02))


@d("derivada-direccional")
def _():
    win(-2, 2, -1.256, 1.256); niveles(lambda x, y: .7 * x * x + 1.2 * y * y + .4 * x * y, 10, (3, 4, 0, 1), 2, .35); p = np.array([.75, .35]); arr(p, p + (.62, .55), 2, 5.5, hs=20); arr(p, p + (.85, -.1), 0, 5.5, hs=20); dot(*p, 7, 13, e=2); tx(1.5, 1.0, "$\\nabla f$", 24); tx(1.78, .2, "$v$", 26, 0)


@d("matriz-jacobiana")
def _():
    win(-2, 2, -1.256, 1.256)
    for s in lin(-.7, .7, 8):
        t = lin(-.7, .7, 100); ln(-1.1 + t, 0 * t + s, 3, 2); ln(-1.1 + 0 * t + s, t, 3, 2); g = lambda x, y: (1.05 + .95 * x + .28 * sin(2.4 * y), .9 * y + .25 * sin(2.6 * x)); ln(*g(t, s), 1, 2); ln(*g(0 * t + s, t), 1, 2)
    rect(-1.1 + .1, .1, -1.1 + .3, .3, 0, .9, 0); q = [g(a, b) for a, b in ((.1, .1), (.3, .1), (.3, .3), (.1, .3))]; poly(q, 0, .9, 0); arr((-.3, .75), (.25, .75), 2, 4.5, cv=-.3)


@d("cambio-de-variable")
def _():
    win(-2, 2, -1.256, 1.256)
    for k in range(7): s = k / 6; rect(-1.8, -.7, -.5, .7, 3, .04, 0); seg((-1.8 + 1.3 * s, -.7), (-1.8 + 1.3 * s, .7), c=3, w=2.4); seg((-1.8, -.7 + 1.4 * s), (-.5, -.7 + 1.4 * s), c=0, w=2.4); r = .3 + s * .95; arc(.6, -.75, r, 0, pi / 2, 3, 2.4); a = s * pi / 2; seg((.6 + .3 * cos(a), -.75 + .3 * sin(a)), (.6 + 1.25 * cos(a), -.75 + 1.25 * sin(a)), c=0, w=2.4)
    arr((-.35, .35), (.35, .35), 2, 4.5, cv=-.35); tx(0, .72, "$\\varphi$", 28)


@d("matriz-hessiana")
def _():
    ver(40, 30, .62); graf(lambda x, y: .45 * (x * x + y * y) - .4, 1.1, r2=1.1); s3arr((0, 0, -.38), (1.15, 0, -.38 + .02), 1, .03); s3arr((0, 0, -.38), (0, 1.15, -.38 + .02), 0, .03); t = lin(-1.1, 1.1, 200); tubo(t, 0 * t, .45 * t * t - .39, .03, 1); tubo(0 * t, t, .45 * t * t - .39, .03, 0)


@d("punto-critico")
def _():
    win(-2, 2, -1.256, 1.256); f = lambda x, y: sin(1.6 * x + .2) * cos(1.5 * y); niveles(f, 14, (5, 3, 4, 0, 1), 2, .5); [dot(x, y, 2, 14, e=7) for x, y in ((.857, 0), (-1.107, 0), (-.125, 1.047), (-.125, -1.047), (1.84, 1.047), (1.84, -1.047))]


@d("punto-de-silla")
def _():
    ver(38, 26, .66); f = lambda x, y: .48 * (x * x - y * y); graf(f, 1.1); t = lin(-1.1, 1.1, 200); tubo(t, 0 * t, f(t, 0) + .012, .03, 0); tubo(0 * t, t, f(0, t) + .012, .03, 1); esf(.08, 2, (0, 0, .03))


@d("integral-de-linea")
def _():
    ver(-58, 34, .7); t = lin(0, 1, 200); x, y = -1.2 + 2.4 * t, .55 * sin(5 * t) - .1; z = .55 + .3 * sin(7 * t); sur(lambda u, v: (np.interp(u, t, x), np.interp(u, t, y), -.4 + v * np.interp(u, t, z)), (0, 1), (0, 1), 3, 1100, 500, .8, (24, 0)); tubo(x, y, 0 * t - .4, .035, 1); tubo(x, y, z - .4, .04, 0)


# ------------------------------------------------ variable compleja

@d("funcion-holomorfa")
def _():
    dom(lambda z: (z ** 2 - 1) * (z - 1.2 - .8j) ** 2 / (z ** 2 + 2 + 2j), 2.3)


@d("funcion-entera")
def _():
    dom(lambda z: exp(z) + z * 0, 4.2)


@d("funcion-meromorfa")
def _():
    dom(sp.gamma, 2.4, -1.4)


@d("polo")
def _():
    ver(40, 24, .62); f = lambda u, v: np.minimum(.14 / v ** 1.35, 1.9) - .7; sur(lambda u, v: (v * cos(u), v * sin(u), f(u, v)), (0, tau), (.12, 1.4), lambda U, V, *_: rueda(U * 2 % tau, .58, .7), 1300, 900, malla=(24, 10))


@d("acotacion-del-modulo")
def _():
    cam(1.1); grid(.5, .1); t = lin(0, pi, 200); x, y = -1.0 + 2 * (t / pi), .75 * sin(t) + .18 * sin(3 * t) - .4; ln(x, y, 0, 6); arr((x[95], y[95]), (x[101], y[101]), 0, 6, hs=22)
    for k in range(6, 200, 17): circ(x[k], y[k], .17, 3, .14, 1.8)
    tx(0, -.35, "$ML$", 40); dot(x[0], y[0], 1, 14); dot(x[-1], y[-1], 1, 14)


@d("indice-de-una-curva")
def _():
    cam(1.1); X, Y = pix(1.1); t = lin(0, 2 * tau, 900); r = .62 + .3 * cos(t / 2 + .3); x, y = r * cos(t) * 1.15, r * sin(t); poly(np.c_[x, y], 3, .18, 0); ln(x, y, 0, 5); [arr((x[k], y[k]), (x[k + 5], y[k + 5]), 0, 5, hs=20) for k in (120, 560)]; dot(0, 0, 1, 14); tx(.18, .0, "$2$", 30, 1); tx(1.25, .75, "$0$", 26, 6)


@d("transformacion-de-mobius")
def _():
    X, Y = pix(1.5); z = X + 1j * Y; w = (z - 1) / (z + 1); u, v = log(np.abs(w)) / log(1.7), np.angle(w) / tau * 16; k = (np.floor(u) + np.floor(v)) % 2; C = np.where(k[..., None] > 0, rgb(3), rgb(0)) * np.clip(.5 + .5 * np.minimum(np.abs(z - 1), np.abs(z + 1))[..., None], .6, 1); img(C * .9, z=1); dot(1, 0, 2, 9); dot(-1, 0, 2, 9)


@d("transformacion-conforme")
def _():
    win(-2, 2, -1.256, 1.256); g = lambda z: z
    f = lambda z: 1.0 + .75 * (z * exp(.9j * abs(0)) + .28 * z ** 2 - .16j * z ** 3)
    for s in lin(-1, 1, 11):
        t = lin(-1, 1, 160); a, b = t + 1j * s, s + 1j * t; ln(-1.05 + .72 * a.real, .72 * a.imag, 3, 1.9); ln(-1.05 + .72 * b.real, .72 * b.imag, 0, 1.9); a, b = f(a * .8), f(b * .8); ln(a.real, a.imag, 3, 1.9); ln(b.real, b.imag, 0, 1.9)


@d("esfera-de-riemann", "proyeccion-estereografica")
def _():
    ver(30, 16, .52, 0, -.15); sur(lambda u, v: (u, v, 0 * u - .0), (-2.1, 2.1), (-2.1, 2.1), 4, 700, 700, .45, (14, 14)); esf(.8, 3, (0, 0, .8), malla=(16, 10)); N = np.array([0, 0, 1.6])
    for a in (.3, 1.5, -.9): P = np.array([1.75 * cos(a), 1.75 * sin(a), 0]); s3seg(N, P, .016, 0); esf(.06, 1, tuple(P)); k = 4 * .8 ** 2 / (1.75 ** 2 + 4 * .8 ** 2); Q = N + (P - N) * (1 - (1.75 ** 2 - 0) / (1.75 ** 2 + 4 * .64)) ; esf(.06, 1, tuple(Q))
    esf(.08, 2, tuple(N))


@d("funcion-armonica")
def _():
    ver(40, 28, .7); f = lambda u, v: .32 * v ** 3 * cos(3 * u); sur(lambda u, v: (v * cos(u), v * sin(u), f(u, v)), (0, tau), (.001, 1.2), porz((5, 3, 4, 0, 1), -.5, .5), 1100, 700, malla=(24, 6)); t = lin(0, tau, 400); tubo(1.2 * cos(t), 1.2 * sin(t), f(t, 1.2), .035, 2)


@d("ecuacion-de-laplace")
def _():
    win(-2, 2, -1.256, 1.256); f = lambda x, y: log((x - .9) ** 2 + y * y + .004) - log((x + .9) ** 2 + y * y + .004); niveles(f, lv=lin(-6, 6, 21), cs=(3, 5, 1, 0), w=2.4, relleno=.5); circ(.9, 0, .1, 0, 1, 0, z=5); circ(-.9, 0, .1, 3, 1, 0, z=5)


@d("ecuacion-de-poisson")
def _():
    ver(40, 34, .68); f = lambda x, y: .2 * log((x - .45) ** 2 + (y - .2) ** 2 + .012) + .2 * log((x + .5) ** 2 + (y + .35) ** 2 + .03) + .1; graf(f, 1.25, lo=-.7, hi=.3); esf(.11, 1, (.45, .2, -.35)); esf(.11, 1, (-.5, -.35, -.2))


def _P(z, w1=1.0, w2=1j, n=6):
    s = 1 / z ** 2
    for a in range(-n, n + 1):
        for b in range(-n, n + 1):
            if a or b: w = a * w1 + b * w2; s = s + 1 / (z - w) ** 2 - 1 / w ** 2
    return s


D["funcion-p-de-weierstrass"] = lambda: dom(lambda z: _P(z, 1, .3 + .9j), 1.05)
D["funcion-eliptica"] = lambda: (dom(lambda z: _P(z) ** 2 - 60, 1.0), poly([(-.75, -.5), (.25, -.5), (.25, .5), (-.75, .5)], 2, .1, 5))


@d("funcion-theta")
def _():
    X, Y = pix(1.0); z = X + 1j * Y; q = .93 * z / 1.6 * 1.6; m = np.abs(q) < .985; w = sum(q ** (n * n) * (2 if n else 1) for n in range(0, 14)); w = np.where(m, w, 0); C = rueda(np.angle(w) % tau, .4 + .2 * (np.log2(np.abs(w) + 1e-9) % 1)[..., None], .65); img(np.dstack([C, m * .97]), z=1); circ(0, 0, 1.055, 2, 0, 3.5)


@d("funcion-beta")
def _():
    V(0, 1, -.1, 3, (.1, .5)); [(F(lambda x: sp.gamma(a + b) / sp.gamma(a) / sp.gamma(b) * x ** (a - 1) * (1 - x) ** (b - 1), .001, .999, c=c), area(lambda x: sp.gamma(a + b) / sp.gamma(a) / sp.gamma(b) * x ** (a - 1) * (1 - x) ** (b - 1), .001, .999, c, .2)) for a, b, c in ((2, 5, 3), (5, 2, 1), (3, 3, 0), (.5, .5, 4))]


@d("funciones-de-bessel")
def _():
    ver(35, 34, .6); sur(lambda u, v: (v * cos(u), v * sin(u), .95 * sp.j0(v * 8)), (0, tau), (.001, 1.75), porz((5, 3, 4, 0, 1), -.4, .9), 1200, 900, malla=(24, 0))


@d("funcion-w-de-lambert")
def _():
    V(-1, 4, -3.4, 1.8); w = lin(-1, 1.6, 400); ln(w * exp(w), w, 0, 5.5); w = lin(-5, -1, 400); ln(w * exp(w), w, 3, 5.5); dot(-1 / np.e, -1, 1, 15); tx(2.5, 1.35, "$W_0$", 26, 0); tx(.75, -2.6, "$W_{-1}$", 26, 3)


@d("funcion-hipergeometrica")
def _():
    X, Y = pix(1.35, .3); z = X + 1j * Y; w = sp.hyp2f1(.5, 1.5, .7, z) - 1.2; C = rueda(np.angle(w) % tau, .42 + .17 * (np.log2(np.abs(w) + 1e-9) % 1)[..., None], .6); img(np.nan_to_num(C), z=.6); [dot(x, 0, 2, 13, e=7) for x in (0, 1)]; seg((1, 0), (3, 0), c=2, w=4)


@d("integral-eliptica")
def _():
    V(-.2, 1.05, -.1, 3.6, (.1, .5)); F(lambda m: sp.ellipk(m), 0, .9999, w=5.5, n=4000); F(lambda m: sp.ellipe(m), 0, 1, c=3, w=5.5); tx(.55, 2.35, "$K(m)$", 26, 0); tx(.5, .95, "$E(m)$", 26, 3); dot(0, pi / 2, 1, 14)


def _orto(f, n, r, y, p=1, k=None):
    V(-r, r, -y, y); [F(lambda x: f(i, x), c=(5, 3, 4, 1, 0, 2)[i % 6], w=3.4) for i in (k or range(1, n))]


D["polinomios-de-chebyshev"] = lambda: _orto(lambda n, x: np.where(abs(x) <= 1, cos(n * np.arccos(np.clip(x, -1, 1))), np.nan), 6, 1.05, 1.25)
D["polinomios-de-legendre"] = lambda: _orto(lambda n, x: np.where(abs(x) <= 1, sp.eval_legendre(n, x), np.nan), 6, 1.05, 1.15)
D["polinomios-de-hermite"] = lambda: _orto(lambda n, x: sp.eval_hermite(n, x) * exp(-x * x / 2) / sqrt(2.0 ** n * sp.factorial(n) * sqrt(pi)), 5, 4.5, .95, k=range(0, 5))


@d("polinomios-ortogonales")
def _():
    V(-1, 1, -1.3, 1.3); P = lambda n: (lambda x: sp.eval_legendre(n, x)); f = lambda x: P(2)(x) * P(3)(x) * 1.6; area(lambda x: np.maximum(f(x), 0), -1, 1, 4, .55); area(lambda x: np.minimum(f(x), 0), -1, 1, 1, .55); F(P(2), c=3, w=3.5); F(P(3), w=3.5); tx(0, 1.02, "$\\langle p_2,p_3\\rangle=0$", 22)


# ------------------------------------------------ funcional y medida

@d("transformada-de-laplace")
def _():
    win(0, 4, -1.2, 1.5); x = lin(0, 1.75, 400); y = 1.1 * exp(-1.4 * x) * cos(9 * x); ln(x + .05, y, 3, 4.5); ln(x + .05, 1.1 * exp(-1.4 * x), 3, 2, .6, "--"); arr((1.85, .2), (2.3, .2), 2, 4.5); tx(2.08, .55, "$\\mathcal{L}$", 30); X = lin(0, 1.6, 300); s = X * 3; z = (s + .6) / ((s + .6) ** 2 + .5); ln(X + 2.4, z * 1.3, 0, 5); L.ax.fill_between(X + 2.4, 0, z * 1.3, color=PAL[0], alpha=.3); seg((0, 0), (1.8, 0), c=2, w=1.5, a=.6); seg((2.4, 0), (4, 0), c=2, w=1.5, a=.6)


@d("espacio-de-banach")
def _():
    ver(35, 24, .8); s = [-1, 1]; V_ = [(a, 0, 0) for a in s] + [(0, a, 0) for a in s] + [(0, 0, a) for a in s]; poliedro(np.array(V_) * .98, (0, 1, 3, 4)); r = lambda t: t; esf(.0001, 2)


@d("sigma-algebra")
def _():
    cam(1); P = [(x, y) for x in (-.9, -.3, .3, .9) for y in (0,)]; lv = [[0], [1, 2, 3], [4, 5, 6], [7]]; N = {0: (0, -.8), 1: (-.9, -.27), 2: (0, -.27), 3: (.9, -.27), 4: (-.9, .27), 5: (0, .27), 6: (.9, .27), 7: (0, .8)}; S = {0: (), 1: (0,), 2: (1,), 3: (2,), 4: (0, 1), 5: (0, 2), 6: (1, 2), 7: (0, 1, 2)}
    for a in S:
        for b in S:
            if len(S[b]) == len(S[a]) + 1 and set(S[a]) <= set(S[b]): seg(N[a], N[b], c=3, w=2.2, a=.7)
    for k, (x, y) in N.items(): rect(x - .25, y - .13, x + .25, y + .13, 7, .95, 2.5, z=5, e=0); [circ(x - .14 + .14 * i, y, .05, (1, 4, 5)[i] if i in S[k] else 6, 1 if i in S[k] else .35, 0, z=6) for i in range(3)]


@d("funcion-medible")
def _():
    V(-.3, 4, -.3, 2.3); f = lambda x: 1.0 + .75 * sin(2.2 * x); x = lin(0, 4, 4000); m = f(x) > 1.35; F(f); ln([-.3, 4], [1.35, 1.35], 1, 3, s="--"); L.ax.fill_between(x, 1.35, f(x), where=m, color=PAL[1], alpha=.5); e = np.flatnonzero(np.diff(m.astype(int))); e = np.r_[0, e] if m[0] else e; [seg((x[a], 0), (x[b], 0), c=0, w=10) for a, b in zip(e[::2], np.r_[e[1::2], len(x) - 1][:len(e[::2])])]


@d("conjunto-de-vitali")
def _():
    cam(1.05); r = np.random.default_rng(7); base = np.sort(r.random(16)); [[dot((.45 + .085 * k) * cos(tau * (b + q / 7)), (.45 + .085 * k) * sin(tau * (b + q / 7)), (0, 1, 3, 4, 5, 2, 6)[k], 7) for b in base] for k, q in enumerate(range(7))]; [circ(0, 0, .45 + .085 * k, 2, 0, .8, .35) for k in range(7)]; tx(0, 0, "$?$", 46)


@d("conjunto-de-medida-nula")
def _():
    cam(1); X = recta(0, 10, None, [], -.15); r = np.random.default_rng(3); p = [1, 3.1, 4.6, 5.9, 7, 7.9, 8.6, 9.2]
    for k, x in enumerate(p): w = .95 * .68 ** k; rect(X(x - w), -.15 - .5 * .85 ** k, X(x + w), -.15 + .5 * .85 ** k, (3, 4, 5)[k % 3], .4, 2.5); dot(X(x), -.15, 0, 10)
    tx(.3, .72, "$\\sum|I_n|<\\varepsilon$", 28)


@d("medida-de-haar")
def _():
    cam(1.05); circ(0, 0, .8, 3, .12, 3); [arc(0, 0, .8, a, a + .7, c, 17, 0) for a, c in ((.1, 0), (1.9, 1), (3.9, 4))]; arc(0, 0, .5, .5, 2.1, 2, 4); arr((.5 * cos(2.05), .5 * sin(2.05)), (.5 * cos(2.25), .5 * sin(2.25)), 2, 4); tx(0, -.05, "$\\mu(gA)=\\mu(A)$", 17)


@d("espacio-prehilbertiano")
def _():
    cam(1.0, .2, .2); o = np.array([-.75, -.45]); arr(o, o + (1.7, .25), 3, 6, hs=22); arr(o, o + (.75, 1.2), 0, 6, hs=22); ang(o, o + (1.7, .25), o + (.75, 1.2), .5, 1, .45); tx(1.1, -.0, "$x$", 30, 3); tx(-.2, .85, "$y$", 30, 0); tx(-.02, .1, "$\\theta$", 26, 2); tx(1.15, .85, "$\\langle x,y\\rangle$", 30)


@d("operador-acotado")
def _():
    win(-2, 2, -1.256, 1.256); circ(-1.1, 0, .5, 3, .3, 4.5); circ(.95, 0, .98, 2, 0, 2.5); A = np.array([[.85, .42], [-.1, .6]]); z = A @ [cos(T), sin(T)]; poly(np.c_[.95 + z[0], z[1]], 0, .4, 4.5); arr((-.5, .1), (-.1, .1), 2, 5); tx(-.3, .35, "$T$", 28); [arr((-1.1, 0), (-1.1 + .5 * cos(a), .5 * sin(a)), 1, 2.6) for a in (.2, 2.2)]; u, s, v = np.linalg.svd(A); arr((.95, 0), (.95 + u[0, 0] * s[0], u[1, 0] * s[0]), 1, 4)


@d("operador-compacto")
def _():
    win(0, 4, -1.2, 1.2); r = .55
    for k in range(9): a = .78 * .62 ** k; x = .7 + 2.9 * (1 - .68 ** k); circ_ = (x + a * .55 * cos(T), a * sin(T)); poly(np.c_[circ_], (3, 4, 5, 1, 0)[k % 5], .35, 3.5)
    dot(3.65, 0, 2, 11); ejes(None, 0)


@d("operador-autoadjunto")
def _():
    cam(1.1); grid(.5, .1); A = np.array([[.95, .38], [.38, .5]]); z = A @ [cos(T), sin(T)]; circ(0, 0, .6, 3, .1, 2.5); poly(np.c_[z[0], z[1]], 4, .25, 4); w, v = np.linalg.eigh(A); [(seg(-v[:, i] * 2, v[:, i] * 2, c=2, w=1.8, s="--"), arr((0, 0), v[:, i] * w[i], (1, 0)[i], 6)) for i in (0, 1)]; recto((0, 0), v[:, 0], v[:, 1], .1)


@d("espectro-de-un-operador")
def _():
    cam(1.2); grid(.5); ejes(); r = np.random.default_rng(2); circ(0, 0, 1.05, 3, .08, 2.5); poly(np.c_[-.35 + .42 * cos(T) + .08 * cos(2 * T), .25 + .3 * sin(T)], 1, .45, 4); seg((.35, -.55), (.85, -.2), c=1, w=8); [dot(*p, 0, 13) for p in ((.55, .5), (-.6, -.6), (.1, -.75), (.8, .15))]; tx(1.35, .85, "$\\sigma(T)$", 26)


@d("convergencia-debil")
def _():
    V(0, pi, -1.4, 1.4, (.25, .25)); [F(lambda x: 1.1 * sin(n * x), c=c, w=2.4, al=.9) for n, c in ((3, 3), (8, 4), (22, 5))]; ln([0, pi], [0, 0], 0, 6.5); tx(2.55, 1.2, "$\\rightharpoonup 0$", 30, 0)


@d("algebra-de-banach")
def _():
    cam(1.05); circ(-.35, 0, .78, 3, .22, 4); circ(.45, 0, .5, 0, .28, 4); tx(-.72, 0, "$xy$", 34); tx(1.1, .7, "$\\|xy\\|\\leq\\|x\\|\\|y\\|$", 17); [dot(-.35 + a, b, 4, 8) for a, b in ((.35, .4), (.2, -.5), (-.1, .6), (.55, .1), (.5, -.2))]


@d("c-algebra")
def _():
    mat([["" for _ in range(6)] for _ in range(6)], cs=lambda i, j, v: (0 if i == j else (1 if abs(i - j) == 1 else 3 if abs(i - j) == 2 else 6)), paren=1, hueco=.07); seg((-.95, .95), (.95, -.95), c=2, w=2.5, s="--"); tx(1.35, .72, "$*$", 60, 0)


@d("funcion-de-green")
def _():
    V(0, 1, -.1, 1.15, (.1, .2)); G = lambda s: (lambda x: 3.8 * np.where(x < s, x * (1 - s), s * (1 - x))); [F(G(s), c=c, w=3) for s, c in ((.15, 5), (.3, 3), (.7, 4), (.85, 1))]; F(G(.5), w=6); arr((.5, 1.12), (.5, .98), 1, 4)


@d("espacio-de-schwartz")
def _():
    V(-4.5, 4.5, -1.1, 1.4, (1, .25)); [F(lambda x: sp.eval_hermite(n, x) * exp(-x * x / 2) / sqrt(2.0 ** n * sp.factorial(n)), c=c, w=4) for n, c in ((0, 0), (1, 3), (2, 1))]; area(lambda x: exp(-x * x / 2), -4.5, 4.5, 0, .2)


# ------------------------------------------------ movimiento y ecuaciones

@d("paradojas-de-zenon")
def _():
    cam(1); y = -.35; seg((-1.45, y), (1.45, y), c=2, w=3); x, w = -1.35, 1.35;
    for k in range(9): arc(x + w / 2, y, w / 2, 0, pi, (0, 1, 3, 4, 5)[k % 5], 4); seg((x, y - .07), (x, y + .07), w=3); x += w; w /= 2
    seg((1.35, y), (1.35, y + .75), c=1, w=4); poly([(1.35, y + .75), (1.35, y + .45), (1.02, y + .6)], 1, .95, 0); tx(-.68, -.6, "$\\frac{1}{2}$", 26); tx(.34, -.6, "$\\frac{1}{4}$", 26); tx(.85, -.6, "$\\frac{1}{8}$", 22)


@d("braquistocrona", "ecuacion-de-euler-lagrange")
def _(): pass


def _braq(t=0):
    cam(1.02); u = lin(0, pi, 300); R = .78; x, y = -1.2 + R * (u - sin(u)), .78 - R * (1 - cos(u)); seg((x[0], y[0]), (x[-1], y[-1]), c=3, w=3.5); s = lin(0, 1, 200); q = lin(0, 1, 200); ln(x[0] + (x[-1] - x[0]) * q ** 2.6, y[0] + (y[-1] - y[0]) * q ** .55, 4, 3.5); ln(x, y, 0, 6); k = 165; dot(x[k], y[k] + .07, 1, 22); dot(x[0], y[0], 2, 11); dot(x[-1], y[-1], 2, 11)


D["braquistocrona"] = _braq


@d("ecuacion-de-euler-lagrange")
def _():
    cam(1.05); t = lin(0, 1, 300); a, b = np.array([-1.25, -.6]), np.array([1.25, .1]); y = lambda h: (a[1] + (b[1] - a[1]) * t + (1.15 + h) * 4 * t * (1 - t) * .75); x = a[0] + (b[0] - a[0]) * t; L.ax.fill_between(x, y(.28), y(-.28), color=PAL[3], alpha=.3); [ln(x, y(h), 3, 2, .8, "--") for h in (.28, -.28, .14, -.14)]; ln(x, y(0), 0, 6); dot(*a, 1, 14); dot(*b, 1, 14); tx(-.02, -.3, "$\\delta S=0$", 34)


@d("ecuacion-en-derivadas-parciales")
def _():
    ver(-58, 34, .66); graf(lambda x, t: .55 * exp(-6 * (x + .5) ** 2 / (1 + 2.2 * (t + 1))) / sqrt(1 + 1.1 * (t + 1)) + .35 * exp(-9 * (x - .7) ** 2 / (1 + 2 * (t + 1))) - .25, 1.4, r2=1); t = lin(-1.4, 1.4, 200); tubo(t, 0 * t - 1, .55 * exp(-6 * (t + .5) ** 2) + .35 * exp(-9 * (t - .7) ** 2) - .25, .035, 0)


@d("soliton", "ecuacion-kdv")
def _():
    win(-4, 4, -.35, 1.6); grid((1, .25)); y0 = [0, .12, .24, .36, .48]
    for k in range(5)[::-1]: f = lambda x: 1.0 / np.cosh(2.2 * (x + 2.6 - 1.3 * k)) ** 2 + .12 * k; F(f, c=(0, 1, 5, 3, 4)[4 - k] if k < 4 else 0, w=4 if k == 4 else 3, al=.5 + .12 * k); area(f, -4, 4, 0 if k == 4 else 3, .14, .12 * k)
    arr((.2, 1.5), (2.2, 1.5), 1, 4.5)


@d("ecuacion-kdv")
def _():
    ver(-64, 38, .64); s = lambda x, a: a / np.cosh(sqrt(a) * 3.2 * x) ** 2; graf(lambda x, t: np.minimum(.75 * s(x - 1.15 * t - .05 * np.tanh(4 * t), 1) + .75 * s(x - .4 * t + .12 * np.tanh(4 * t), .4), .95) - .3, 1.5, r2=1, lo=-.3, hi=.5, malla=(0, 22))


@d("ecuacion-de-burgers")
def _():
    V(-3, 5, -.2, 1.5); x = lin(-4, 5, 1500); u = 1.2 * exp(-x * x); [ln(x + s * u, u, c, 3.5) for s, c in ((0, 5), (.5, 3), (1, 4))]; m = x + 1.9 * u; i = np.argsort(x); xs = 1.82; a = (m < xs) & (x < 1.2); ln(m[a], u[a], 0, 5.5); k = np.flatnonzero(a)[-1]; seg((xs, u[k]), (xs, .02), c=0, w=5.5); ln([xs, 5], [.02, 0], 0, 5.5)


@d("solucion-debil")
def _():
    V(-2, 2, -1.3, 1.5); u = lambda x: np.where(x < -.5, .9, np.where(x < .6, .9 - 1.3 * (x + .5), -.55)); F(u, -2, -.5, w=5.5); F(u, -.5, .6, w=5.5); F(u, .6, 2, w=5.5); f = lambda x: .8 * bump((x) / 1.4); F(f, c=3, w=3); area(f, -1.4, 1.4, 3, .25); dot(-.5, .9, 1, 13); dot(.6, -.53, 1, 13); tx(1.1, .8, "$\\varphi$", 28, 3)


@d("ecuacion-de-variables-separables")
def _():
    win(-2, 2, -1.256, 1.256); flechas(lambda x, y: -y, lambda x, y: x, 15, 6, 1.8); [circ(0, 0, r, c, 0, 4) for r, c in ((.3, 1), (.6, 0), (.9, 4), (1.2, 3), (1.6, 5))]


@d("factor-integrante")
def _():
    V(-.2, 4, -.3, 2.5); y = lambda c: (lambda x: 1 + c * exp(-x)); [F(y(c), c=k, w=3) for c, k in ((-1, 3), (-.5, 4), (.6, 5), (1.3, 1))]; F(lambda x: exp(.55 * x) * .5, w=5.5); tx(2.0, 2.05, "$\\mu(x)$", 28, 0)


@d("wronskiano")
def _():
    V(0, 6.3, -1.5, 1.5); F(sin, w=5); F(cos, c=3, w=5); a = .95; arr((a, 0), (a, sin(a)), 0, 4); tg(sin, a, .6, 2, 2.5); tg(cos, a, .6, 2, 2.5); tx(4.2, 1.1, "$y_1y_2'-y_1'y_2$", 24)


@d("problema-de-contorno")
def _():
    V(0, pi, -1.5, 1.5, (.25, .25), (None, 0)); [F(lambda x: 1.15 * sin(n * x), c=c, w=w) for n, c, w in ((3, 5, 3), (2, 3, 3.5), (1, 0, 5.5))]; [dot(x, 0, 1, 17) for x in (.04, pi - .04)]
