"""Análisis (primera parte): cálculo, análisis real, complejo y funcional."""
from escenas import *
from scipy import special as sp

bump = lambda x: np.where(abs(x) < 1, exp(1 - 1 / np.maximum(1 - x * x, 1e-9)), 0)
T = lin(0, tau, 300)


@d("teorema-fundamental-del-calculo")
def _():
    V(-.3, 4, -.4, 2.4); f = lambda x: 1.2 + .6 * sin(1.5 * x); area(f, .5, 2.6, 3, .45); area(f, 2.6, 2.95, 0, .8); F(f)
    tx(1.5, .65, "$F(x)$", 26); tx(3.4, .5, "$f(x)\\,dx$", 17, 0); seg((2.6, 0), (2.6, f(2.6)), c=1, w=3)


@d("identidad-de-euler")
def _():
    cam(1.15); grid(.5); ejes(); circ(0, 0, 1, 3, .12, 2.5); arc(0, 0, 1, 0, pi, 0, 6); arr((0, 0), (-1, 0), 1, 4)
    dot(-1, 0, 1, 15); dot(1, 0, 2, 11); tx(-1.35, .18, "$e^{i\\pi}$", 28, 0); tx(1.2, -.17, "$1$", 22); tx(0, .55, "$\\pi$", 28, 0)


@d("numero-e")
def _():
    V(-2.2, 1.9, -.5, 4); F(exp); tg(exp, 1, .75); seg((1, 0), (1, np.e), c=3, s=":"); tx(1, -.25, "$1$", 18); tx(-.25, 2.95, "$e$", 32, 1); seg((0, np.e), (1, np.e), c=3, s=":")


@d("derivada")
def _():
    V(-1.8, 2.6, -1.2, 2.2); f = lambda x: .35 * x ** 3 - .6 * x + .5; F(f)
    for h, a in ((1.1, .35), (.75, .5), (.4, .7)):
        m = (f(1 + h) - f(1)) / h; seg((0, f(1) - m), (2.6, f(1) + 1.6 * m), c=3, w=2, a=a); dot(1 + h, f(1 + h), 3, 8)
    tg(f, 1, 1.5)


@d("integral")
def _():
    V(-.4, 4.2, -.4, 2.6); f = lambda x: 1.3 + .7 * sin(1.3 * x + .3); rie(f, .4, 3.7, 14, 3); F(f); tx(2.2, .75, "$\\int$", 58)


@d("integral-de-riemann")
def _():
    V(-.3, 4.2, -.4, 2.6); f = lambda x: 1.2 + .8 * sin(1.4 * x); rie(f, .3, 3.9, 8, 3, 0); rie(f, .3, 3.9, 8, 1, 1, .25); F(f)


@d("teorema-de-los-residuos")
def _():
    cam(1.1); grid(.5, .08); P = [(-.75, .25), (.05, -.3), (.7, .3)]
    x, y = 1.2 * cos(T) + .1 * cos(2 * T), .72 * sin(T) + .08 * sin(3 * T); ln(x, y, 0, 5); arr((x[72], y[72]), (x[78], y[78]), 0, 5, hs=20); tx(1.4, .65, "$\\gamma$", 28, 0)
    for k, p in enumerate(P):
        for r in (.1, .17, .24): circ(*p, r, 1, .12, 1.5)
        dot(*p, 1, 12); tx(p[0] + .27, p[1] + .22, f"$z_{k+1}$", 18)


@d("residuo")
def _():
    dom(lambda z: 1 / z + .25 * z, 1.3); circ(0, 0, .62, 2, 0, 4.5); arr((-.03, .62), (-.08, .62), 2, 4.5, hs=20); dot(0, 0, 2, 11)


@d("teorema-de-representacion-de-riesz")
def _():
    cam(1.1); u = np.array([.5, .86]); n = np.array([-.86, .5])
    for k in range(-5, 6): p = u * k * .28; seg(p - n * 2.5, p + n * 2.5, c=3, w=2.2, a=.75 if k else 1)
    arr((0, 0), u * .95, 0, 6, hs=22); arr((0, 0), (1.05, .35), 1, 4); seg((1.05, .35), u * (u @ [1.05, .35]), c=2, s=":"); tx(.25, .92, "$y$", 28, 0); tx(1.18, .3, "$x$", 26, 1)


@d("teorema-de-uniformizacion")
def _():
    ver(0, 22, .6); esf(.62, 0, (0, -1.75, 0), malla=(12, 8)); sur(lambda u, v: (u * .8, v * .62, 0 * u), (-1, 1), (-1, 1), 4, 500, 500, malla=(8, 8))
    sur(lambda u, v: (v * cos(u) * .72, 1.75 + v * sin(u) * .72, .35 * v * v * sin(3 * u)), (0, tau), (.001, 1), 5, 700, 400, malla=(18, 6))


@d("transformada-de-fourier")
def _():
    ver(-58, 24, .62); t = lin(-1.7, 1.7, 900)
    cs = [(1, .5, 0), (2, .34, 1), (3.5, .24, 3), (5, .15, 4)]
    tubo(t, 0 * t - 1.1, sum(a * sin(k * 3 * t) for k, a, _ in cs) * .75, .03, 2)
    for i, (k, a, c) in enumerate(cs): tubo(t, 0 * t - .35 + i * .5, a * sin(k * 3 * t), .024, c); s3seg((1.95, -.35 + i * .5, 0), (1.95, -.35 + i * .5, a * 1.7), .05, c)


@d("espacio-de-sobolev")
def _():
    V(-2, 2, -1.6, 1.6); f = lambda x: 1.3 * np.maximum(1 - abs(x), 0); F(f); area(f, -1, 1); ln([-2, -1, -1, 0, 0, 1, 1, 2], [0, 0, 1.2, 1.2, -1.2, -1.2, 0, 0], 1, 3.5); tx(.55, 1.1, "$u$", 26, 0); tx(-1.3, 1.05, "$u'$", 26, 1)


@d("derivada-debil")
def _():
    V(-1.8, 1.8, -1.4, 1.7); F(abs); ln([-1.8, 0], [-1, -1], 1, 4.5); ln([0, 1.8], [1, 1], 1, 4.5); dot(0, -1, 7, 10, e=1); dot(0, 1, 7, 10, e=1); tx(-.75, 1.3, "$|x|$", 24, 0); tx(1.3, .72, "$\\mathrm{sgn}$", 22, 1)


@d("superficie-de-riemann")
def _():
    ver(-60, 24, .68); sur(lambda u, v: (v * cos(u), v * sin(u), sqrt(v) * cos(u / 2) * .95), (0, 2 * tau), (0, 1.3), lambda U, V, *_: rueda(U / 2 % tau, .6, .75), 1500, 600, malla=(48, 6))


