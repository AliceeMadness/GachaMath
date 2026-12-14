"""Matemáticos de los que no hay retrato libre: se dibuja aquello por lo que se les recuerda.

Estas láminas son más altas (560x536): con cam(1) se ve x en [-1,3, 1,3] e y en [-1,24, 1,24]."""
from math import comb, factorial
from scipy.integrate import solve_ivp

from escenas import *
from algebra import CG, flecha, tabla
from azar import RNG
from discreta import completo, dirig, lado, nodo
from geometria2 import S, bola, cur, gran, hgeo, impl3, pliega
from numeros import ell, ficha
from topologia import nudo, ocho, trebol

T = lin(0, tau, 500)


# ---------------------------------------------------------------- geometría y topología

@d("maryam-mirzajani")
def _():
    ver(20, 48, .92); F_ = lambda x, y, z: ((x + 1) * x * x * (x - 1) * 1.0 + y * y) ** 2 + z * z - .022
    def c(P): x, y = P[:, 0], P[:, 1]; C = rampa((x + 1.1) / 2.2, (3, 5, 1)); m = (np.abs(x) < .022) | ((np.abs(y) < .022) & (np.abs(x) > .55)); C[m] = rgb(0); return C
    impl3(F_, 1.3, c, pasos=380)


@d("hipatia")
def _():
    ver(28, 16, .78, 0, .0); sur(lambda u, v: (v * cos(u) * .62, v * sin(u) * .62, v), (0, tau), (-1.15, 1.15), 3, a=.55, malla=(16, 8), cm=2); k = .6; a = T; q = .62; r = .35 / (1 / q - k * cos(a)) * 1.0
    v = .62 / (1 - .62 * .75 * cos(a)); cur(np.c_[v * .62 * cos(a), v * .62 * sin(a), v * 1.0], .03, 0); cara([(-.95, -.85, .62 - .75 * .95), (.95, -.85, .62 + .75 * .95), (.95, .85, .62 + .75 * .95), (-.95, .85, .62 - .75 * .95)], 1, .4, 2, .014); v = -.75; cur(np.c_[v * .62 * cos(a), v * .62 * sin(a), v + 0 * a], .028, 4)


@d("menelao-de-alejandria")
def _():
    ver(38, 30, .98); esf(1, "#2c4fa0", malla=(24, 12)); A, B, C = S(.35, .2), S(1.5, -.05), S(1.35, 1.35); [cur(gran(p, q, 90, 1.012), .028, 0) for p, q in ((A, B), (B, C), (C, A))]; D_ = gran(A, B, 81)[38]; E = gran(A, C, 81)[58]; n = np.cross(D_, E); m = np.cross(B, C); X = np.cross(n, m); X = X / np.linalg.norm(X); X = X if X @ C > 0 else -X; cur(gran(D_, X, 140, 1.012), .024, 1); cur(gran(C, X, 90, 1.012), .02, 2); [bola(p * 1.02, .05, 2) for p in (A, B, C)]; [bola(p * 1.02, .05, 1) for p in (D_, E, X)]


@d("papo-de-alejandria")
def _():
    cam(1); f = lambda x: .62 + .16 * x; g = lambda x: -.62 - .12 * x; X, Y = (-1.02, -.2, .95), (-.95, .05, 1.0); A = [np.array((x, f(x))) for x in X]; B = [np.array((x, g(x))) for x in Y]; seg((-1.4, f(-1.4)), (1.4, f(1.4)), c=2, w=4); seg((-1.4, g(-1.4)), (1.4, g(1.4)), c=2, w=4); P = []
    for (i, j), c in zip(((0, 1), (0, 2), (1, 2)), (3, 4, 5)): seg(A[i], B[j], c=c, w=3.5); seg(A[j], B[i], c=c, w=3.5); u, v = B[j] - A[i], B[i] - A[j]; t = np.linalg.solve(np.array([u, -v]).T, A[j] - A[i])[0]; P.append(A[i] + t * u)
    d_ = P[2] - P[0]; seg(P[0] - d_, P[2] + d_, c=0, w=7); [dot(*p, 2, 20, e=7) for p in A + B]; [dot(*p, 1, 26, e=2) for p in P]


@d("giovanni-ceva")
def _():
    cam(1, 0, .1); A, B, C = np.array((-.25, 1.1)), np.array((-1.15, -.75)), np.array((1.15, -.75)); poly([A, B, C], 3, .18, 6); G = .4 * A + .28 * B + .32 * C; k = [(.28 * B + .32 * C) / .6, (.4 * A + .32 * C) / .72, (.4 * A + .28 * B) / .68]; [seg(p, q, c=c, w=5) for p, q, c in zip((A, B, C), k, (0, 1, 4))]; [dot(*q, c, 21, e=2) for q, c in zip(k, (0, 1, 4))]; [dot(*p, 2, 21, e=7) for p in (A, B, C)]; dot(*G, 2, 30, e=0)


@d("eudoxo-de-cnido")
def _():
    cam(1); [poly(aro(n, 1.08), c, .22, 4) for n, c in ((4, 1), (8, 5), (16, 3))]; circ(0, 0, 1.08, 0, 0, 7)


@d("gilles-de-roberval")
def _():
    cam(1, 0, .0); r = .39; X = lambda t: (r * (t - sin(t)) - pi * r, r * (1 - cos(t)) - .55); t = T; x, y = X(t); poly(np.c_[x, y], 0, .28, 0); seg((-1.4, -.55), (1.4, -.55), c=2, w=4); ln(x, y, 0, 7.5); a = 2.25; c = (r * a - pi * r, r - .55); circ(*c, r, 3, .3, 5); p = X(a); seg(c, p, c=2, w=4); dot(*c, 2, 13); dot(*p, 1, 26, e=2); [arc(r * b - pi * r, r - .55, r, 0, tau, 3, 1.5, a=.35) for b in (3.3, 4.4, 5.4)]


