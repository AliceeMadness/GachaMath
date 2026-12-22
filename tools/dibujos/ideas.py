"""Conceptos de la ampliación: dinámica, algoritmos, curvas, sólidos, números y aplicada."""
from escenas import *
from azar import RNG, moneda
from aplicada import degr, sol
from discreta import nodo
from geometria2 import bola, cur, impl3
from numeros import ficha
from topologia import boy

T = lin(0, tau, 500)


def lsys(ax, reglas, n, ang, ini=0.0):
    s = ax
    for _ in range(n):
        s = "".join(reglas.get(ch, ch) for ch in s)
    p, a, P = np.zeros(2), ini, [np.zeros(2)]
    for ch in s:
        if ch in "FAB":
            p = p + (cos(a), sin(a)); P.append(p)
        elif ch == "+":
            a += ang
        elif ch == "-":
            a -= ang
    return np.array(P)


def encaja(P, w, h, cx=0, cy=0):
    lo, hi = P.min(0), P.max(0); k = min(w / max(hi[0] - lo[0], 1e-9), h / max(hi[1] - lo[1], 1e-9))
    return (P - (lo + hi) / 2) * k + (cx, cy)


def cubos_iso(C, s=.1, cs=(0, 3, 5), cx=0, cy=0):
    """Cubos (i, j, k) en perspectiva isométrica, pintados de atrás adelante."""
    ex, ey, ez = np.array((cos(pi / 6), -sin(pi / 6))) * s, np.array((-cos(pi / 6), -sin(pi / 6))) * s, np.array((0, 1)) * s
    o = np.array((cx, cy))
    for i, j, k in sorted(C, key=lambda q: q[0] + q[1] + q[2]):
        b = o + i * ex + j * ey + k * ez
        poly([b + ez, b + ez + ex, b + ez + ex + ey, b + ez + ey], cs[0], 1, 1, 7)
        poly([b + ex, b + ex + ey, b + ex + ey + ez, b + ex + ez], cs[1], 1, 1, 7)
        poly([b + ey, b + ey + ex, b + ey + ex + ez, b + ey + ez], cs[2], 1, 1, 7)


def tri(A, B, C, c=3, f=.15, w=4):
    poly([A, B, C], c, f, w)


def pie(P, A, B):
    d_ = B - A; return A + d_ * ((P - A) @ d_) / (d_ @ d_)


def circun(A, B, C):
    ax, ay = A; bx, by = B; cx, cy = C; d_ = 2 * (ax * (by - cy) + bx * (cy - ay) + cx * (ay - by))
    ux = ((ax * ax + ay * ay) * (by - cy) + (bx * bx + by * by) * (cy - ay) + (cx * cx + cy * cy) * (ay - by)) / d_
    uy = ((ax * ax + ay * ay) * (cx - bx) + (bx * bx + by * by) * (ax - cx) + (cx * cx + cy * cy) * (bx - ax)) / d_
    O = np.array((ux, uy)); return O, np.hypot(*(A - O))


def incirc(A, B, C):
    a, b, c = np.hypot(*(B - C)), np.hypot(*(C - A)), np.hypot(*(A - B)); I = (a * A + b * B + c * C) / (a + b + c); s = (a + b + c) / 2
    return I, sqrt(s * (s - a) * (s - b) * (s - c)) / s


# ---------------------------------------------------------------- teoremas

@d("teorema-de-polya-del-paseo-aleatorio")
def _():
    cam(1); grid(.1, .08); R = RNG(11); M = np.array([(1, 0), (-1, 0), (0, 1), (0, -1)]); P = np.r_[[(0, 0)], np.cumsum(M[R.integers(0, 4, 1500)], 0)].astype(float)
    o = (P.min(0) + P.max(0)) / 2; k = min(2.9 / np.ptp(P[:, 0]), 1.8 / np.ptp(P[:, 1])); P = (P - o) * k; degr(*P.T, (3, 5, 1, 0), 2.2); dot(*P[0], 4, 16, e=2); dot(*P[-1], 1, 12, e=2)


@d("teorema-de-la-sensibilidad")
def _():
    cam(1); V_ = [(i, j, k, l) for i in (0, 1) for j in (0, 1) for k in (0, 1) for l in (0, 1)]; u = [np.array(q) for q in ((.55, .0), (.0, .55), (.3, .22), (-.3, .22) )]
    P = [sum(a * b for a, b in zip(v, u)) - np.array((.28, .5)) for v in V_]; E = [(a, b) for a in range(16) for b in range(a + 1, 16) if sum(x != y for x, y in zip(V_[a], V_[b])) == 1]
    on = {a for a in range(16) if sum(V_[a]) % 2 == 0}; [seg(P[a], P[b], c=1 if a in on and b in on else 6, w=4 if a in on and b in on else 2) for a, b in E]; [dot(*P[a], 1 if a in on else 2, 14, e=7) for a in range(16)]


@d("teorema-de-paris-harrington")
def _():
    cam(1); P = aro(6, .95); R = RNG(4); E = [(a, b) for a in range(6) for b in range(a + 1, 6)]
    for a, b in E:
        seg(P[a], P[b], c=1 if (a + b) % 3 == 0 or (a, b) in ((0, 2), (2, 4), (0, 4)) else 3, w=6 if (a, b) in ((0, 2), (2, 4), (0, 4)) else 3)
    [dot(*p, 2, 18, e=7) for p in P]; tx(0, -1.12, "R(3, 3) = 6", 18)


@d("hidra-de-kirby-paris")
def _():
    cam(1); P = {0: (0, -1.05), 1: (0, -.5), 2: (-.6, 0), 3: (.5, -.05), 4: (-.9, .45), 5: (-.35, .5), 6: (.5, .55)}; E = [(0, 1), (1, 2), (1, 3), (2, 4), (2, 5), (3, 6)]
    [seg(P[a], P[b], c=4, w=6) for a, b in E]; [dot(*P[k], 4, 14) for k in P]; [dot(*P[k], 0, 26, e=7) for k in (4, 5)]; seg((.35, .7), (.65, .4), c=1, w=4); seg((.35, .4), (.65, .7), c=1, w=4)
    [(seg(P[2], q, c=4, w=4, a=.7), dot(*q, 0, 22, e=7, a=.8)) for q in ((-1.15, .05), (-1.05, -.25), (-.95, .75), (-.2, .85))]


@d("teorema-de-marden")
def _():
    cam(1); z = np.array((-1.0 - .55j, .95 - .7j, -.1 + 1.0j)); A, B, C = [np.array((q.real, q.imag)) for q in z]; tri(A, B, C, 3, .12)
    G = (A + B + C) / 3; E = np.array([G + (A - G) / 2 * cos(t) + (B - C) / (2 * sqrt(3)) * sin(t) for t in T]); poly(E, 0, .2, 4)
    f = np.roots(np.polyder(np.poly(z))); [dot(q.real, q.imag, 1, 16, e=2) for q in f]; [dot(*p, 2, 16, e=7) for p in (A, B, C)]


