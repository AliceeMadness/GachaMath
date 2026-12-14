"""Topología: superficies, nudos, homología, topología general."""
from escenas import *
from algebra import CG, flecha
from geometria2 import S, bola, cur, gran, pl, geod

T = lin(0, tau, 400)
A2 = lambda *a: np.array(a, float)


def nudo(f, n=700, r=.12, c=0, a=0, b=tau, dos=None):
    """Cuerda 3D a lo largo de f(t)."""
    t = lin(a, b, n)
    P = np.array(f(t)).T
    if dos is None:
        tubo(*P.T, r, c)
    else:
        tubo(*P.T, r, lambda s: rampa(.5 - .5 * cos(tau * s * 1.0), (c, dos)))


trebol = lambda e=.36, z=.32: (lambda t: (e * (sin(t) + 2 * sin(2 * t)), e * (cos(t) - 2 * cos(2 * t)), -z * sin(3 * t)))
ocho = lambda e=.33, z=.3: (lambda t: (e * (2 + cos(2 * t)) * cos(3 * t), e * (2 + cos(2 * t)) * sin(3 * t), z * sin(4 * t)))


def blob(x=0, y=0, r=.7, k=(.12, .07), f=(3, 2), ex=1.3, fa=0.0):
    q = r * (1 + k[0] * cos(f[0] * T + fa) + k[1] * sin(f[1] * T + 1 + fa))
    return np.c_[x + ex * q * cos(T), y + q * sin(T)]


def klein(c1=3, c2=5, a=.75, e=.135):
    """Botella de Klein clásica."""
    def f(u, v):
        r = 4 * (1 - cos(u) / 2)
        x = np.where(u < pi, 6 * cos(u) * (1 + sin(u)) + r * cos(u) * cos(v), 6 * cos(u) * (1 + sin(u)) + r * cos(v + pi))
        y = np.where(u < pi, 16 * sin(u) + r * sin(u) * cos(v), 16 * sin(u))
        z = r * sin(v)
        return z * e * .62, x * e * .62, (y - 1) * e * .42
    sur(f, (0, tau), (0, tau), lambda U, V_, x, y, z: rampa(.5 - .5 * cos(U), (c1, c2)), 1500, 700, a, (28, 10), gr=.03)


def boy(c=(3, 5, 1, 0), e=.95, n=900):
    """Superficie de Boy (Bryant-Kusner)."""
    def f(r, t):
        w = r * exp(1j * t); d_ = w ** 6 + sqrt(5) * w ** 3 - 1
        g1 = -1.5 * np.imag(w * (1 - w ** 4) / d_); g2 = -1.5 * np.real(w * (1 + w ** 4) / d_); g3 = np.imag((1 + w ** 6) / d_) - .5
        g = g1 ** 2 + g2 ** 2 + g3 ** 2
        return e * g1 / g, e * g2 / g, e * g3 / g + .75 * e
    sur(f, (.0005, 1), (0, tau), porz(c, -1.0, .75), n, 1500, malla=(6, 24), gr=.03)


# ---------------------------------------------------------------- superficies

@d("toro")
def _():
    ver(35, 38, .8); toro(.98, .45, 3, malla=(28, 14)); cur([((.98 + .47 * cos(v)) * cos(.5), (.98 + .47 * cos(v)) * sin(.5), .47 * sin(v)) for v in T[::4]], .03, 1); cur([((.98 + .47 * cos(1.1)) * cos(u), (.98 + .47 * cos(1.1)) * sin(u), .47 * sin(1.1)) for u in T[::3]], .03, 0)


@d("cinta-de-mobius")
def _():
    ver(38, 32, .86); g = lambda u, v: ((1 + v * cos(u / 2)) * cos(u), (1 + v * cos(u / 2)) * sin(u), v * sin(u / 2)); sur(g, (0, tau), (-.42, .42), lambda U, V_, *_: rampa(U / tau, (0, 1, 5, 3, 4, 0)), 1400, 420, malla=(30, 6)); u = lin(0, 2 * tau, 700); cur(np.array(g(u, .42)).T, .03, 2)


@d("botella-de-klein")
def _():
    ver(16, 10, .82, 0, 0); klein(a=.8)


@d("plano-proyectivo-real")
def _():
    ver(30, 35, .66, 0, .05); boy()


@d("genero-de-una-superficie")
def _():
    ver(90, 34, .6, 0, .12); esf(.5, 0, (1.75, 0, .0), malla=(12, 8)); toro(.42, .21, 3, at=(.62, 0, 0), malla=(16, 8)); [toro(.4, .2, 1, at=(x, 0, 0), malla=(16, 8)) for x in (-.68, -1.62)]; [tx(p3(x, 0, 0)[0], -.6, f"$g={g}$", 24) for x, g in ((1.75, 0), (.62, 1), (-1.15, 2))]


@d("teorema-de-clasificacion-de-superficies")
def _():
    ver(90, 34, .5, 0, 0); esf(.52, 0, (1.9, 0, 1.1), malla=(12, 8)); toro(.45, .22, 3, at=(.35, 0, 1.1), malla=(16, 8)); [toro(.42, .2, 1, at=(x, 0, 1.1), malla=(16, 8)) for x in (-1.2, -2.1)]; [toro(.42, .2, 4, at=(x, 0, -1.0), malla=(16, 8)) for x in (2.2, 1.28, .36)]; [toro(.36, .18, 5, at=(x, y, -1.0), malla=(16, 8)) for x, y in ((-1.1, 0), (-1.85, 0), (-2.6, 0), (-1.85, .0))]


@d("suma-conexa")
def _():
    ver(90, 34, .7); toro(.6, .28, 3, at=(1.12, 0, 0), malla=(20, 10)); toro(.6, .28, 1, at=(-1.12, 0, 0), malla=(20, 10)); sur(lambda u, v: (v, (.15 + .12 * (v / .34) ** 2) * cos(u), (.15 + .12 * (v / .34) ** 2) * sin(u)), (0, tau), (-.36, .36), 0, 400, 300, malla=(12, 6)); tx(0, -.75, "M # N", 30)


@d("cobordismo")
def _():
    ver(90, 12, .78); r = .3
    for s, c in ((1, 3), (-1, 3)):
        x = lambda v: s * .78 * (1 - cos(pi * np.clip(v, 0, 1))) / 2 * 1.0; sur(lambda u, v: (x(v) + r * cos(u), r * sin(u), .75 - 1.6 * v), (0, tau), (0, 1), porz((1, 0, 4, 3), -.85, .75), 800, 800, malla=(16, 10))
    [cur([(x0 + r * cos(t), r * sin(t), z) for t in T[::4]], .03, c) for x0, z, c in ((0, .75, 1), (.78, -.85, 3), (-.78, -.85, 3))]; tx(.55, .72, "$M$", 30, 1); tx(1.3, -.7, "$N$", 30, 3)


@d("funcion-de-morse")
def _():
    ver(72, 8, .74, -.25, 0); f = lambda u, v: (.42 * sin(v) * 1.0, (.72 + .42 * cos(v)) * cos(u), (.72 + .42 * cos(v)) * sin(u)); sur(f, c=porz((3, 5, 1, 0), -1.14, 1.14), malla=(26, 12)); [bola((0, 0, z), .07, 2) for z in (1.15, .31, -.31, -1.15)]; arr((1.15, -.9), (1.15, .9), 2, 4.5, hs=20); [(seg((1.08, p3(0, 0, z)[1]), (1.22, p3(0, 0, z)[1]), c=c, w=6)) for z, c in ((1.15, 0), (.31, 1), (-.31, 1), (-1.15, 3))]; tx(1.4, .8, "$f$", 30)


