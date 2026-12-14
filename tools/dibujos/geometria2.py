"""Geometría diferencial, algebraica, hiperbólica y esférica."""
from escenas import *

T = lin(0, tau, 400)
A3 = lambda *a: np.array(a, float)


def S(t, f, r=1.0):
    """Punto de la esfera con colatitud t y longitud f."""
    return np.array([r * sin(t) * cos(f), r * sin(t) * sin(f), r * cos(t)])


def gran(a, b, n=80, r=1.0):
    """Arco de círculo máximo entre a y b."""
    a, b = a / np.linalg.norm(a), b / np.linalg.norm(b)
    w = np.arccos(np.clip(a @ b, -1, 1))
    t = lin(0, 1, n)[:, None]
    return r * (sin((1 - t) * w) * a + sin(t * w) * b) / sin(w)


def cur(P, r=.025, c=0):
    P = np.asarray(P, float)
    tubo(P[:, 0], P[:, 1], P[:, 2], r, c)


def bola(p, r=.05, c=1):
    esf(r, c, tuple(p), n=160)


def pl(o, u, v, c=3, a=.4, malla=(4, 4), n=420):
    """Trozo de plano centrado en o, con semilados u y v."""
    sur(lambda s, t: tuple(o[i] + s * u[i] + t * v[i] for i in range(3)), (-1, 1), (-1, 1), c, n, n, a, malla, gr=.02)


def der(f, p, q, e=1e-4):
    g = lambda *a: np.array(f(*a), float)
    return (g(p + e, q) - g(p - e, q)) / 2 / e, (g(p, q + e) - g(p, q - e)) / 2 / e


def geod(f, u, v, du, dv, largo, n=700):
    """Geodésica de la superficie f(u, v), integrada paso a paso."""
    g = lambda *a: np.array(f(*a), float)
    def ac(u, v, a, b):
        fu, fv = der(f, u, v)
        e = 1e-3
        s = (g(u + e * a, v + e * b) - 2 * g(u, v) + g(u - e * a, v - e * b)) / e ** 2
        M = np.array([[fu @ fu, fu @ fv], [fu @ fv, fv @ fv]])
        return -np.linalg.solve(M, [fu @ s, fv @ s])
    fu, fv = der(f, u, v)
    k = np.linalg.norm(fu * du + fv * dv)
    y = np.array([u, v, du / k, dv / k], float)
    h = largo / n
    F_ = lambda y: np.r_[y[2:], ac(*y)]
    R = [y]
    for _ in range(n):
        a = F_(y); b = F_(y + h / 2 * a); y = y + h * b
        R.append(y)
    R = np.array(R)
    return R[:, 0], R[:, 1], np.array([g(*q[:2]) for q in R])


def impl3(F_, R=1.3, c=0, c2=None, pasos=220, caja=0):
    """Superficie implícita F(x, y, z)=0 dentro de una bola (o caja) de radio R, rayo a rayo."""
    s = L.s3
    (x0, x1), (y0, y1) = L.ax.get_xlim(), L.ax.get_ylim()
    X, Y = np.meshgrid(x0 + (np.arange(s.W) + .5) / s.W * (x1 - x0), y1 - (np.arange(s.H) + .5) / s.H * (y1 - y0))
    X, Y = X.ravel() - s.c[0], Y.ravel() - s.c[1]
    D_ = R * (1.75 if caja else 1.02)
    m = np.hypot(X, Y) < s.sc * D_ * 1.25
    X, Y = X[m], Y[m]
    def pt(q, X=X, Y=Y):
        k = (s.d - q) / s.sc / s.d
        return np.stack(np.broadcast_arrays(X * k, Y * k, q), -1) @ s.R
    den = (lambda P: np.abs(P).max(-1) < R) if caja else (lambda P: (P ** 2).sum(-1) < R * R)
    ev = lambda P: F_(P[..., 0], P[..., 1], P[..., 2])
    hit = np.full(X.shape, np.nan)
    q = lin(D_, -D_, pasos)
    P = pt(np.full(X.shape, q[0])); a, da = ev(P), den(P)
    for i in range(1, pasos):
        P = pt(np.full(X.shape, q[i])); b, db = ev(P), den(P)
        k = np.isnan(hit) & da & db & (a * b <= 0)
        hit[k] = q[i - 1] + (q[i] - q[i - 1]) * (a[k] / (a[k] - b[k] + 1e-15))
        a, da = b, db
    ok = np.isfinite(hit)
    X, Y, h = X[ok], Y[ok], hit[ok]
    lo, hi = h + (q[0] - q[1]) * .6, h - (q[0] - q[1]) * .6
    fa = ev(pt(lo, X, Y))
    for _ in range(14):
        mid = (lo + hi) / 2; f = ev(pt(mid, X, Y)); k = f * fa > 0
        lo, hi = np.where(k, mid, lo), np.where(k, hi, mid)
    P = pt((lo + hi) / 2, X, Y); e = 1e-4
    N = np.stack([ev(P + e * v) - ev(P - e * v) for v in np.eye(3)], -1)
    C = c(P) if callable(c) else np.broadcast_to(rgb(c), P.shape).copy()
    if c2 is not None:  # otra cara
        C = np.where(((N @ s.R.T)[:, 2] < 0)[:, None], rgb(c2), C)
    _v(P, N, C)


def _v(P, N, C):
    from motor import _pinta
    _pinta(P, N, C)


def pliega(p, q, h=1.04, it=40):
    """Teselado hiperbólico {p,q} en el disco: devuelve X, Y, paridad, vueltas y el punto plegado."""
    X, Y = pix(h)
    z = X + 1j * Y
    dentro = np.abs(z) < .9995
    z = np.where(dentro, z, 0)
    k = sqrt(cos(pi / q) ** 2 - sin(pi / p) ** 2)
    D_, r = cos(pi / q) / k, sin(pi / p) / k
    par, cap = np.zeros(X.shape, int), np.zeros(X.shape, int)
    for _ in range(it):
        a = np.angle(z) % (tau / p)
        f = a > pi / p
        par += f
        z = np.abs(z) * exp(1j * np.where(f, tau / p - a, a))
        w = np.abs(z - D_) < r
        par += w; cap += w
        z = np.where(w, D_ + r * r / np.conj(np.where(w, z, 0) - D_), z)
        if not w.any():
            break
    return X, Y, par % 2, cap, z, dentro


def hgeo(a, b, c=0, w=4, **k):
    """Geodésica del disco de Poincaré entre dos ángulos del borde."""
    m, h = (a + b) / 2, abs(b - a) / 2
    if abs(h - pi / 2) < 1e-6:
        return seg((cos(a), sin(a)), (cos(b), sin(b)), c=c, w=w, **k)
    d_, r = 1 / cos(h), abs(tan(h))
    t = np.linspace(-(pi / 2 - h), pi / 2 - h, 200) if h < pi / 2 else None
    ln(d_ * cos(m) - r * cos(m + t), d_ * sin(m) - r * sin(m + t), c, w, **k)


# ---------------------------------------------------------------- superficies de curvatura

@d("teorema-de-gauss-bonnet")
def _():
    ver(90, 34, .52, 0, .1); a = lambda x: (x, 0, 0)
    esf(.62, 0, (1.95, 0, 0), malla=(12, 8)); toro(.48, .22, 3, at=(.45, 0, 0), malla=(18, 8)); [toro(.42, .2, 1, at=(x, 0, 0), malla=(16, 8)) for x in (-1.15, -2.1)]
    [tx(p3(x, 0, 0)[0], -.62, f"$\\chi={t}$", 22) for x, t in ((1.95, "2"), (.45, "0"), (-1.62, "-2"))]


@d("curvatura-de-gauss")
def _():
    ver(90, 24, .52, 0, .08); R = .72
    sur(lambda u, v: (1.95 + .68 * sin(v) * cos(u), .68 * sin(v) * sin(u), .68 * cos(v) - .05), (0, tau), (0, pi), 0, malla=(14, 8)); sur(lambda u, v: (.5 * cos(u), .5 * sin(u), v), (0, tau), (-.65, .65), 4, malla=(14, 5))
    sur(lambda u, v: (-1.95 + .72 * u, .72 * v, .55 * (u * u - v * v)), (-1, 1), (-1, 1), 1, 700, 700, malla=(8, 8)); [tx(p3(x, 0, 0)[0], -.72, t, 22) for x, t in ((1.95, "$K>0$"), (0, "$K=0$"), (-1.95, "$K<0$"))]