@d("teorema-de-los-cinco-colores")
def _():
    X, Y = pix(1); R = RNG(21); S_ = R.uniform((-1.6, -1), (1.6, 1), (22, 2)); d_ = (X[..., None] - S_[:, 0]) ** 2 + (Y[..., None] - S_[:, 1]) ** 2; k = d_.argmin(-1)
    from scipy.ndimage import sobel
    C = np.array([rgb(c) for c in (0, 1, 3, 4, 5)]); lab = np.array([(i * 3 + (i // 5)) % 5 for i in range(22)]); im = C[lab[k]] * .85
    b = (np.abs(sobel(k.astype(float), 0)) + np.abs(sobel(k.astype(float), 1))) > 0; im[b] = rgb(7); img(im)


@d("proceso-de-galton-watson")
def _():
    cam(1); P = {0: (0, .85), 1: (-.7, .4), 2: (.6, .4), 3: (-1.0, -.05), 4: (-.4, -.05), 5: (.6, -.05), 6: (-.4, -.5), 7: (.3, -.5), 8: (.9, -.5)}
    E = [(0, 1), (0, 2), (1, 3), (1, 4), (2, 5), (4, 6), (5, 7), (5, 8)]; [seg(P[a], P[b], c=3, w=3) for a, b in E]; [dot(*P[k], 0, 16, e=7) for k in P]
    [(seg((P[k][0] - .08, P[k][1] - .18), (P[k][0] + .08, P[k][1] - .3), c=1, w=3), seg((P[k][0] + .08, P[k][1] - .18), (P[k][0] - .08, P[k][1] - .3), c=1, w=3)) for k in (3, 6, 7, 8)]; tx(1.2, .8, "μ ≤ 1", 20, 1)


@d("urna-de-polya")
def _():
    cam(1); R = RNG(5)
    for s, c in zip(range(6), (0, 1, 3, 4, 5, 2)):
        r, b, P = 1, 1, []
        for k in range(400):
            if R.random() < r / (r + b): r += 1
            else: b += 1
            P.append(r / (r + b))
        ln(lin(-1.2, 1.2, 400), np.array(P) * 1.7 - .95, c, 2.5)
    seg((-1.2, -.95), (-1.2, .75), c=2, w=2); seg((-1.2, -.95), (1.2, -.95), c=2, w=2)


@d("ley-del-arcoseno")
def _():
    win(-.08, 1.08, -.1, 4.2); x = lin(.012, .988, 600); area(lambda x: 1 / (pi * sqrt(x * (1 - x))), .012, .988, 1, .3); F(lambda x: 1 / (pi * sqrt(x * (1 - x))), .012, .988, 1, 4); seg((0, 0), (1, 0), c=2, w=2)


@d("teorema-de-de-finetti")
def _():
    cam(1); [moneda(-1.05 + .3 * k, -.75, .12, "CX"[b], 0 if b == 0 else 6) for k, b in enumerate((0, 1, 0, 0, 1, 0, 0, 1))]
    x = lin(0, 1, 300); y = x ** 3 * (1 - x) ** 2 * 60 + .2; ln(-1.1 + 2.2 * x, -.3 + y * .55, 5, 4); poly(np.r_[np.c_[-1.1 + 2.2 * x, -.3 + y * .55], [(1.1, -.3), (-1.1, -.3)]], 5, .25, 0); tx(0, .95, "moneda con sesgo al azar", 15)


@d("teorema-de-routh")
def _():
    cam(1, 0, .05); A, B, C = np.array((-1.2, -.75)), np.array((1.2, -.75)), np.array((-.2, 1.0)); tri(A, B, C, 3, .1)
    D_, E, F_ = B + (C - B) / 3, C + (A - C) / 3, A + (B - A) / 3; [seg(p, q, c=0, w=3) for p, q in ((A, D_), (B, E), (C, F_))]
    def cruce(p, q, r, s): t = np.linalg.solve(np.array([q - p, r - s]).T, r - p)[0]; return p + t * (q - p)
    poly([cruce(A, D_, B, E), cruce(B, E, C, F_), cruce(C, F_, A, D_)], 1, .7, 3)


@d("teorema-de-van-aubel")
def _():
    cam(1); Q = [np.array(p) for p in ((-.55, -.45), (.5, -.5), (.4, .35), (-.35, .45))]; poly(Q, 2, .15, 4); cs = []
    for i in range(4):
        a, b = Q[i], Q[(i + 1) % 4]; n = np.array((b[1] - a[1], a[0] - b[0])); poly([a, b, b + n, a + n], (3, 1, 4, 5)[i], .35, 3); cs.append((a + b + n) / 2)
    seg(cs[0], cs[2], c=0, w=5); seg(cs[1], cs[3], c=0, w=5); [dot(*c, 2, 12) for c in cs]


@d("teorema-de-miquel")
def _():
    cam(1); A, B, C = np.array((-1.1, -.75)), np.array((1.1, -.75)), np.array((.1, 1.0)); tri(A, B, C, 2, .08)
    D_, E, F_ = A + (B - A) * .45, B + (C - B) * .4, C + (A - C) * .55
    for (p, q, r), c in zip(((A, D_, F_), (B, E, D_), (C, F_, E)), (3, 1, 4)):
        O, rr = circun(p, q, r); circ(*O, rr, c, .12, 3)
    O, rr = circun(A, D_, F_); O2, r2 = circun(B, E, D_)
    d_ = O2 - O; a_ = (rr ** 2 - r2 ** 2 + d_ @ d_) / (2 * np.hypot(*d_)); h = sqrt(max(rr ** 2 - a_ ** 2, 0)); m = O + a_ * d_ / np.hypot(*d_); n = np.array((-d_[1], d_[0])) / np.hypot(*d_)
    M = min((m + h * n, m - h * n), key=lambda p: np.hypot(*(p - D_)) * -1); dot(*M, 0, 18, e=7); [dot(*p, 2, 12) for p in (D_, E, F_)]


@d("teorema-japones")
def _():
    cam(1); a = np.radians([100, 160, 215, 260, 320, 20]); P = [np.array((cos(t), sin(t))) * 1.05 for t in a]; circ(0, 0, 1.05, 2, 0, 2.5); poly(P, 2, .05, 3)
    for i, c in zip(range(1, 5), (3, 1, 4, 5)):
        seg(P[0], P[i + 1], c=2, w=2) if i < 4 else None; I, r = incirc(P[0], P[i], P[i + 1]); circ(*I, r, c, .6, 2.5)


@d("teorema-de-erdos-mordell")
def _():
    cam(1, 0, .05); A, B, C = np.array((-1.25, -.75)), np.array((1.2, -.75)), np.array((-.1, 1.0)); tri(A, B, C, 2, .1); P = np.array((-.05, -.1))
    [seg(P, q, c=0, w=4) for q in (A, B, C)]; [(seg(P, pie(P, a, b), c=1, w=4), recto(pie(P, a, b), P, b, .07)) for a, b in ((A, B), (B, C), (C, A))]; dot(*P, 2, 14)


@d("teorema-de-steiner-lehmus")
def _():
    cam(1, 0, .05); A, B, C = np.array((-.85, -.85)), np.array((.85, -.85)), np.array((0, 1.05)); tri(A, B, C, 3, .12)
    for P, Q, R_, c in ((A, B, C, 0), (B, A, C, 1)):
        a, b = np.hypot(*(Q - R_)), np.hypot(*(P - R_)); D_ = Q + (R_ - Q) * np.hypot(*(P - Q)) / (np.hypot(*(P - Q)) + b); seg(P, D_, c=c, w=5); ang(P, Q, D_, .18, c); ang(P, D_, R_, .24, c)


@d("recta-de-simson")
def _():
    cam(1); A, B, C = [np.array((cos(t), sin(t))) * .95 for t in np.radians((200, 330, 95))]; circ(0, 0, .95, 2, 0, 2.5); tri(A, B, C, 3, .1); P = np.array((cos(np.radians(160)), sin(np.radians(160)))) * .95
    def pie2(P, A, B): d_ = B - A; return A + d_ * ((P - A) @ d_) / (d_ @ d_)
    F_ = [pie2(P, a, b) for a, b in ((A, B), (B, C), (C, A))]; [(seg(P, f, c=2, w=2, s="--"), seg(a, f, c=3, w=1.5, a=.6)) for f, a in zip(F_, (A, B, C))]
    d_ = F_[2] - F_[0]; seg(F_[0] - .3 * d_, F_[2] + .6 * d_, c=1, w=5); [dot(*f, 1, 14) for f in F_]; dot(*P, 0, 18, e=7)


@d("teorema-de-pitot")
def _():
    cam(1); r = .62; t = np.radians([30, 120, 200, 290]); Q = []
    for i in range(4):
        a, b = t[i], t[(i + 1) % 4]; m = (a + b) / 2 + (pi if b < a else 0); Q.append(np.array((cos(m), sin(m))) * r / cos((b - a) % tau / 2))
    poly(Q, 3, .15, 4); circ(0, 0, r, 0, .25, 4); [seg(Q[i], Q[(i + 1) % 4], c=(1, 4, 1, 4)[i], w=6) for i in range(4)]


@d("teorema-de-los-tres-circulos-de-monge")
def _():
    cam(1); C_ = [(np.array((-.8, .45)), .42, 3), (np.array((.65, .55)), .3, 1), (np.array((-.05, -.55)), .22, 4)]; [circ(*c, r, k, .3, 3) for c, r, k in C_]; X = []
    for i, j in ((0, 1), (1, 2), (0, 2)):
        (c1, r1, _), (c2, r2, _) = C_[i], C_[j]; X.append((c2 * r1 - c1 * r2) / (r1 - r2))
    for x, (i, j) in zip(X, ((0, 1), (1, 2), (0, 2))):
        for c, r, _ in (C_[i],):
            d_ = np.hypot(*(c - x)); a = np.arctan2(*(c - x)[::-1]); b = np.arcsin(r / d_); [seg(x, x + (cos(a + s * b), sin(a + s * b)) * np.array(d_ * 1.15), c=2, w=1.5, a=.7) for s in (-1, 1)]
    d_ = X[2] - X[0]; seg(X[0] - .2 * d_, X[2] + .2 * d_, c=0, w=4); [dot(*x, 0, 14, e=7) for x in X]; cam(1.6, -0.3, .2)


@d("teorema-de-schoenflies")
def _():
    cam(1); r = .55 + .18 * sin(5 * T) + .1 * cos(3 * T); P = np.c_[(r * cos(T)) - .55, r * sin(T) + .1]; poly(P, 4, .4, 4); arr((.05, .1), (.45, .1), 2, 3); circ(.85, .1, .4, 4, .4, 4); [seg((-.55 + .1 * k, -.9), (-.55 + .1 * k, -.9), c=2) for k in range(1)]


@d("problema-de-dido")
def _():
    cam(1); rect(-1.6, -1.3, 1.6, -.45, 3, .6, 0); seg((-1.6, -.45), (1.6, -.45), c=2, w=3); arc(0, -.45, 1.05, 0, pi, 0, 5, .3); [arc(0, -.45, 1.05 - .1 * k, 0, pi, 0, 1, a=.35) for k in range(1, 9)]; tx(0, .1, "Cartago", 20, 2)


# ---------------------------------------------------------------- dinámica

@d("atractor-de-rossler")
def _():
    t = lin(0, 400, 60000); X = sol(lambda t, p: (-p[1] - p[2], p[0] + .2 * p[1], .2 + p[2] * (p[0] - 5.7)), (1, 1, 0), t)[:, 5000:]
    win(-12, 14, -12, 9); degr(X[0], X[1] - X[2] * .25, (3, 5, 1, 0), 1.2, 900)


@d("mapa-de-henon")
def _():
    x, y, P = .1, .1, []
    for _ in range(60000):
        x, y = 1 - 1.4 * x * x + y, .3 * x; P.append((x, y))
    P = np.array(P[100:]); win(-1.4, 1.4, -.42, .42); L.ax.scatter(P[:, 0], P[:, 1], s=.9, c=rampa((P[:, 0] + 1.3) / 2.6, (3, 5, 1, 0)), zorder=3, linewidths=0)


@d("hormiga-de-langton")
def _():
    n = 80; G = np.zeros((n, n), int); x = y = n // 2; d_ = 0
    for _ in range(11000):
        d_ = (d_ + (1 if G[y, x] == 0 else -1)) % 4; G[y, x] ^= 1; x += (0, 1, 0, -1)[d_]; y += (-1, 0, 1, 0)[d_]
    im = np.where(G[..., None] == 1, rgb(0), mix(7, 6, .25)); im[y, x] = rgb(1); cam(1); img(im, (-1.24, 1.24, -1.24, 1.24), smooth=False)


@d("regla-30")
def _():
    n, m = 121, 61; G = np.zeros((m, n), int); G[0, n // 2] = 1
    for i in range(1, m):
        a = np.roll(G[i - 1], 1); b = G[i - 1]; c = np.roll(G[i - 1], -1); G[i] = a ^ (b | c)
    im = np.where(G[..., None] == 1, rgb(0), mix(7, 6, .3)); cam(1); img(im, (-1.3, 1.3, -.66, .66), smooth=False)


@d("mapa-de-la-tienda")
def _():
    win(-.08, 1.08, -.06, 1.06); F(lambda x: 1 - np.abs(1 - 2 * x), 0, 1, 0, 4.5); seg((0, 0), (1, 1), c=2, w=2, a=.6); x = .2137; P = [(x, 0)]
    for _ in range(14):
        y = 1 - abs(1 - 2 * x); P += [(x, y), (y, y)]; x = y
    ln(*np.array(P).T, 1, 2)


@d("billar-matematico")
def _():
    cam(1); r = .5; a = .55; poly(np.r_[np.c_[a + r * cos(lin(-pi / 2, pi / 2, 100)), r * sin(lin(-pi / 2, pi / 2, 100))], np.c_[-a + r * cos(lin(pi / 2, 3 * pi / 2, 100)), r * sin(lin(pi / 2, 3 * pi / 2, 100))]], 4, .15, 4)
    p, v, P = np.array((-.3, .1)), np.array((cos(.7), sin(.7))), [np.array((-.3, .1))]
    for _ in range(45):
        ts = lin(1e-3, 3, 3000); Q = p + ts[:, None] * v; dentro = np.where(np.abs(Q[:, 0]) <= a, np.abs(Q[:, 1]) <= r, np.hypot(np.abs(Q[:, 0]) - a, Q[:, 1]) <= r); k = np.argmin(dentro) - 1; p = Q[k]
        n = np.array((0, np.sign(p[1]))) if abs(p[0]) <= a else (p - (np.sign(p[0]) * a, 0)) / r; v = v - 2 * (v @ n) * n; P.append(p)
    ln(*np.array(P).T, 0, 1.6, .85)


@d("modelo-de-la-pila-de-arena")
def _():
    n = 121; G = np.zeros((n, n), int); G[n // 2, n // 2] = 2 ** 14
    while (G >= 4).any():
        t = G // 4; G -= 4 * t; G[1:] += t[:-1]; G[:-1] += t[1:]; G[:, 1:] += t[:, :-1]; G[:, :-1] += t[:, 1:]
    C = np.array([mix(7, 6, .2), rgb(3), rgb(5), rgb(0)]); cam(1); img(C[G], (-1.24, 1.24, -1.24, 1.24), smooth=False)


@d("problema-de-los-tres-cuerpos")
def _():
    cam(1); t = T; x, y = sin(t), sin(t) * cos(t) * .9; ln(x * 1.05, y * 1.05, 2, 3, .6); [(degr(1.05 * sin(t[:150] + s), 1.05 * sin(t[:150] + s) * cos(t[:150] + s) * .9, (c, c), 4), bola) for s, c in ((0, 0), (tau / 3, 1), (2 * tau / 3, 3))]
    [dot(1.05 * sin(s + t[149]), 1.05 * sin(s + t[149]) * cos(s + t[149]) * .9, c, 22, e=2) for s, c in ((0, 0), (tau / 3, 1), (2 * tau / 3, 3))]


@d("puntos-de-lagrange")
def _():
    cam(1); circ(0, 0, .9, 3, 0, 2, .6); dot(0, 0, 0, 34, e=1); dot(.9, 0, 3, 16, e=2); P = {"L1": (.68, 0), "L2": (1.12, 0), "L3": (-.92, 0), "L4": (.9 * cos(pi / 3), .9 * sin(pi / 3)), "L5": (.9 * cos(pi / 3), -.9 * sin(pi / 3))}
    [(dot(*p, 1, 10), tx(p[0], p[1] + .14, k, 14, 1)) for k, p in P.items()]


@d("tautocrona")
def _():
    cam(1); r = .42; t = lin(0, tau, 400); x, y = r * (t - sin(t)) - pi * r, -r * (1 - cos(t)) + .45; poly(np.r_[np.c_[x, y], [(x[-1], -1.1), (x[0], -1.1)]], 6, .35, 0); ln(x, y, 0, 5)
    for s, c in ((.8, 1), (1.6, 3), (2.4, 4)):
        dot(r * (s - sin(s)) - pi * r, -r * (1 - cos(s)) + .45 + .06, c, 18, e=2)
    dot(0, -2 * r + .45 + .06, 2, 12); tx(0, -.75, "mismo tiempo", 16)


# ---------------------------------------------------------------- algoritmos

@d("ordenamiento-rapido")
def _():
    cam(1); v = [3, 1, 4, 2, 5, 9, 6, 8, 7]; v = [2, 1, 3, 4] + [5] + [9, 6, 8, 7]; [rect(-1.4 + .31 * k, -.8, -1.16 + .31 * k, -.8 + .16 * x, 3 if x < 5 else 1 if x > 5 else 0, .9, 1.5, e=2) for k, x in enumerate(v)]; tx(-1.4 + .31 * 4 + .12, .85, "pivote", 15, 0)


@d("busqueda-binaria")
def _():
    cam(1); v = [2, 5, 8, 12, 16, 23, 38, 56, 72, 91]; [ficha(-1.35 + .3 * k, .2, str(x), 0 if x == 23 else 3, .13, 14) for k, x in enumerate(v)]
    for (a, b), y, c in (((0, 9), -.15, 2), ((5, 9), -.35, 1), ((5, 6), -.55, 4)):
        seg((-1.35 + .3 * a - .1, y), (-1.35 + .3 * b + .1, y), c=c, w=4)


def arbol_minimo(c1, prim=False):
    cam(1); R = RNG(13); P = R.uniform((-1.1, -1.05), (1.1, 1.05), (16, 2))
    from scipy.sparse.csgraph import minimum_spanning_tree
    from scipy.spatial.distance import cdist
    D_ = cdist(P, P); T_ = minimum_spanning_tree(D_).toarray(); E = [(i, j) for i in range(16) for j in range(16) if T_[i, j] > 0]
    [seg(P[i], P[j], c=6, w=1, a=.4) for i in range(16) for j in range(i + 1, 16) if D_[i, j] < .7]; [seg(P[i], P[j], c=c1, w=5) for i, j in E]; [dot(*p, 2, 13, e=7) for p in P]
    if prim:
        dot(*P[0], 1, 22, e=2)


@d("algoritmo-de-kruskal")
def _():
    arbol_minimo(0)


@d("algoritmo-de-prim")
def _():
    arbol_minimo(4, True)


@d("algoritmo-a")
def _():
    cam(1); n, m = 14, 9; s = .2; W = {(5, k) for k in range(1, 8)} | {(9, k) for k in range(0, 6)}
    cuad(n, m, lambda k, i, j: 6 if (i, j) in W else mix(7, 6, .3), s, forma="q", g=.04); P = [(1, 4), (2, 4), (3, 5), (4, 6), (4, 7), (5, 8), (6, 8), (7, 7), (8, 6), (8, 5), (9, 6), (10, 6), (11, 5), (12, 4)]
    X = [((i - (n - 1) / 2) * s, -(j - (m - 1) / 2) * s) for i, j in P]; ln(*np.array(X).T, 0, 5); dot(*X[0], 4, 18, e=2); dot(*X[-1], 1, 18, e=2)


@d("algoritmo-de-grover")
def _():
    cam(1); v = [.25] * 16; v[11] = 1.6; [rect(-1.45 + .18 * k, -.7, -1.33 + .18 * k, -.7 + x, 1 if x > 1 else 3, .9, 0) for k, x in enumerate(v)]; seg((-1.5, -.7), (1.5, -.7), c=2, w=2); tx(-1.45 + .18 * 11 + .06, 1.0, "√N pasos", 14, 1)


@d("algoritmo-de-karatsuba")
def _():
    cam(1); rect(-1.0, -.8, .2, .2, 3, .8, 2, e=2); rect(.2, -.8, 1.0, .2, 0, .4, 2, e=2); rect(-1.0, .2, .2, .8, 0, .4, 2, e=2); rect(.2, .2, 1.0, .8, 1, .8, 2, e=2)
    tx(-.4, -.3, "ac", 26, 7); tx(.6, .5, "bd", 22, 7); tx(.6, -.3, "(a+b)(c+d)\n− ac − bd", 12, 2); tx(-.4, .5, "", 12)


@d("codificacion-de-huffman")
def _():
    cam(1); P = {"r": (0, 1.0), "a": (-.7, .4), "b": (.6, .4), "c": (.1, -.2), "d": (1.0, -.2), "e": (-.3, -.8), "f": (.5, -.8)}
    E = [("r", "a", "0"), ("r", "b", "1"), ("b", "c", "0"), ("b", "d", "1"), ("c", "e", "0"), ("c", "f", "1")]; [(seg(P[a], P[b], c=2, w=3), tx((P[a][0] + P[b][0]) / 2 - .08, (P[a][1] + P[b][1]) / 2, t, 15, 0)) for a, b, t in E]
    for k, t in (("a", "E"), ("d", "S"), ("e", "Q"), ("f", "Z")):
        nodo(*P[k], t, 1, 40, 18)
    [dot(*P[k], 3, 14) for k in "rbc"]


@d("algoritmo-de-gale-shapley")
def _():
    cam(1); L_ = [(-.75, .9 - .55 * k) for k in range(4)]; R_ = [(.75, .9 - .55 * k) for k in range(4)]; [seg(L_[i], R_[j], c=6, w=1.2, a=.5) for i in range(4) for j in range(4)]
    [seg(L_[i], R_[j], c=1, w=5) for i, j in ((0, 2), (1, 0), (2, 3), (3, 1))]; [persona_(p, 3) for p in L_]; [persona_(p, 0) for p in R_]


def persona_(p, c):
    x, y = p; circ(x, y + .1, .07, c, 1, 0, z=6); poly([(x - .1, y - .12), (x + .1, y - .12), (x + .06, y + .02), (x - .06, y + .02)], c, 1, 0, z=6)


@d("algoritmo-de-strassen")
def _():
    cam(1); [rect(-1.45 + .45 * i, .05 - .45 * j, -1.05 + .45 * i, .45 - .45 * j, (3, 4)[(i + j) % 2], .7, 1.5, e=2) for i in range(2) for j in range(2)]; tx(-.4, -.05, "×", 30)
    [rect(-.15 + .45 * i, .05 - .45 * j, .25 + .45 * i, .45 - .45 * j, (1, 5)[(i + j) % 2], .7, 1.5, e=2) for i in range(2) for j in range(2)]; tx(.95, .0, "=", 30)
    [ficha(1.25 + .0 * k, .75 - .25 * k, f"M{k + 1}", 0, .14, 11, h=.1) for k in range(7)]


# ---------------------------------------------------------------- curvas y fractales

@d("curva-del-dragon")
def _():
    cam(1); P = lsys("F", {"F": "F+G", "G": "F-G"}.copy(), 0, pi / 2)
    s = "FX"
    for _ in range(12):
        s = "".join({"X": "X+YF+", "Y": "-FX-Y"}.get(ch, ch) for ch in s)
    P = lsys(s, {}, 0, pi / 2); P = encaja(P, 2.4, 2.3); degr(*P.T, (3, 5, 1, 0), 1.8, 600)


@d("esponja-de-menger")
def _():
    cam(1); C = [(i, j, k) for i in range(9) for j in range(9) for k in range(9) if all(not ((a // 3 ** l) % 3 == 1 and (b // 3 ** l) % 3 == 1) for l in range(2) for a, b in ((i, j), (j, k), (i, k)))]
    cubos_iso(C, .118, (0, 3, 5), 0, -.55)


@d("gomboc")
def _():
    ver(30, 12, .95, 0, -.1)
    def f(u, v):
        r = 1 - .28 * np.clip(sin(v) ** 6, 0, 1) * (cos(u) ** 8); z = cos(v) * (1 - .35 * (cos(v) > 0) * cos(v) ** 2)
        return r * sin(v) * cos(u) * .95, r * sin(v) * sin(u) * .7, z * .78
    sur(f, (0, tau), (0, pi), 4, malla=(16, 10), cm=2); arr((-1.0, .9), (-.5, 1.15), 1, 3, cv=-.3)


@d("curva-de-peano")
def _():
    def pe(n):
        if n == 0: return [(0, 0)]
        P, s, out = pe(n - 1), 3 ** (n - 1), []
        for i in range(3):
            for j0 in range(3):
                j = j0 if i % 2 == 0 else 2 - j0
                out += [(i * s + (s - 1 - x if j % 2 else x), j * s + (s - 1 - y if i % 2 else y)) for x, y in P]
        return out
    cam(1); P = encaja(np.array(pe(3), float), 2.3, 2.3); degr(*P.T, (3, 4, 0, 1), 2.6, 600)


@d("alfombra-de-sierpinski")
def _():
    n = 243; i, j = np.indices((n, n)); m = np.ones((n, n), bool)
    for k in range(5):
        m &= ~(((i // 3 ** k) % 3 == 1) & ((j // 3 ** k) % 3 == 1))
    im = np.where(m[..., None], rampa((i + j)[..., None][..., 0] / (2 * n), (3, 5, 1)), mix(7, 6, .1)); cam(1); img(im, (-1.15, 1.15, -1.15, 1.15), smooth=False)


@d("arbol-de-pitagoras")
def _():
    cam(1, 0, .05)
    def rama(a, b, n):
        d_ = b - a; p = np.array((-d_[1], d_[0])); c_, e = a + p, b + p; poly([a, b, e, c_], rampa(np.array([n / 10]), (5, 3, 4, 0))[0], .9, 0)
        if n < 10:
            t = c_ + d_ / 2 + p / 2; rama(c_, t, n + 1); rama(t, e, n + 1)
    rama(np.array((-.2, -1.15)), np.array((.2, -1.15)), 0)


@d("curva-de-gosper")
def _():
    cam(1); s = "A"
    for _ in range(4):
        s = "".join({"A": "A-B--B+A++AA+B-", "B": "+A-AA--B-A++A+B"}.get(ch, ch) for ch in s)
    P = encaja(lsys(s, {}, 0, pi / 3), 2.3, 2.3); degr(*P.T, (3, 4, 0, 1), 1.6, 800)


@d("deltoide")
def _():
    cam(1); R = .9; r = R / 3; circ(0, 0, R, 2, 0, 3, .6); para(lambda t: (2 * r * cos(t) + r * cos(2 * t), 2 * r * sin(t) - r * sin(2 * t)), 0, tau, 0, 5); a = .9
    c = np.array((2 * r * cos(a), 2 * r * sin(a))); circ(*c, r, 3, .2, 3); p = np.array((2 * r * cos(a) + r * cos(2 * a), 2 * r * sin(a) - r * sin(2 * a))); seg(c, p, c=2, w=2.5); dot(*p, 1, 16, e=2)


@d("nefroide")
def _():
    cam(1); R = 1.05; arc(0, 0, R, pi, tau, 2, 6); [seg((x, 1.1), (x, -sqrt(R * R - x * x)), c=0, w=1, a=.35) for x in lin(-1, 1, 15)]
    for x in lin(-.98, .98, 30):
        y = -sqrt(R * R - x * x); n = np.array((x, y)) / R; d_ = np.array((0, -1)) - 2 * (np.array((0, -1)) @ n) * n; seg((x, y), (x + d_[0] * 1.2, y + d_[1] * 1.2), c=0, w=1, a=.5)
    para(lambda t: (R / 4 * (3 * cos(t) - cos(3 * t)) * 0 + R / 4 * (3 * sin(t) - sin(3 * t)), -R / 4 * (3 * cos(t) - cos(3 * t))), -pi / 2, pi / 2, 1, 5)


@d("espiral-de-teodoro")
def _():
    cam(1); a = 0.0; s = .27
    for n in range(1, 17):
        r = sqrt(n) * s; A = np.array((r * cos(a), r * sin(a))); b = a + np.arctan(1 / sqrt(n)); B = np.array((sqrt(n + 1) * s * cos(b), sqrt(n + 1) * s * sin(b)))
        poly([(0, 0), A, B], rampa(np.array([n / 16]), (3, 4, 0, 1))[0], .55, 2, 7); a = b


@d("solido-de-steinmetz")
def _():
    ver(35, 25, .75); sur(lambda u, v: (u * np.abs(cos(v)), cos(v), sin(v)), (-1, 1), (0, tau), 3, malla=(0, 16)); sur(lambda u, v: (cos(v), u * np.abs(cos(v)), sin(v)), (-1, 1), (0, tau), 0, malla=(0, 16))


@d("superficie-de-boy")
def _():
    ver(30, 22, .75, 0, -.15); boy()


@d("cuerpos-de-meissner")
def _():
    ver(28, 18, .95); V_ = np.array([(1, 1, 1), (1, -1, -1), (-1, 1, -1), (-1, -1, 1)], float) * .62; s = np.hypot(*(V_[0] - V_[1])) if False else np.linalg.norm(V_[0] - V_[1])
    impl3(lambda x, y, z: np.max([(x - a) ** 2 + (y - b) ** 2 + (z - c) ** 2 - s * s for a, b, c in V_], 0), 1.3, lambda P: rampa((P[:, 2] + 1) / 2, (5, 3, 4)), pasos=300)


def casco(P, c, a=1):
    poliedro(P, c, a, None)


@d("oloide")
def _():
    ver(30, 20, .8); t = lin(0, tau, 40, endpoint=False)
    P = np.r_[np.c_[cos(t) - .5, sin(t), 0 * t], np.c_[.5 - cos(t), 0 * t, sin(t)]]; poliedro(P * .9, (3, 5), 1, None)


@d("esfericon")
def _():
    ver(30, 18, .72); t = lin(0, pi, 24); A = np.r_[np.c_[cos(t), sin(t), 0 * t], [(0, 0, 1.2), (0, 0, -1.2)]]; poliedro(A * .85, (0,), 1, None)
    t2 = lin(pi, tau, 24); B = np.r_[np.c_[cos(t2), sin(t2), 0 * t2], [(0, 0, 1.2), (0, 0, -1.2)]] @ np.array([[0, 0, -1], [0, 1, 0], [1, 0, 0]]).T; poliedro(B * .85, (1,), 1, None)


@d("poliedro-de-szilassi")
def _():
    ver(30, 40, .58)
    def c(u, v, x, y, z):
        k = (np.floor(7 * (u / tau + 2 * v / tau)) % 7).astype(int); C = np.array([rgb(q) for q in (0, 1, 3, 4, 5, 2, 6)]); return C[k]
    sur(lambda u, v: ((1.1 + .5 * cos(v)) * cos(u), (1.1 + .5 * cos(v)) * sin(u), .5 * sin(v)), (0, tau), (0, tau), c, malla=(7, 0))


@d("poliedros-de-kepler-poinsot")
def _():
    cam(1); E = aro(5, 1.15); I = aro(5, 1.15 * .382, -pi / 2)
    for k in range(5):
        poly([E[k], I[(k + 2) % 5], I[(k + 3) % 5]], (0, 1, 3, 4, 5)[k], .85, 2.5, 7)
    poly(I, 2, .9, 2.5, 7); [seg(E[k], E[(k + 2) % 5], c=7, w=1.5) for k in range(5)]


@d("poliedro-de-csaszar")
def _():
    cam(1); P = aro(7, 1.0); [seg(P[i], P[j], c=(0, 1, 3, 4, 5, 2, 6)[(j - i) % 7 % 3 + (i % 2) * 3], w=3, a=.85) for i in range(7) for j in range(i + 1, 7)]; [dot(*p, 2, 18, e=7) for p in P]; tx(0, -1.18, "7 vértices, todos unidos", 15)


@d("politopo-de-120-celdas")
def _():
    cam(1); R = RNG(1)
    for k in range(12):
        r = 1.2 * (1 - k / 13); a0 = (k % 2) * pi / 30; P = [(r * cos(a0 + tau * i / 30), r * sin(a0 + tau * i / 30)) for i in range(30)]
        poly(P, rampa(np.array([k / 12]), (3, 5, 1, 0))[0], 0, 1.5); [dot(*p, rampa(np.array([k / 12]), (3, 5, 1, 0))[0], 4) for p in P]
        if k:
            r2 = 1.2 * (1 - (k - 1) / 13); a1 = ((k - 1) % 2) * pi / 30; [seg(P[i], (r2 * cos(a1 + tau * i / 30), r2 * sin(a1 + tau * i / 30)), c=2, w=.8, a=.4) for i in range(30)]


@d("pendientes-hawaianos")
def _():
    cam(1); [circ(-.95 + r, 0, r, rampa(np.array([k / 12]), (0, 1, 5, 3))[0], 0, 3.5) for k, r in enumerate(1.1 / np.arange(1, 14))]; dot(-.95, 0, 2, 14)


@d("recta-larga")
def _():
    cam(1); y = .9
    for k in range(7):
        w = 2.4 * .82 ** k; seg((-1.2, y), (-1.2 + w, y), c=(3, 4, 0, 1, 5, 3, 4)[k], w=5); [seg((x, y - .05), (x, y + .05), c=2, w=1.5) for x in lin(-1.2, -1.2 + w, 8)]; y -= .28
    tx(1.0, -1.05, "ω₁", 28, 0)


# ---------------------------------------------------------------- números y sucesiones

@d("constante-de-kaprekar")
def _():
    cam(1); N = ["3524", "3087", "8352", "6174"]; [(ficha(-1.2 + .8 * k, 0, n, 0 if n == "6174" else 3, .3, 18, h=.17), arr((-1.2 + .8 * k + .32, 0), (-1.2 + .8 * k + .48, 0), 2, 2.5, hs=9) if k < 3 else None) for k, n in enumerate(N)]
    arc(1.2, .25, .18, -pi / 2 + .3, pi * 1.4, 0, 3)


@d("constante-de-khinchin")
def _():
    cam(1); p = [-np.log2(1 - 1 / (k + 1) ** 2) for k in range(1, 11)]; barras(p, 3, m=None)


@d("constante-de-champernowne")
def _():
    cam(1); s = "".join(str(k) for k in range(1, 60)); tx(-1.5, .85, "0,", 22, 0, ha="left")
    for k, ch in enumerate(s[:96]):
        tx(-1.22 + .11 * (k % 25), .85 - .26 * (k // 25), ch, 17, (0, 1, 3, 4, 5, 2, 6, 0, 1, 3)[int(ch)])


@d("sucesion-mirar-y-decir")
def _():
    cam(1); s = "1"
    for k in range(8):
        [tx(-1.45 + .1 * i, .86 - .245 * k, ch, 16, (0, 3, 1)[int(ch) - 1]) for i, ch in enumerate(s[:30])]; s = "".join(str(len(list(g))) + c for c, g in __import__("itertools").groupby(s))


@d("sucesion-de-recaman")
def _():
    a, seen, v = 0, {0}, [0]
    for n in range(1, 66):
        b = a - n if a - n > 0 and a - n not in seen else a + n; seen.add(b); v.append(b); a = b
    m = max(v); win(-2, m + 2, -m * .33, m * .33)
    for n in range(1, len(v)):
        c, r = (v[n] + v[n - 1]) / 2, abs(v[n] - v[n - 1]) / 2; t0, t1 = (0, pi) if n % 2 else (pi, tau); arc(c, 0, r, t0, t1, rampa(np.array([n / 66]), (3, 5, 1, 0))[0], 1.6)


@d("numeros-felices")
def _():
    cam(1); A = ["7", "49", "97", "130", "10", "1"]; [(nodo(-1.35 + .54 * k, .55, t, 0 if t == "1" else 3, 46, 14), arr((-1.35 + .54 * k + .18, .55), (-1.35 + .54 * k + .36, .55), 2, 2, hs=8) if k < 5 else None) for k, t in enumerate(A)]
    B = ["4", "16", "37", "58", "89", "145", "42", "20"]; P = aro(8, .45, pi / 2, 0, -.5, 2.6); [nodo(*P[k], B[k], 1, 40, 12) for k in range(8)]; [arr(P[k], P[(k + 1) % 8], 6, 1.5, hs=7, cv=-.15) for k in range(8)]


@d("numeros-narcisistas")
def _():
    cam(1); tx(-.85, .55, "153", 46, 0, b=True); tx(.55, .55, "= 1³ + 5³ + 3³", 24); x = -1.2
    for n, c in ((1, 3), (5, 1), (3, 4)):
        s = .075; [rect(x + s * i, -.85 + s * j, x + s * (i + 1), -.85 + s * (j + 1), c, .85, .8, e=7) for i in range(n) for j in range(n)]; x += s * n + .25


@d("numero-plastico")
def _():
    win(-1.2, 1.9, -1.4, 1.6); grid(.5, .1); ejes(); F(lambda x: x ** 3 - x - 1, -1.2, 1.75, 3, 4); dot(1.3247, 0, 1, 16, e=2); tx(1.33, .35, "ρ", 24, 1)


@d("numero-de-plata")
def _():
    cam(1); h = .95; w = h * (1 + sqrt(2)); x0 = -w / 2; rect(x0, -h / 2, x0 + w, h / 2, 2, 0, 3); rect(x0, -h / 2, x0 + h, h / 2, 3, .5, 3); rect(x0 + h, -h / 2, x0 + 2 * h, h / 2, 4, .5, 3); rect(x0 + 2 * h, -h / 2, x0 + w, h / 2, 0, .7, 3)


@d("numeros-vampiro")
def _():
    cam(1); tx(0, .3, "1260 = 21 × 60", 36, 2); [poly([(x - .08, -.15), (x + .08, -.15), (x, -.5)], 2, 1, 2, 1) for x in (-.25, .25)]; arc(0, -.05, .55, pi + .3, tau - .3, 1, 4)


@d("numeros-de-smith")
def _():
    cam(1); tx(0, .45, "4 937 775", 34, 0, b=True); tx(0, -.05, "= 3 · 5 · 5 · 65 837", 22); tx(0, -.55, "4+9+3+7+7+7+5 = 42 = 3+5+5+6+5+8+3+7", 15, 4)


@d("primo-de-wieferich")
def _():
    cam(1); [(circ(x, 0, .6, c, .25, 4), tx(x, 0, t, 34, 2, b=True)) for x, t, c in ((-.75, "1093", 3), (.75, "3511", 1))]; tx(0, -.85, "p² | 2ᵖ⁻¹ − 1", 20, 0)


@d("sucesion-de-thue-morse")
def _():
    cam(1); s = [0]
    for k in range(7):
        n = len(s); [rect(-1.5 + 3.0 * i / n, .8 - .25 * k, -1.5 + 3.0 * (i + 1) / n, .6 - .25 * k, 0 if b else 3, .9, 0) for i, b in enumerate(s)]; s = s + [1 - b for b in s]


@d("sucesion-de-kolakoski")
def _():
    cam(1); s = [1, 2, 2]; i = 2
    while len(s) < 24:
        s += [2 if s[-1] == 1 else 1] * s[i]; i += 1
    s = s[:20]; [ficha(-1.45 + .152 * k, .3, str(v), 0 if v == 1 else 3, .07, 14, h=.13) for k, v in enumerate(s)]
    k = j = 0
    while k < 20:
        n = s[j]; seg((-1.45 + .152 * k - .06, -.05), (-1.45 + .152 * min(k + n - 1, 19) + .06, -.05), c=1, w=4); tx(-1.45 + .152 * (k + (n - 1) / 2), -.25, str(n), 14, 1); k += n; j += 1


@d("sucesion-de-golomb")
def _():
    cam(1); g = [0, 1, 2, 2]
    for n in range(4, 40):
        g.append(1 + g[n - g[g[n - 1]]])
    barras(g[1:31], 3)


@d("sucesion-de-sylvester")
def _():
    cam(1); x0, w = -1.45, 2.9; x = x0
    for k, d_ in enumerate((2, 3, 7, 43, 1807)):
        rect(x, -.35, x + w / d_, .35, (0, 1, 3, 4, 5)[k], .85, 1.5, e=7); tx(x + w / d_ / 2, .55, f"1/{d_}", 18 if d_ < 40 else 11) if d_ < 100 else None; x += w / d_
    seg((x0 + w, -.5), (x0 + w, .5), c=2, w=2, s="--")


@d("sucesion-de-padovan")
def _():
    cam(1); P = [1, 1, 1, 2, 2, 3, 4, 5, 7, 9]; s = .052; x = -1.5
    for k, n in enumerate(P):
        poly([(x, -.7), (x + n * s, -.7), (x + n * s / 2, -.7 + n * s * sqrt(3) / 2)], rampa(np.array([k / 10]), (3, 4, 0, 1))[0], .75, 2, 7); x += n * s + .04
    tx(0, .75, "Pₙ = Pₙ₋₂ + Pₙ₋₃", 22); tx(0, .4, "1  1  1  2  2  3  4  5  7  9", 17, 0)


@d("algoritmo-de-shor")
def _():
    cam(1); v = [pow(7, x, 15) for x in range(16)]; [rect(-1.45 + .18 * k, -.75, -1.33 + .18 * k, -.75 + v[k] * .1, (0, 1, 3, 4)[k % 4], .9, 0) for k in range(16)]
    seg((-1.45, .85), (-1.45 + .72, .85), c=2, w=2.5); tx(-1.09, .68, "r = 4", 16); tx(1.1, .8, "7ˣ mod 15", 15)


@d("constante-de-chaitin")
def _():
    cam(1); tx(-1.4, .4, "Ω = 0,0000001000000100000", 22, 0, ha="left"); tx(-1.4, -.15, "1101010011101 ? ? ? ? ? ?", 22, 6, ha="left"); tx(0, -.7, "probabilidad de que un programa pare", 15, 2)


@d("transformada-de-radon")
def _():
    cam(1); X, Y = pix(1); F_ = ((X / .5) ** 2 + ((Y - .55) / .35) ** 2 < 1) * .7 + (((X + .15) / .18) ** 2 + ((Y - .6) / .12) ** 2 < 1) * .5
    [seg((-1.1 + .1 * k, .0), (-1.1 + .1 * k, 1.15), c=3, w=.8, a=.5) for k in range(23)]; img(np.where(F_[..., None] > 0, rampa(F_ / 1.2, (6, 0, 1)), 0), a=.9); x = lin(-1.1, 1.1, 300); ln(x, -.7 + .45 * np.sqrt(np.clip(1 - (x / .5) ** 2, 0, 1)) + .2 * np.sqrt(np.clip(1 - ((x + .15) / .18) ** 2, 0, 1)), 0, 4); seg((-1.2, -.7), (1.2, -.7), c=2, w=2)


@d("transformada-z")
def _():
    cam(1); ejes(); circ(0, 0, .8, 3, .08, 3); [tx(.8 * cos(a), .8 * sin(a), "×", 26, 1) for a in (.6, -.6)]; [circ(x, 0, .06, 4, 0, 3) for x in (-.5,)]; circ(.5 * cos(1.6), .5 * sin(1.6), .06, 4, 0, 3); tx(1.25, .85, "|z| = 1", 16, 3)


@d("sedeniones")
def _():
    cam(1); V_ = [(i, j, k, l) for i in (0, 1) for j in (0, 1) for k in (0, 1) for l in (0, 1)]; u = [np.array(q) for q in ((.75, .0), (.0, .75), (.38, .3), (-.38, .3))]
    P = [sum(a * b for a, b in zip(v, u)) - np.array((.38, .68)) for v in V_]; [seg(P[a], P[b], c=5, w=2.5) for a in range(16) for b in range(a + 1, 16) if sum(x != y for x, y in zip(V_[a], V_[b])) == 1]
    [nodo(*P[a], f"e{a}", (0, 1, 3, 4)[a % 4], 30, 8) for a in range(16)]


@d("combinador-y")
def _():
    cam(1); tx(0, .45, "Y = λf.(λx.f(x x)) (λx.f(x x))", 22, 0); tx(0, -.25, "Y g = g (Y g)", 26, 3); arc(.55, -.4, .25, pi, tau + .3, 1, 3)


@d("problema-sat")
def _():
    cam(1); X = [(-1.0 + .67 * k, .65) for k in range(4)]; C = [(-1.1 + .55 * k, -.55) for k in range(5)]; E = [(0, 0, 1), (1, 0, 0), (1, 1, 1), (2, 1, 0), (2, 2, 1), (3, 2, 1), (0, 3, 0), (3, 3, 0), (1, 4, 1), (3, 4, 0)]
    [seg(X[a], C[b], c=4 if p else 1, w=3, s="-" if p else "--") for a, b, p in E]; [nodo(*x, f"x{k + 1}", 3, 46, 14) for k, x in enumerate(X)]; [ficha(*c, "∨", 0, .13, 18) for c in C]; tx(0, -1.0, "∧", 26, 0)


@d("logica-difusa")
def _():
    win(0, 40, -.12, 1.2); x = lin(0, 40, 400); ln(x, np.clip((20 - x) / 8, 0, 1), 3, 4.5); ln(x, np.clip(np.minimum((x - 12) / 8, (32 - x) / 8), 0, 1), 4, 4.5); ln(x, np.clip((x - 24) / 8, 0, 1), 1, 4.5); seg((0, 0), (40, 0), c=2, w=2); seg((17, 0), (17, 1.1), c=2, w=1.5, s="--")


@d("correspondencia-de-curry-howard")
def _():
    cam(1); [(tx(-.75, y, a, 20, 0), tx(.75, y, b, 20, 3), arr((-.25, y), (.25, y), 2, 2, hs=9), arr((.25, y), (-.25, y), 2, 2, hs=9)) for y, a, b in ((.6, "A → B", "función"), (0, "A ∧ B", "par (a, b)"), (-.6, "demostración", "programa"))]


@d("bootstrap")
def _():
    cam(1); R = RNG(6); d_ = R.normal(0, 1, 12); [dot(-1.0 + .18 * k, .95, 3, 13) for k in range(12)]; [[dot(-1.0 + .18 * k, .7 - .17 * r, 3 if (k * 7 + r) % 4 else 1, 7, a=.8) for k in range(12)] for r in range(3)]
    m = [R.choice(d_, 12).mean() for _ in range(3000)]; h, e = np.histogram(m, 22); [rect(-1.0 + 2.0 * i / 22, -1.1, -1.0 + 2.0 * (i + 1) / 22 - .01, -1.1 + h[i] / h.max() * .9, 0, .85, 0) for i in range(22)]


@d("ley-de-zipf")
def _():
    win(-.2, 3.2, -3.4, .75); x = np.log10(np.arange(1, 1000)); [dot(a, -a + .05 * np.sin(40 * a), 3, 3) for a in x[::7]]; ln(x, -x, 1, 3); [(dot(np.log10(k), -np.log10(k), 0, 14, e=2), tx(np.log10(k) + .12, -np.log10(k) + .1, w, 16, 0, ha="left")) for k, w in ((1, "de"), (2, "la"), (3, "que"))]


@d("cuarteto-de-anscombe")
def _():
    cam(1); D_ = [([10, 8, 13, 9, 11, 14, 6, 4, 12, 7, 5], [8.04, 6.95, 7.58, 8.81, 8.33, 9.96, 7.24, 4.26, 10.84, 4.82, 5.68]), ([10, 8, 13, 9, 11, 14, 6, 4, 12, 7, 5], [9.14, 8.14, 8.74, 8.77, 9.26, 8.10, 6.13, 3.10, 9.13, 7.26, 4.74]),
          ([10, 8, 13, 9, 11, 14, 6, 4, 12, 7, 5], [7.46, 6.77, 12.74, 7.11, 7.81, 8.84, 6.08, 5.39, 8.15, 6.42, 5.73]), ([8] * 7 + [19] + [8] * 3, [6.58, 5.76, 7.71, 8.84, 8.47, 7.04, 5.25, 12.50, 5.56, 7.91, 6.89])]
    for k, (x, y) in enumerate(D_):
        cx, cy = (-.62, .6) if k == 0 else (.62, .6) if k == 1 else (-.62, -.6) if k == 2 else (.62, -.6); f = lambda a, b: (cx - .5 + (a - 3) / 17 * 1.0, cy - .45 + (b - 3) / 10 * .9)
        rect(cx - .55, cy - .5, cx + .55, cy + .5, 6, .15, 1.5, e=6); seg(f(3, 4.5), f(20, 13), c=1, w=2.5); [dot(*f(a, b), (0, 3, 4, 5)[k], 8) for a, b in zip(x, y)]


@d("filtro-de-kalman")
def _():
    cam(1); R = RNG(2); t = lin(-1.2, 1.2, 50); y = .6 * sin(2 * t); z = y + R.normal(0, .25, 50); e = np.zeros(50); P_ = 1.0; e[0] = z[0]
    for k in range(1, 50):
        P_ += .02; K = P_ / (P_ + .06); e[k] = e[k - 1] + (y[k] - y[k - 1]) + K * (z[k] - e[k - 1] - (y[k] - y[k - 1])); P_ *= (1 - K)
    poly(np.r_[np.c_[t, e + .18], np.c_[t[::-1], e[::-1] - .18]], 3, .25, 0); [dot(a, b, 1, 7) for a, b in zip(t, z)]; ln(t, e, 3, 4); ln(t, y, 2, 2, s="--")


@d("codigo-de-reed-solomon")
def _():
    cam(1); x = lin(-1.1, 1.1, 9); f = lambda x: .5 * x ** 3 - .6 * x + .1; F(f, -1.2, 1.2, 3, 4); [dot(a, f(a) + (.45 if k == 5 else 0), 1 if k == 5 else 0, 14, e=2) for k, a in enumerate(x)]; arr((x[5], f(x[5]) + .4), (x[5], f(x[5]) + .06), 1, 2.5)


@d("teoria-de-colas")
def _():
    cam(1); rect(.9, -.6, 1.4, .4, 6, .7, 2.5, e=2); [(circ(.6 - .3 * k, -.05, .1, (3, 4, 0, 1, 5)[k], 1, 0), poly([(.6 - .3 * k - .12, -.4), (.6 - .3 * k + .12, -.4), (.6 - .3 * k + .08, -.17), (.6 - .3 * k - .08, -.17)], (3, 4, 0, 1, 5)[k], 1, 0)) for k in range(5)]
    arr((-1.5, -.15), (-.95, -.15), 2, 2.5); tx(0, .7, "L = λ W", 26, 0)