@d("variedad-orientable")
def _():
    ver(35, 24, .84); esf(.9, 3, malla=(18, 12)); V_ = [S(t, f) for t, n in ((.35, 4), (.85, 8), (1.35, 11), (1.85, 11)) for f in np.arange(n) * tau / n + t]; [s3arr(.9 * p, 1.22 * p, 0, .02) for p in V_]


@d("esfera-cornuda-de-alexander")
def _():
    ver(14, 12, .66, 0, .12); sur(lambda u, v: (.62 * sin(v) * cos(u), 1.32 * sin(v) * sin(u), -1.0 + .42 * cos(v)), (0, tau), (0, pi), 3)
    def par(P, Q, R, r, n, c):
        """Arco de P a Q partido en dos pinzas que casi se tocan."""
        m = (P + Q) / 2; u = (Q - P) / np.linalg.norm(Q - P); w = np.linalg.norm(Q - P) / 2; v = R / np.linalg.norm(R); g = .42 if n < 4 else 1.35; t0 = pi / 2 - g * .5
        A = [m - u * w * cos(t) + v * w * 1.15 * sin(t) for t in lin(0, t0, 40)]; B = [m + u * w * cos(t) + v * w * 1.15 * sin(t) for t in lin(0, t0, 40)]; cur(A, r, c[0]); cur(B, r, c[0])
        if n < 4:
            k = np.cross(u, v); a, b = A[-1], B[-1]; h = w * .40
            for p, s, d_ in ((a, 1, k), (b, -1, v)): o = p; e = d_ / np.linalg.norm(d_); cur([o - e * h, o + e * h], r, c[0]); par(o - e * h, o + e * h, u * s, r * .55, n + 1, c[1:])
    par(A2(0, -1.05, -.75), A2(0, 1.05, -.75), A2(0, 0, 1), .15, 1, (3, 4, 0, 1, 5))


@d("eversion-de-la-esfera")
def _():
    ver(90, 22, .55); esf(.68, 0, (1.95, 0, 0), malla=(12, 8)); a = lambda t: 1
    def mori(u, v): s = 2.2; k = 4; p = v; r = .62; w = 1.15 * sin(2 * p) * cos(k * u) * .42; x = r * (sin(p) * cos(u) + w * cos(u * (k - 1)) * .6); y = r * (sin(p) * sin(u) - w * sin(u * (k - 1)) * .6); return x, y, r * cos(p) * (1 - .9 * cos(k * u) * sin(p) ** 2)
    from motor import _pinta
    U, V_ = np.meshgrid(lin(0, tau, 1100), lin(.001, pi - .001, 700), indexing="ij"); P = np.stack(mori(U, V_), -1); N = np.cross(np.gradient(P, axis=0), np.gradient(P, axis=1)); fr = (np.tensordot(N, L.s3.R.T, axes=1)[..., 2] > 0)[..., None]; C = np.where(fr, rgb(0), rgb(5)); _pinta(P, N, C)
    esf(.68, 5, (-1.95, 0, 0), malla=(12, 8)); arr((-.62, -.68), (.62, -.68), 2, 4.5, hs=20)


@d("esfera-exotica")
def _():
    ver(35, 22, .88); sur(lambda u, v: (lambda r: (r * sin(v) * cos(u), r * sin(v) * sin(u), r * cos(v)))(.9 + .06 * sin(7 * u + 5 * v) * sin(v) ** 2 + .035 * sin(15 * v - 9 * u) * sin(v) ** 2), (0, tau), (0, pi), lambda U, V_, *_: rampa(.5 + .5 * sin(7 * U + 5 * V_) * sin(V_) ** 2, (5, 3, 4, 0)), 1300, 900); tx(1.25, .65, "$\\Sigma^7$", 36)


@d("conjetura-de-poincare")
def _():
    ver(35, 22, .92); esf(.98, 3, malla=(18, 12)); n = S(.75, .7)
    u = np.cross(n, (0, 0, 1)); u /= np.linalg.norm(u); v = np.cross(n, u)
    for k, a in enumerate((1.35, 1.05, .75, .45, .2)): cur([1.0 * (cos(a) * n + sin(a) * (cos(t) * u + sin(t) * v)) for t in T[::3]], .03 - .002 * k, col(tuple(mix(0, 1, k / 4))))
    bola(n * 1.0, .05, 2)


@d("teorema-de-geometrizacion")
def _():
    from geometria2 import pliega
    ver(90, 30, .5, 0, 0); esf(.62, 0, (2.1, 0, .85), malla=(14, 8)); pl((.72, 0, .85), (.62, 0, 0), (0, .62, 0), 4, 1, (6, 6)); sur(lambda u, v: (-.72 + .6 * u, .6 * v, .85 + .4 * (u * u - v * v)), (-1, 1), (-1, 1), 1, 600, 600, malla=(8, 8)); sur(lambda u, v: (-2.1 + .42 * cos(u), .42 * sin(u), .85 + v), (0, tau), (-.55, .55), 3, malla=(14, 5))
    sur(lambda u, v: (1.45 + .6 * u, .6 * v, -.95 + .35 * u * v), (-1, 1), (-1, 1), 5, 600, 600, malla=(8, 8)); sur(lambda u, v: (0 + v * cos(u), v * sin(u), -1.2 + .12 * u), (-pi * 1.4, pi * 1.4), (0, .6), mix(0, 1, .5), 800, 400, malla=(20, 4)); sur(lambda u, v: (-1.45 + .6 * u, .6 * v, -.95 + .25 * sin(3 * u) * cos(0 * v)), (-1, 1), (-1, 1), mix(3, 4, .5), 600, 600, malla=(8, 8))


@d("conjetura-de-poincare-diferenciable-en-dimension-4")
def _():
    ver(30, 22, .86); esf(.98, 5, a=.4, malla=(16, 10)); esf(.55, 0, malla=(12, 8)); [s3seg(S(t, f, .55), S(t, f, .98), .012, 2) for t in (.6, 1.3, 2.0) for f in np.arange(8) * tau / 8]; tx(1.3, 0, "?", 90, 1)


@d("variedad")
def _():
    ver(90, 30, .68, 0, .18); toro(.62, .3, 3, at=(.0, 0, .0), malla=(22, 10)); toro(.6, .3, 3, at=(1.15, 0, 0), malla=(22, 10)); f = lambda u, v: ((.62 + .305 * cos(v)) * cos(u), (.62 + .305 * cos(v)) * sin(u), .305 * sin(v)); sur(f, (1.9, 2.7), (.5, 1.5), 0, 400, 400, malla=(4, 4))
    x0, y0 = -1.25, -.78; [(seg((x0 + .14 * i, y0), (x0 + .14 * i, y0 + .56), c=2, w=1.8), seg((x0, y0 + .14 * i), (x0 + .56, y0 + .14 * i), c=2, w=1.8)) for i in range(5)]; rect(x0, y0, x0 + .56, y0 + .56, 0, .65, 3); tx(-.4, -.6, "$\\mathbb{R}^2$", 28); p = p3(*f(2.3, 1.0)); arr((p[0] + .0, p[1] - .1), (x0 + .5, y0 + .62), 1, 4.5, cv=.25, hs=18)


@d("teorema-del-indice-de-atiyah-singer")
def _():
    ver(90, 34, .6, -.55, .0); toro(.5, .25, 5, at=(.55, 0, 0), malla=(20, 10)); toro(.5, .25, 5, at=(-.45, 0, 0), malla=(20, 10)); tx(.52, 0, "=", 44); rect(.8, .18, 1.42, .5, 0, .85, 3, e=2); rect(.8, -.5, 1.42, -.18, 3, .85, 3, e=2); tx(1.11, .34, "$\\ker D$", 24, 7); tx(1.11, -.34, "$\\mathrm{coker}$", 20, 7); seg((1.03, 0), (1.19, 0), c=2, w=5)