def _helcat(t, n=1000):
    """De helicoide (0) a catenoide (pi/2), sin estirar."""
    return lambda u, v: (cos(t) * np.sinh(v) * sin(u) + sin(t) * np.cosh(v) * cos(u), -cos(t) * np.sinh(v) * cos(u) + sin(t) * np.cosh(v) * sin(u), u * cos(t) + v * sin(t))


@d("teorema-egregio")
def _():
    ver(60, 22, .2, 0, 0); r = np.radians(60)
    for k, (t, y) in enumerate(((0, -5.1), (.8, 0), (pi / 2, 5.1))): f = _helcat(t); sur(lambda u, v: tuple(a + b for a, b in zip(f(u, v), (-sin(r) * y, cos(r) * y, 0))), (-pi, pi), (-1.15, 1.15), porz((3, 4, 0, 1), -3, 3) if k != 2 else porz((3, 4, 0, 1), -1.3, 1.3), 1000, 500, malla=(20, 6))
    arr((-.62, -.82), (.62, -.82), 2, 3); arr((.62, -.82), (-.62, -.82), 2, 3)


@d("helicoide")
def _():
    ver(40, 20, .75); sur(lambda u, v: (v * cos(u), v * sin(u), u * .24), (-1.35 * pi, 1.35 * pi), (-1, 1), porz((3, 5, 1, 0), -1.1, 1.1), 1300, 700, malla=(30, 8)); s3seg((0, 0, -1.2), (0, 0, 1.2), .03, 2)


@d("catenoide")
def _():
    ver(35, 20, .62); a = .62; sur(lambda u, v: (a * np.cosh(v / a) * cos(u), a * np.cosh(v / a) * sin(u), v), (0, tau), (-.92, .92), porz((3, 4, 0, 1), -.92, .92), 1300, 800, malla=(28, 10)); R = a * np.cosh(.92 / a); [tubo(R * cos(T), R * sin(T), 0 * T + z, .045, 2) for z in (-.92, .92)]


@d("superficie-minima")
def _():
    ver(32, 24, .72); k = pi * 1.0; impl3(lambda x, y, z: sin(k * x) * cos(k * y) + sin(k * y) * cos(k * z) + sin(k * z) * cos(k * x), 1.0, 0, 5, caja=1, pasos=260)


@d("pseudoesfera")
def _():
    ver(35, 14, .72); v = 2.6; sur(lambda u, v: (cos(u) / np.cosh(v), sin(u) / np.cosh(v), v - np.tanh(v)), (0, tau), (-2.5, 2.5), porz((3, 5, 1), -1.5, 1.5), 1200, 1200, malla=(24, 16))


@d("teorema-de-hilbert-sobre-superficies")
def _():
    ver(35, 18, .62, 0, .05); b = .18; g = lambda u, v: (cos(u) * sin(v), sin(u) * sin(v), cos(v) + log(tan(v / 2)) + b * u - 1.0); sur(g, (0, 4 * pi), (.14, pi / 2), porz((5, 3, 4, 0), -2.6, 1.4), 2200, 700, malla=(44, 8)); u = lin(0, 4 * pi, 700); cur(np.c_[cos(u), sin(u), b * u - 1.0], .045, 1)


@d("curvatura-media")
def _():
    ver(38, 34, .78, 0, -.05); f = lambda x, y: .3 * sin(2.6 * x) * cos(2.4 * y) + .06 * x; graf(f, 1.25, lambda U, V, x, y, z: rampa(.5 + .5 * sin(2.6 * x) * cos(2.4 * y), (1, 0, 2, 3, 5)))


@d("curvaturas-principales")
def _():
    ver(28, 30, .78); f = lambda x, y: .5 * (x * x - y * y); graf(f, 1.05, 3, malla=(14, 14)); s = lin(-1.05, 1.05, 80); cur(np.c_[s, 0 * s, .5 * s * s + .015], .04, 0); cur(np.c_[0 * s, s, -.5 * s * s + .015], .04, 1); bola((0, 0, .02), .075, 2); s3arr((0, 0, 0), (0, 0, .85), 2, .025)


@d("segunda-forma-fundamental")
def _():
    ver(30, 14, .82, 0, -.15); f = lambda x, y: -.42 * x * x - .22 * y * y; graf(f, 1.1, 4, malla=(12, 12)); pl((0, 0, .03), (1.1, 0, 0), (0, 1.1, 0), 3, .35); s3arr((0, 0, 0), (0, 0, .85), 0, .035); bola((0, 0, .03), .06, 1); [s3seg((x, y, .03), (x, y, f(x, y)), .016, 1) for x in (-.75, 0, .75) for y in (-.75, 0, .75) if x or y]


@d("primera-forma-fundamental")
def _():
    ver(35, 34, .85, 0, .05); f = lambda x, y: .35 * cos(1.5 * x) * cos(1.2 * y); g = lambda u, v: (u, v, f(u, v)); graf(f, 1.15, 5, malla=(10, 10)); p = (.23, -.23); a, b = der(g, *p); o = A3(*g(*p)); s3arr(o, o + a * .75, 0, .035); s3arr(o, o + b * .75, 1, .035); bola(o, .06, 2); sur(lambda u, v: (p[0] + u, p[1] + v, f(p[0] + u, p[1] + v) + .012), (0, .46), (0, .46), 0, 300, 300); tx(*(np.array(p3(*(o + a * .85))) + (-.02, -.13)), "$x_u$", 24, 0); tx(*(np.array(p3(*(o + b * .85))) + (.13, .03)), "$x_v$", 24, 1)


@d("superficie-reglada")
def _():
    ver(30, 26, .85); n = 22; sur(lambda u, v: (u, v, .75 * u * v), (-1, 1), (-1, 1), 3, a=.55); [(s3seg((s, -1, -.75 * s), (s, 1, .75 * s), .016, 0), s3seg((-1, s, -.75 * s), (1, s, .75 * s), .012, 1)) for s in lin(-1, 1, 17)]


@d("superficie-desarrollable")
def _():
    ver(40, 24, .62, 0, -.02); b = .22; sur(lambda u, v: (cos(u) - v * sin(u), sin(u) + v * cos(u), b * (u + v) - .75), (0, 2.2 * pi), (0, 1.2), porz((3, 5, 1, 0), -.8, 1), 1600, 600, malla=(40, 0)); u = lin(0, 2.2 * pi, 300); cur(np.c_[cos(u), sin(u), b * u - .75], .04, 0)


@d("aplicacion-de-gauss")
def _():
    ver(90, 22, .62, 0, 0); f = lambda x, y: -.45 * x * x - .6 * y * y + .35; k = .7; g = lambda u, v: (1.35 + u, v, f(u, v)); sur(g, (-k, k), (-k, k), 3, malla=(8, 8)); N = lambda u, v: A3(.9 * u, 1.2 * v, 1) / np.linalg.norm((.9 * u, 1.2 * v, 1))
    esf(.72, 5, (-1.35, 0, 0), malla=(16, 10)); q = lambda u, v: 1 / np.sqrt((.9 * u) ** 2 + (1.2 * v) ** 2 + 1); sur(lambda u, v: (-1.35 + .74 * .9 * u * q(u, v), .74 * 1.2 * v * q(u, v), .74 * q(u, v)), (-k, k), (-k, k), 0, 400, 400)
    for u in (-.6, 0, .6):
        for v in (-.5, .5): p = A3(*g(u, v)); n = N(u, v); s3arr(p, p + .42 * n, 0, .018); s3arr(A3(-1.35, 0, 0) + .74 * n, A3(-1.35, 0, 0) + 1.12 * n, 0, .018)
    arr((-.28, -.55), (.28, -.55), 2, 4, hs=18); tx(0, -.75, "$N$", 26)


@d("teorema-de-meusnier")
def _():
    ver(50, 18, .86, 0, 0); esf(1, 3, a=.3, malla=(16, 10)); P = A3(0, 0, 1.0)
    for a, c in ((0, 0), (.55, 1), (.95, 4), (1.25, 5)): r = cos(a); n = A3(sin(a), 0, -cos(a)); o = P + r * n; cur([o - r * n * cos(t) + r * A3(0, 1, 0) * sin(t) for t in T[::3]], .028, c)
    s3seg((0, -1.1, 1), (0, 1.1, 1), .022, 2); bola(P, .07, 2)


@d("triedro-de-frenet")
def _():
    ver(35, 20, .78, 0, -.05); g = lambda t: A3(.95 * cos(t), .95 * sin(t), .26 * t - .7); t = lin(-.4, 6.2, 400); cur([g(q) for q in t], .03, 2)
    for q in (.6, 2.6, 5.1):
        p = g(q); T_ = A3(-.95 * sin(q), .95 * cos(q), .26); T_ /= np.linalg.norm(T_); N = A3(-cos(q), -sin(q), 0); B = np.cross(T_, N); [s3arr(p, p + .55 * v, c, .028) for v, c in ((T_, 1), (N, 4), (B, 0))]