@d("teorema-del-valor-medio")
def _():
    V(-.2, 3.2, -.3, 2.6); f = lambda x: .5 + .35 * x + .8 * sin(1.35 * x); a, b = .3, 2.9
    F(f); m = (f(b) - f(a)) / (b - a); seg((a, f(a)), (b, f(b)), c=3, w=3.5); dot(a, f(a), 3, 12); dot(b, f(b), 3, 12)
    x = lin(a, b, 4000); c = x[np.argmin(abs(np.gradient(f(x), x) - m))]; seg((c - .8, f(c) - .8 * m), (c + .8, f(c) + .8 * m), c=1, w=4); dot(c, f(c), 1, 13); tx(c, f(c) + .28, "$c$", 24, 1)


@d("teorema-del-valor-medio-de-cauchy")
def _():
    cam(1.1); t = lin(0, 1, 900); x, y = -1.2 + 2.3 * t + .2 * sin(tau * t), -.75 + .9 * t + .75 * sin(pi * t); ln(x, y, 0, 5)
    m = np.array([x[-1] - x[0], y[-1] - y[0]]); seg((x[0], y[0]), (x[-1], y[-1]), c=3, w=3.5); k = np.argmin(abs(np.gradient(x) * m[1] - np.gradient(y) * m[0])[50:850]) + 50
    u = m / np.hypot(*m) * .7; seg((x[k] - u[0], y[k] - u[1]), (x[k] + u[0], y[k] + u[1]), c=1, w=4); [dot(x[q], y[q], cc, 12) for q, cc in ((0, 3), (-1, 3), (k, 1))]; tx(-.95, .85, "$(g,f)$", 22, 0)