@d("teorema-de-la-bola-peluda")
def _():
    ver(35, 30, .82); esf(.88, 1)
    for t in lin(.12, pi - .15, 17):
        n = int(5 + 30 * sin(t))
        for f in np.arange(n) * tau / n + t * 3: p = S(t, f, .88); e = A2(-sin(f), cos(f), 0); u = A2(cos(t) * cos(f), cos(t) * sin(f), -sin(t)); q = p + .2 * e * min(1, 1.3 * sin(t)) + .07 * u + .06 * p; m = p + .09 * e + .07 * p; s = lin(0, 1, 12)[:, None]; (cur((1 - s) ** 2 * p + 2 * s * (1 - s) * m + s * s * q, .013, 0) if (p @ L.s3.R[2]) > -.25 else None)
    bola(S(0, 0, .9), .05, 2)


@d("teorema-de-poincare-hopf")
def _():
    win(-2.6, 2.6, -1.634, 1.634); campo(lambda x, y: x * x - y * y - 1.3, lambda x, y: 1.6 * x * y, 3, 1.25, 2.0); r = sqrt(1.3); [(dot(x, 0, c, 34, e=2), tx(x, 0, t, 22, 7)) for x, c, t in ((-r, 0, "+1"), (r, 0, "+1"))]


@d("teorema-del-punto-fijo-de-brouwer")
def _():
    cam(1.05); n = 8; p = np.zeros(2); a = .55; k = .72; o = None; R = np.array([[cos(a), -sin(a)], [sin(a), cos(a)]]); b = A2(.16, .06); fijo = np.linalg.solve(np.eye(2) - k * R, b)
    for i in range(9): M = np.linalg.matrix_power(k * R, i); c = fijo - M @ fijo; q = np.c_[cos(T), sin(T)] * .97 @ M.T + c; poly(q, CG[i % 5], .22, 3.6 - .3 * i); u = M @ A2(0, .97) + c; seg(c, u, c=CG[i % 5], w=2.4)
    dot(*fijo, 2, 17, e=7)


@d("teorema-del-punto-fijo-de-lefschetz")
def _():
    ver(35, 40, .78); toro(.98, .44, 5, malla=(26, 12)); P = lambda u, v, r=.455: A2((.98 + r * cos(v)) * cos(u), (.98 + r * cos(v)) * sin(u), r * sin(v))
    for k, (u, v) in enumerate(((.65, .75), (.65, 2.2), (2.3, 1.2), (-1.0, 1.0))): bola(P(u, v), .065, 1); [(lambda a: s3arr(P(u + .13 * cos(a), v + .28 * sin(a), .47), P(u + .3 * cos(a), v + .62 * sin(a), .49), 0, .016))(a) for a in np.arange(6) * tau / 6]


@d("numero-de-lefschetz")
def _():
    win(-.1, 3.3, -.0686, 2.0686); x0 = .75; rect(x0, .0, x0 + 2, 2, 3, .12, 4); x = lin(0, 2, 400); seg((x0, 0), (x0 + 2, 2), c=2, w=4, s="--"); f = lambda x: 1 + .85 * sin(2.6 * x - .6) * .9 - .12 * (x - 1); ln(x0 + x, f(x), 0, 6); from scipy.optimize import brentq; g = lambda t: f(t) - t; [dot(x0 + r, r, 1, 18, e=2) for a, b in zip(lin(0, 2, 60), lin(0, 2, 60)[1:]) if g(a) * g(b) < 0 for r in [brentq(g, a, b)]]


# ---------------------------------------------------------------- homotopía y homología

def _homo(c=(0, 1), n=9):
    f = lambda x: .55 * sin(pi * x * .9 + .3) * .9 + .15; g = lambda x: -.5 + .25 * cos(2.5 * x)
    x = lin(-1.15, 1.15, 200); A, B = np.c_[x, .62 * (1 - (x / 1.15) ** 2) + .12 * sin(3 * x) * (1 - (x / 1.15) ** 2)], np.c_[x, -.68 * (1 - (x / 1.15) ** 2) + .15 * sin(4 * x) * (1 - (x / 1.15) ** 2)]
    for k in range(n): s = k / (n - 1); q = A * (1 - s) + B * s; ln(q[:, 0], q[:, 1], mix(*c, s), 6 if k in (0, n - 1) else 2.5, 1 if k in (0, n - 1) else .85)


@d("homotopia")
def _():
    cam(1); _homo(); dot(-1.15, 0, 2, 16); dot(1.15, 0, 2, 16); tx(0, .85, "$f$", 32, 0); tx(0, -.88, "$g$", 32, 1)


@d("grupo-fundamental")
def _():
    cam(1.04); P = blob(0, 0, .85, (.06, .04)); poly(P, 3, .25, 5); [poly(np.c_[x + .17 * cos(T), y + .17 * sin(T)], 7, 1, 4.5, 3, z=2.4) for x, y in ((-.52, .12), (.55, .1))]; o = A2(0, -.55)
    for s, c in ((-1, 0), (1, 1)): t = lin(0, 1, 200); a = -pi / 2 + s * .0; q = np.c_[s * (.55 * sin(pi * t) * 1.0 + .36 * sin(tau * t) * 0), 0 * t]; K = np.array([o, (s * .85, -.42), (s * .95, .35), (s * .25, .42), o]); from scipy.interpolate import splprep, splev; tck, _u = splprep(K.T, s=0, k=3); X, Y = splev(lin(0, 1, 200), tck); ln(X, Y, c, 5.5); i = 95; arr((X[i], Y[i]), (X[i + 3], Y[i + 3]), c, 5, hs=24)
    dot(*o, 2, 17); tx(.0, -.74, "$x_0$", 26)


@d("espacio-simplemente-conexo")
def _():
    cam(1.02); poly(blob(0, 0, .88, (.07, .05)), 4, .25, 5); [(lambda q: ln(q[:, 0], q[:, 1], mix(0, 1, k / 6), 5 - .5 * k))(blob(.1 * k / 6, 0, .62 * (1 - k / 6.6), (.2, .1), (3, 2), 1.3, .5)) for k in range(6)]; dot(.1, 0, 2, 14)


@d("espacio-contractil")
def _():
    cam(1.04); p = blob(0, 0, .9, (.18, .1), (5, 2), 1.25); [poly(p * k ** 1 + (0, 0), mix(3, 1, i / 7), .16, 3.5) for i, k in enumerate((1, .84, .68, .53, .39, .26, .14))]; dot(0, 0, 2, 16); [arr(A2(1.25 * .86 * cos(a), .86 * sin(a)), A2(1.25 * .5 * cos(a), .5 * sin(a)), 0, 3.5, hs=14) for a in np.arange(8) * tau / 8 + .2]


@d("equivalencia-homotopica")
def _():
    cam(1); poly(np.c_[-.95 + .52 * cos(T), .52 * sin(T)], 3, .45, 5); poly(np.c_[-.95 + .2 * cos(T), .2 * sin(T)], 7, 1, 4, 3, z=2.5); [arr((-.95 + r0 * cos(a), r0 * sin(a)), (-.95 + r1 * cos(a), r1 * sin(a)), 0, 2.5, hs=10) for a in np.arange(8) * tau / 8 for r0, r1 in ((.5, .39),)]; circ(.95, 0, .4, 0, 0, 8); tx(0, 0, "$\\simeq$", 60)