@d("jean-frederic-frenet")
def _():
    ver(-55, 24, .68, 0, -.02); g = lambda t: np.array([.85 * cos(t), .85 * sin(t), .2 * t - 1.05]); t = lin(-1.0, 11.2, 900); cur(g(t).T, .035, 3)
    for a in (2.35, 6.9, 10.4): e = 1e-3; T_ = g(a + e) - g(a - e); T_ /= np.linalg.norm(T_); N = np.array([-cos(a), -sin(a), 0]); B = np.cross(T_, N); p = g(a); [s3arr(p, p + .62 * v, c, .026) for v, c in ((T_, 0), (N, 1), (B, 4))]; bola(p, .06, 2)


@d("elie-cartan")
def _():
    cam(1); r = [(cos(k * pi / 3), sin(k * pi / 3)) for k in range(6)]; l = [(sqrt(3) * cos(pi / 6 + k * pi / 3), sqrt(3) * sin(pi / 6 + k * pi / 3)) for k in range(6)]; s = .64; poly([(s * x, s * y) for x, y in l], 5, .12, 2.5); poly([(s * x, s * y) for x, y in r], 3, .18, 2.5); [arr((0, 0), (s * x, s * y), 0, 6.5, hs=26) for x, y in r]; [arr((0, 0), (s * x, s * y), 1, 6.5, hs=26) for x, y in l]; dot(0, 0, 2, 24, e=7)


@d("james-waddell-alexander")
def _(): ver(0, 90, .82); nudo(trebol(), r=.15, c=3, dos=1)


@d("solomon-lefschetz")
def _():
    ver(28, 14, .74, 0, 0); sur(lambda u, v: (.95 * cos(u) * np.cosh(.0 * v), .95 * sin(u), v), (0, tau), (-1.15, -1.1), 6, a=.2, malla=None); R = lambda z: .16 + .5 * np.abs(z) ** 1.0
    sur(lambda u, v: (np.sqrt(v * v + .0008) * .75 * cos(u), np.sqrt(v * v + .0008) * .75 * sin(u), v), (0, tau), (-1.15, 1.15), porz((3, 5, 1), -1.1, 1.1), malla=(16, 12), cm=2); [cur(np.c_[abs(z) * .76 * cos(T), abs(z) * .76 * sin(T), z + 0 * T], .028, 0) for z in (-1.1, -.7, -.35, .35, .7, 1.1)]; bola((0, 0, 0), .1, 2)


@d("witold-hurewicz")
def _():
    ver(30, 22, .84); toro(.98, .42, 3, malla=(24, 12)); P = lambda u, v, r=.455: np.array([(.98 + r * cos(v)) * cos(u), (.98 + r * cos(v)) * sin(u), r * sin(v)]).T; cur(P(.75 + 0 * T, T), .04, 0); cur(P(T, .95 + 0 * T), .04, 1); bola(P(np.array([.75]), np.array([.95]))[0], .085, 2)


@d("georges-de-rham")
def _():
    cam(1.0); X, Y = pix(1.28); campo(lambda x, y: -y / (x * x + y * y + .02), lambda x, y: x / (x * x + y * y + .02), 3, 1.5, 2.6); circ(0, 0, .3, 7, 1, 5, e=2, z=6); r = .82 + .1 * cos(3 * T); ln(r * cos(T), r * sin(T), 0, 8, z=5); a = 1.15; tx(0, 0, "$\\oint$", 44, 2, z=9)


@d("serguei-novikov")
def _():
    ver(24, 26, .86); R, r = .95, .46; sur(lambda u, v: ((R + r * cos(v)) * cos(u), (R + r * cos(v)) * sin(u), r * sin(v)), (.35, tau * .83), (0, tau), 3, a=.28, malla=(16, 10)); f = lambda s: 1.0 * s
    for k, u0 in enumerate(np.arange(.5, tau * .82, .52)): sur(lambda s, v, u0=u0: (((R + s * r * cos(v)) * cos(u0 + .75 * s ** 4)), ((R + s * r * cos(v)) * sin(u0 + .75 * s ** 4)), s * r * sin(v)), (0, .93), (0, tau), CG[k % 5], 360, 360, malla=None)


@d("wang-zhenyi")
def _():
    r = np.random.default_rng(3); cam(1.14, .1); [dot(r.uniform(-1.4, 1.6), r.uniform(-1.42, 1.42), 2, r.uniform(1, 4), a=.8) for _ in range(120)]; y = .12; S_ = (-1.02, .0); circ(*S_, .62, 0, 1, 0, z=3); [circ(*S_, .62 + .07 * k, 0, .12, 0, z=2) for k in range(1, 5)]
    poly([(.16, .2), (.16, -.2), (.98, -.05), (.98, .05)], 7, .75, 0, z=3); poly([(.16, .2), (.16, -.2), (1.5, -.95), (1.5, .95)], 7, .3, 0, z=3); circ(.16, 0, .2, 6, 1, 3, e=2, z=5); circ(1.0, 0, .36, 3, 1, 4, e=2, z=4); conj(.93, 0, .05, .09, 7, .9, 0); [seg((S_[0] + .61, s * .1), (.16, s * .2), c=2, w=2, s="--", z=4) for s in (1, -1)]; circ(1.0, 0, .62, 2, 0, 1.5, .5); arc(1, 0, .84, 1.9, 4.4, 2, 1.5, s=":")


@d("alicia-boole-stott")
def _():
    from itertools import product; ver(22, 18, 1.0); V4 = [np.array(p, float) for p in product((-1, 1), repeat=4)] + [2 * s * e for e in np.eye(4) for s in (1, -1)]; a = .42; R = np.eye(4); R[0, 0] = R[3, 3] = cos(a); R[0, 3], R[3, 0] = -sin(a), sin(a); b = .3; Q = np.eye(4); Q[1, 1] = Q[2, 2] = cos(b); Q[1, 2], Q[2, 1] = -sin(b), sin(b); W = [Q @ R @ v for v in V4]; P = [v[:3] * 1.72 / (3.6 - v[3]) for v in W]
    for i in range(24):
        for j in range(i):
            if abs(np.linalg.norm(V4[i] - V4[j]) - 2) < 1e-6: s3seg(P[i], P[j], .02, int([3, 5, 1, 0][min(3, max(0, int((W[i][3] + W[j][3] + 4) / 2)))]))
    [bola(p, .05, 2) for p in P]