@d("torsion-de-una-curva")
def _():
    ver(35, 16, .78); t = lin(-1.6, 1.6, 500); w = lambda s: 1.9 * s; g = lambda u, v: (.35 * cos(1.6 * u) + v * cos(w(u)), u * 1.0, .28 * sin(1.8 * u) + v * sin(w(u))); sur(g, (-1.7, 1.7), (-.36, .36), ajedrez(28, 2, 5, 3, (-1.7, 1.7), (-.36, .36)), 1400, 260); cur([g(q, 0) for q in lin(-1.7, 1.7, 300)], .035, 0)


@d("teorema-fundamental-de-las-curvas")
def _():
    s = lin(0, 18, 1800); k, ta = 1.0 + .75 * sin(.9 * s), .55 * cos(.6 * s) + .12; h = s[1] - s[0]; F_ = np.eye(3); P = [np.zeros(3)]
    for a, b in zip(k, ta): P.append(P[-1] + h * F_[0]); F_ = F_ + h * np.array([a * F_[1], -a * F_[0] + b * F_[2], -b * F_[1]]); F_, _r = np.linalg.qr(F_.T); F_ = (F_ * np.sign(np.diag(_r))).T
    P = np.array(P); P -= (P.max(0) + P.min(0)) / 2; P /= np.abs(P).max() * 1.05; ver(40, 24, .85, .62, 0); cur(P, .035, 0); x = -1.45 + s / 18 * .95
    for y, f, c, t in ((.42, k, 1, "\\kappa"), (-.5, ta + .6, 3, "\\tau")): ln(x, y + (f - f.mean()) * .28, c, 4); seg((-1.45, y - .3), (-.48, y - .3), c=2, w=2); seg((-1.45, y - .3), (-1.45, y + .33), c=2, w=2); tx(-1.25, y + .4, f"${t}(s)$", 20, c)


@d("teorema-de-clairaut")
def _():
    ver(30, 18, .72); R = lambda v: .62 + .3 * sin(1.7 * v + .5); f = lambda u, v: (R(v) * cos(u), R(v) * sin(u), v); sur(f, (0, tau), (-1.15, 1.15), 3, 1200, 900, malla=(20, 10)); _u, _v2, P = geod(f, 0, .55, 1, .33, 12.5); k = np.abs(P[:, 2]) < 1.15; P = P * [1.02, 1.02, 1]; cur(P[k], .03, 0)


@d("geodesica")
def _():
    ver(35, 38, .72); toro(1.0, .45, 5, malla=(26, 12)); f = lambda u, v: ((1 + .45 * cos(v)) * cos(u), (1 + .45 * cos(v)) * sin(u), .45 * sin(v)); u, v, P = geod(f, .2, .4, 1, 1.05, 20, 1100); P = np.c_[(1 + .465 * cos(v)) * cos(u), (1 + .465 * cos(v)) * sin(u), .465 * sin(v)]; cur(P, .025, 0)


@d("triangulo-geodesico")
def _():
    ver(40, 34, .8); f = lambda x, y: .55 * (x * x - y * y); graf(f, 1.05, 3, malla=(12, 12)); g = lambda u, v: (u, v, f(u, v)); V3 = [(-.85, -.1), (.55, .85), (.6, -.8)]
    for i in range(3):
        a, b = np.array(V3[i]), np.array(V3[(i + 1) % 3]); P = a + lin(0, 1, 60)[:, None] * (b - a)  # relaja la curva hasta la geodésica
        for _ in range(1500): q = np.c_[P, f(*P.T)]; m = (q[2:] + q[:-2]) / 2 - q[1:-1]; n = np.c_[-1.1 * P[1:-1, 0], 1.1 * P[1:-1, 1], np.ones(58)]; n /= np.linalg.norm(n, axis=1)[:, None]; m -= (m * n).sum(1)[:, None] * n; P[1:-1] += .9 * m[:, :2]
        cur(np.c_[P, f(*P.T) + .015], .032, 0)
    [bola((x, y, f(x, y) + .02), .065, 1) for x, y in V3]


_A, _B, _C = S(.3, 1.0), S(1.35, -.15), S(1.45, 1.45)


def _triesf(c=0, r=1.006):
    """Triángulo esférico relleno."""
    a, b, k = _A, _B, _C
    sur(lambda u, v: (lambda p: tuple(r * p / np.sqrt((p ** 2).sum(0))))(np.array([a[i] * (1 - u) + (b[i] * (1 - v) + k[i] * v) * u for i in range(3)])), (0, 1), (0, 1), c, 700, 700)


@d("triangulo-esferico")
def _():
    ver(35, 24, .9); esf(1, 3, malla=(18, 12)); _triesf(0); [cur(gran(a, b, r=1.012), .03, 1) for a, b in ((_A, _B), (_B, _C), (_C, _A))]; [bola(p, .06, 2) for p in (_A, _B, _C)]


@d("geometria-esferica")
def _():
    ver(30, 22, .92); v = np.array(solidos(20)); from itertools import combinations
    F3 = [np.array([v[i], v[j], v[k]]) for i, j, k in combinations(range(12), 3) if max(np.linalg.norm(v[i] - v[j]), np.linalg.norm(v[i] - v[k]), np.linalg.norm(v[j] - v[k])) < 1.1]; N = [np.cross(v[i], v[j]) for i in range(12) for j in range(i)]; e = np.array([p / np.linalg.norm(p) for p in [v[i] + v[j] for i in range(12) for j in range(i) if np.linalg.norm(v[i] - v[j]) < 1.1]]); e = np.array([p for p in e if tuple(np.round(p, 6)) > (0, 0, 0)])
    def c(U, V_, x, y, z): s = (np.einsum("ijk,lk->ijl", np.stack([x, y, z], -1), e) > 0).sum(-1) % 2; m = np.abs(np.einsum("ijk,lk->ijl", np.stack([x, y, z], -1), e)).min(-1) < .008; q = np.where(s[..., None] > 0, rgb(0), rgb(3)); q[m] = rgb(2); return q
    esf(1, c, n=1300)


@d("teorema-de-bonnet-myers")
def _():
    ver(20, 18, .86); esf(1, 3, malla=(18, 12)); [cur([S(t, f, 1.01) for t in lin(0, pi, 90)], .03 if f == .45 else .016, 0 if f == .45 else 2) for f in (-.5, -.02, .45, .95, 1.4)]; [bola((0, 0, z), .08, 1) for z in (1.01, -1.01)]; tx(1.2, 0, "$\\pi$", 44, 0)


@d("teorema-de-la-esfera")
def _():
    ver(90, 20, .62); g = lambda u, v: (lambda r: (1.3 + r * sin(v) * cos(u), r * sin(v) * sin(u), r * cos(v)))(.78 * (1 + .13 * cos(3 * u) * sin(v) ** 3 + .12 * cos(2 * v))); sur(g, (0, tau), (0, pi), 5, malla=(18, 12)); esf(.82, 0, (-1.3, 0, 0), malla=(18, 12)); arr((-.2, 0), (.2, 0), 2, 5, hs=20)


@d("teorema-de-cartan-hadamard")
def _():
    ver(35, 36, .72); f = lambda x, y: .32 * (x * x - y * y); R = 1.3; sur(lambda u, v: (v * cos(u), v * sin(u), f(v * cos(u), v * sin(u))), (0, tau), (.0, R), 4, 1000, 600, malla=(0, 6)); g = lambda u, v: (u, v, f(u, v))
    for a in np.arange(16) * tau / 16 + .1: _a, _b, P = geod(g, 0, 0, cos(a), sin(a), 1.55, 120); P = P[np.hypot(P[:, 0], P[:, 1]) < R]; cur(P + (0, 0, .012), .018, 0)
    bola((0, 0, 0), .08, 1)