@d("grado-de-una-aplicacion")
def _():
    cam(1.04); circ(0, 0, .42, 2, 0, 4, .8); t = lin(0, 3 * tau, 1200); r = .72 + .035 * t / tau + .03 * sin(t / 3) * 0; ln(r * cos(t), r * sin(t), 0, 5); [arr((r * cos(a), r * sin(a)), (r * cos(a + .05), r * sin(a + .05)), 1, 5, hs=22) for a, r in ((.8, .73), (2.6, .78), (4.6, .8))]; seg((r[-1], 0), (r[0], 0), c=0, w=5); tx(0, 0, "3", 60, 1)


@d("espacio-recubridor")
def _():
    ver(35, 18, .78, 0, .02); t = lin(0, 7 * pi, 900); cur(np.c_[.72 * cos(t), .72 * sin(t), -.45 + 1.55 * t / (7 * pi)], .04, 0); cur([(.72 * cos(q), .72 * sin(q), -1.05) for q in T[::3]], .045, 3); a = .9; [bola((.72 * cos(a), .72 * sin(a), -.45 + 1.55 * (a + tau * k) / 7 / pi), .075, 1) for k in range(3)]; bola((.72 * cos(a), .72 * sin(a), -1.05), .075, 1); s3seg((.72 * cos(a), .72 * sin(a), -1.05), (.72 * cos(a), .72 * sin(a), 1.0), .012, 2)


@d("fibrado-de-hopf")
def _():
    ver(30, 34, .5)
    for k, (th, n) in enumerate(((.55, 10), (1.0, 14), (1.5, 18))):
        for j in range(n):
            f = tau * j / n; a, b = cos(th / 2), sin(th / 2); t = lin(0, tau, 260); x1, x2 = a * cos(t + f), a * sin(t + f); x3, x4 = b * cos(t), b * sin(t); w = 1 - x4 * 1.0; P = np.c_[x1 / w, x2 / w, x3 / w]; cur(P, .03, col(tuple(rueda(np.array([f]), .58, .62)[0])))


@d("grupos-de-homotopia-superiores")
def _():
    cam(1); ver(35, 24, .62, -.75, 0); esf(.95, 3, malla=(16, 10)); M = [["$\\mathbb{Z}$", "0", "0", "0"], ["0", "$\\mathbb{Z}$", "$\\mathbb{Z}$", "$\\mathbb{Z}_2$"], ["0", "0", "$\\mathbb{Z}$", "$\\mathbb{Z}_2$"]]; mat(M, None, .34, .78, -.08, lambda i, j, v: 6 if v == "0" else 0 if "2" not in v else 1, 20); [tx(.78 + (j - 1.5) * .34, .58, f"$\\pi_{j + 1}$", 20) for j in range(4)]


@d("teorema-de-hurewicz")
def _():
    cam(1); ver(35, 26, .6, -.95, 0); esf(.72, 3, malla=(14, 8)); tx(-.95, -.72, "$\\pi_n$", 34, 3); arr((-.35, 0), (.35, 0), 0, 6, hs=24); tx(0, .22, "$h$", 32, 0); [poly(p, c, .55, 4, 2) for p, c in (([(.6, -.4), (1.35, -.4), (.98, .42)], 1), ([(1.35, -.4), (1.5, .3), (.98, .42)], 5))]; tx(1.0, -.72, "$H_n$", 34, 1)


@d("cohomologia")
def _():
    cam(1); X = (-1.12, 0, 1.12)
    for i, x in enumerate(X): conj(x, 0, .4, .78, 3, .22, 4); conj(x, 0, .29, .54, 0, .45, 3.5); conj(x, 0, .16, .28, 1, .75, 3)
    for a, b in zip(X, X[1:]): poly([(a, .78), (b, .28), (b, -.28), (a, -.78)], 5, .18, 0, z=1); arr((a + .44, .0), (b - .44, 0), 2, 3.5, hs=14);
    [tx(x, -.92, f"$C^{k}$", 24) for x, k in zip(X, ("{n-1}", "n", "{n+1}"))]; [tx(x, .18, "$d$", 24) for x in (-.56, .56)]


@d("homologia")
def _():
    ver(35, 40, .8); toro(.98, .44, 3, malla=(0, 0)); f = lambda u, v, r=.455: A2((.98 + r * cos(v)) * cos(u), (.98 + r * cos(v)) * sin(u), r * sin(v)); cur([f(.55, v) for v in T[::4]], .035, 1); cur([f(u, 1.25) for u in T[::3]], .035, 0); cur([f(2.2 + .3 * cos(t), 1.2 + .55 * sin(t)) for t in T[::5]], .03, 4); tx(1.25, -.62, "$a$", 30, 1); tx(-1.25, -.62, "$b$", 30, 0); tx(1.25, .72, "$0$", 30, 4)


@d("numeros-de-betti")
def _():
    cam(1.03); [dot(x, y, 0, 24, e=2) for x, y in ((-1.2, .35), (-.92, .05), (-1.22, -.2))]; t = T; ln(.0 + .35 * cos(t), .05 + .35 * sin(t), 1, 8); circ(1.05, .05, .4, 3, .4, 5); ln(1.05 + .4 * cos(t), .05 + .13 * sin(t), 2, 2.2, .8, "--"); [tx(x, -.72, f"$b_{k}$", 34, c) for k, (x, c) in enumerate(((-1.1, 0), (0, 1), (1.05, 3)))]


@d("cohomologia-de-de-rham")
def _():
    win(-2.4, 2.4, -1.508, 1.508); campo(lambda x, y: -y / (x * x + y * y + .02), lambda x, y: x / (x * x + y * y + .02), 3, 1.0, 2.0); poly(np.c_[.3 * cos(T), .3 * sin(T)], 7, 1, 4.5, 1, z=5); ln(1.02 * cos(T), 1.02 * sin(T), 0, 6); arr((1.02 * cos(2.2), 1.02 * sin(2.2)), (1.02 * cos(2.25), 1.02 * sin(2.25)), 0, 6, hs=28)


@d("dualidad-de-poincare")
def _():
    cam(1); V_ = {}; P = np.array([(x * .46 + (y % 2) * .23, y * .4) for y in range(-3, 4) for x in range(-4, 5)]); from scipy.spatial import Delaunay; D_ = Delaunay(P); C = P[D_.simplices].mean(1); [seg(*P[[s[0], s[1], s[2], s[0]]], c=3, w=3.2) for s in D_.simplices]; [seg(C[i], C[j], c=0, w=3.2) for i, v in enumerate(D_.neighbors) for j in v if j > i]; [dot(*p, 3, 11) for p in P]; [dot(*p, 0, 9) for p in C]


@d("sucesion-de-mayer-vietoris")
def _():
    cam(1); P = blob(0, 0, .6, (.05, .02)); conj(-.42, 0, .92, .68, 3, .35, 4.5); conj(.42, 0, .92, .68, 1, .35, 4.5); tx(-.88, 0, "$A$", 42); tx(.88, 0, "$B$", 42); tx(0, 0, "$A\\cap B$", 28); [arr((x, -.82), (x + .5, -.82), 0, 3.5, hs=15) for x in (-1.2, -.25, .7)]


@d("teorema-de-seifert-van-kampen")
def _():
    cam(1); poly(blob(-.48, 0, .62, (.05, .03), ex=1.35), 3, .32, 4.5); poly(blob(.48, 0, .62, (.05, .03), ex=1.35, fa=2), 1, .32, 4.5); [poly(np.c_[x + .13 * cos(T), .13 * sin(T)], 7, 1, 3.5, 2, z=2.6) for x in (-.78, .78)]
    for s, c in ((-1, 0), (1, 4)): K = A2((0, 0), (s * .6, -.38), (s * 1.15, 0), (s * .6, .38), (0, 0)); from scipy.interpolate import splprep, splev; tck, _u = splprep(K.T, s=0, k=3); X, Y = splev(lin(0, 1, 160), tck); ln(X, Y, c, 5); arr((X[78], Y[78]), (X[81], Y[81]), c, 5, hs=22)
    dot(0, 0, 2, 16); tx(-1.2, .78, "$U$", 34, 3); tx(1.2, .78, "$V$", 34, 1)