@d("marjorie-rice")
def _():
    # Teselado pentagonal de El Cairo: en cada casilla, un segmento central y cuatro brazos hasta las esquinas;
    # cada pentágono es un trapecio de una casilla más el triángulo de la vecina.
    cam(1.0); c = (0, 3, 1, 4); A = .44; h = A * .366
    for i in range(-3, 4):
        for j in range(-3, 4):
            o = np.array((2 * A * i, 2 * A * j)); hz = (i + j) % 2 == 0; u, v = np.eye(2) if hz else np.eye(2)[::-1]; q = lambda a, b: o + A * a * u + A * b * v
            for k, s in enumerate((1, -1)): poly([o + h * u, o - h * u, q(-1, s), q(1, s)], c[k + (0 if hz else 2)], .95, 0); poly([o + h * s * u, q(s, 1), q(s, -1)], c[1 - k + (2 if hz else 0)], .95, 0)
            seg(o + h * u, o - h * u, c=7, w=4.5); [seg(o + a * h * u, q(a, b), c=7, w=4.5) for a in (1, -1) for b in (1, -1)]


@d("miguel-de-guzman")
def _():
    cam(1.0); P = [(0, 1.0), (-1.1, -.75), (.9, -.95)]; A, B, C = map(np.array, P); r = .5; poly([A, B, C], 3, .15, 5)
    for k, c in enumerate((0, 1, 4, 5, 2, 3)): pass
    a, b, cc = np.linalg.norm(B - C), np.linalg.norm(A - C), np.linalg.norm(A - B); I = (a * A + b * B + cc * C) / (a + b + cc); s = (a + b + cc) / 2; R = sqrt((s - a) * (s - b) * (s - cc) / s); circ(*I, R, 0, .35, 6)
    for V_, l in zip((A, B, C), (a, b, cc)):
        q = V_; ro = R; d_ = np.linalg.norm(I - V_); sn = R / d_
        for k in range(5): ro2 = ro * (1 - sn) / (1 + sn); d_ -= ro + ro2; ro = ro2; circ(*(V_ + (I - V_) / np.linalg.norm(I - V_) * d_), ro, CG[(k + 1) % 5], .55, 4)


@d("pedro-puig-adam")
def _():
    cam(1.0); r = .3; D_ = 1.0
    poly([(-1.0, -.9), (1.0, -.9), (-1.0, .6)], 0, .85, 5, 2); poly([(1.0, -.9), (1.0, .6), (-1.0, .6)], 3, .55, 5, 2); n = 7; [seg((-1.0 + 2 * k / n, -.9), (-1.0 + 2 * k / n, -.9 + .07), c=7, w=3, z=6) for k in range(1, n)]; s = .42; poly([(1.0 - .16, -.9), (1.0 - .16, -.9 + .16), (1.0, -.9 + .16)], 2, 0, 3, 2); tx(-.42, -.38, "½", 54, 7); tx(.45, .12, "½", 54, 2); seg((-1.0, .85), (1.0, .85), c=1, w=5); [dot(x, .85, 1, 17, e=2) for x in (-1.0, 1.0)]; tx(0, 1.03, "$b$", 36, 1)


# ---------------------------------------------------------------- números

@d("diofanto")
def _():
    cam(1.0); s = .18; o = np.array((-.42, -.42)); a, b = np.array((3 * s, 0)), np.array((0, 4 * s)); s = .2; O = np.array((-.2, -.35)); rect(O[0], O[1] - 3 * s, O[0] + 3 * s, O[1], 3, .7, 4, e=2); rect(O[0] - 4 * s, O[1], O[0], O[1] + 4 * s, 1, .7, 4, e=2); P, Q = O + (3 * s, 0), O + (0, 4 * s); n = np.array((4 * s, 3 * s)); poly([P, Q, Q + n, P + n], 0, .75, 4, 2); poly([O, P, Q], 2, .9, 4, 7); [tx(*p, t, 46, 7, b=True) for p, t in ((O + (1.5 * s, -1.5 * s), "9"), (O + (-2 * s, 2 * s), "16"), ((P + Q + n) / 2, "25"))]


@d("brahmagupta")
def _():
    cam(1.0); t = T; ln(.62 * cos(t), .88 * sin(t), 0, 34); ln(.62 * cos(t), .88 * sin(t), 2, 3, .8); [tx(x, y, t, 34, c, a=.95) for x, y, t, c in ((-1.05, .8, "−3", 1), (-1.05, .0, "−2", 1), (-1.05, -.8, "−1", 1), (1.05, .8, "+3", 4), (1.05, 0, "+2", 4), (1.05, -.8, "+1", 4))]


@d("madhava-de-sangamagrama")
def _():
    s = np.cumsum([4 * (-1) ** k / (2 * k + 1) for k in range(16)]); V(-.6, 15.6, 2.45, 4.25, 0, None); seg((-.6, pi), (15.6, pi), c=0, w=6); [seg((k, s[k]), (k + 1, s[k + 1]), c=3 if k % 2 == 0 else 1, w=4) for k in range(15)]; [dot(k, v, 3 if k % 2 else 1, 16, e=2) for k, v in enumerate(s)]; tx(13.8, 3.4, "$\\pi$", 64, 0); tx(9.8, 4.0, "$4-\\frac{4}{3}+\\frac{4}{5}-\\cdots$", 34)


@d("qin-jiushao")
def _():
    cam(1.0); R = ((3, 2, 0, .95), (5, 3, 3, .68), (7, 2, 1, .4))
    for m, r, c, q in R:
        ln(q * cos(T), q * sin(T), c, 5, .8)
        for k in range(m): a = pi / 2 - tau * k / m; dot(q * cos(a), q * sin(a), c if k == r else 7, 34 if k == r else 26, e=2 if k == r else c); tx(q * cos(a), q * sin(a), str(k), 20 if k == r else 16, 7 if k == r else c, z=9)
    tx(0, 0, "23", 46, 2, b=True)


@d("rafael-bombelli", "caspar-wessel")
def _():
    cam(1.0); seg((-1.3, 0), (1.3, 0), c=2, w=3); seg((0, -1.24), (0, 1.24), c=2, w=3); circ(0, 0, .82, 6, .1, 2.5); [(arr((0, 0), (.8 * cos(k * pi / 2), .8 * sin(k * pi / 2)), CG[k], 7, hs=28), tx(1.04 * cos(k * pi / 2) + (.1 if k % 2 else 0), 1.04 * sin(k * pi / 2) + (0 if k % 2 else .13), t, 38, CG[k])) for k, t in enumerate(("1", "$i$", "−1", "$-i$"))]; [arc(0, 0, .42, k * pi / 2 + .15, (k + 1) * pi / 2 - .15, 2, 3) for k in range(4)]