@d("teorema-de-hopf-rinow")
def _():
    ver(40, 34, .72, 0, -.2); f = lambda x, y: .75 * exp(-2.2 * ((x - .35) ** 2 + y * y)) + .35 * exp(-4 * ((x + .7) ** 2 + (y + .5) ** 2)); graf(f, 1.35, porz((5, 3, 4, 0), 0, .75), malla=(18, 18)); a, b = np.array([-.1, -1.2]), np.array([.2, 1.2])
    for off, c, r in ((1.0, 2, .014), (0, 0, .04)):
        P = a + lin(0, 1, 80)[:, None] * (b - a); P[:, 0] += (off - .55) * sin(pi * lin(0, 1, 80)) * 1.0
        if c == 0:
            for _ in range(4000): q = np.c_[P, f(*P.T)]; m = (q[2:] + q[:-2]) / 2 - q[1:-1]; e = 1e-4; x, y = P[1:-1].T; n = np.c_[-(f(x + e, y) - f(x - e, y)) / 2 / e, -(f(x, y + e) - f(x, y - e)) / 2 / e, np.ones(78)]; n /= np.linalg.norm(n, axis=1)[:, None]; m -= (m * n).sum(1)[:, None] * n; P[1:-1] += .9 * m[:, :2]
        cur(np.c_[P, f(*P.T) + .02], r, c)
    [bola((*p, f(*p) + .02), .07, 1) for p in (a, b)]


@d("tensor-de-curvatura-de-riemann")
def _():
    ver(35, 38, .85, 0, .05); f = lambda x, y: .42 * (1 - .5 * x * x - .6 * y * y); graf(f, 1.15, 3, malla=(12, 12)); C_ = [(-.55, -.55), (.55, -.55), (.55, .55), (-.55, .55), (-.55, -.55)]
    for i, (p, q) in enumerate(zip(C_, C_[1:])): P = np.array(p) + lin(0, 1, 40)[:, None] * (np.array(q) - p); cur(np.c_[P, f(*P.T) + .015], .03, 2)
    for k, (p, a, c) in enumerate(((C_[0], .5, 0), (C_[1], .62, 0), (C_[2], .76, 0), (C_[3], .9, 0), (C_[0], 1.25, 1))): fu, fv = der(lambda u, v: (u, v, f(u, v)), *p); o = A3(*p, f(*p) + .02); s3arr(o, o + .5 * (cos(a) * fu + sin(a) * fv), c, .028)
    bola((*C_[0], f(*C_[0]) + .02), .06, 2)


@d("holonomia")
def _():
    ver(40, 26, .88); esf(1, 3, malla=(18, 12)); a, b, k = S(.02, .0), S(pi / 2, .1), S(pi / 2, 1.45); [cur(gran(p, q, r=1.012), .025, 2) for p, q in ((a, b), (b, k), (k, a))]
    for t in (.0, .33, .66, 1): p = gran(a, b, 4, 1.02)[int(round(t * 3))]; u = np.cross(A3(0, 0, 1), b); s3arr(p, p + .38 * A3(-sin(.1), cos(.1), 0), 0, .022)
    for q in gran(b, k, 4, 1.02)[1:]: f = np.arctan2(q[1], q[0]); s3arr(q, q + .38 * A3(-sin(f), cos(f), 0), 4, .022)
    for q in gran(k, a, 4, 1.02)[1:]: s3arr(q, q + .38 * A3(-sin(1.45), cos(1.45), 0), 1, .022)


@d("transporte-paralelo")
def _():
    ver(30, 30, .88); esf(1, 5, malla=(18, 12)); th = .95; f = lin(0, tau, 200); cur([S(th, q, 1.01) for q in f], .022, 2)
    for q in np.arange(14) * tau / 14: a = -q * cos(th) + .3; p = S(th, q, 1.02); et, ef = A3(cos(th) * cos(q), cos(th) * sin(q), -sin(th)), A3(-sin(q), cos(q), 0); s3arr(p, p + .42 * (cos(a) * et + sin(a) * ef), 0, .022)


@d("conexion-de-levi-civita")
def _():
    ver(38, 34, .78, 0, -.05); f = lambda x, y: .32 * sin(1.7 * x) * cos(1.5 * y); graf(f, 1.25, 4, malla=(14, 14)); g = lambda u, v: (u, v, f(u, v)); u, v, P = geod(g, -1.05, -.9, .75, .7, 2.9, 300); m = np.maximum(np.abs(u), np.abs(v)) < 1.22; cur(P[m] + (0, 0, .015), .03, 2); n = m.sum()
    for i in np.linspace(0, n - 30, 7).astype(int): fu, fv = der(g, u[i], v[i]); t = (P[i + 1] - P[i]); t /= np.linalg.norm(t); N = np.cross(fu, fv); N /= np.linalg.norm(N); w = np.cross(N, t) * .8 + t * .35; s3arr(P[i] + .02 * N, P[i] + .48 * w, 0, .024)


@d("derivada-covariante")
def _():
    ver(38, 30, .85, 0, -.1); f = lambda x, y: .45 - .33 * x * x - .33 * y * y; g = lambda u, v: (u, v, f(u, v)); graf(f, 1.15, 5, malla=(12, 12)); fu, fv = der(g, .25, .1); o = A3(*g(.25, .1)); N = np.cross(fu, fv); N /= np.linalg.norm(N); pl(o + .01 * N, fu * .62 / np.linalg.norm(fu), fv * .62 / np.linalg.norm(fv), 3, .45); w = .5 * fv - .15 * fu; s3arr(o, o + w + .55 * N, 2, .024); s3arr(o, o + w, 0, .036); s3seg(o + w, o + w + .55 * N, .014, 1); bola(o, .05, 1)


@d("simbolos-de-christoffel")
def _():
    cam(1.1, .55, .45); [circ(0, 0, r, 3, 0, 1.8, .6) for r in (.4, .8, 1.2, 1.6, 2)]; [seg((0, 0), (2.6 * cos(a), 2.6 * sin(a)), c=3, w=1.6, a=.6) for a in lin(-pi / 2, pi, 13)]
    for a in (-.26, .26, .785, 1.31, 1.83): p = np.array([1.2 * cos(a), 1.2 * sin(a)]); arr(p, p + .34 * np.array([cos(a), sin(a)]), 0, 5); arr(p, p + .42 * np.array([-sin(a), cos(a)]), 1, 5); dot(*p, 2, 9)


@d("curvatura-seccional")
def _():
    ver(38, 24, .9, 0, -.12); [pl((0, 0, 0), u, v, c, .5) for u, v, c in (((.8, 0, 0), (0, .8, 0), 3), ((.8, 0, 0), (0, 0, .8), 1), ((0, .8, 0), (0, 0, .8), 4))]; bola((0, 0, 0), .08, 0); [s3arr((0, 0, 0), q, 2, .02) for q in np.eye(3) * 1.02]


@d("curvatura-escalar")
def _():
    ver(90, 30, .62, 0, 0); R = .85; esf(R, 3, (1.25, 0, 0), malla=(18, 12)); t = .95; sur(lambda u, v: (1.25 + 1.005 * R * sin(v) * cos(u), 1.005 * R * sin(v) * sin(u), 1.005 * R * cos(v)), (0, tau), (0, t), 0, 600, 300); cur([A3(1.25, 0, 0) + S(t, q, R * 1.01) for q in T[::4]], .022, 2); pl((-1.25, 0, 0), (.95, 0, 0), (0, .95, 0), 3, .6, (8, 8)); sur(lambda u, v: (-1.25 + v * cos(u), v * sin(u), 0 * u + .01), (0, tau), (0, R * t), 0, 600, 300); cur([(-1.25 + R * t * cos(q), R * t * sin(q), .01) for q in T[::4]], .022, 2)


@d("variedad-riemanniana")
def _():
    cam(1); f = lambda x, y: (1.6 * x * cos(1.2 * y), -1.5 * sin(2 * y) - .6 * x); x = lin(-1.7, 1.7, 200)
    for a in np.arange(-6, 7) * .28:
        ln(x, a + .09 * sin(3 * x + a * 3), 3, 1.5, .6); ln(a + .09 * sin(3 * x + 2 * a), x, 3, 1.5, .6); ln(a + .28 * 7 * np.sign(a + .01) + .09 * sin(3 * x + a), x, 3, 1.5, 0)
    for X in np.arange(-5, 6) * .3:
        for Y in np.arange(-3, 4) * .3: a, b = .135 * (.6 + .4 * cos(1.7 * X)), .135 * (.6 - .38 * sin(2.1 * Y + X)); w = .9 * X - .8 * Y; e = np.c_[a * cos(T), b * sin(T)] @ np.array([[cos(w), sin(w)], [-sin(w), cos(w)]]); poly(e + (X, Y), 0, .55, 2.4)