@d("k-teoria")
def _():
    ver(35, 24, .86, 0, -.18); cur([(cos(t), sin(t), -.45) for t in T[::3]], .03, 2)
    for k, f in enumerate(np.arange(22) * tau / 22): p = A2(cos(f), sin(f), 0); n = A2(0, 0, 1); s3seg(p * 1 + (0, 0, -.45), p + (0, 0, .25), .014, 3); a = f / 2 * 1.0; o = p + (0, 0, .62); s3seg(o - .22 * (cos(a) * n + sin(a) * p), o + .22 * (cos(a) * n + sin(a) * p), .02, 1)


@d("conjetura-de-novikov")
def _():
    ver(90, 34, .56); toro(.55, .27, 3, at=(1.2, 0, 0), malla=(18, 9)); sur(lambda u, v: (lambda q: (-1.2 + (.55 + q * cos(v)) * cos(u), (.55 + q * cos(v)) * sin(u), q * sin(v) + .1 * sin(3 * u)))(.25 + .05 * sin(4 * u + 2 * v)), c=0, malla=(18, 9)); tx(0, 0, "$\\simeq$", 50); tx(0, -.7, "$\\sigma(M)=\\sigma(N)$", 28)


@d("conjetura-de-andrews-curtis")
def _():
    cam(1); ch = [["x", "x", "y", "X", "Y", "Y"], ["x", "y", "X", "y"], ["x", "y"], ["x"], []];
    for k, w in enumerate(ch): y = .75 - .38 * k; [(circ(-.95 + .3 * i, y, .13, 3 if q in "xX" else 1, .9, 2, e=2), tx(-.95 + .3 * i, y, f"${q.lower()}$" if q.islower() else f"$\\bar{{{q.lower()}}}$", 20, 7)) for i, q in enumerate(w)]; (arr((1.05, y - .06), (1.05, y - .32), 0, 3.5, hs=14) if k < 4 else None)
    tx(-.95, -.77, "$1$", 34, 0); tx(1.35, .0, "?", 50, 1)


# ---------------------------------------------------------------- complejos

@d("formula-de-euler-para-poliedros")
def _():
    ver(28, 20, .8, -.48, 0); v = np.array(solidos(20)); poliedro(v, (3,), .55, 0, .028); [bola(p, .065, 1) for p in v]; [tx(1.05, y, t, 30, c) for y, t, c in ((.6, "$V=12$", 1), (.2, "$E=30$", 0), (-.2, "$F=20$", 3), (-.68, "$\\chi=2$", 2))]


@d("caracteristica-de-euler")
def _():
    ver(30, 22, .62, -.8, 0); v = np.array(solidos(6)); poliedro(v * 1.05, (3, 4, 5), rb=.04); [bola(p * 1.05, .085, 1) for p in v]; bolas_ = [(dot(x, y, c, 46, e=2), tx(x, y, t, 22, 7)) for x, y, c, t in ((.2, .12, 1, "8"), (.72, .12, 0, "12"), (1.24, .12, 3, "6"))]; tx(.46, .12, "−", 34); tx(.98, .12, "+", 34); tx(.72, -.4, "= 2", 44)


@d("triangulacion")
def _():
    ver(35, 24, .9); from scipy.spatial import ConvexHull; n = 110; k = np.arange(n) + .5; V_ = np.array([S(np.arccos(1 - 2 * i / n), pi * (1 + 5 ** .5) * i) for i in k]); H = ConvexHull(V_); [cara(V_[s], CG[(i * 7) % 5] if i % 1 == 0 else 3, 1, 2, .008) for i, s in enumerate(H.simplices) if V_[s].mean(0) @ L.s3.R[2] > -.1]


@d("complejo-simplicial")
def _():
    cam(1.02); P = A2((-1.25, -.35), (-.75, .5), (-.35, -.45), (.2, .25), (.1, -.75), (.75, -.35), (.8, .6), (1.3, .05), (-1.2, .75)); [poly(P[list(s)], c, .55, 0) for s, c in (((0, 1, 2), 3), ((1, 2, 3), 5), ((2, 3, 4), 4), ((3, 5, 6), 1))]; [seg(P[a], P[b], c=0, w=4) for a, b in ((0, 1), (0, 2), (1, 2), (1, 3), (2, 3), (2, 4), (3, 4), (3, 5), (3, 6), (5, 6), (5, 7), (6, 7), (1, 8), (4, 5))]; [dot(*p, 2, 16) for p in P]


@d("complejo-cw")
def _():
    cam(1); dot(-1.3, 0, 0, 20, e=2); [tx(x, -.8, f"$X^{k}$", 28) for x, k in ((-1.3, 0), (-.45, 1), (.85, 2))]; circ(-.45, 0, .36, 1, 0, 6); dot(-.81, 0, 0, 20, e=2); ver(60, 24, .62, .85, .02); esf(.85, 3, malla=(0, 0)); cur([(.86 * cos(t), .86 * sin(t), 0) for t in T[::3]], .035, 1); bola(S(pi / 2, 1.0, .87), .085, 0); [arr((x, 0), (x + .14, 0), 2, 4, hs=16) for x in (-1.12, .05)]


@d("simplice")
def _():
    cam(1); dot(-1.35, -.25, 0, 22); seg((-1.05, -.25), (-.6, -.25), c=0, w=5); [dot(x, -.25, 0, 16) for x in (-1.05, -.6)]; poly([(-.3, -.25), (.25, -.25), (-.02, .25)], 3, .5, 5, 0); [dot(x, y, 0, 16) for x, y in ((-.3, -.25), (.25, -.25), (-.02, .25))]; P = A2((.55, -.22), (1.2, -.38), (1.42, .02), (.98, .5)); poly(P[[0, 1, 3]], 1, .5, 5, 0); poly(P[[1, 2, 3]], 5, .6, 5, 0); seg(P[0], P[2], c=0, w=3, s="--"); [dot(*p, 0, 16) for p in P]; [tx(x, -.72, f"$\\Delta^{k}$", 28) for x, k in ((-1.35, 0), (-.82, 1), (-.02, 2), (1.0, 3))]


@d("homologia-persistente")
def _():
    cam(1); r = np.random.default_rng(3); a = lin(0, tau, 15)[:-1] + r.normal(0, .08, 14); p = np.c_[-.85 + (.5 + r.normal(0, .035, 14)) * cos(a), (.5 + r.normal(0, .035, 14)) * sin(a)]; [circ(*q, .17, 3, .25, 1.5) for q in p]; [seg(p[i], p[j], c=3, w=2) for i in range(14) for j in range(i) if np.hypot(*(p[i] - p[j])) < .34]; [dot(*q, 0, 11) for q in p]
    L_ = [(.0, 1.2), (.0, .3), (0, .26), (0, .22), (0, .33), (0, .2), (0, .28)]; [seg((.15 + u, .72 - .13 * i), (.15 + v, .72 - .13 * i), c=0, w=6) for i, (u, v) in enumerate(L_)]; [seg((.15 + u, -.4 - .16 * i), (.15 + v, -.4 - .16 * i), c=1, w=6) for i, (u, v) in enumerate(((.32, 1.12), (.28, .42), (.5, .58)))]; seg((.15, -.88), (.15, .88), c=2, w=2.5)


# ---------------------------------------------------------------- nudos