@d("caspar-wessel")
def _():
    cam(.74, .38, .42); grid((.25, .25)); seg((-1.3, 0), (1.8, 0), c=2, w=3); seg((0, -1.24), (0, 1.8), c=2, w=3); z, w = .85 * exp(.42j), 1.18 * exp(.72j); p = z * w; [(arr((0, 0), (u.real, u.imag), c, 7, hs=26), arc(0, 0, r, 0, np.angle(u), c, 5)) for u, c, r in ((z, 3, .55), (w, 4, .42), (p, 0, .28))]; [tx(u.real * 1.06 + a, u.imag * 1.06 + b, t, 36, c) for u, t, c, a, b in ((z, "$z$", 3, .1, .02), (w, "$w$", 4, .1, .05), (p, "$zw$", 0, .0, .12))]


@d("jean-robert-argand")
def _():
    cam(1.0, .1, .12); seg((-1.3, 0), (1.5, 0), c=2, w=3.5); seg((0, -1.2), (0, 1.5), c=2, w=3.5); z = .95 + .8j; seg((z.real, 0), (z.real, z.imag), (0, z.imag), c=6, w=3, s="--"); arc(0, 0, .38, 0, np.angle(z), 1, 6); arr((0, 0), (z.real, z.imag), 0, 8, hs=30); dot(z.real, z.imag, 0, 24, e=2); tx(1.05, .98, "$z$", 48, 0); tx(.5, .15, "$\\theta$", 38, 1); tx(.36, .52, "$r$", 38, 0); tx(.95, -.15, "$a$", 36, 3); tx(-.16, .8, "$b$", 36, 4); seg((0, 0), (z.real, 0), c=3, w=6); seg((0, 0), (0, z.imag), c=4, w=6)


@d("yutaka-taniyama")
def _():
    cam(1.0); X, Y = pix(1.3); h = lin(-1.3, 1.3, 900); cam(1.6); ell(-1.6, .9, 0, 7); seg((-2.2, -.9), (2.2, 1.65), c=3, w=4); P = np.roots([1, -(2.55 / 4.4) ** 2, -1.6 - 2 * (2.55 / 4.4) * (-.9 + 2.55 / 4.4 * 2.2), .9 - (-.9 + 2.55 / 4.4 * 2.2) ** 2]); [dot(x.real, -.9 + 2.55 / 4.4 * (x.real + 2.2), 1, 24, e=2) for x in P if abs(x.imag) < 1e-9]


def moda(z, n=24):
    q = exp(2j * pi * z); return q * np.prod([(1 - q ** k) ** 24 for k in range(1, n)], 0)


@d("goro-shimura")
def _():
    X, Y = pix(1.02); z = X + 1j * Y; m = np.abs(z) < .985; z = np.where(m, z, 0); t = 1j * (1 + z) / (1 - z); w = np.log(np.abs(moda(t, 60)) * np.abs(t.imag) ** 6 + 1e-300); a = np.angle(moda(t, 60)); C = rueda(a, .42 + .16 * ((w * .55) % 1)[..., None], .62); img(np.dstack([C, m * 1.0]), z=1); circ(0, 0, .985, 2, 0, 5)


@d("shinichi-mochizuki")
def _():
    cam(1.0); n = 46; s = 2.3 / n
    from math import gcd
    R = [1] * (2 * n + 1)
    for q in range(2, 2 * n + 1):
        if R[q] == 1:
            for m in range(q, 2 * n + 1, q): R[m] *= q
    for a in range(1, n):
        for b in range(1, n):
            if gcd(a, b) == 1: r = R[a] * R[b] * R[a + b]; v = np.clip((log(a + b) / log(r) - .22) / .85, 0, 1); rect(-1.17 + s * a, -1.17 + s * b, -1.17 + s * a + s * .9, -1.17 + s * b + s * .9, rampa(np.array([v]), ("#24387f", 3, 5, 1, 0, 2))[0], .95, 0)


@d("klaus-roth")
def _():
    cam(1.0); n = 13
    for q in range(1, n):
        for p in range(0, q + 1):
            from math import gcd
            if gcd(p, q) == 1: r = .5 / q ** 2 * 2.3; circ(-1.15 + 2.3 * p / q, -.75 + r, r, CG[q % 5], .5, max(1.5, 5 - .4 * q))
    seg((-1.4, -.75), (1.4, -.75), c=2, w=4); x = -1.15 + 2.3 * (sqrt(2) - 1); seg((x, -1.1), (x, 1.2), c=1, w=4.5, s="--")


@d("roger-apery")
def _():
    ver(72, 20, .74, 0, -.12); x = -1.62
    for k in range(1, 8):
        s = 1.35 / k; c = np.array((x + s / 2, 0, -.7 + s / 2)); v = np.array([(a, b, e) for a in (-1, 1) for b in (-1, 1) for e in (-1, 1)]) * s / 2 * .98 + c; poliedro(v * (-1, 1, 1), (CG[(k - 1) % 5],), borde=2, rb=.014); x += s + .05
    tx(0, .92, "$\\zeta(3)$", 70, 0)