@d("aplicacion-exponencial")
def _():
    ver(40, 20, .8, 0, -.22); esf(.95, 3, malla=(18, 12)); pl((0, 0, .96), (1.15, 0, 0), (0, 1.15, 0), 5, .45, (6, 6)); a = .9; u = A3(cos(a), sin(a), 0)
    for q, c in ((a, 0), (a + 1.2, 4), (a - 1.25, 1)): u = A3(cos(q), sin(q), 0); s3arr((0, 0, .98), A3(0, 0, .98) + 1.02 * u, c, .03); cur([S(t, q, .965) for t in lin(0, 1.05, 60)], .03, c); bola(S(1.05, q, .965), .055, 2)
    bola((0, 0, .97), .06, 2)


@d("campo-de-jacobi")
def _():
    ver(35, 14, .88); esf(1, 3, malla=(0, 12)); F_ = (.35, .62, .89); [cur([S(t, f, 1.01) for t in lin(.0, pi, 90)], .022, 0) for f in (.2, 1.05)]
    for t in lin(.35, pi - .35, 8): a, b = S(t, .2, 1.03), S(t, 1.05, 1.03); s3arr(a, a + (b - a) * .93, 1, .02)
    [bola((0, 0, z), .075, 2) for z in (1, -1)]


@d("formula-de-la-primera-variacion")
def _():
    cam(1); x = lin(-1.25, 1.25, 300); s = (x + 1.25) / 2.5
    for k, h in enumerate(lin(1, -.15, 8)): ln(x, -.3 + h * (sin(pi * s) * .95 + .2 * sin(3 * pi * s)), 0 if abs(h) < .02 else 3, 2.6, .35 + .08 * k)
    ln(x, 0 * x - .3, 0, 6.5); [arr((a, -.3 + (sin(pi * q) * .95 + .2 * sin(3 * pi * q))), (a, -.3 + .22 * sin(pi * q)), 1, 3.5) for a in (-.75, -.25, .25, .75) for q in [(a + 1.25) / 2.5]]; dot(-1.25, -.3, 2, 15); dot(1.25, -.3, 2, 15)


@d("formula-de-la-segunda-variacion")
def _():
    ver(70, 24, .88); esf(1, 5, malla=(18, 12)); P = lambda k, t: (lambda p: 1.012 * p / np.linalg.norm(p))(A3(cos(t), sin(t), k * (cos(t - 1.2) - cos(2.0)))); q = lin(1.2 - 2.0, 1.2 + 2.0, 120); [cur([P(k, t) for t in q], .035 if k == 0 else .02, 0 if k == 0 else 1) for k in (0, .25, .55, .9)]; [bola(P(0, t), .075, 2) for t in (q[0], q[-1])]


@d("derivada-de-lie")
def _():
    cam(1); campo(lambda x, y: 1 + 0 * x, lambda x, y: .55 * sin(1.8 * x + .4) + .25 * y, 3, .7, 1.8); P = lambda s: np.array([-1.15 + 1.15 * s, 0.]); from scipy.integrate import odeint
    q = odeint(lambda p, t: [1, .55 * sin(1.8 * p[0] + .4) + .25 * p[1]], [-1.2, -.25], lin(0, 2.3, 100)); ln(q[:, 0], q[:, 1], 2, 4)
    for i in (0, 33, 66, 99): a = 1.35 - .55 * i / 99; arr(q[i], q[i] + .55 * np.array([cos(a), sin(a)]), 0, 5.5); arr(q[i], q[i] + .55 * np.array([cos(1.35 + .45 * i / 99), sin(1.35 + .45 * i / 99)]), 1, 4) if i else None; dot(*q[i], 2, 11)


@d("derivada-exterior")
def _():
    cam(1); dot(-1.2, .12, 0, 24); seg((-.32, -.2), (.28, .4), c=0, w=3.2); arr((-.32, -.2), (.28, .4), 3, 7, hs=26); rect(.95, -.2, 1.55, .4, 1, .55, 4); [arr(a, b, 2, 3.5) for a, b in (((1.07, -.08), (1.43, -.08)), ((1.43, -.08), (1.43, .28)), ((1.43, .28), (1.07, .28)), ((1.07, .28), (1.07, -.08)))]
    for x in (-.95, .42): arr((x, .1), (x + .42, .1), 2, 4, hs=18); tx(x + .2, .28, "$d$", 26)
    [tx(x, -.5, f"$\\Omega^{k}$", 30, c) for k, (x, c) in enumerate(((-1.2, 0), (0, 3), (1.25, 1)))]


@d("forma-diferencial")
def _():
    ver(25, 22, .85); [pl((0, y, 0), (.62, 0, 0), (0, 0, .62), 3, .42, (4, 4)) for y in (-.9, -.45, 0, .45, .9)]; s3arr((.15, -1.45, -.35), (-.1, 1.5, .4), 0, .045); [bola(A3(.15, -1.45, -.35) + (y + 1.45) / 2.95 * A3(-.25, 2.95, .75), .06, 1) for y in (-.9, -.45, 0, .45, .9)]


@d("espacio-tangente")
def _():
    ver(40, 26, .78, 0, -.2); esf(.95, 4, malla=(18, 12)); n = S(.62, .75); u = A3(cos(.62) * cos(.75), cos(.62) * sin(.75), -sin(.62)); v = A3(-sin(.75), cos(.75), 0); o = n * .97; pl(o, u * .78, v * .78, 3, .5, (6, 6)); [s3arr(o, o + .68 * (cos(a) * u + sin(a) * v), c, .03) for a, c in ((.3, 0), (2.0, 1))]; bola(o, .06, 2); tx(*(np.array(p3(*(o + .95 * v))) + (.05, .12)), "$T_pM$", 24)


@d("fibrado-vectorial")
def _():
    ver(30, 34, .8); g = lambda u, v: ((1 + v * cos(u / 2)) * cos(u), (1 + v * cos(u / 2)) * sin(u), v * sin(u / 2)); sur(g, (0, tau), (-.42, .42), 5, 1200, 260, .55); cur([g(t, 0) for t in T], .035, 1)
    for t in lin(0, tau, 37)[:-1]: s3arr(g(t, -.44), g(t, .46), 0, .014)


@d("fibrado-principal")
def _():
    ver(35, 26, .8, 0, -.12); f = lambda x, y: .16 * sin(2 * x) * cos(1.7 * y) - .6; graf(f, 1.15, 3, malla=(12, 12))
    for i, x in enumerate((-.75, 0, .75)):
        for j, y in enumerate((-.75, 0, .75)): z = f(x, y); s3seg((x, y, z), (x, y, z + .28), .01, 2); cur([(x, y + .2 * sin(t), z + .48 - .2 * cos(t)) for t in T[::6]], .03, (0, 1, 4, 5)[(i + j) % 4]); a = .8 * i + .9 * j + .5; bola((x, y + .2 * sin(a), z + .48 - .2 * cos(a)), .05, 2)


@d("clases-de-chern")
def _():
    ver(30, 24, .92); Z = [(S(.75, .2), 1), (S(1.2, 1.25), 1), (S(1.95, .45), 1)]
    def c(U, V_, x, y, z):
        w = (x + 1j * y) / (1.0001 - z); k = 1
        for p, s in Z: a = (p[0] + 1j * p[1]) / (1 - p[2]); k = k * (w - a)
        return .82 * rueda(np.angle(k) % tau, (.46 + .1 * (np.log2(np.abs(k)) % 1))[..., None], .5)
    esf(1, c, n=1300); [bola(p * 1.01, .065, 2) for p, _s in Z]


@d("variedad-de-kahler")
def _():
    venn(lambda a, b, c: a & b & c, 3, c=0, et=None); [tx(x, y, t, 34, c) for x, y, t, c in ((-.5, .36, "$g$", 3), (.5, .36, "$J$", 1), (0, -.55, "$\\omega$", 4))]


@d("flujo-de-ricci")
def _():
    ver(90, 18, .52, 0, 0); P = lambda k, x0, e: sur(lambda u, v: (x0 + e * cos(v) * 1.05, *(lambda r: (r * cos(u), r * sin(u)))(e * sin(v) * (1 - k * exp(-9 * cos(v) ** 2)))), (0, tau), (.001, pi - .001), lambda U, V_, x, y, z: rampa(.5 + (np.sqrt(y * y + z * z) / e - .55) * .9, (1, 0, 4, 3)), malla=(14, 18)); P(.62, 1.95, .85); P(.32, 0, .75); P(0, -1.75, .6); [arr((x, 0), (x + .16, 0), 2, 4.5, hs=18) for x in (-.5, .42)]