@d("nudo")
def _():
    ver(90, 89.9, .84); nudo(ocho(), 1200, .125, 0, dos=1)


@d("nudo-trebol")
def _():
    ver(90, 89.9, .82, 0, .06); nudo(trebol(.36, .32), 900, .15, 0)


@d("polinomio-de-jones")
def _():
    ver(90, 89.9, .54, 0, .0); t5 = lambda t: (.45 * (2 + .85 * cos(5 * t / 2 * 1.0)) * cos(t), .45 * (2 + .85 * cos(5 * t / 2)) * sin(t), .3 * sin(5 * t / 2)); nudo(t5, 1400, .15, 3, 0, 2 * tau, dos=5); [tx(x, y, t, 30, c) for x, y, t, c in ((-1.3, .7, "$V_+$", 4), (1.3, .7, "$V_-$", 1), (1.3, -.72, "$V_0$", 0))]


@d("polinomio-de-alexander")
def _():
    ver(90, 89.9, .62, 0, .14); nudo(trebol(.36, .32), 900, .14, 5); tx(0, -.8, "$t-1+t^{-1}$", 36, 0)


@d("enlace-de-hopf")
def _():
    ver(80, 55, .86); [nudo(f, 500, .115, c) for f, c in ((lambda t: (.0 * t + .12 * sin(t), -.38 + .68 * cos(t), .68 * sin(t) * .95), 0), (lambda t: (.68 * sin(t), .38 + .68 * cos(t), .12 * sin(t)), 3))]


@d("anillos-de-borromeo")
def _():
    ver(38, 26, .72); a, b = 1.15, .62; [nudo(f, 500, .085, c) for f, c in ((lambda t: (a * cos(t), b * sin(t), 0 * t), 0), (lambda t: (0 * t, a * cos(t), b * sin(t)), 1), (lambda t: (b * sin(t), 0 * t, a * cos(t)), 3))]


@d("numero-de-enlace")
def _():
    ver(90, 89.9, .86); w = lambda s: (lambda t: ((1.15 + .0) * cos(t) , (.28 * s) * cos(t) * 0 + .62 * sin(t) * .55 + s * .30 * cos(2 * t), s * .22 * sin(2 * t))); [nudo(w(s), 700, .085, c) for s, c in ((1, 0), (-1, 3))]; tx(0, -.82, "$\\mathrm{lk}=2$", 32)


@d("movimientos-de-reidemeister")
def _():
    cam(1.03); f = "#171f5c"
    def hilo(x, y, c, w=7, t=0): ln(x, y, "#12263a", w + 9, z=3 + t); ln(x, y, c, w, z=3.1 + t)
    t = lin(-1, 1, 200); hilo(-1.15 + .62 * (t ** 3 - .62 * t) * 1.5, .62 * t * 0 + .75 - 1.5 * (1 - t * t) * .0 + .72 * t * t - .55, 0) ; s = lin(-1, -.0, 100); hilo(-1.15 + .62 * (s ** 3 - .62 * s) * 1.5, .75 + .72 * s * s - .55, 0, t=1); y = lin(-.8, .8, 200); hilo(.0 - .2 * cos(pi * y / 1.0), y, 1); hilo(.0 + .2 * cos(pi * y / 1.0), y, 3, t=1)
    for (a, b), c, k in ((((.75, -.6), (1.5, .6)), 0, 0), (((1.5, -.6), (.75, .6)), 1, 1), (((.65, .18), (1.6, .18)), 3, 2)): q = lin(0, 1, 60); hilo(a[0] + (b[0] - a[0]) * q, a[1] + (b[1] - a[1]) * q, c, t=k)
    [tx(x, -.92, r, 26) for x, r in ((-1.15, "I"), (0, "II"), (1.12, "III"))]


# ---------------------------------------------------------------- topología general