@d("christian-goldbach")
def _():
    cam(1.0, 0, .02); P = primos(30); P = [2, 3, 5, 7, 11, 13, 17, 19]; s = 2.1 / len(P)
    for i, p in enumerate(P):
        for j, q in enumerate(P):
            if j <= i: x, y = (i - j) * s * 0 + (j - i / 2) * .285, .98 - i * .27; dot(x, y, CG[((p + q) // 2) % 5] if (p + q) % 2 == 0 else 6, 40, e=2); tx(x, y, str(p + q), 18, 7)


@d("manjul-bhargava")
def _():
    ver(28, 22, .72); P = {(a, b, c): np.array((a, b, c), float) * 1.6 - .8 for a in (0, 1) for b in (0, 1) for c in (0, 1)}; [s3seg(P[p], P[q], .03, 2) for p in P for q in P if p < q and sum(abs(i - j) for i, j in zip(p, q)) == 1]; [cara([(s, -.8, -.8), (s, .8, -.8), (s, .8, .8), (s, -.8, .8)], c, .35, None) for s, c in ((.8, 0), (-.8, 3))]
    for (k, p), t in zip(P.items(), "abcdefgh"): esf(.2, (3, 0)[k[0]], tuple(p)); tx(*p3(*p), f"${t}$", 34, 7, z=30)


@d("dattathreya-ramchandra-kaprekar")
def _():
    cam(1.0); n = 3524; y = .92; S_ = []
    while True:
        a = int("".join(sorted(f"{n:04d}", reverse=True))); b = int("".join(sorted(f"{n:04d}"))); S_.append((n, a, b)); n = a - b
        if n == 6174: break
    S_ = S_[:3]
    for k, (m, a, b) in enumerate(S_): tx(0, .95 - .48 * k, f"{a} − {b:04d} =", 32, 2); arr((.0, .95 - .48 * k - .13), (0, .95 - .48 * k - .35), CG[1 + k], 4, hs=18)
    [ficha(-.69 + .46 * i, -.72, q, 0, .22, 54) for i, q in enumerate("6174")]; arc(0, -.86, .9, pi + .55, tau - .55, 4, 5)
    L.ax.lines[-1].set_visible(False)


@d("james-stirling")
def _():
    V(.2, 6.3, -20, 760, 0, None); from scipy.special import gamma; F(lambda x: np.sqrt(tau * x) * (x / e_) ** x, c=3, w=7); [(seg((n, 0), (n, factorial(n)), c=0, w=4), dot(n, factorial(n), 0, 24, e=2)) for n in range(1, 7)]; seg((.2, 0), (6.3, 0), c=2, w=3); tx(2.6, 560, "$\\sqrt{2\\pi n}\\,\\left(\\frac{n}{e}\\right)^n$", 46, 3); tx(2.6, 380, "$n!$", 50, 0)


e_ = float(np.e)


# ---------------------------------------------------------------- álgebra

@d("teano")
def _():
    cam(1.0); P = aro(5, 1.08, y=-.05); poly(P, 3, .12, 5); Q = P
    for k in range(3): E = [Q[(2 * i) % 5] for i in range(5)]; [seg(E[i], E[(i + 1) % 5], c=(0, 1, 4)[k], w=6 - 1.4 * k) for i in range(5)]; Q = [(-.381966 * x, -.381966 * (y + .05) - .05) for x, y in Q]; [dot(*q, 2, 12 - 2 * k) for q in Q]
    [dot(*p, 2, 21, e=7) for p in P]


@d("al-karaji")
def _():
    cam(1.0, 0, 0)
    for n in range(6):
        for k in range(n + 1): x, y = (k - n / 2) * .4, .95 - n * .37; dot(x, y, CG[min(k, n - k)], 54, e=2); tx(x, y, str(comb(n, k)), 26, 7)


@d("thabit-ibn-qurra")
def _():
    cam(1.0); r = np.random.default_rng(2)
    [(circ(x, .0, .58, c, .25, 5), tx(x, .02, t, 58, 2, b=True)) for x, t, c in ((-.66, "220", 0), (.66, "284", 3))]; arr((-.55, .66), (.55, .66), 0, 6, cv=-.35, hs=26); arr((.55, -.66), (-.55, -.66), 3, 6, cv=-.35, hs=26); tx(0, 1.07, "1+2+4+5+10+…+110", 20, 0); tx(0, -1.09, "1+2+4+71+142", 22, 3)


@d("ludovico-ferrari")
def _():
    f = lambda x: .55 * (x + 1.75) * (x + .6) * (x - .55) * (x - 1.6); V(-2.2, 2.1, -2.0, 2.4, (.4, .4), None); seg((-2.2, 0), (2.1, 0), c=2, w=3.5); area(f, -2.2, 2.1, 3, .18); F(f, c=0, w=8); [dot(x, 0, 1, 28, e=2) for x in (-1.75, -.6, .55, 1.6)]


@d("alexandre-theophile-vandermonde")
def _():
    cam(1.0); mat([["1", "$x$", "$x^2$", "$x^3$"], ["1", "$y$", "$y^2$", "$y^3$"], ["1", "$z$", "$z^2$", "$z^3$"], ["1", "$w$", "$w^2$", "$w^3$"]], None, .5, 0, 0, lambda i, j, v: (3, 4, 0, 1)[j], 38, paren=1)


@d("ernst-steinitz")
def _():
    cam(1.0, 0, .12); V_ = np.array(solidos(12)); P = aro(5, 1.18, y=.0) + aro(5, .76, y=.0) + aro(5, .6, pi / 2 + pi / 5) + aro(5, .3, pi / 2 + pi / 5); E = [(i, (i + 1) % 5, 0) for i in range(5)] + [(i, 5 + i, 0) for i in range(5)] + [(5 + i, 10 + i, 3) for i in range(5)] + [(5 + i, 10 + (i + 1) % 5, 3) for i in range(5)] + [(10 + i, 15 + i, 1) for i in range(5)] + [(15 + i, 15 + (i + 1) % 5, 1) for i in range(5)]; grafo(P, E, 2, 2, 18, 6)


@d("william-burnside")
def _():
    cam(1.0); C = []
    from itertools import product
    for c in product((0, 1), repeat=4):
        if c == min(c[i:] + c[:i] for i in range(4)): C.append(c)
    for k, c in enumerate(C): x, y = -.85 + .85 * (k % 3), (.52, -.52)[k // 3]; [rect(x + (-.3 if q in (0, 3) else .0) + .01, y + (0 if q < 2 else -.3) + .01, x + (0 if q in (0, 3) else .3) - .01, y + (.3 if q < 2 else 0) - .01, (3, 0)[v], .95, 2.5, e=2) for q, v in enumerate(c)]
    [arc(-.85 + .85 * (k % 3), (.52, -.52)[k // 3], .43, .3, 1.3, 1, 3.5) for k in range(6)]


@d("maria-josepa-wonenburger")
def _():
    cam(1.0); n = 8; r = [np.exp(1j * pi * k / 4) for k in range(8)]
    P = [(-1.0, .55), (-.5, .55), (0, .55), (.5, .55), (1.0, .55), (0, 1.0)]; seg(P[0], P[4], c=2, w=5); seg(P[2], P[5], c=2, w=5); [dot(*p, 3 if k != 5 else 0, 28, e=2) for k, p in enumerate(P)]
    c = (0, -.5); z = [.62 * np.exp(1j * (pi / 6 * k)) * (1 if k % 2 == 0 else 1) for k in range(12)]; [arr(c, (c[0] + q.real, c[1] + q.imag), 1 if k % 2 else 4, 4.5, hs=18) for k, q in enumerate(z)]; dot(*c, 2, 18, e=7)


@d("daniel-quillen")
def _():
    cam(1.0); diag({"QP": (-.75, .75), "BQP": (.75, .75), "P": (-.75, -.15), "K_n(R)": (.6, -.15)}, [("P", "QP", "Q", 3, -.22, 0), ("QP", "BQP", "B", 4, 0, .2), ("BQP", "K_n(R)", "\\pi_{n+1}", 0, .36, 0)], 48, 32, w=6, r=.26); ln(-.75 + .2 * cos(T), -.15 + .2 * sin(T), 3, 0.01, 0); [arr((x, -.78), (x + .42, -.78), CG[k], 5, hs=20) for k, x in enumerate((-1.1, -.5, .1, .7))]; [tx(x, -1.05, t, 28, 2) for x, t in ((-.85, "$K_0$"), (-.25, "$K_1$"), (.35, "$K_2$"), (.95, "$K_3$"))]


# ---------------------------------------------------------------- análisis

@d("george-green")
def _():
    cam(1.0); r = .86 + .13 * cos(3 * T + .6) + .06 * sin(2 * T); x, y = 1.12 * r * cos(T), r * sin(T); poly(np.c_[x, y], 3, .3, 0); from matplotlib.path import Path; P = Path(np.c_[x, y])
    for a in np.arange(-1.2, 1.21, .24):
        for b in np.arange(-1.08, 1.09, .24):
            if P.contains_point((a, b)) and P.contains_points(np.c_[a + .13 * cos(T[::50]), b + .13 * sin(T[::50])]).all(): arc(a, b, .075, .5, tau, 4, 2.6)
    ln(x, y, 0, 9); [arr((x[k], y[k]), (x[k + 3], y[k + 3]), 0, 8, hs=36) for k in (30, 150, 280, 400)]


@d("luitzen-brouwer")
def _():
    cam(1.0); f = lambda x, y: (.62 * (x * cos(.9) - y * sin(.9)) + .18, .62 * (x * sin(.9) + y * cos(.9)) + .12); circ(0, 0, 1.1, 3, .18, 5); M = np.array([[1 - .62 * cos(.9), .62 * sin(.9)], [-.62 * sin(.9), 1 - .62 * cos(.9)]]); p = np.linalg.solve(M, (.18, .12))
    for r, n in ((.3, 8), (.62, 14), (.94, 20)):
        for k in range(n): a = tau * k / n; x, y = p[0] * (1 - r / 1.1) + r * cos(a), p[1] * (1 - r / 1.1) + r * sin(a); u, v = f(x, y); arr((x, y), (x + .42 * (u - x), y + .42 * (v - y)), rampa(np.array([r / 1.1]), (0, 4, 3))[0], 3, hs=13)
    dot(*p, 1, 30, e=2)


@d("emile-picard")
def _():
    X, Y = pix(.52); z = X + 1j * Y; cam(.52)
    with np.errstate(all="ignore"): w = 1 / z; a = w.imag; r = w.real
    C = rueda(a, .4 + .17 * ((r / log(2)) % 1)[..., None], .62); img(C, z=1)


@d("grace-chisholm-young")
def _():
    V(-1, 1, -1.9, 2.1, 0, None); x = lin(-1, 1, 9000); y = sum(.55 ** k * cos(9 ** k * pi * x) for k in range(5)); ln(x, y, 3, 1.6); a = lin(0, 1, 60); x0 = .0; y0 = float(sum(.55 ** k for k in range(5))); [seg((x0, y0), (x0 + s * .5, y0 - m * .5), c=c, w=5) for s, m, c in ((1, 7.4, 0), (-1, 7.4, 1), (1, 1.5, 4), (-1, 1.5, 5))]; dot(x0, y0, 2, 22, e=7)


@d("alberto-calderon")
def _():
    f = lambda x: .55 + 1.9 * exp(-((x - .31) / .035) ** 2) + 1.2 * exp(-((x - .66) / .07) ** 2) + .18 * sin(9 * x); V(0, 1, -.15, 2.9, 0, None); h = 1.0; seg((0, h), (1, h), c=1, w=4, s="--"); Q = []
    def q(a, b, n):
        m = np.mean(f(lin(a, b, 80)))
        if m > h: Q.append((a, b, m)); return
        if n < 7: c = (a + b) / 2; q(a, c, n + 1); q(c, b, n + 1)
    q(0, 1, 0); area(f, 0, 1, 3, .2); [rect(a, 0, b, m, CG[k % 2 * 4], .55, 2.5) for k, (a, b, m) in enumerate(Q)]; F(f, c=3, w=6); seg((0, 0), (1, 0), c=2, w=3); tx(.06, 1.16, "$\\lambda$", 44, 1)


@d("nina-uraltseva")
def _():
    ver(-55, 34, .86, 0, -.18); h = lambda x, y: .62 - 1.1 * ((x - .1) ** 2 + (y + .05) ** 2); n = 110; g = np.linspace(-1, 1, n); X, Y = np.meshgrid(g, g); O = h(X, Y); U = np.maximum(O, 0) * 1.0
    for _ in range(2600): W = U.copy(); W[1:-1, 1:-1] = .25 * (U[2:, 1:-1] + U[:-2, 1:-1] + U[1:-1, 2:] + U[1:-1, :-2]); W[0] = W[-1] = W[:, 0] = W[:, -1] = 0; U = np.maximum(W, O)
    from scipy.interpolate import RegularGridInterpolator as R; I = R((g, g), U); J = R((g, g), (U - O > 1e-3) * 1.0)
    def cm_(*P): return None
    sur(lambda x, y: (x, y, I(np.stack(np.broadcast_arrays(y, x), -1))), (-1, 1), (-1, 1), 3, malla=(14, 14), cm=2); m = (U - O <= 1e-3); i = np.argwhere(m[1:-1, 1:-1]) + 1; b = [(a, c) for a, c in i if not (m[a + 1, c] and m[a - 1, c] and m[a, c + 1] and m[a, c - 1])]; P = np.array([(g[c], g[a], U[a, c]) for a, c in b]); P = P[np.argsort(np.arctan2(P[:, 1] + .05, P[:, 0] - .1))]; from scipy.ndimage import uniform_filter1d; P = uniform_filter1d(P, 9, axis=0, mode="wrap"); cur(np.r_[P, P[:1]] + (0, 0, .015), .026, 0)


@d("walter-rudin")
def _():
    cam(1.0)
    def caja(x, y, s, n):
        rect(x, y, x + s, y + s, CG[n] if n else 2, .95 if n == 3 else .22, 0 if n == 3 else 3 - .6 * n)
        if n < 3: [caja(x + a * s * .6, y + b * s * .6, s * .4, n + 1) for a in (0, 1) for b in (0, 1)]
    caja(-1.1, -1.1, 2.2, 0)


@d("james-wilkinson")
def _():
    V(0, 21, -4.2, 4.2, (1, 1), None); import mpmath as mp
    try: mp.mp.dps = 60; c = [mp.mpf(1)]
    except Exception: return
    for k in range(1, 21): c = [a - k * b for a, b in zip(c + [mp.mpf(0)], [mp.mpf(0)] + c)]
    c[1] -= mp.mpf(2) ** -23; r = mp.polyroots(c, maxsteps=500, extraprec=400); seg((0, 0), (21, 0), c=2, w=3); [dot(k, 0, 3, 14, e=2) for k in range(1, 21)]; [(seg((min(range(1, 21), key=lambda k: abs(k - float(q.real))), 0), (float(q.real), float(q.imag)), c=1, w=1.5, s=":"), dot(float(q.real), float(q.imag), 1 if abs(q.imag) > 1e-9 else 0, 17, e=2)) for q in r]


# ---------------------------------------------------------------- lógica, azar y combinatoria

@d("paul-cohen")
def _():
    cam(1.0); P = {"": (0, -1.0)}
    def r(s, x, y, w, n):
        if n == 0: return
        for k, q in enumerate("01"): t = s + q; X = x + (k - .5) * w; Y = y + .43; on = "0110".startswith(t) or "01101".startswith(t); seg((x, y), (X, Y), c=0 if on else 3, w=8 if on else 2.5); r(t, X, Y, w / 2, n - 1); dot(X, Y, 0 if on else 3, 19 if on else 11, e=2); tx(X + (.1 if k else -.1), Y - .02, q, 18, 0) if on else None
    r("", 0, -1.0, 1.25, 5); dot(0, -1.0, 2, 20, e=7); tx(.85, -.85, "$M[G]$", 46, 0)


@d("alonzo-church")
def _(): cam(1.0); circ(0, 0, 1.05, 3, .16, 6); tx(0, .04, "$\\lambda$", 300, 0)


@d("haskell-curry")
def _():
    cam(1.0); f = ((-.95, 3, "$a$"), (-.32, 4, "$b$"), (.31, 1, "$c$")); rect(-1.15, .28, .02, 1.0, 5, .35, 5); tx(-.56, .64, "$(a,b)$", 46); arr((.1, .64), (.55, .64), 2, 6, hs=24); circ(.86, .64, .25, 0, .95, 4, e=2); tx(.86, .64, "$c$", 46, 7); arr((0, .16), (0, -.2), 2, 5, hs=22); [(circ(x, -.62, .23, c, .95, 4, e=2), tx(x, -.62, t, 42, 7)) for x, c, t in ((-.95, 3, "$a$"), (0, 4, "$b$"), (.95, 0, "$c$"))]; arr((-.66, -.62), (-.28, -.62), 2, 6, hs=24); arr((.28, -.62), (.66, -.62), 2, 6, hs=24)


@d("frank-ramsey")
def _():
    cam(1.0); P = aro(6, 1.05, 0); A = {(0, 1), (1, 2), (2, 3), (3, 4), (4, 5), (0, 5)}; R = A | {(0, 3)}; [seg(P[a], P[b], c=1 if (a, b) in R else 3, w=5) for a, b in completo(6)]; poly([P[1], P[3], P[5]], 3, .35, 9); [dot(*p, 2, 28, e=7) for p in P]


@d("klaus-wagner")
def _():
    cam(1.0); P = aro(5, .56, x=-.64, y=.5); grafo(P, completo(5), 0, 2, 20, 4.5); Q = [(x, y) for y in (-.15, -1.0) for x in (-.0, .5, 1.0)]; grafo(Q, [(i, 3 + j) for i in range(3) for j in range(3)], 1, 2, 20, 4.5)


@d("gertrude-cox")
def _():
    cam(1.0); r = np.random.default_rng(4); M = [[0, 1, 2, 3, 4], [2, 3, 4, 0, 1], [4, 0, 1, 2, 3], [1, 2, 3, 4, 0], [3, 4, 0, 1, 2]]; c = ("#4e9a5a", "#e0b23a", "#c96a3c", "#2f7fb8", "#8a62c9"); s = .46
    for i in range(5):
        for j in range(5):
            x, y = (j - 2) * s, (2 - i) * s; q = M[i][j]; rect(x - s * .47, y - s * .47, x + s * .47, y + s * .47, c[q], .9, 0); [seg((x - s * .4, y - s * .34 + k * s * .17), (x + s * .4, y - s * .34 + k * s * .17), c=7, w=1.4, a=.3) for k in range(5)]; tx(x, y, "ABCDE"[q], 34, 2, b=True)



@d("john-wallis-tukey")
def _():
    cam(1.0); r = np.random.default_rng(6); seg((-1.1, -1.05), (1.2, -1.05), c=2, w=3)
    for x, m, s, c in ((-.75, -.1, .3, 3), (0, .25, .22, 0), (.75, -.25, .42, 1)): v = r.normal(m, s, 60); a, b, d_ = np.quantile(v, (.25, .5, .75)); i = d_ - a; lo, hi = v[v > a - 1.5 * i].min(), v[v < d_ + 1.5 * i].max(); seg((x, lo), (x, a), c=2, w=4); seg((x, d_), (x, hi), c=2, w=4); [seg((x - .13, q), (x + .13, q), c=2, w=4) for q in (lo, hi)]; rect(x - .24, a, x + .24, d_, c, .8, 4, e=2); seg((x - .24, b), (x + .24, b), c=7, w=6, z=5); [dot(x, q, c, 13, e=2) for q in (hi + .2, lo - .17)]


@d("richard-hamming")
def _():
    X, Y = pix(1.0); cam(1.0); C = [(0, .42, 0), (-.4, -.28, 3), (.4, -.28, 1)]; [circ(x, y, .7, c, .3, 5) for x, y, c in C]; B = {(0, .75): 0, (-.78, -.5): 1, (.78, -.5): 1, (-.37, .2): 1, (.37, .2): 0, (0, -.5): 1, (0, -.04): 1}; [nodo(*p, str(v), 2, 48, 30) for p, v in B.items()]; nodo(.37, .2, "0", 1, 58, 32)


@d("joan-clarke")
def _():
    cam(1.0, 0, 0)
    for k, (x, c, o) in enumerate(((-.82, 3, 4), (0, 0, 17), (.82, 1, 9))):
        rect(x - .34, -.75, x + .34, 1.0, 7, .85, 5, e=c); n = 7
        for j in range(n): y = .125 + (j - 3) * .25; h = cos((j - 3) / 3.6 * pi / 2); rect(x - .3, y - .11, x + .3, y + .11, c if j == 3 else 6, 1 if j == 3 else .18 + .35 * h, 0); tx(x, y, chr(65 + (o + 3 - j) % 26), 30 if j == 3 else 22 * h + 4, 7 if j == 3 else 2, b=j == 3)
        [seg((x + .34, -.7 + .12 * i), (x + .4, -.7 + .12 * i), c=c, w=5) for i in range(15)]
    [dot(-.9 + .2 * i, -1.02, 0 if i == 4 else 6, 21, e=2) for i in range(10)]


# ---------------------------------------------------------------- sistemas y aplicada

@d("mitchell-feigenbaum")
def _():
    from aplicada import logis; logis(2.85, 4, cs=(3, 4, 0, 1))


@d("alfred-lotka")
def _():
    V(-1.2, 14.5, -.6, 8.4, (1, 1), None)
    for x0, c in ((1.2, 3), (2.0, 4), (2.9, 0), (3.6, 1)): y = solve_ivp(lambda t, v: (1.1 * v[0] - .4 * v[0] * v[1], .1 * v[0] * v[1] - .4 * v[1]), (0, 14), (4, x0 * .95 - .6), rtol=1e-9, atol=1e-9, max_step=.01).y; ln(*y, c, 5); i = len(y[0]) // 9; arr(y[:, i], y[:, i + 4], c, 5, hs=24)
    dot(4, 2.75, 2, 22, e=7); seg((-1.2, 0), (14.5, 0), c=2, w=3); seg((0, -.6), (0, 8.4), c=2, w=3)


@d("jurgen-moser")
def _():
    n = 260; r = RNG(4); K = .85; q = np.r_[lin(pi, tau, 70), np.zeros(90) + pi, r.uniform(0, tau, 100)]; p = np.r_[np.zeros(70), lin(0, tau, 90), r.uniform(0, tau, 100)]; k = len(q); Q0 = p.copy(); H = []
    for _ in range(1500): p = (p + K * sin(q)) % tau; q = (q + p) % tau; H.append((q, p))
    H = np.array(H); cam(1.0); X = (H[:, 0] / tau - .5) * 2.6; Y = (((H[:, 1] + pi) % tau) / tau - .5) * 2.5; C = rampa(r.uniform(size=k), (3, 4, 0, 1, 5)); [L.ax.plot(X[:, i], Y[:, i], ",", color=C[i], zorder=3) for i in range(k)]


@d("richard-bellman")
def _():
    cam(1.0); P = {"s": (-1.1, 0)}; X = (-1.1, -.37, .37, 1.1); N = {0: (0,), 1: (.75, 0, -.75), 2: (.75, 0, -.75), 3: (0,)}; W = {}; r = np.random.default_rng(11); V_ = {(3, 0): 0}; B = {}
    for k in (2, 1, 0):
        for i in range(len(N[k])):
            o = [];
            for j in range(len(N[k + 1])): w = int(r.integers(1, 9)); W[(k, i, j)] = w; o.append((w + V_[(k + 1, j)], j))
            V_[(k, i)], B[(k, i)] = min(o)
    on = set(); i = 0
    for k in range(3): on.add((k, i, B[(k, i)])); i = B[(k, i)]
    [seg((X[k], N[k][i]), (X[k + 1], N[k + 1][j]), c=0 if (k, i, j) in on else 6, w=10 if (k, i, j) in on else 2.5) for (k, i, j) in W]; [nodo(X[k], N[k][i], str(v), 1 if k in (0, 3) else 3, 50, 28) for (k, i), v in V_.items()]; tx(0, -1.08, "$V(s)=\\min\\,\\{c+V(s')\\}$", 34)


@d("edward-lorenz")
def _():
    from aplicada import degr, lorenz; cam(1.0); x, y, z = lorenz(60, 18000); degr((x * .85 + y * .2) / 17.5, (z - 24.5) / 21, (3, 5, 1, 0), 1.7, 240, .9)


@d("grant-sanderson")
def _():
    cam(1.0); t = lin(0, tau, 2400); f = lambda t: (1.0 + .0 * t) * (.62 * np.exp(1j * t) + .34 * np.exp(-2j * t) + .16 * np.exp(5j * t)); z = f(t); ln(z.real, z.imag, 0, 5.5); o = 0j; a = .62
    for r, n, c in ((.62, 1, 3), (.34, -2, 4), (.16, 5, 1)): q = o + r * np.exp(1j * n * a); circ(o.real, o.imag, r, c, .08, 2.5); arr((o.real, o.imag), (q.real, q.imag), 2, 4, hs=16); o = q
    dot(o.real, o.imag, 1, 20, e=2)