@d("curvatura-de-ricci")
def _():
    ver(38, 24, .95, 0, -.12); g = lambda s, a, r: (lambda w: A3(w * cos(a), s * 2.2 - 1.1, w * sin(a)))(r * sin(pi * (s * .8 + .1)))
    sur(lambda u, v: (.5 * sin(pi * (v * .84 + .08)) * cos(u), v * 2.2 - 1.1, .5 * sin(pi * (v * .84 + .08)) * sin(u)), (0, tau), (0, 1), 3, 700, 700, .4, (0, 8)); [cur([(.5 * sin(pi * (v * .84 + .08)) * cos(u), v * 2.2 - 1.1, .5 * sin(pi * (v * .84 + .08)) * sin(u)) for v in lin(0, 1, 60)], .016, 0) for u in lin(0, tau, 15)[:-1]]
    for v, c in ((.06, 1), (.5, 1), (.94, 1)): r = .5 * sin(pi * (v * .84 + .08)); sur(lambda u, w: (w * cos(u), 0 * u + v * 2.2 - 1.1, w * sin(u)), (0, tau), (0, r), c, 300, 200, .75)


@d("teorema-de-inmersion-de-nash")
def _():
    ver(30, 42, .74); def_ = lambda u, v: .42 + .035 * sin(11 * u + 5 * v) + .022 * sin(26 * v - 14 * u) + .008 * sin(70 * u + 30 * v); f = lambda u, v: ((1 + def_(u, v) * cos(v)) * cos(u), (1 + def_(u, v) * cos(v)) * sin(u), def_(u, v) * sin(v)); sur(f, c=lambda U, V_, *_: rampa((def_(U, V_) - .355) / .13, (5, 3, 4, 0, 2)), n=2000, m=1100)


@d("conjetura-de-caratheodory")
def _():
    ver(25, 20, .86); a, b, c = 1.9, 1.1, .5; import itertools
    for sx, sy, sz in itertools.product((1, -1), repeat=3):
        def g(u, v): q = lambda t: np.sqrt(np.clip(t, 0, None)); return sx * q(a * (a - u) * (a - v) / ((a - b) * (a - c))), sy * q(b * (b - u) * (v - b) / ((a - b) * (b - c))), sz * q(c * (u - c) * (v - c) / ((a - c) * (b - c)))
        U = lambda t: c + (b - c) * (1 - cos(pi * t)) / 2; W = lambda t: b + (a - b) * (1 - cos(pi * t)) / 2
        sur(lambda s, t: g(U(s), W(t)), (0, 1), (0, 1), 5, 420, 420, malla=(6, 6), cm=2, gr=.05)
    x, z = sqrt(a * (a - b) / (a - c)), sqrt(c * (b - c) / (a - c)); [bola((s * x, 0, t * z), .075, 0) for s in (1, -1) for t in (1, -1)]


@d("estructura-compleja-en-la-esfera-s6")
def _():
    ver(35, 22, .86); esf(1, 5, malla=(0, 0))
    for t, n in ((.35, 5), (.8, 10), (1.25, 13), (1.7, 13), (2.15, 10)):
        for q in np.arange(n) * tau / n + t: p = S(t, q, 1.01); u = A3(cos(t) * cos(q), cos(t) * sin(q), -sin(t)); v = A3(-sin(q), cos(q), 0); a = 1.1 * q + t; w = cos(a) * u + sin(a) * v; j = -sin(a) * u + cos(a) * v; s3arr(p, p + .24 * w, 0, .014); s3arr(p, p + .24 * j, 1, .014)
    tx(1.25, .0, "?", 90, 2)


@d("desigualdad-isoperimetrica")
def _():
    cam(1.12); r = .52; P = tau * r; l = P / 3; poly(aro(3, l / sqrt(3), x=-1.1, y=-.06), 1, .5, 5.5); poly(aro(4, P / 4 / sqrt(2), pi / 4, x=-.05, y=0), 4, .5, 5.5); circ(1.05, 0, r, 0, .6, 5.5); [tx(x, -.0, t, 34) for x, t in ((-.6, "<"), (.43, "<"))]


# ---------------------------------------------------------------- hiperbólica, esférica, parámetros

@d("geometria-hiperbolica")
def _():
    X, Y, p, k, z, m = pliega(7, 3); C = np.where(p[..., None] > 0, rgb(0), rgb(3)) * .95; C = np.where((k % 2)[..., None] > 0, C * .78, C); img(np.dstack([C, m * 1.0]), z=1); circ(0, 0, 1, 2, 0, 4)


@d("disco-de-poincare")
def _():
    cam(1.06); circ(0, 0, 1, 3, .12, 5)
    def par(a, b, n, c): m = a + (b - a) / 2; hgeo(a, b, c, 4.5 - n * .65); (par(a, m, n + 1, (0, 1, 4, 5)[n % 4]), par(m, b, n + 1, (0, 1, 4, 5)[n % 4])) if n < 5 else None
    [par(pi / 2 + tau * k / 3, pi / 2 + tau * (k + 1) / 3, 0, 2) for k in range(3)]


@d("quinto-postulado-de-euclides")
def _():
    cam(1); f, g = lambda x: .55 - .2 * (x + .8), lambda x: -.6 + .18 * (x + .8); seg((-2, f(-2)), (2, f(2)), c=3, w=5.5); seg((-2, g(-2)), (2, g(2)), c=3, w=5.5); a, b = (-.65, f(-.65)), (-.95, g(-.95)); u = np.array(a) - b; seg(np.array(b) - u, np.array(a) + u, c=2, w=5); ang(a, b, (1, f(1)), .26, 0); ang(b, a, (1, g(1)), .26, 1); tx(-.22, .2, "$\\alpha$", 26, 0); tx(-.5, -.3, "$\\beta$", 26, 1); tx(.75, -.75, "$\\alpha+\\beta<180^\\circ$", 22)


@d("rectas-paralelas")
def _():
    cam(1); [seg((-2, y), (2, y), c=3, w=6) for y in (.42, -.42)]; u = np.array([.55, .84]); s = .84 / u[1]; a, b = u * s / 2, -u * s / 2; seg(a * 4, b * 4, c=0, w=5)
    for p in (a, b): ang(p, p + (1, 0), p + u, .25, 1); ang(p, p - (1, 0), p - u, .25, 1); ang(p, p + u, p - (1, 0), .18, 4)


@d("espacio-proyectivo")
def _():
    ver(35, 22, .82, 0, -.2); sur(lambda u, v: (sin(v) * cos(u), sin(v) * sin(u), cos(v)), (0, tau), (0, pi / 2), 3, a=.5, malla=(18, 6))
    for t, f, c in ((.5, .4, 0), (.95, 2.3, 1), (1.0, 4.4, 4), (.75, 1.2, 5)): p = S(t, f); s3seg(-.35 * p, 1.35 * p, .022, c); bola(p, .065, 2)
    cur([S(pi / 2, q, 1) for q in T[::3]], .022, 2); [bola(S(pi / 2, q), .065, 0) for q in (.75, .75 + pi)]; s3seg(S(pi / 2, .75), S(pi / 2, .75 + pi), .022, 0)


@d("grassmanniana")
def _():
    ver(35, 24, .88)
    for a, b, c in ((.0, .15, 3), (.6, 1.0, 0), (2.4, .95, 1), (4.2, 1.15, 4)): n = S(b, a); u = np.cross(n, (0, .01, 1)); u /= np.linalg.norm(u); v = np.cross(n, u); sur(lambda q, r: tuple(r * (cos(q) * u[i] + sin(q) * v[i]) for i in range(3)), (0, tau), (0, 1), c, 900, 500, .55); cur([cos(q) * u + sin(q) * v for q in T[::3]], .018, c)
    bola((0, 0, 0), .07, 2)


@d("espacio-de-minkowski")
def _():
    ver(35, 13, .72); [sur(lambda u, v: (v * cos(u), v * sin(u), s * v), (0, tau), (0, 1.1), 0, 900, 600, .45, (20, 0)) for s in (1, -1)]; [sur(lambda u, v: (v * cos(u), v * sin(u), s * np.sqrt(v * v + .16)), (0, tau), (0, 1.0), 1, 700, 500, .7) for s in (1, -1)]; s3arr((0, 0, -1.35), (0, 0, 1.4), 2, .02); t = lin(-1.15, 1.15, 200); cur(np.c_[.22 * sin(1.9 * t), .3 * t + .1 * sin(3 * t), t], .032, 3); tx(.16, 1.0, "$t$", 26)