@d("topologia")
def _():
    cam(1.02)
    for k, fam in enumerate((((),), ((0,),), ((0,), (0, 1)), ((0,), (1,), (0, 1)), ((0, 1), (1, 2), (1,)), ((2,), (0, 1)))):
        x, y = (-1.05, 0, 1.05)[k % 3], (.48, -.48)[k // 3]; P = [(x - .28, y), (x, y), (x + .28, y)]; conj(x, y, .46, .38, 3, .18, 3.5); [conj(np.mean([P[i][0] for i in s]), y, .13 + .14 * (len(s) - 1), .15 + .07 * (len(s) - 1), CG[2 + j], .3, 2.5) for j, s in enumerate(fam) if s]; [dot(*p, 0, 13) for p in P]


@d("topologia-discreta")
def _():
    cam(1); r = np.random.default_rng(2); [(circ(x + dx, y + dy, .12, CG[(i * 3 + j * 2) % 5], .3, 3, ), dot(x + dx, y + dy, 2, 11)) for i, x in enumerate(lin(-1.25, 1.25, 8)) for j, y in enumerate(lin(-.72, .72, 5)) for dx, dy in [r.uniform(-.03, .03, 2)]]


@d("topologia-producto")
def _():
    cam(1.02); rect(-.6, -.42, 1.1, .85, 3, .15, 3.5); rect(-.15, -.42, .5, .85, 0, .35, 0); rect(-.6, .05, 1.1, .5, 1, .35, 0); rect(-.15, .05, .5, .5, 2, .45, 4); seg((-.6, -.72), (1.1, -.72), c=2, w=3); seg((-.15, -.72), (.5, -.72), c=0, w=9); seg((-.9, -.42), (-.9, .85), c=2, w=3); seg((-.9, .05), (-.9, .5), c=1, w=9); tx(.17, -.92, "$U$", 26, 0); tx(-1.12, .28, "$V$", 26, 1)


@d("topologia-cociente")
def _():
    cam(1); seg((-1.4, 0), (-.5, 0), c=3, w=8); dot(-1.4, 0, 1, 20, e=2); dot(-.5, 0, 1, 20, e=2); arc(-.95, -.02, .45, .35, pi - .35, 0, 3.5, s="--"); tx(-1.4, -.28, "0", 28); tx(-.5, -.28, "1", 28); arr((-.15, 0), (.4, 0), 2, 5, hs=20); circ(1.0, 0, .42, 3, 0, 8); dot(1.0, .42, 1, 22, e=2); tx(1.0, .7, "$0\\sim1$", 26, 1)


@d("compactificacion-de-alexandrov")
def _():
    ver(35, 20, .78, 0, .04); esf(.72, 3, (0, 0, 0), a=.62, malla=(16, 10)); pl((0, 0, -.74), (1.45, 0, 0), (0, 1.45, 0), 5, .55, (10, 10)); N = A2(0, 0, .74); bola(N, .085, 0); tx(*(A2(*p3(0, 0, .74)) + (.18, .1)), "$\\infty$", 34, 0)
    for f in np.arange(7) * tau / 7 + .3: P = A2(1.25 * cos(f), 1.25 * sin(f), -.74); s3seg(N, P, .011, 2); bola(P, .045, 1)


@d("curva-seno-del-topologo")
def _():
    win(-.06, .68, -1.35, 1.35); x = np.r_[lin(.0015, .02, 9000), lin(.02, .7, 5000)]; seg((0, -1), (0, 1), c=1, w=8); ln(x, sin(1 / x), 0, 2.2)


@d("conexion")
def _():
    cam(1); poly(blob(-.85, 0, .5, (.12, .08), ex=1.1), 3, .45, 5); [poly(blob(x, y, r, (.1, .06), ex=1.0, fa=2), 1, .45, 5) for x, y, r in ((.6, .35, .3), (1.15, -.3, .33))]; seg((.15, -.85), (.15, .85), c=2, w=2, s="--")


@d("conexion-por-caminos")
def _():
    cam(1); t = lin(0, 1, 300); poly(blob(0, 0, .88, (.1, .08), (3, 2), 1.4), 4, .22, 5); X, Y = -.95 + 1.9 * t, .35 * sin(tau * 1.3 * t) * (1 - .2 * t) - .12; ln(X, Y, 0, 6); arr((X[150], Y[150]), (X[154], Y[154]), 0, 6, hs=26); dot(X[0], Y[0], 1, 19, e=2); dot(X[-1], Y[-1], 1, 19, e=2); tx(X[0] - .05, Y[0] + .25, "$x$", 30); tx(X[-1], Y[-1] - .25, "$y$", 30)


@d("conjunto-abierto")
def _():
    cam(1); P = blob(0, 0, .85, (.12, .07)); poly(P, 3, .3, 0); ln(P[:, 0], P[:, 1], 3, 5, s="--"); [(circ(x, y, r, 0, .3, 3.5), dot(x, y, 2, 12)) for x, y, r in ((.05, .1, .36), (-.78, .12, .16), (.62, -.32, .15), (.9, .25, .1))]


@d("conjunto-cerrado")
def _():
    cam(1); P = blob(0, 0, .85, (.12, .07)); poly(P, 5, .35, 7); q = P[40]; o = A2(-.7, -.3); [dot(*(o + (q - o) * (1 - .62 ** k) + A2(0, .12 * sin(k) * .7 ** k)), 0, 15 - k, e=None) for k in range(10)]; dot(*q, 1, 20, e=2)


@d("frontera")
def _():
    cam(1); P = blob(0, 0, .85, (.14, .08)); poly(P, 3, .3, 0); ln(P[:, 0], P[:, 1], 0, 10); q = P[70]; circ(*q, .26, 1, .2, 4); dot(*q, 1, 14); tx(-.15, -.05, "$\\partial A$", 44, 0)


@d("punto-de-acumulacion")
def _():
    cam(1); o = A2(.0, 0); r = np.random.default_rng(7); [circ(0, 0, q, 1, .1, 2.6) for q in (.88, .55, .3)]; [dot(q * cos(a) * 1.35, q * sin(a), 0, 3.5 + 8 * q) for q, a in zip(1.05 * .95 ** np.arange(95), r.uniform(0, tau, 95))]; dot(0, 0, 1, 17, e=2)


@d("compacidad")
def _():
    cam(1.04); P = blob(0, 0, .6, (.1, .06), ex=1.5); B = [(-.78, .05, .42), (-.35, .38, .42), (-.3, -.35, .42), (.2, .0, .45), (.5, .42, .4), (.62, -.32, .42), (.95, .08, .35)]; r = np.random.default_rng(4); [circ(*(r.uniform(-1, 1), r.uniform(-.6, .6)), r.uniform(.2, .45), 6, .03, 1.2, .5) for _ in range(26)]; poly(P, 3, .55, 4.5); [circ(x, y, q, 0, .1, 4) for x, y, q in B]


@d("teorema-de-heine-borel")
def _():
    cam(1); seg((-1.6, -.1), (1.6, -.1), c=2, w=2.5); seg((-1.0, -.1), (1.0, -.1), c=3, w=12); [dot(x, -.1, 3, 20, e=2) for x in (-1, 1)]
    for a, b, c in ((-1.22, -.62, 0), (-.78, -.1, 1), (-.28, .42, 4), (.25, .85, 5), (.68, 1.25, 0)): y = -.1; conj((a + b) / 2, y, (b - a) / 2, .42, c, .2, 4)


@d("espacio-de-hausdorff")
def _():
    cam(1); [(circ(x, y, .52, c, .3, 0), ln(x + .52 * cos(T), y + .52 * sin(T), c, 5, s="--"), dot(x, y, 2, 16), tx(x + .18, y - .02, t, 30), tx(x, y + .68, u, 30, c)) for x, y, c, t, u in ((-.75, -.12, 3, "$x$", "$U$"), (.75, -.12, 1, "$y$", "$V$"))]


@d("espacio-metrico")
def _():
    cam(1); x, y, z = A2(-1.1, -.5), A2(1.15, -.3), A2(.0, .62); seg(x, y, c=3, w=5); seg(y, z, c=4, w=5); seg(z, x, c=0, w=5); [circ(*p, .24, c, .25, 3) for p, c in ((x, 3), (y, 4), (z, 0))]; [dot(*p, 2, 16) for p in (x, y, z)]; tx(.0, -.62, "$d(x,z)$", 24, 3); tx(-.85, .22, "$d(x,y)$", 24, 0); tx(.95, .32, "$d(y,z)$", 24, 4)


@d("espacio-metrico-completo")
def _():
    cam(1); L_ = A2(.75, .1); n = np.arange(26); p = np.c_[L_[0] - 2.1 * .84 ** n * cos(.9 * n * .55), L_[1] + .85 * .84 ** n * sin(.9 * n)]; ln(p[:, 0], p[:, 1], 3, 2, .7); [dot(*q, 0, 14 * .95 ** i) for i, q in enumerate(p)]; [circ(*L_, r, 1, .12, 2.5) for r in (.45, .25)]; dot(*L_, 1, 17, e=2)


@d("teorema-de-baire")
def _():
    cam(1); r = np.random.default_rng(6); rect(-1.6, -1.1, 1.6, 1.1, 3, .4, 0)
    for k in range(5): c = CG[k]; a = r.uniform(0, pi); t = lin(-2.5, 2.5, 200); x, y = t * cos(a) + r.uniform(-.4, .4), t * sin(a) + r.uniform(-.4, .4) + .2 * sin(3 * t + k); ln(x, y, 7, 9); ln(x, y, c, 2.5)
    [dot(r.uniform(-1.5, 1.5), r.uniform(-.95, .95), 2, 4, a=.8) for _ in range(150)]


@d("teorema-de-tijonov")
def _():
    cam(1); X = lin(-1.25, 1.25, 7); r = np.random.default_rng(5); H = r.uniform(.45, .8, 7); [(seg((x, -h), (x, h), c=c, w=9), [seg((x - .07, s * h), (x + .07, s * h), c=c, w=6) for s in (1, -1)]) for x, h, c in zip(X, H, CG)]; Y = r.uniform(-.4, .4, 7); ln(X, Y, 2, 3.5); [dot(x, y, 2, 14, e=7) for x, y in zip(X, Y)]; tx(1.5, 0, "…", 36)


@d("lema-de-urysohn")
def _():
    ver(30, 30, .8, 0, -.22); f = lambda x, y: .85 / (1 + exp(-5 * (y + .12 * sin(3 * x)))); graf(f, 1.15, porz((3, 5, 1, 0), 0, .85), malla=(14, 14)); tx(*(A2(*p3(1.15, -1.0, 0)) + (.0, -.14)), "$f=0$", 24, 3); tx(*(A2(*p3(-.2, 1.2, .9)) + (.0, .17)), "$f=1$", 24, 0)


@d("teorema-de-extension-de-tietze")
def _():
    ver(38, 32, .8, 0, -.12); f = lambda x, y: .35 * sin(2.2 * x) * cos(1.6 * y) + .25 * y * 0; graf(f, 1.2, 3, a=.55, malla=(14, 14)); [sur(lambda u, v: (x + v * cos(u), y + v * sin(u), f(x + v * cos(u), y + v * sin(u)) + .02), (0, tau), (0, r), 0, 500, 250) for x, y, r in ((.55, -.4, .38), (-.45, .5, .42))]


@d("teorema-de-invariancia-del-dominio")
def _():
    cam(1); seg((-1.35, 0), (-.45, 0), c=0, w=9); rect(.5, -.42, 1.34, .42, 3, .6, 5); tx(.02, 0, "$\\cong$", 60, 1); seg((-.14, -.17), (.18, .2), c=1, w=6); tx(-.9, -.65, "$\\mathbb{R}$", 36, 0); tx(.92, -.7, "$\\mathbb{R}^2$", 36, 3)


@d("teorema-de-inmersion-de-whitney")
def _():
    t = T; cam(1); ln(-.85 + .55 * sin(t), .55 * sin(2 * t) * .9, 1, 7); dot(-.85, 0, 2, 15); arr((-.15, 0), (.3, 0), 2, 5, hs=20); ver(35, 25, .62, .95, 0); u = T; cur(np.c_[.0 * u + .5 * cos(u), .85 * sin(u), .85 * sin(2 * u) * .9], .055, 0); tx(-.85, -.85, "$\\mathbb{R}^2$", 28); tx(.95, -.85, "$\\mathbb{R}^3$", 28)


@d("teorema-de-la-curva-de-jordan")
def _():
    cam(1.03); t = lin(0, 1, 900); a = 5.2 * pi * t ** .62 + .3; r = .1 + .78 * t ** .72 + .022 * sin(14 * a / 3); C = np.c_[1.45 * r * cos(a), r * sin(a)]; N = np.gradient(C, axis=0); N = np.c_[-N[:, 1], N[:, 0]] / np.hypot(*N.T)[:, None]; w = (.085 * np.sqrt(np.clip(1 - (2 * t - 1) ** 30, 0, 1)))[:, None]; P = np.r_[C + w * N, (C - w * N)[::-1]]; rect(-2, -2, 2, 2, 3, .22, 0, z=.8); poly(P, 0, .65, 6, 2); dot(*C[700], 1, 15, e=2); dot(1.3, .78, 2, 15)


@d("teorema-de-borsuk-ulam")
def _():
    ver(35, 22, .9); esf(.95, lambda U, V_, x, y, z: rampa(.5 + .45 * sin(3 * x + 1.5 * z) * cos(2.4 * y - z), (3, 4, 0, 1)), malla=(16, 10)); p = S(1.0, 1.95, .97); bola(p, .075, 2); s3seg(p, p * 1.35, .02, 2); s3seg(-p, -p * 1.35, .02, 2); bola(-p * 1.35, .055, 2); bola(p * 1.35, .055, 2)


@d("teorema-del-sandwich-de-jamon")
def _():
    ver(38, 20, .82, 0, 0); g = lambda z, h, c, f: (sur(lambda u, v: (lambda q: (q * .95 * np.sign(cos(u)) * np.abs(cos(u)) ** .55, q * .95 * np.sign(sin(u)) * np.abs(sin(u)) ** .55, 0 * u + z + h))(v * (1 + f * sin(9 * u))), (0, tau), (0, 1), c, 900, 400), sur(lambda u, v: (lambda q: (q * .95 * np.sign(cos(u)) * np.abs(cos(u)) ** .55, q * .95 * np.sign(sin(u)) * np.abs(sin(u)) ** .55, z + h * v))(1 + f * sin(9 * u)), (0, tau), (0, 1), mix(c, 7, .2), 900, 200)); g(-.62, .26, "#e9b667", 0); g(-.32, .1, "#f08a8a", .05); g(-.18, .07, "#ffd84d", .03); g(-.07, .26, "#e9b667", 0); pl((0, 0, -.15), (.35, 1.25, .0), (.0, .0, .95), 3, .5, (6, 6))


@d("homeomorfismo")
def _():
    ver(90, 26, .62); toro(.58, .27, 0, at=(1.15, 0, 0), malla=(18, 9)); r = .62
    sur(lambda u, v: (-1.35 + .45 * cos(u), .45 * sin(u), v), (0, tau), (-.5, .5), 3, malla=(16, 6)); sur(lambda u, v: (-1.35 + v * cos(u), v * sin(u), 0 * u - .5), (0, tau), (0, .45), 3, 400, 200); sur(lambda u, v: (-1.35 + (.38 + 0 * v) * cos(u), .38 * sin(u), v), (0, tau), (-.48, .5), 5, malla=(16, 6)); t = lin(-pi / 2, pi / 2, 100); cur(np.c_[-1.35 - .45 - .34 * cos(t), 0 * t, .33 * sin(t)], .07, 3); arr((-.14, 0), (.18, 0), 2, 5, hs=20); arr((.18, 0), (-.14, 0), 2, 5, hs=20)


@d("difeomorfismo")
def _():
    cam(1); n = 9; s = lin(-.5, .5, 120); g = lambda x, y: (.92 + x + .12 * sin(5 * y + 1) + .05 * cos(6 * x), y + .13 * sin(5 * x) - .05 * cos(7 * y))
    for k in lin(-.5, .5, n): seg((-.9 + k, -.5), (-.9 + k, .5), c=3, w=3); seg((-1.4, k), (-.4, k), c=3, w=3); ln(*g(0 * s + k, s), 0, 3); ln(*g(s, 0 * s + k), 0, 3)
    arr((-.22, 0), (.2, 0), 2, 5, hs=20)


@d("particion-de-la-unidad")
def _():
    win(-.2, 5.2, -.2, 1.35); grid((.5, .25)); b = lambda x, c: np.exp(-((x - c) / .42) ** 4 * 1.4); x = lin(-.5, 5.5, 900); C = np.arange(-1, 8) * .85; S_ = sum(b(x, c) for c in C); [(L.ax.fill_between(x, 0, b(x, c) / S_, color=col(CG[i % 5]), alpha=.35, lw=0, zorder=2), ln(x, b(x, c) / S_, CG[i % 5], 5)) for i, c in enumerate(C)]; seg((-.5, 1), (5.5, 1), c=2, w=3, s="--"); seg((-.5, 0), (5.5, 0), c=2, w=2.5)


@d("bola-y-esfera")
def _():
    ver(90, 22, .74); sur(lambda u, v: (1.0 + .82 * sin(v) * cos(u), .82 * sin(v) * sin(u), .82 * cos(v)), (pi / 2 + .62, pi * 2.5 - .75), (0, pi), 0, 900, 600, malla=(14, 10)); [sur(lambda u, v: (1.0 + u * sin(v) * cos(b), u * sin(v) * sin(b), u * cos(v)), (0, .82), (0, pi), 1, 400, 600) for b in (pi / 2 + .62, pi / 2 - .75)]; esf(.82, 3, (-1.0, 0, 0), a=.5, malla=(16, 10)); tx(p3(1, 0, 0)[0], -.82, "$B^3$", 30, 0); tx(p3(-1, 0, 0)[0], -.82, "$S^2$", 30, 3)


@d("problema-del-cuadrado-inscrito")
def _():
    cam(1.03); from scipy.optimize import fsolve; f = lambda t: np.array([1.12 * (.72 + .12 * cos(3 * t + .6) + .09 * sin(2 * t)) * cos(t) * 1.25, 1.05 * (.72 + .12 * cos(3 * t + .6) + .09 * sin(2 * t)) * sin(t)]); P = f(T).T; poly(P, 3, .2, 6)
    def g(q): a, b, c, e = [f(x) for x in q]; u = b - a; return np.r_[c - b - A2(-u[1], u[0]), e - a - A2(-u[1], u[0])]
    r = np.random.default_rng(1)
    for _ in range(200):
        q, _i, ok, _m = fsolve(g, np.sort(r.uniform(0, tau, 4)), full_output=True); K = np.array([f(x) for x in q])
        if ok == 1 and np.hypot(*(K[0] - K[1])) > .4: break
    poly(K, 0, .4, 6); [dot(*k, 1, 18, e=2) for k in K]