@d("teorema-de-taylor")
def _():
    V(-5, 5, -2.2, 2.2, (1, .5))
    for n, c in ((1, 5), (3, 3), (5, 4), (7, 1)): F(lambda x: sum((-1) ** k * x ** (2 * k + 1) / sp.factorial(2 * k + 1) for k in range((n + 1) // 2)), c=c, w=2.8, al=.9)
    F(sin, w=5.5)


@d("series-de-maclaurin")
def _():
    V(-6, 6, -1.8, 1.8, (1, .5))
    for n, c in ((2, 3), (4, 4), (6, 1)): F(lambda x: sum((-1) ** k * x ** (2 * k) / sp.factorial(2 * k) for k in range(n)), c=c, w=2.8, al=.9)
    F(cos, w=5.5); dot(0, 1, 2, 13)


@d("serie-de-taylor")
def _():
    V(-3, 3, -1, 5); [F(lambda x: sum(x ** k / sp.factorial(k) for k in range(n)), c=c, w=2.8) for n, c in ((1, 5), (2, 3), (3, 4), (4, 1))]; F(exp, w=5.5); dot(0, 1, 2, 11)


@d("teorema-del-punto-fijo-de-banach")
def _():
    cam(1.15); f = lambda q: np.array([[.62 * cos(.5), -.62 * sin(.5)], [.62 * sin(.5), .62 * cos(.5)]]) @ q + np.array([.12, -.02])
    P = np.array([(-1.5, -1.05), (1.5, -1.05), (1.5, 1.05), (-1.5, 1.05)])
    for k in range(9): poly(P, (3, 4, 0, 1, 5)[k % 5], .22, 2.6, z=2 + k * .1); P = np.array([f(q) for q in P])
    dot(*P.mean(0), 2, 12)


@d("teorema-de-hahn-banach")
def _():
    cam(1.05); poly(np.c_[-.75 + .55 * cos(T) + .06 * cos(3 * T), -.12 + .55 * sin(T)], 3, .4, 3.5); dot(.75, .35, 1, 16); seg((-.35, 1.2), (.65, -1.2), c=0, w=5); tx(-.78, -.12, "$C$", 30); tx(.95, .5, "$x_0$", 26, 1); tx(.85, -.75, "$f=c$", 20, 0)


@d("teorema-de-liouville")
def _():
    ver(35, 28, .6); esf(1.25, 5, a=.22); sur(lambda u, v: (u, v, 0 * u), (-1.6, 1.6), (-1.6, 1.6), 0, 700, 700, malla=(12, 12))


@d("teorema-de-la-aplicacion-de-riemann")
def _():
    win(-2, 2, -1.256, 1.256); f = lambda z: -1.02 + .78 * (z + .22 * z ** 2 - .12j * z ** 3 + .05 * z ** 4) / 1.15; g = lambda z: 1.08 + .76 * z
    for q in (f, g):
        z = q(exp(1j * T)); poly(np.c_[z.real, z.imag], 3, .25, 4.5)
        for r in (.25, .5, .75): z = q(r * exp(1j * T)); ln(z.real, z.imag, 4, 1.8)
        for k in range(12): z = q(lin(0, 1, 60) * exp(1j * tau * k / 12)); ln(z.real, z.imag, 0, 1.8)
    arr((-.2, .95), (.5, .95), 2, 4, cv=-.3)


@d("formula-integral-de-cauchy")
def _():
    cam(1.1); grid(.5, .08); circ(0, 0, .82, 3, .18, 5); arr((-.05, .82), (-.1, .82), 3, 5, hs=20); dot(.2, -.12, 1, 13)
    for k in range(16): a = tau * k / 16; seg((.2, -.12), (.82 * cos(a), .82 * sin(a)), c=0, w=1.6, a=.7)
    tx(.36, -.26, "$a$", 24, 1); tx(1.0, .6, "$\\gamma$", 28, 3)


@d("teorema-de-la-integral-de-cauchy")
def _():
    dom(lambda z: z * z + .5, 1.1, rad=0); ln(.95 * cos(T) + .12 * cos(2 * T), .68 * sin(T) + .1 * sin(3 * T), 2, 5.5); tx(0, 0, "$\\oint f=0$", 32, 2)


@d("teorema-de-morera")
def _():
    dom(lambda z: exp(z) - .6, 1.3, rad=0); P = np.array([(-.8, -.6), (.85, -.5), (.1, .75)]); poly(P, 2, .12, 5)
    for i in range(3): m = (P[i] + P[(i + 1) % 3]) / 2; u = (P[(i + 1) % 3] - P[i]) * .04; arr(m - u, m + u, 2, 5, hs=22)


@d("problema-de-basilea")
def _():
    cam(1); x = -1.45
    for n in range(1, 10): s = 1.1 / n; rect(x, -.6, x + s, -.6 + s, (0, 1, 3, 4, 5)[n % 5], .75, 1.5, e=2); n < 4 and tx(x + s / 2, -.6 + s / 2, ("$1$", "$\\frac{1}{4}$", "$\\frac{1}{9}$")[n - 1], (38, 30, 22)[n - 1], 7); x += s + .015
    tx(.75, .5, "$\\frac{\\pi^2}{6}$", 38, 0)


@d("teorema-de-la-funcion-inversa", "funcion-inversa")
def _():
    cam(1.5, .4, .4); grid(.5); ejes(); f = lambda x: .35 * x ** 3 + .35 * x + .1; x = lin(-3, 3, 900); seg((-2, -2), (3, 3), c=2, w=2, s=":"); ln(x, f(x), 0, 5); ln(f(x), x, 3, 5); p = 1.25; dot(p, f(p), 1, 12); dot(f(p), p, 1, 12); seg((p, f(p)), (f(p), p), c=1, w=2); tx(-.1, 1.45, "$f^{-1}$", 26, 3); tx(1.75, 1.1, "$f$", 26, 0)


@d("lema-de-riemann-lebesgue")
def _():
    V(0, 12, -1.3, 1.3); e = lambda x: 1.1 * exp(-x / 4.2); F(lambda x: e(x) * cos(5 * x)); F(e, c=1, w=2.5, s="--"); F(lambda x: -e(x), c=1, w=2.5, s="--")


@d("teorema-de-la-aplicacion-abierta")
def _():
    win(-2, 2, -1.256, 1.256); ln(-1.05 + .6 * cos(T), .6 * sin(T), 3, 4, s="--"); poly(np.c_[-1.05 + .6 * cos(T), .6 * sin(T)], 3, .4, 0); z = np.array([[.75, .35], [-.1, .5]]) @ [cos(T), sin(T)]; poly(np.c_[1.05 + z[0], z[1]], 0, .4, 0); ln(1.05 + z[0], z[1], 0, 4, s="--"); arr((-.35, .5), (.3, .5), 2, 4.5, cv=-.25); tx(0, .85, "$T$", 28); tx(-1.05, 0, "$U$", 30); tx(1.05, 0, "$T(U)$", 26)


@d("teorema-de-la-grafica-cerrada")
def _():
    V(-2, 2, -1.5, 1.5); f = lambda x: .7 * x; F(f, w=6); tx(-1.2, .2, "$G(T)$", 28, 0)
    for k in range(1, 9): dot(.9 - 1.6 * .6 ** k, f(.9) + 1.2 * .6 ** k, 3, 10)
    dot(.9, f(.9), 1, 15)


@d("principio-de-acotacion-uniforme")
def _():
    V(-1, 1, -1.5, 1.5); [F(lambda x: m * x, c=(0, 1, 3, 4, 5)[i % 5], w=2.8) for i, m in enumerate(lin(-1.05, 1.05, 12))]; b = lambda x: 1.18 * abs(x); area(b, -1, 1, 2, .14, lambda x: -b(x)); F(b, c=2, w=3.5, s="--"); F(lambda x: -b(x), c=2, w=3.5, s="--")


@d("teorema-de-banach-alaoglu")
def _():
    cam(1.05); circ(0, 0, .85, 3, .22, 4.5); r = np.random.default_rng(4)
    for k in range(60): a, q = r.random() * tau, sqrt(r.random()) * .82; dot(q * cos(a), q * sin(a), 2, 4, a=.55)
    for k in range(16): a = k * .7; q = .55 * .84 ** k; dot(.2 + q * cos(a), .1 + q * sin(a) * .9, 0, 10 - k * .3)
    dot(.2, .1, 1, 15); tx(1.15, .6, "$B_{X^*}$", 26, 3)


@d("teorema-de-plancherel", "identidad-de-parseval")
def _():
    win(0, 4, -1.2, 1.5); x = lin(0, 1.8, 500); y = exp(-((x - .9) / .4) ** 2) * cos(14 * x); ln(x, y, 3, 4); L.ax.fill_between(x, 0, y, color=PAL[3], alpha=.4); tx(2, 0, "$=$", 34)
    for k in range(15): h = 1.35 * exp(-((k - 7) / 3) ** 2); rect(2.25 + k * .11, -.5, 2.33 + k * .11, -.5 + h, 0, .9, 0)
    tx(.9, -.98, "$\\int|f|^2$", 20, 3); tx(3.07, -.85, "$\\sum|c_n|^2$", 20, 0)


@d("teorema-de-carleson")
def _():
    V(-pi, pi, -1.5, 1.5); S = lambda n: (lambda x: sum(4 / pi * sin((2 * k + 1) * x) / (2 * k + 1) for k in range(n))); F(S(2), c=5, w=2, al=.7); F(S(5), c=3, w=2.2, al=.8); F(S(14), c=4, w=2.5); ln([-pi, 0], [-1, -1], 0, 5); ln([0, pi], [1, 1], 0, 5)


@d("serie-de-fourier")
def _():
    cam(1.1); x0, y0, t = -1.0, 0, 2.2; S = lin(0, 9, 900); Y = 0
    for k, c in zip((1, 3, 5, 7), (3, 4, 1, 5)):
        r = .62 / k; circ(x0, y0, r, c, 0, 2, .8); a, b = x0 + r * cos(k * t), y0 + r * sin(k * t); seg((x0, y0), (a, b), c=c, w=3); x0, y0 = a, b; Y = Y + r * sin(k * (t - S))
    seg((x0, y0), (-.05, y0), c=2, w=2, s=":"); ln(-.05 + S * .19, Y, 0, 4.5); dot(x0, y0, 0, 10)


@d("fenomeno-de-gibbs")
def _():
    V(-.6, 3.6, -1.6, 1.6); ln([-.6, 0, 0, pi, pi, 3.6], [-1, -1, 1, 1, -1, -1], 3, 3, s="--"); F(lambda x: sum(4 / pi * sin((2 * k + 1) * x) / (2 * k + 1) for k in range(12)), n=3000); L.ax.plot([.13, pi - .13], [1.16, 1.16], "o", ms=32, mfc="none", mec=PAL[1], mew=3.5, zorder=7)


@d("nucleo-de-dirichlet")
def _():
    V(-pi, pi, -4, 14.5); [F(lambda x: sin((n + .5) * x) / sin(x / 2), c=c, w=w, n=2400) for n, c, w in ((2, 5, 2.5), (4, 3, 2.8), (6, 0, 4.5))]


@d("teorema-de-fejer")
def _():
    V(-pi, pi, -1.5, 1.5); ln([-pi, 0, 0, pi], [-1, -1, 1, 1], 3, 3, s="--"); N = 11
    F(lambda x: sum(4 / pi * sin(k * x) / k for k in range(1, N, 2)), c=1, w=2, al=.6); F(lambda x: sum((1 - k / N) * 4 / pi * sin(k * x) / k for k in range(1, N, 2)))


@d("teorema-de-arzela-ascoli")
def _():
    V(0, 6, -1.6, 1.6); [F(lambda x: .9 * sin(x + .35 * k) * cos(.3 * x * (1 + .08 * k)) + .06 * k, c=(3, 4, 5, 1)[k % 4], w=2.2, al=.75) for k in range(9)]; F(lambda x: .9 * sin(x) * cos(.3 * x), w=6)


@d("teorema-de-stone-weierstrass", "teorema-de-aproximacion-de-weierstrass")
def _():
    V(0, 1, -.2, 1.25, (.1, .2)); f = lambda x: .55 + .4 * np.abs(((x * 3) % 1) - .5) * 2 - .3 * (x - .5) ** 2; X = lin(0, 1, 400)
    for n, c, w in ((3, 5, 2.4), (7, 3, 2.8), (15, 1, 3.4)): F(np.polynomial.chebyshev.Chebyshev.fit(X, f(X), n), c=c, w=w)
    F(f, w=5)


@d("teorema-grande-de-picard", "singularidad-esencial")
def _():
    dom(lambda z: exp(1 / z), .42); dot(0, 0, 2, 7)


@d("principio-del-modulo-maximo")
def _():
    ver(40, 30, .74); f = lambda u, v: .38 * abs((v * exp(1j * u)) ** 3 + .9 * (v * exp(1j * u)) + .5); sur(lambda u, v: (v * cos(u), v * sin(u), f(u, v) - .4), (0, tau), (.001, 1.1), porz((5, 3, 4, 0), -.4, .5), 1000, 700, malla=(24, 6)); tubo(1.1 * cos(T), 1.1 * sin(T), f(T, 1.1) - .4, .035, 1)


@d("teorema-de-rouche", "principio-del-argumento")
def _():
    dom(lambda z: (z - .4) * (z + .5j) * (z + .55 - .3j) / (z - 1.5), 1.2); circ(0, 0, .92, 2, 0, 5); [dot(*p, 2, 10, e=7) for p in ((.4, 0), (0, -.5), (-.55, .3))]


@d("desigualdad-de-sobolev")
def _():
    ver(40, 28, .7); graf(lambda x, y: 1.05 * exp(-2.5 * (x * x + y * y)) - .35, 1.35); [tubo(q * cos(T), q * sin(T), 0 * T - .35 + 1.05 * exp(-2.5 * q * q) + .01, .016, 7) for q in (.3, .55, .8)]


@d("teorema-de-lax-milgram")
def _():
    ver(40, 26, .62); graf(lambda x, y: .42 * (x * x + 1.4 * y * y + .5 * x * y) - .5, 1.2); esf(.09, 1, (0, 0, -.42))


@d("teorema-de-cauchy-kovalevskaya")
def _():
    ver(-62, 26, .7); f = lambda x, y: .28 * sin(3 * x + 1.5 * y) * (1 + .5 * y); graf(f, 1.3, r2=1); t = lin(-1.3, 1.3, 200); tubo(t, 0 * t - 1, f(t, -1) + .01, .045, 0)


@d("principio-de-incertidumbre")
def _():
    win(-3, 3, -1.5, 1.3); ejes(None, 0); ejes(None, -1.3); f = lambda x: 1.05 * exp(-x * x * 14); g = lambda x: -1.3 + .75 * exp(-x * x / 3); F(f); area(f, -3, 3, 0); F(g, c=3); area(g, -3, 3, 3, .35, -1.3); tx(1.2, .75, "$\\sigma_x$", 26, 0); tx(2.3, -.5, "$\\sigma_p$", 26, 3)


@d("teorema-de-gauss-lucas")
def _():
    cam(1.1); grid(.5, .1); r = [-1.0 - .5j, .9 - .65j, 1.05 + .45j, -.2 + .85j, -1.1 + .4j]; poly([(z.real, z.imag) for z in r], 3, .22, 3.5); [dot(z.real, z.imag, 0, 14) for z in r]; [dot(z.real, z.imag, 1, 12) for z in np.roots(np.polyder(np.poly(r)))]


@d("limite")
def _():
    V(-1, 3, -.4, 2.3); f = lambda x: 1 + .45 * (x - 1) + .25 * sin(2.4 * (x - 1)); e, q = .35, .34; rect(-1, 1 - e, 3, 1 + e, 3, .22, 0); rect(1 - q, -.4, 1 + q, 2.3, 1, .22, 0); F(f); dot(1, 1, 7, 13, e=0); tx(1, -.22, "$a$", 22, 1); tx(-.2, 1, "$L$", 24, 3); tx(1 + q + .15, .25, "$\\delta$", 22, 1); tx(2.75, 1 - e - .13, "$\\varepsilon$", 22, 3)


@d("espacio-de-hilbert")
def _():
    ver(32, 24, .78, 0, -.25); ejes3(1.15); s3arr((0, 0, 0), (.75, .7, .85), 1, .032); [s3seg(a, b, .012, 3) for a, b in (((.75, .7, .85), (.75, .7, 0)), ((.75, .7, 0), (.75, 0, 0)), ((.75, .7, 0), (0, .7, 0)), ((0, 0, 0), (.75, .7, 0)))]; s3arr((0, 0, 0), (-.4, .5, .95), 4, .025); tx(-1.0, .65, "$\\ell^2$", 36, 0)


@d("integral-de-lebesgue")
def _():
    V(-.2, 4.2, -.3, 2.5); f = lambda x: 1.15 + .95 * sin(1.6 * x) * cos(.4 * x); X = lin(0, 4, 900)
    for i in range(8): a = i * .28; L.ax.fill_between(X, a, a + .25, where=f(X) > a + .13, color=PAL[(3, 4, 5, 1)[i % 4]], alpha=.65, lw=0)
    F(f, 0, 4)


@d("funcion-gamma")
def _():
    V(-4.2, 4.4, -5, 6.5, (1, 1)); [F(sp.gamma, a + .002, b - .002, n=900) for a, b in ((0, 4.4), (-1, 0), (-2, -1), (-3, -2), (-4, -3))]; [dot(n, sp.gamma(n), 1, 10) for n in (1, 2, 3, 4)]


@d("convergencia-uniforme")
def _():
    V(0, 6, -1.6, 1.6); f = lambda x: sin(x) * .9; area(lambda x: f(x) + .3, 0, 6, 3, .28, lambda x: f(x) - .3); [F(lambda x: f(x) + s * .3, c=3, w=2, s="--") for s in (1, -1)]; F(lambda x: f(x) + .2 * sin(7 * x), c=1, w=3); F(f, w=4.5)


@d("convergencia-puntual")
def _():
    V(0, 1.05, -.15, 1.2, (.1, .2)); [F(lambda x: x ** n, 0, 1, c=(3, 4, 5, 1)[i % 4], w=2.8) for i, n in enumerate((1, 2, 4, 8, 16, 40))]; ln([0, 1], [0, 0], 0, 5.5); dot(1, 0, 7, 12, e=0); dot(1, 1, 0, 13)


@d("sucesion-de-funciones")
def _():
    V(-3, 3, -.3, 1.5); [F(lambda x: 1.25 * exp(-x ** 2 * n), c=(5, 3, 4, 1, 0)[i], w=3 + i * .4) for i, n in enumerate((.2, .6, 2, 7, 40))]


@d("espacio-dual")
def _():
    cam(1.05); [seg((-2, -1.1 + k * .32 + .5), (2, -1.1 + k * .32 - .5), c=3, w=2.5, a=.85) for k in range(-1, 9)]; arr((-.9, -.6), (.7, .55), 0, 6, hs=22); tx(.85, .72, "$v$", 28, 0); tx(1.15, -.78, "$\\varphi$", 32, 3)


@d("espacios-lp")
def _():
    cam(1.15); grid(.5, .1); ejes()
    for p, c in ((.5, 5), (1, 3), (2, 0), (4, 1), (60, 4)): t = lin(0, tau, 1200); ln(np.sign(cos(t)) * abs(cos(t)) ** (2 / p), np.sign(sin(t)) * abs(sin(t)) ** (2 / p), c, 4)
    tx(1.3, .85, "$L^{\\infty}$", 24, 4); tx(-1.3, .2, "$L^1$", 22, 3)


@d("norma")
def _():
    cam(1.1, .1, .1); grid(.5); ejes(); [circ(0, 0, r, 3, 0, 2, .6) for r in (.3, .6, .9)]; arr((0, 0), (.95, .72), 0, 6, hs=22); seg((.95, .72), (.95, 0), c=1, w=3, s=":"); seg((0, 0), (.95, 0), c=1, w=3); tx(.35, .55, "$\\|x\\|$", 28, 0)


@d("medida-de-lebesgue")
def _():
    cam(1.02); R = lambda t: .72 + .1 * sin(3 * t) + .07 * cos(5 * t); ok = lambda x, y: np.hypot(x * .72, y) < R(np.arctan2(y, x * .72)); h = .13
    for i in range(-9, 9):
        for j in range(-8, 8):
            q = [ok((i + a) * h, (j + b) * h) for a in (0, 1) for b in (0, 1)]
            if any(q): rect(i * h, j * h, i * h + h, j * h + h, 3 if all(q) else 1, .5, 1.2)
    ln(R(T) * cos(T) / .72, R(T) * sin(T), 0, 5)


@d("integral-de-riemann-stieltjes")
def _():
    V(0, 4, -.2, 2.4); F(lambda x: .35 * np.floor(x * 1.6) + .12 * x, c=3, w=3.5, n=4000); f = lambda x: 1.1 + .7 * sin(1.7 * x); F(f); [seg((k / 1.6, 0), (k / 1.6, f(k / 1.6)), c=1, w=6, a=.75) for k in range(1, 7)]; tx(3.6, 1.95, "$g$", 24, 3); tx(.45, 2, "$f$", 24, 0)


@d("integral-de-lebesgue-stieltjes")
def _():
    V(0, 4, -.2, 1.35); c = lambda x: np.interp(x, [0, .8, .8001, 1.6, 2.4, 2.4001, 3.2, 4], [0, .1, .4, .5, .62, .9, .96, 1]); F(c, w=5, n=3000); area(c, 0, 4, 0, .15); [arr((x, 0), (x, h), 1, 5) for x, h in ((.8, .3), (2.4, .28))]


@d("distribucion-o-funcion-generalizada")
def _():
    V(-2, 2, -.3, 1.6); f = lambda x: 1.1 * bump(x / 1.3); F(f, c=3); area(f, -1.3, 1.3, 3, .3); arr((.4, 0), (.4, 1.45), 1, 6, hs=22); dot(.4, f(np.array(.4)), 0, 13); tx(-1.35, .9, "$\\varphi$", 28, 3); tx(.78, 1.35, "$\\delta_a$", 26, 1)


@d("delta-de-dirac")
def _():
    V(-2, 2, -.3, 2.6); [F(lambda x: exp(-(x / s) ** 2) / s / sqrt(pi), c=c, w=2.8) for s, c in ((.9, 5), (.55, 3), (.35, 4), (.24, 1))]; arr((0, 0), (0, 2.5), 0, 7, hs=26)


@d("funcion-de-weierstrass")
def _():
    V(-2, 2, -2.2, 2.2); F(lambda x: sum(.5 ** k * cos(3 ** k * pi * x) for k in range(12)), w=2, n=9000)


@d("calculo-de-variaciones")
def _():
    cam(1.05); a, b = np.array([-1.25, .6]), np.array([1.25, -.45]); t = lin(0, 1, 300); p = a + t[:, None] * (b - a)
    for k, h in enumerate(lin(-.85, .75, 9)): ln(p[:, 0], p[:, 1] + h * sin(pi * t) * (1 + .3 * sin(3 * t)), (3, 4, 5)[k % 3], 2.2, .75)
    ln(p[:, 0], p[:, 1] - .25 * sin(pi * t), 0, 6); dot(*a, 1, 14); dot(*b, 1, 14)


@d("problema-del-subespacio-invariante")
def _():
    ver(35, 22, .75); sur(lambda u, v: (u, v, .35 * u - .15 * v), (-1.1, 1.1), (-1.1, 1.1), 3, 600, 600, .55, (8, 8)); s3arr((0, 0, 0), (.8, .3, .235), 0, .035); s3arr((0, 0, 0), (-.2, .85, -.2), 1, .035); s3arr((0, 0, 0), (.2, -.3, .95), 5, .03); tx(-1.2, .62, "$?$", 48, 0)


@d("teorema-del-valor-intermedio")
def _():
    V(-.2, 4, -.3, 2.4); f = lambda x: .35 + .45 * x + .35 * sin(2.2 * x); F(f); a, b, y = .4, 3.5, 1.2; x = lin(a, b, 3000); c = x[np.argmin(abs(f(x) - y))]; ln([-.2, 4], [y, y], 3, 3, s="--"); seg((c, 0), (c, y), c=1, w=3, s=":"); [dot(q, f(q), 0, 12, e=2) for q in (a, b)]; dot(c, y, 1, 14); tx(c, -.17, "$c$", 22, 1)


@d("teorema-de-bolzano")
def _():
    V(-.2, 4, -1.6, 1.6); f = lambda x: -1.15 + .7 * x + .25 * sin(3 * x); F(f); x = lin(0, 4, 4000); c = x[np.argmin(abs(f(x)))]; a, b = .4, 3.2; seg((a, 0), (a, f(a)), c=1, w=3, s=":"); seg((b, 0), (b, f(b)), c=4, w=3, s=":"); dot(a, f(a), 1, 13); dot(b, f(b), 4, 13); dot(c, 0, 2, 15); tx(a, .3, "$-$", 30, 1); tx(b, -.3, "$+$", 30, 4)


@d("teorema-de-weierstrass", "maximo-y-minimo")
def _():
    V(-.2, 4.2, -1.4, 1.6); f = lambda x: 1.05 * sin(1.7 * x) * (1 - .1 * x) + .05; F(f, .2, 4); x = lin(.2, 4, 4000); M, m = x[np.argmax(f(x))], x[np.argmin(f(x))]; tg(f, M, .5, 1); tg(f, m, .5, 3); tx(M, f(M) + .28, "máx", 17, 1); tx(m, f(m) - .25, "mín", 17, 3)


@d("teorema-de-rolle")
def _():
    V(-.2, 3.6, -.3, 2); f = lambda x: .5 + 1.05 * sin(pi * (x - .4) / 2.6) * (1 + .25 * (x - 1.7)); F(f, .4, 3.0); ln([-.2, 3.6], [.5, .5], 3, 2.5, s="--"); dot(.4, .5, 3, 13); dot(3, .5, 3, 13); x = lin(.4, 3, 4000); c = x[np.argmax(f(x))]; tg(f, c, .75, 1); tx(.9, 1.6, "$f'(c)=0$", 20, 1)


@d("regla-de-l-hopital")
def _():
    V(-1.8, 1.8, -1.4, 1.5); F(lambda x: sin(1.3 * x) * .9); F(lambda x: exp(.5 * x) - 1, c=3); seg((-1.2, -1.4), (1.2, 1.4), c=0, w=2, s="--"); seg((-1.8, -.9), (1.8, .9), c=3, w=2, s="--"); dot(0, 0, 1, 15); tx(1.3, -.8, "$\\frac{0}{0}$", 42)


@d("teorema-de-bolzano-weierstrass")
def _():
    V(0, 30, -1.6, 1.6, (5, .4)); r = np.random.default_rng(3); n = np.arange(1, 30); y = np.where(n % 3 == 0, .55 + 1.2 / n * (-1.0) ** n, r.uniform(-1.2, 1.2, 29)); ln([0, 30], [.55, .55], 1, 3, s="--"); ln(n[2::3], y[2::3], 0, 2.5); [dot(a, b, 0 if a % 3 == 0 else 6, 11 if a % 3 == 0 else 7) for a, b in zip(n, y)]; ln([0, 30], [1.4, 1.4], 2, 2, .6); ln([0, 30], [-1.4, -1.4], 2, 2, .6)


@d("subsucesion")
def _():
    V(0, 20, -1.5, 1.5, (2, .5)); n = np.arange(1, 20); y = (-1.0) ** n * (1 - .6 / n); [dot(a, b, 0 if a % 2 == 0 else 6, 12 if a % 2 == 0 else 8) for a, b in zip(n, y)]; ln(n[1::2], y[1::2], 0, 3); ln([0, 20], [1, 1], 1, 2.5, s="--")


@d("teorema-de-green")
def _():
    cam(1.05); x, y = 1.15 * cos(T) + .1 * cos(2 * T), .78 * sin(T) + .08 * sin(3 * T); poly(np.c_[x, y], 3, .2, 5, 0)
    for i in np.arange(-.9, 1, .3):
        for j in np.arange(-.6, .7, .3):
            if (i / 1.02) ** 2 + (j / .66) ** 2 < .8: arc(i, j, .085, .3, 5.4, 4, 2); q = i + .085 * cos(5.4), j + .085 * sin(5.4); arr((q[0] - .02, q[1] - .02), q, 4, 2, hs=8)
    [arr((x[k], y[k]), (x[k + 4], y[k + 4]), 0, 5, hs=22) for k in (20, 100, 180, 260)]


@d("teorema-de-stokes")
def _():
    ver(35, 28, .85, 0, -.3); z = lambda v: .75 * (1 - v * v); sur(lambda u, v: (v * cos(u), v * sin(u), z(v)), (0, tau), (.001, 1), 3, 900, 500, malla=(20, 6)); tubo(cos(T), sin(T), 0 * T, .045, 0); [s3arr((v * cos(u), v * sin(u), z(v)), (v * cos(u) * 1.35, v * sin(u) * 1.35, z(v) + .33), 1, .02) for v in (.05, .6) for u in (lin(0, tau, 6)[:-1] if v > .1 else [0])]


@d("teorema-de-la-divergencia")
def _():
    ver(35, 22, .66); esf(.85, 3, malla=(16, 10)); [s3arr(p * .86, p * 1.4, 0, .025) for p in solidos(20)]


@d("teorema-de-fubini")
def _():
    ver(-50, 28, .72); f = lambda x, y: .55 + .3 * cos(1.8 * x) * cos(1.5 * y); graf(lambda x, y: f(x, y) - .4, 1.1, a=.5)
    for y, c in ((-.7, 0), (-.1, 1), (.5, 4)): sur(lambda u, v: (u, 0 * u + y, -.4 + v * f(u, y)), (-1.1, 1.1), (0, 1), c, 500, 300)


@d("teorema-de-la-convergencia-dominada")
def _():
    V(-3.5, 3.5, -.3, 1.6); g = lambda x: 1.4 / (1 + .5 * x * x); F(g, c=1, w=3.5, s="--"); area(g, -3.5, 3.5, 1, .12); [F(lambda x: g(x) * (.75 + .2 * sin(n * x) / sqrt(q)), c=c, w=2.2, al=.85) for n, q, c in ((2, 1, 5), (5, 2, 3), (9, 5, 4))]; F(lambda x: g(x) * .75); tx(1.6, 1.15, "$g$", 28, 1)


@d("teorema-de-la-convergencia-monotona")
def _():
    V(-3, 3, -.2, 1.6); f = lambda x: 1.4 * exp(-x * x / 2)
    for h, c in ((.25, 5), (.5, 3), (.8, 4), (1.1, 1)): F(lambda x: np.minimum(f(x), h), c=c, w=2.8); area(lambda x: np.minimum(f(x), h), -3, 3, c, .18)
    F(f)


@d("lema-de-fatou")
def _():
    V(-3.5, 6.5, -.2, 1.4)
    for m, c in ((-2, 0), (.6, 3), (3.2, 4)): F(lambda x: 1.1 * bump((x - m) / 1.1), c=c, w=3); area(lambda x: 1.1 * bump((x - m) / 1.1), m - 1.1, m + 1.1, c, .3)
    arr((4.5, .55), (6.2, .55), 1, 5, hs=20)


@d("formula-de-de-moivre")
def _():
    cam(1.2); grid(.5, .1); ejes(); circ(0, 0, 1, 3, 0, 2.5)
    for k in range(1, 6): a = .5 * k; arr((0, 0), (cos(a), sin(a)), (0, 1, 4, 5, 3)[k - 1], 4.5); tx(1.15 * cos(a), 1.12 * sin(a), "$z$" if k == 1 else f"$z^{k}$", 19)


@d("formula-de-euler")
def _():
    ver(-55, 20, .62); t = lin(0, 4 * pi, 900); x = t / tau * 1.5 - 1.5; tubo(x, .55 * cos(t), .55 * sin(t), .045, 0); tubo(x, .55 * cos(t), 0 * t - 1.0, .022, 3); tubo(x, 0 * t + 1.1, .55 * sin(t), .022, 1); s3arr((-1.7, 0, 0), (1.85, 0, 0), 2, .016)


@d("formula-de-stirling")
def _():
    V(0, 5.5, -10, 125, (1, 20)); F(lambda x: sqrt(tau * x) * (x / np.e) ** x); [(seg((k, 0), (k, sp.factorial(k)), c=3, w=9, a=.8), dot(k, sp.factorial(k), 1, 11)) for k in range(6)]; tx(1.7, 85, "$n!$", 44)


@d("desigualdad-de-cauchy-schwarz")
def _():
    cam(1.0); u, v = np.array([1.75, .25]), np.array([.95, 1.2]); p = u * (u @ v) / (u @ u); o = np.array([-.9, -.65]); arr(o, o + u, 3, 6, hs=22); arr(o, o + v, 0, 6, hs=22); seg(o + v, o + p, c=2, w=3, s=":"); seg(o, o + p, c=1, w=9, a=.8); recto(o + p, o, o + v, .1); ang(o, o + u, o + v, .3, 4); tx(.95, -.3, "$u$", 28, 3); tx(-.15, .65, "$v$", 28, 0)


@d("desigualdad-de-jensen")
def _():
    V(-2, 2.2, -.4, 2.6); f = lambda x: .5 * x * x + .25; a, b = -1.5, 1.9; F(f); seg((a, f(a)), (b, f(b)), c=3, w=4); m = .35; y = f(a) + (f(b) - f(a)) * (m - a) / (b - a); seg((m, f(m)), (m, y), c=1, w=4); [dot(*q, c, 12) for q, c in (((a, f(a)), 3), ((b, f(b)), 3), ((m, f(m)), 0), ((m, y), 1))]


@d("funcion-convexa")
def _():
    V(-2, 2, -.3, 2.6); f = lambda x: .55 * x * x + .2; area(lambda x: 0 * x + 3, -2, 2, 3, .25, f); F(f, w=5.5); [seg((a, f(a)), (b, f(b)), c=1, w=2.8) for a, b in ((-1.8, .6), (-1, 1.5), (-.4, 1.9))]


@d("teorema-de-picard-lindelof", "problema-de-valor-inicial")
def _():
    win(-3, 3, -1.9, 1.9); f = lambda x, y: sin(x) - .5 * y; flechas(lambda x, y: 1, f, 17, 3, 1.8); h = .01; X = np.arange(0, 3, h); y, z = [.9], [.9]; [y.append(y[-1] + h * f(x, y[-1])) for x in X[:-1]]; [z.append(z[-1] - h * f(-x, z[-1])) for x in X[:-1]]; ln(np.r_[-X[::-1], X], np.r_[z[::-1], y], 0, 5.5); dot(0, .9, 1, 15)


@d("ecuacion-diferencial")
def _():
    win(-3, 3, -1.9, 1.9); flechas(lambda x, y: 1, lambda x, y: x - y * .9, 19, 6, 1.8); x = lin(-3, 3, 400); [ln(x, (c * exp(-.9 * x) + x / .9 - 1 / .81), k, 3.8) for c, k in ((-.4, 3), (-.1, 4), (.1, 5), (.5, 0), (1.6, 1))]


@d("teorema-de-peano")
def _():
    win(-2, 2, -1.6, 1.6); flechas(lambda x, y: 1, lambda x, y: 2 * sqrt(abs(y)), 17, 6, 1.8); x = lin(-2, 2, 800); [ln(x, np.maximum(x - a, 0) ** 2, c, 4) for a, c in ((0, 0), (.3, 1), (.6, 3), (.9, 4))]; dot(0, 0, 2, 14)


@d("teorema-de-radon-nikodym")
def _():
    V(0, 4, -.2, 2.2); f = lambda x: 1 + .75 * sin(1.7 * x + .4); X = lin(0, 4, 41)
    for i in range(40): rect(X[i], 0, X[i + 1], f(X[i] + .05), mix(3, 1, f(X[i]) / 1.8), .85, 0)
    F(f, c=2, w=4); tx(2.75, 1.5, "$\\frac{d\\nu}{d\\mu}$", 36, 0)


@d("criterio-m-de-weierstrass")
def _():
    V(-pi, pi, -1.8, 1.8); [F(lambda x: s * 0 * x + s * 1.6, c=1, w=3, s="--") for s in (1, -1)]; [F(lambda x: sum(sin(k * k * x) / k ** 2 for k in range(1, n)), c=c, w=w, n=3000) for n, c, w in ((2, 5, 2.4), (3, 3, 2.4), (15, 0, 3.5))]


@d("teorema-de-dini")
def _():
    V(-2, 2, -.2, 2); [F(lambda x: sqrt(x * x + 1 / n), c=c, w=3) for n, c in ((1, 5), (2.2, 3), (6, 4), (25, 1))]; F(abs, w=5.5)


@d("teorema-de-reordenacion-de-riemann")
def _():
    V(0, 60, -.3, 1.9, (10, .25)); s, p, q, Y, C = 0, 1, 2, [0], []
    for _ in range(60):
        if s <= 1.3: s += 1 / p; p += 2; C.append(4)
        else: s -= 1 / q; q += 2; C.append(1)
        Y.append(s)
    ln([0, 60], [1.3, 1.3], 0, 3.5, s="--"); [seg((i, Y[i]), (i + 1, Y[i + 1]), c=C[i], w=3.5) for i in range(60)]


@d("teorema-de-la-funcion-implicita")
def _():
    cam(1.25); grid(.5); ejes(); impl(lambda x, y: x ** 3 + y ** 3 - 2.2 * x * y, 3, 4.5); rect(.35, .75, 1.0, 1.3, 1, .2, 3); x = lin(.35, 1.0, 50); y = [max(r.real for r in np.roots([1, 0, -2.2 * q, q ** 3]) if abs(r.imag) < 1e-6) for q in x]; ln(x, y, 0, 8)


@d("lema-de-schwarz")
def _():
    cam(1.08); circ(0, 0, .95, 3, .18, 4.5); [(lambda w: ln(w.real, w.imag, c, 3.5))(q * exp(1j * T) * (.45 + .5 * q * exp(1j * T))) for q, c in ((.95, 0), (.7, 1), (.45, 4))]; dot(0, 0, 2, 11); tx(1.25, .6, "$\\mathbb{D}$", 34, 3)


@d("principio-de-identidad", "continuacion-analitica")
def _():
    dom(lambda z: sin(2.2 * z) + .2, 1.1, rad=0); C = [(-1.1, .1, .42), (-.6, -.1, .45), (-.05, .05, .5), (.5, -.1, .45), (1.02, .1, .45)]; [circ(x, y, r, 2, .13, 3.5) for x, y, r in C]; [dot(x, y, 7, 8) for x, y, _ in C]; ln([c[0] for c in C], [c[1] for c in C], 7, 2.5)


@d("ecuaciones-de-cauchy-riemann")
def _():
    cam(1.1); niveles(lambda x, y: x * x - y * y, lv=lin(-1.8, 1.8, 13), cs=(0, 1), w=2.4, relleno=0); niveles(lambda x, y: 2 * x * y, lv=lin(-1.8, 1.8, 13), cs=(3, 4), w=2.4, relleno=0)


@d("desigualdad-de-holder")
def _():
    V(0, 1.9, -.12, 2.1, (.25, .25)); f = lambda x: x ** 1.6; a, b = 1.2, 1.75; y = lin(0, b, 200); area(f, 0, a, 3, .6); L.ax.fill_betweenx(y, 0, y ** (1 / 1.6), color=PAL[1], alpha=.55, lw=0); F(f, 0, 1.9, w=5); rect(0, 0, a, b, 2, 0, 3.5); tx(1.45, .6, "$fg$", 30)


@d("desigualdad-de-young")
def _():
    V(0, 1.9, -.12, 1.9, (.25, .25)); f = lambda x: x ** 1.4; a, b = 1.45, 1.05; y = lin(0, b, 200); area(f, 0, a, 3, .6); L.ax.fill_betweenx(y, 0, y ** (1 / 1.4), color=PAL[1], alpha=.55, lw=0); F(f, 0, 1.9, w=5); rect(0, 0, a, b, 2, 0, 3.5); tx(1.05, .4, "$\\frac{a^p}{p}$", 26); tx(.3, .75, "$\\frac{b^q}{q}$", 26)


@d("desigualdad-de-minkowski")
def _():
    cam(1.0); o = np.array([-.9, -.6]); u, v = np.array([1.2, .25]), np.array([.65, .95]); arr(o, o + u, 3, 5.5); arr(o + u, o + u + v, 1, 5.5); arr(o, o + u + v, 0, 6); t = lin(0, tau, 600); [ln(o[0] + k * np.sign(cos(t)) * abs(cos(t)) ** .5, o[1] + k * np.sign(sin(t)) * abs(sin(t)) ** .5, 2, 1.8, .4) for k in (.4, .8, 1.2, 1.6, 2)]; tx(-.1, -.68, "$f$", 26, 3); tx(.85, .1, "$g$", 26, 1); tx(-.2, .4, "$f+g$", 24, 0)


@d("desigualdad-de-bessel", "teorema-de-la-proyeccion", "proyeccion-ortogonal")
def _():
    ver(32, 22, .85, 0, -.25); sur(lambda u, v: (u, v, 0 * u), (-1.1, 1.1), (-1.1, 1.1), 3, 600, 600, .5, (8, 8)); s3arr((0, 0, 0), (-.35, .75, .95), 0, .035); s3arr((0, 0, 0), (-.35, .75, .02), 1, .035); s3seg((-.35, .75, .95), (-.35, .75, 0), .016, 2); X, Y = p3(-.35, .95, .95); tx(X + .05, Y, "$x$", 30, 0); X, Y = p3(-.35, .95, 0); tx(X + .1, Y, "$Px$", 26, 1)


@d("identidad-del-paralelogramo")
def _():
    cam(1.0); o, u, v = np.array([-1.05, -.6]), np.array([1.35, .15]), np.array([.65, 1.05]); poly([o, o + u, o + u + v, o + v], 3, .22, 4.5); arr(o, o + u + v, 0, 5.5); arr(o + v, o + u, 1, 5.5); tx(-.3, -.72, "$x$", 28, 3); tx(-.95, .05, "$y$", 28, 3); tx(.4, .62, "$x+y$", 20, 0, rot=32); tx(.38, -.22, "$x-y$", 18, 1)


@d("teorema-de-convolucion", "convolucion")
def _():
    V(-2.2, 2.6, -.25, 1.35); c = lambda a: (lambda x: np.where(abs(x - a) < .5, 1, 0)); F(c(0), c=3, w=3.5); F(c(.7), c=1, w=3.5); area(c(0), .2, .5, 2, .6); F(lambda x: np.maximum(1 - abs(x), 0), w=5.5); dot(.7, .3, 0, 14)


@d("teorema-de-lusin")
def _():
    V(0, 4, -1.4, 1.5); f = lambda x: np.where(x < 1.3, .5 + .3 * sin(3 * x), np.where(x < 2.6, -.5 + .2 * x, 1.0 - .25 * (x - 2.6) ** 2)); F(f, 0, 1.29); F(f, 1.31, 2.59); F(f, 2.61, 4)
    for a in (1.3, 2.6): rect(a - .12, -1.4, a + .12, 1.5, 1, .35, 0); ln([a - .12, a + .12], [f(np.array(a - .12)), f(np.array(a + .12))], 4, 4.5)


@d("teorema-de-egorov")
def _():
    V(0, 1.05, -.12, 1.15, (.1, .2)); [F(lambda x: x ** n, 0, 1, c=(3, 4, 5, 1)[i % 4], w=2.8) for i, n in enumerate((2, 4, 8, 16, 40))]; rect(.84, -.12, 1.0, 1.15, 1, .4, 2.5); ln([0, .84], [0, 0], 0, 7); tx(.92, 1.02, "$\\varepsilon$", 24)


@d("teorema-de-diferenciacion-de-lebesgue")
def _():
    V(-.2, 4, -.2, 2.2); f = lambda x: 1.1 + .6 * sin(1.8 * x); [rect(2 - r, 0, 2 + r, f(lin(2 - r, 2 + r, 99)).mean(), c, .35, 2.4) for r, c in ((1.4, 5), (.9, 3), (.5, 4), (.2, 1))]; F(f); dot(2, f(2), 2, 14)


@d("desigualdad-de-gronwall")
def _():
    V(0, 3, -.2, 4.2, (.5, .5)); b = lambda x: .5 * exp(.68 * x); F(b, c=1, w=4, s="--"); area(b, 0, 3, 1, .15); F(lambda x: .5 + .42 * x * (1 + .25 * sin(4 * x)) + .05 * x ** 2); tx(1.6, 2.6, "$Ce^{Kt}$", 28, 1); tx(2.5, 1.05, "$u(t)$", 24, 0)


@d("desigualdad-de-poincare")
def _():
    ver(40, 28, .72); z = lambda u, v: .6 * (1 - v * v) * (1 + .35 * v * sin(3 * u)); sur(lambda u, v: (v * cos(u) * 1.2, v * sin(u) * 1.2, z(u, v) - .2), (0, tau), (.001, 1), porz((5, 3, 4, 0), -.2, .45), 900, 500, malla=(20, 6)); tubo(1.2 * cos(T), 1.2 * sin(T), 0 * T - .2, .035, 1)