@d("teseracto")
def _():
    ver(28, 16, .68); from itertools import product; V4 = np.array(list(product((-1, 1), repeat=4)), float); a = .35; R = np.eye(4); R[0, 0] = R[3, 3] = cos(a); R[0, 3] = -sin(a); R[3, 0] = sin(a); W = V4 @ R.T; P = W[:, :3] * (2.1 / (3.2 - W[:, 3]))[:, None] * .95
    for i in range(16):
        for j in range(i):
            k = np.nonzero(V4[i] != V4[j])[0]
            if len(k) == 1: s3seg(P[i], P[j], .03, 1 if k[0] == 3 else 0 if V4[i][3] > 0 else 3)
    [bola(p, .075, 2) for p in P]


@d("problema-del-sofa")
def _():
    cam(1.12, -.42, .12); s = .62
    poly([(-2.6, .9 * s + .25), (.95, .9 * s + .25), (.95, -1.6), (.95 - s, -1.6), (.95 - s, .9 * s + .25 - s), (-2.6, .9 * s + .25 - s)], 6, .4, 5, 2)
    a = lin(0, pi / 2, 60); w = 2 / pi; P = [(-w - cos(q), sin(q)) for q in a] + [(w + sin(q), cos(q)) for q in a] + [(w * cos(q), w * sin(q)) for q in lin(0, pi, 80)]
    P = np.array(P) * s * .97; y0 = .9 * s + .25 - s * .985; poly(P + (-.92, y0), 1, .92, 3.5, 2, z=4)
    c = np.array([.33, .19]); t = -pi / 4; Q = np.array(P) @ np.array([[cos(t), sin(t)], [-sin(t), cos(t)]]);
    arr((-.1, .98), (.62, .98), 0, 4, hs=18); arr((1.12, .62), (1.12, -.35), 0, 4, hs=18)


@d("problema-del-numero-de-beso")
def _():
    ver(20, 22, .34); v = np.array(solidos(20)) * 2.0; esf(1, 1); R = L.s3.R
    for i, p in enumerate(v): (esf(.98, (3, 0, 4)[i % 3], tuple(p)) if (R @ p)[2] < 1.2 else sur(lambda u, w: (p[0] + .98 * sin(w) * cos(u), p[1] + .98 * sin(w) * sin(u), p[2] + .98 * cos(w)), (0, tau), (0, pi), (3, 0, 4)[i % 3], 600, 400, .28))


@d("conjetura-de-kepler")
def _():
    ver(30, 22, .42, 0, -.28); n = 5; h = sqrt(2)
    for k in range(n):
        for i in range(n - k):
            for j in range(n - k): esf(.5, ("#ffb13d", "#ff9a2e", "#ffc65a")[(i + 2 * j + k) % 3], (i - (n - k - 1) / 2, j - (n - k - 1) / 2, k * h / 2 - .7), n=320)


@d("empaquetamiento-de-esferas-en-dimension-8")
def _():
    from itertools import product, combinations
    R = [np.eye(8)[i] * a + np.eye(8)[j] * b for i, j in combinations(range(8), 2) for a in (1, -1) for b in (1, -1)] + [np.array(s) / 2 for s in product((1, -1), repeat=8) if np.prod(s) > 0]; R = np.array(R, float)
    e = np.eye(8); s = [e[i] - e[i + 1] for i in range(6)] + [e[5] + e[6], -np.ones(8) / 2]; C_ = np.eye(8)
    for a in s: C_ = C_ @ (np.eye(8) - np.outer(a, a) * 2 / (a @ a))
    w, U = np.linalg.eig(C_); k = np.argmin(np.abs(w - exp(1j * tau / 30))); z = R @ U[:, k]; z /= np.abs(z).max() / .97; cam(1.03); G = np.triu(R @ R.T > .99, 1) & np.triu(R @ R.T < 1.01); I, J = np.nonzero(G); n = np.full(len(I), np.nan); o = np.argsort(np.abs(z[I] + z[J]))
    for a, c in zip(np.array_split(o, 4), (1, 0, 4, 3)): ln(np.c_[z[I[a]].real, z[J[a]].real, n[a]].ravel(), np.c_[z[I[a]].imag, z[J[a]].imag, n[a]].ravel(), c, .8, .4)
    for q in z: dot(q.real, q.imag, 2, 5)


# ---------------------------------------------------------------- algebraica

@d("conjetura-de-hodge")
def _():
    cam(1.04); H = [[1], [0, 0], [1, 20, 1], [0, 0], [1]]
    for i, f in enumerate(H):
        for j, v in enumerate(f): x, y = (j - (len(f) - 1) / 2) * .78, .78 - i * .39; c = 0 if x == 0 else 3; circ(x, y, .175, c, .9 if c == 0 else .45, 3, e=2); tx(x, y, f"${v}$", 24, 7 if c == 0 else 2)
    seg((0, .98), (0, -.98), c=0, w=16, a=.25, z=1); tx(1.2, .0, "$h^{k,k}$", 28, 0)


@d("teorema-de-riemann-roch")
def _():
    ver(90, 36, .68); toro(.62, .3, 3, at=(.72, 0, 0), malla=(22, 10)); toro(.62, .3, 3, at=(-.72, 0, 0), malla=(22, 10)); P = lambda x, u, v: A3(x + (.62 + .31 * cos(v)) * cos(u), (.62 + .31 * cos(v)) * sin(u), .31 * sin(v))
    for p, c, t in ((P(.72, .5, 1.2), 0, "+2"), (P(.72, 2.2, 1.0), 1, "-1"), (P(-.72, 1.1, .9), 0, "+3"), (P(-.72, 3.6, 1.4), 1, "-1")): bola(p, .085, c); x, y = p3(*p); tx(x * 1.0, .82 if p[1] > 0 and x * 0 + y > 0 else -.82, f"${t}$", 28, c); seg((x, y), (x, .7 if p[1] > 0 and y > 0 else -.7), c=c, w=2, s=":", z=9)


@d("esquema")
def _():
    cam(1.16, .02, -.04); X = [-1.15, -.55, .05, .65]
    for x, t in zip(X, ("2", "3", "5", "7")): seg((x, -.55), (x, .95), c=3, w=3); tx(x, -.98, f"$({t})$", 20); dot(x, -.75, 1, 12); circ(x, .85, .1, 3, .25, 0)
    seg((1.28, -.55), (1.28, .95), c=3, w=2, s=":"); seg((-1.5, -.75), (1.55, -.75), c=2, w=3); circ(1.28, -.75, .15, 0, .3, 2, e=0); tx(1.28, -.98, "$(0)$", 20, 0); s = lin(-1.5, 1.5, 300); ln(s, -.35 + 0 * s, 0, 4); ln(s, .2 + .28 * sin(2.6 * s + .6) , 1, 4); u = lin(-1.5, 1.2, 300); ln(u, .62 + .16 * np.sqrt(np.clip(1.2 - u, 0, None)), 4, 3.5); ln(u, .62 - .16 * np.sqrt(np.clip(1.2 - u, 0, None)), 4, 3.5); [dot(x, -.35, 0, 11) for x in X]; [dot(x, .2 + .28 * sin(2.6 * x + .6), 1, 11) for x in X]


@d("haz")
def _():
    ver(40, 26, .92, 0, -.1); D_ = lambda x, y, r, z, c, a=.6: (sur(lambda u, v: (x + v * cos(u), y + v * sin(u), z(x + v * cos(u), y + v * sin(u))), (0, tau), (0, r), c, 600, 300, a), cur([(x + r * cos(t), y + r * sin(t), z(x + r * cos(t), y + r * sin(t))) for t in T[::4]], .014, c)); f = lambda x, y: .42 + .2 * sin(2 * y + .5) + .12 * x
    D_(0, -.4, .68, lambda x, y: 0 * x - .7, 3); D_(0, .4, .68, lambda x, y: 0 * x - .7, 1); D_(0, -.4, .68, f, 3, .85); D_(0, .4, .68, lambda x, y: f(x, y) + .004, 1, .85); [s3seg((0, y, -.7), (0, y, f(0, y)), .012, 2) for y in (-.95, -.5, 0, .5, .95)]; [bola((0, y, f(0, y)), .05, 0) for y in (-.95, -.5, 0, .5, .95)]


@d("variedad-de-calabi-yau")
def _():
    ver(32, 24, .74); n = 5; a = .95
    for k1 in range(n):
        for k2 in range(n):
            def g(x, y): w = x + 1j * y; z1 = exp(2j * pi * k1 / n) * np.cosh(w) ** (2 / n); s = np.sinh(w); z2 = exp(2j * pi * k2 / n) / 1j * (np.abs(s) ** (2 / n) * exp(1j * np.angle(s) * 2 / n)); return z1.real, z2.real, cos(a) * z1.imag + sin(a) * z2.imag
            sur(g, (-1.0, 1.0), (.0, pi / 2), mix((0, 1, 3, 4, 5)[(k1 + k2) % n], 2, .1 * ((k1 - k2) % 3)), 360, 360, malla=(8, 8), gr=.03)


@d("variedad-algebraica")
def _():
    ver(22, 18, .6); f = ((1 + sqrt(5)) / 2) ** 2; impl3(lambda x, y, z: 4 * (f * x * x - y * y) * (f * y * y - z * z) * (f * z * z - x * x) - (2 + sqrt(5)) * (x * x + y * y + z * z - 1) ** 2, 1.62, lambda P: rampa((np.linalg.norm(P, axis=1) - .55) / 1.0, (1, 0, 4, 3, 5)), pasos=330)


def _clebsch(x, y, z):
    return 81 * (x ** 3 + y ** 3 + z ** 3) - 189 * (x * x * (y + z) + y * y * (x + z) + z * z * (x + y)) + 54 * x * y * z + 126 * (x * y + x * z + y * z) - 9 * (x * x + y * y + z * z) - 9 * (x + y + z) + 1


@d("las-27-rectas-de-una-superficie-cubica")
def _():
    from scipy.optimize import fsolve
    r = np.random.default_rng(1); G = []; s = np.array([-1., 0, 1, 2]); c0 = A3(.12, .12, .12); R = 1.05
    for ej in range(3):
        o = [i for i in range(3) if i != ej]
        def pun(q, t): P = np.zeros((len(t), 3)); P[:, ej] = t; P[:, o[0]] = q[0] + q[2] * t; P[:, o[1]] = q[1] + q[3] * t; return P
        for _ in range(500):
            q, _i, ok, _m = fsolve(lambda q: _clebsch(*pun(q, s).T), r.normal(0, 1, 4), full_output=True)
            if ok == 1 and np.abs(q).max() < 60: a, b = pun(q, np.array([0., 1])); u = (b - a) / np.linalg.norm(b - a); u *= np.sign(u[np.argmax(np.abs(u))]); m = a - c0 - ((a - c0) @ u) * u; G.append(np.r_[m, u]) if not any(np.abs(np.r_[m, u] - g).max() < 1e-3 for g in G) else None
    ver(28, 26, .9); impl3(lambda x, y, z: _clebsch(x + c0[0], y + c0[1], z + c0[2]), R, 3, 5, pasos=300)
    for i, g in enumerate(G):
        m, u = g[:3], g[3:]; h = R * R - m @ m
        if h > .02: h = sqrt(h); s3seg(m - h * u, m + h * u, .016, (0, 1)[i % 2])


@d("teorema-de-bezout")
def _():
    win(-1.9, 1.9, -1.194, 1.194); f = lambda x: 4 * x ** 3 - 3 * x; x = lin(-1.3, 1.3, 600); ln(x * 1.05, f(x) * .92, 0, 5); ln(f(x) * 1.05, x * .92, 3, 5); from scipy.optimize import brentq; g = lambda x: f(f(x)) - x; q = lin(-1.0001, 1.0001, 4000); z = [brentq(g, a, b) for a, b in zip(q, q[1:]) if g(a) * g(b) < 0]; [dot(a * 1.05, f(a) * .92, 1, 14) for a in z]


@d("topologia-de-zariski")
def _():
    X, Y = pix(1.1); C = np.broadcast_to(rgb(3), X.shape + (3,)); img(np.dstack([C, np.full(X.shape, .34)]), z=.8); impl(lambda x, y: y * y - x ** 3 + .9 * x - .12, 7, 11); impl(lambda x, y: y * y - x ** 3 + .9 * x - .12, 1, 4); impl(lambda x, y: x - .5 * y - .95, 7, 11); impl(lambda x, y: x - .5 * y - .95, 0, 4); [dot(x, y, 2, 13, e=7) for x, y in ((-1.3, .6), (.25, .72), (1.45, -.5))]


@d("variedad-abeliana")
def _():
    ver(35, 40, .78); toro(1, .45, 3, malla=(24, 12)); P = lambda u, v, r=.46: A3((1 + r * cos(v)) * cos(u), (1 + r * cos(v)) * sin(u), r * sin(v)); a, b = np.array([-.1, .7]), np.array([.75, .5])
    for p, q, c in (((0, 0), a, 1), ((0, 0), b, 4), (a, a + b, 4), (b, a + b, 1)): p, q = np.array(p) + (.1, .5), np.array(q) + (.1, .5); cur([P(*(p + s * (q - p))) for s in lin(0, 1, 50)], .022, c)
    [bola(P(*(q + (.1, .5))), .065, c) for q, c in ((np.zeros(2), 2), (a, 1), (b, 4), (a + b, 0))]; tx(*(np.array(p3(*P(*(a + b + (.1, .5))))) * 0 + (1.28, -.8)), "$P+Q$", 26, 0)


@d("motivo")
def _():
    cam(1); circ(0, 0, .3, 0, .9, 3, e=2); tx(0, 0, "$M$", 40, 7)
    for (x, y), t, c in (((-1.2, .55), "H_{B}", 3), ((1.2, .55), "H_{dR}", 1), ((-1.2, -.55), "H_{\\ell}", 4), ((1.2, -.55), "H_{cris}", 5)): u = np.array([x, y]); n = np.hypot(x, y); arr(u / n * .36, u / n * (n - .42), c, 4.5, hs=18); circ(x, y, .3, c, .45, 3, e=2); tx(x, y, f"${t}$", 21)


@d("variedad-simplectica")
def _():
    win(-pi * 1.12, pi * 1.12, -2.22, 2.22); campo(lambda x, y: y, lambda x, y: -sin(x), 3, 1.0, 1.6); p = np.c_[1.75 + .32 * cos(T), .0 + .32 * sin(T)]
    for k in range(5):
        poly(p, (0, 1, 4, 5, 2)[k], .75, 2.5, 2, z=4)
        for _ in range(260): v = p[:, 1] - .005 * sin(p[:, 0]) / 2; x = p[:, 0] + .005 * v; p = np.c_[x, v - .005 * sin(x) / 2]


@d("geometria-no-conmutativa")
def _():
    ver(35, 40, .78); toro(1, .45, 7, n=700, m=500); u = lin(0, 34 * pi, 6000); v = u * (sqrt(5) - 1) / 2; P = np.c_[(1 + .46 * cos(v)) * cos(u), (1 + .46 * cos(v)) * sin(u), .46 * sin(v)]; n = len(P) // 12; [cur(P[i * n:(i + 1) * n + 1], .017, col(tuple(rampa(np.array([i / 11]), (3, 5, 1, 0))[0]))) for i in range(12)]


@d("teorema-de-gromov-sobre-crecimiento")
def _():
    cam(1.04); s = .19
    for i in range(-9, 10):
        for j in range(-6, 7):
            k = abs(i) + abs(j); c = (1, 0, 4, 3, 5)[k % 5] if k < 6 else 6
            for a, b in ((1, 0), (0, 1)): q = max(k, abs(i + a) + abs(j + b)); seg((i * s, j * s), ((i + a) * s, (j + b) * s), c=c if q < 6 else 6, w=2.4 if q < 6 else 1.2, a=.8 if q < 6 else .4)
            dot(i * s, j * s, 2 if k == 0 else c, 14 if k == 0 else 11 if k < 6 else 5)


@d("teorema-de-stokes-generalizado")
def _():
    cam(1); R = lambda t: .82 + .1 * cos(3 * t) + .07 * sin(2 * t); poly(np.c_[1.45 * R(T) * cos(T), R(T) * sin(T)], 3, .3, 0); s = .27; from matplotlib.path import Path; Q = Path(np.c_[1.45 * R(T) * cos(T), R(T) * sin(T)] * .86)
    for i in range(-5, 6):
        for j in range(-3, 4):
            x, y = i * s, j * s
            if Q.contains_point((x, y)): t = lin(.5, 5.6, 30); ln(x + .085 * cos(t), y + .085 * sin(t), 2, 2.2, .85); arr((x + .085 * cos(5.3), y + .085 * sin(5.3)), (x + .087 * cos(5.75), y + .087 * sin(5.75)), 2, 2, hs=9, a=.85)
    ln(1.45 * R(T) * cos(T), R(T) * sin(T), 0, 6); [arr((1.45 * R(t) * cos(t), R(t) * sin(t)), (1.45 * R(t + .06) * cos(t + .06), R(t + .06) * sin(t + .06)), 0, 5, hs=26) for t in (.6, 2.0, 3.5, 5.0)]
