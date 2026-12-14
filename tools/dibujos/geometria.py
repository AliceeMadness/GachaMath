"""Geometría clásica: triángulos, circunferencias, polígonos, curvas y cuerpos."""
from escenas import *

T = lin(0, tau, 400)
P_ = lambda *a: [np.array(p, float) for p in a]
rot = lambda a: np.array([[cos(a), -sin(a)], [sin(a), cos(a)]])


def corte(a, b, c, e):
    """Corte de las rectas ab y ce."""
    M = np.array([b - a, c - e]).T
    return a + (b - a) * np.linalg.solve(M, c - a)[0]


def pie(p, a, b):
    return a + (b - a) * ((p - a) @ (b - a)) / ((b - a) @ (b - a))


def circunc(a, b, c):
    M = 2 * np.array([b - a, c - a])
    o = np.linalg.solve(M, [b @ b - a @ a, c @ c - a @ a])
    return o, np.hypot(*(o - a))


def incen(a, b, c):
    l = [np.hypot(*(b - c)), np.hypot(*(a - c)), np.hypot(*(a - b))]
    i = (l[0] * a + l[1] * b + l[2] * c) / sum(l)
    return i, np.hypot(*(i - pie(i, a, b)))


def pts(*ps, c=2, s=11):
    for p in ps:
        dot(*p, c, s)


def let(ps, ts, size=22, k=.17, o=None, c=2):
    """Letras hacia fuera del centro."""
    o = np.mean(ps, 0) if o is None else o
    for p, t in zip(ps, ts):
        u = (p - o) / np.hypot(*(p - o))
        tx(*(p + u * k), f"${t}$", size, c)


def tri(ps, c=3, f=.22, w=4.5):
    poly(ps, c, f, w)


def prol(p, q, k=3, **o):
    """Segmento pq prolongado k por cada lado."""
    u = (q - p) / np.hypot(*(q - p)) * k
    seg(p - u, q + u, **o)


# ------------------------------------------------ triángulos

@d("teorema-de-pitagoras")
def _():
    cam(1.02); k = .88; a, b = .55, .75; O = np.array([-.13, -.17]); A, B = O + (b * k, 0), O + (0, a * k)
    poly([O, A, A + (0, -b * k), O + (0, -b * k)], 3, .75, 3, 2); poly([O, B, B + (-a * k, 0), O + (-a * k, 0)], 1, .75, 3, 2); n = np.array([B[1] - A[1], A[0] - B[0]]); poly([A, B, B + n, A + n], 0, .75, 3, 2); poly([O, A, B], 2, .5, 4, 2)
    tx(*(O + (b * k / 2, -b * k / 2)), "$b^2$", 30, 7); tx(*(O + (-a * k / 2, a * k / 2)), "$a^2$", 28, 7); tx(*((A + B + n) / 2), "$c^2$", 34, 7)


@d("triangulo-rectangulo")
def _():
    cam(1); C, A, B = P_((-.95, -.6), (1.05, -.6), (-.95, .72)); tri([A, B, C], 3, .35, 5); recto(C, A, B, .17, 0, 4); let([A, B, C], "ABC"); tx(.25, .25, "$c$", 28, 0); tx(0, -.78, "$b$", 28); tx(-1.15, .05, "$a$", 28)


@d("teorema-de-tales")
def _():
    cam(1); O, A, B = P_((-1.25, -.65), (1.25, -.65), (.75, .85)); seg(O, A, c=3, w=5); seg(O, B, c=3, w=5); [seg(O + (A - O) * t, O + (B - O) * t, c=c, w=5) for t, c in ((.42, 0), (.68, 1), (.95, 4))]


@d("semejanza-de-triangulos")
def _():
    cam(1); s = np.array([(0, 0), (1, 0), (.3, .8)])
    for k, o, c in ((.62, (-1.35, -.35), 1), (1.35, (-.35, -.6), 3)): q = s * k + o; tri(q, c, .35); ang(q[0], q[1], q[2], .2 * k ** .5, 0); ang(q[1], q[0], q[2], .2 * k ** .5, 4); ang(q[2], q[0], q[1], .2 * k ** .5, 5)


@d("suma-de-los-angulos-de-un-triangulo")
def _():
    cam(1); A, B, C = P_((-1, -.65), (.95, -.65), (.25, .6)); ln([-1.6, 1.6], [.6, .6], 2, 3, s="--"); tri([A, B, C]); ang(A, B, C, .32, 1); ang(B, A, C, .32, 0); ang(C, A, B, .32, 4); ang(C, A, C - (1, 0), .32, 1); ang(C, B, C + (1, 0), .32, 0)


@d("teorema-del-seno")
def _():
    cam(1.02); A, B, C = [np.array([.85 * cos(t), .85 * sin(t)]) for t in (3.7, 5.75, 1.75)]; circ(0, 0, .85, 2, 0, 3); tri([A, B, C]); ang(A, B, C, .25, 1); ang(B, A, C, .25, 0); ang(C, A, B, .25, 4); seg(B, -B, c=2, w=2.5, s="--"); tx(.03, .22, "$2R$", 20)


@d("teorema-del-coseno")
def _():
    cam(1); A, B, C = P_((-1.05, -.6), (1.05, -.6), (.1, .65)); tri([A, B, C], 3); seg(A, B, c=1, w=6); ang(C, A, B, .33, 0); tx(.08, .12, "$\\gamma$", 26, 0); tx(0, -.78, "$c$", 28, 1); tx(-.62, .15, "$b$", 28, 3); tx(.75, .15, "$a$", 28, 3)


@d("teorema-de-la-altura")
def _():
    cam(1, 0, .28); a, b = 1.5, .85; r = (a + b) / 2; A, B = P_((-r, -.3), (r, -.3)); D_ = A + (a, 0); C = D_ + (0, sqrt(a * b)); arc(0, -.3, r, 0, pi, 2, 2, s="--", a=.6); tri([A, B, C]); seg(C, D_, c=0, w=6); recto(C, A, B, .13); tx(.17, .2, "$h$", 28, 0); tx(-.45, -.47, "$m$", 24, 3); tx(.75, -.47, "$n$", 24, 3)


@d("teorema-del-cateto")
def _():
    cam(1.05); a, b = 1.25, .75; r = (a + b) / 2; A, B = P_((-r, 0), (r, 0)); Q = A + (a, 0); C = Q + (0, sqrt(a * b)); rect(A[0], -.82, Q[0], 0, 1, .5, 2.5); seg(C, Q, c=2, w=3, s="--"); tri([A, B, C]); seg(A, C, c=0, w=7); recto(C, A, B, .12); tx(-.55, .6, "$b$", 28, 0); tx(-.4, -.42, "$b^2=c\\,m$", 22)


@d("formula-de-heron")
def _():
    cam(1); A, B, C = P_((-1.05, -.6), (1.05, -.6), (.3, .7)); tri([A, B, C], 4, .4, 6); tx(0, -.78, "$a$", 28); tx(.85, .15, "$b$", 28); tx(-.55, .18, "$c$", 28); tx(.1, -.22, "$A$", 40)


@d("triangulo-equilatero")
def _():
    cam(1, 0, .12); p = [np.array(q) for q in aro(3, .95)]; tri(p, 0, .4, 6); [ang(p[i], p[i - 1], p[(i + 1) % 3], .24, 1) for i in range(3)]; [(lambda m, u: seg(m - u, m + u, c=2, w=4))((p[i] + p[(i + 1) % 3]) / 2, (p[i] + p[(i + 1) % 3]) / 2 * .13) for i in range(3)]


@d("triangulo-isosceles")
def _():
    cam(1); A, B, C = P_((-.7, -.7), (.7, -.7), (0, .8)); tri([A, B, C], 3, .35, 5.5); seg(C, (0, -.7), c=2, w=3, s="--"); ang(A, B, C, .28, 0); ang(B, A, C, .28, 0); [(lambda m, u: seg(m - u, m + u, c=1, w=4.5))((C + q) / 2, np.array([.07, .035 * s])) for q, s in ((A, -1), (B, 1))]


@d("desigualdad-triangular")
def _():
    cam(1); A, B, C = P_((-1.1, -.45), (1.1, -.45), (.2, .6)); seg(A, B, c=0, w=7); seg(A, C, B, c=1, w=5.5); pts(A, B, C, s=13); tx(0, -.68, "$c$", 28, 0); tx(-.55, .25, "$a$", 28, 1); tx(.82, .22, "$b$", 28, 1)


def _tr():
    return P_((-1.1, -.68), (1.0, -.68), (.25, .8))


@d("baricentro")
def _():
    cam(1); p = _tr(); tri(p); [seg(p[i], (p[i - 1] + p[i - 2]) / 2, c=0, w=3.5) for i in range(3)]; [dot(*((p[i - 1] + p[i - 2]) / 2), 3, 10) for i in range(3)]; pts(*p); dot(*np.mean(p, 0), 1, 18); tx(*(np.mean(p, 0) + (.2, .06)), "$G$", 24, 1)


@d("circuncentro")
def _():
    cam(1.08); p = [np.array([.95 * cos(t), .95 * sin(t)]) for t in (3.65, 5.85, 1.4)]; circ(0, 0, .95, 0, 0, 4); tri(p); [(seg((p[i] + p[i - 1]) / 2 * 1, (0, 0), c=2, w=2.5, s="--"), recto((p[i] + p[i - 1]) / 2, p[i], (0, 0), .09, 2, 2)) for i in range(3)]; pts(*p); dot(0, 0, 1, 16); tx(.16, .08, "$O$", 24, 1)


@d("incentro")
def _():
    cam(1); p = _tr(); i, r = incen(*p); tri(p); [seg(q, i, c=2, w=2.8, s="--") for q in p]; circ(*i, r, 0, .3, 4.5); dot(*i, 1, 16); tx(i[0] + .13, i[1] + .12, "$I$", 24, 1)


@d("ortocentro")
def _():
    cam(1); p = _tr(); tri(p); h = corte(p[0], pie(p[0], p[1], p[2]), p[1], pie(p[1], p[0], p[2])); [(seg(p[k], pie(p[k], p[k - 1], p[k - 2]), c=0, w=3.5), recto(pie(p[k], p[k - 1], p[k - 2]), p[k - 1], p[k], .1)) for k in range(3)]; dot(*h, 1, 17); tx(h[0] + .2, h[1] + .03, "$H$", 24, 1)


@d("mediatriz")
def _():
    cam(1); A, B = P_((-.85, -.35), (.85, -.35)); [arc(*q, 1.12, a - .75, a + .75, 3, 2, s="--", a=.8) for q, a in ((A, 0.45), (B, pi - .45), (A, -.7), (B, pi + .7))]; seg(A, B, c=2, w=5); seg((0, -1.2), (0, 1.2), c=0, w=5.5); recto((0, -.35), B, (0, 1), .13, 1, 3); pts(A, B, s=14); [seg(q, (0, .42), c=1, w=3) for q in (A, B)]; dot(0, .42, 1, 14)


@d("recta-de-euler")
def _():
    cam(1.05); p = P_((-1.15, -.7), (1.0, -.7), (-.35, .85)); tri(p); o, _r = circunc(*p); g = np.mean(p, 0); h = 3 * g - 2 * o; prol(o, h, 2, c=0, w=5); [(dot(*q, c, 15), tx(q[0] + .05, q[1] + .17, f"${t}$", 22, c)) for q, c, t in ((o, 1, "O"), (g, 4, "G"), (h, 5, "H"))]


@d("circunferencia-de-los-nueve-puntos")
def _():
    cam(1.02); p = P_((-1.15, -.75), (1.05, -.75), (-.2, .85)); tri(p, 3, .15, 3.5); o, _r = circunc(*p); h = sum(p) - 2 * o; m = [(p[i] + p[i - 1]) / 2 for i in range(3)]; a = [pie(p[i], p[i - 1], p[i - 2]) for i in range(3)]; e = [(q + h) / 2 for q in p]; [seg(p[i], a[i], c=2, w=1.8, a=.6) for i in range(3)]; c, r = circunc(*m); circ(*c, r, 0, .1, 5); pts(*m, c=1, s=12); pts(*a, c=4, s=12); pts(*e, c=5, s=12)


@d("teorema-de-feuerbach")
def _():
    cam(.84, .0, -.06); p = P_((-1.0, -.72), (.95, -.72), (-.3, .6)); tri(p, 3, .15, 3.5); m = [(p[i] + p[i - 1]) / 2 for i in range(3)]; c, r = circunc(*m); i, q = incen(*p); circ(*c, r, 0, .0, 5); circ(*i, q, 4, .35, 5); u = (i - c) / np.hypot(*(i - c)); dot(*(c + u * r), 1, 17)


@d("teorema-de-euler-del-triangulo")
def _():
    cam(1.08); p = [np.array([.98 * cos(t), .98 * sin(t)]) for t in (3.6, 5.9, 1.9)]; i, r = incen(*p); circ(0, 0, .98, 3, .08, 4); tri(p, 2, .05, 3.5); circ(*i, r, 4, .35, 4); seg((0, 0), i, c=1, w=6); dot(0, 0, 0, 14); dot(*i, 0, 14); tx(.05, .16, "$O$", 22, 0); tx(i[0] - .08, i[1] - .17, "$I$", 22, 0)


@d("teorema-de-ceva")
def _():
    cam(1); A, B, C = _tr(); tri([A, B, C]); G = np.array([.12, -.15]); q = [corte(A, G, B, C), corte(B, G, A, C), corte(C, G, A, B)]; [seg(a, b, c=0, w=4) for a, b in zip((A, B, C), q)]; pts(A, B, C); pts(*q, c=4, s=13); dot(*G, 1, 17)


@d("teorema-de-menelao")
def _():
    cam(1.02, .1); A, B, C = P_((-1.1, -.6), (.65, -.6), (-.2, .8)); tri([A, B, C]); E, F_ = A + .62 * (C - A), B + .38 * (C - B); G = corte(E, F_, A, B); prol(E, G, .5, c=0, w=5); seg(B, G, c=3, w=3, s="--"); pts(A, B, C); pts(E, F_, G, c=1, s=15)


@d("teorema-de-viviani")
def _():
    cam(1, 0, .12); p = [np.array(q) for q in aro(3, 1.0)]; tri(p, 3); q = np.array([.14, -.12]); [(seg(q, pie(q, p[i], p[i - 1]), c=c, w=6), recto(pie(q, p[i], p[i - 1]), p[i], q, .08)) for i, c in zip(range(3), (0, 1, 4))]; dot(*q, 2, 14); H = 1.5; x = 1.2; y = -.5;
    for i, c in zip(range(3), (0, 1, 4)): l = np.hypot(*(q - pie(q, p[i], p[i - 1]))); seg((x, y), (x, y + l), c=c, w=8); y += l


@d("teorema-de-varignon")
def _():
    cam(1); p = P_((-1.2, -.55), (.85, -.8), (1.2, .45), (-.45, .85)); poly(p, 3, .2, 4.5); m = [(p[i] + p[(i + 1) % 4]) / 2 for i in range(4)]; poly(m, 0, .45, 5); seg(p[0], p[2], c=2, w=1.8, s="--"); seg(p[1], p[3], c=2, w=1.8, s="--"); pts(*p); pts(*m, c=1, s=13)


@d("teorema-de-napoleon")
def _():
    cam(1.3, 0, -.12); p = P_((-.55, -.3), (.6, -.25), (-.05, .45)); K = []
    for i, c in zip(range(3), (3, 4, 5)): a, b = p[i], p[(i + 1) % 3]; e = a + rot(-pi / 3) @ (b - a); poly([a, b, e], c, .35, 3.5); K.append((a + b + e) / 3)
    poly(p, 2, .3, 4); poly(K, 0, 0, 6.5); pts(*K, c=1, s=14)


@d("teorema-de-la-bisectriz")
def _():
    cam(1); A, B, C = P_((-.45, .78), (-1.1, -.65), (1.15, -.65)); tri([A, B, C]); b, c = np.hypot(*(A - C)), np.hypot(*(A - B)); q = B + (C - B) * c / (b + c); seg(B, q, c=0, w=7); seg(q, C, c=1, w=7); seg(A, B, c=0, w=7); seg(A, C, c=1, w=7); seg(A, q, c=2, w=4); ang(A, B, q, .3, 4); ang(A, q, C, .36, 4); pts(A, B, C, q)


@d("teorema-de-stewart")
def _():
    cam(1); A, B, C = P_((-.25, .75), (-1.15, -.6), (1.15, -.6)); q = np.array([.35, -.6]); tri([A, B, C]); seg(A, q, c=0, w=6); pts(A, B, C, q); tx(.22, .1, "$d$", 28, 0); tx(-.4, -.79, "$m$", 24); tx(.75, -.79, "$n$", 24); tx(-.85, .18, "$c$", 24, 3); tx(.62, .22, "$b$", 24, 3)


@d("teorema-de-morley")
def _():
    cam(1, -.05); p = _tr(); tri(p, 3, .15); s = []
    def ray(i, j, k): u = p[j] - p[i]; a = ((np.arctan2(*(p[k] - p[i])[::-1]) - np.arctan2(*u[::-1]) + pi) % tau - pi) / 3; return p[i], p[i] + rot(a) @ u
    for i in range(3): j, k = (i + 1) % 3, (i + 2) % 3; a, b = ray(i, j, k); c, e = ray(j, i, k); s.append(corte(a, b, c, e)); seg(p[i], s[-1], p[j], c=(1, 4, 5)[i], w=3)
    poly(s, 0, .85, 4); pts(*p)


@d("angulo")
def _():
    cam(1); V_ = np.array([-.95, -.55]); A, B = V_ + (2.1, 0), V_ + (1.4, 1.45); arc(*V_, .75, 0, np.arctan2(1.45, 1.4), 0, 5, .4); arr(V_, A, 3, 6, hs=20); arr(V_, B, 3, 6, hs=20); dot(*V_, 1, 15); tx(-.05, -.18, "$\\alpha$", 40, 0)


@d("teorema-de-los-angulos-opuestos")
def _():
    cam(1); a = .62; O = np.zeros(2); u, v = np.array([cos(a), sin(a)]), np.array([cos(-a), sin(-a)]); [arc(0, 0, .42, *q, c, 4, .5) for q, c in (((-a, a), 0), ((pi - a, pi + a), 0), ((a, pi - a), 1), ((pi + a, tau - a), 1))]; seg(-2 * u, 2 * u, c=3, w=5.5); seg(-2 * v, 2 * v, c=3, w=5.5); dot(0, 0, 2, 13); [tx(s * .62, 0, "$\\alpha$", 30, 0) for s in (1, -1)]; [tx(0, s * .6, "$\\beta$", 30, 1) for s in (1, -1)]


# ------------------------------------------------ circunferencias

@d("circunferencia")
def _():
    cam(1.05); circ(0, 0, .85, 3, .12, 7); arr((0, 0), (.85 * cos(.6), .85 * sin(.6)), 0, 5.5, hs=20); dot(0, 0, 1, 15); tx(.28, .38, "$r$", 34, 0)


@d("numero-pi")
def _():
    cam(1); R = .38; x0 = -1.2; [circ(x0 + tau * R * k, .2, R, (3, 3)[k], (.3, .0)[k] if k == 0 else .12, 4 if k == 0 else 2.5) for k in (0, 1)]; seg((-1.6, -.18), (1.6, -.18), c=2, w=2.5); seg((x0, -.18), (x0 + tau * R, -.18), c=0, w=8); ln(x0 + R * (T - sin(T)), -.18 + R * (1 - cos(T)), 1, 3.5, s="--"); dot(x0, -.18, 1, 13); dot(x0 + tau * R, -.18, 1, 13); tx(0, -.52, "$\\pi d$", 36, 0)


@d("area-del-circulo")
def _():
    cam(1.42, .33); n = 16
    for k in range(n): a = tau * k / n; c = 0 if k % 2 else 3; poly([(-1.1, 0)] + [(-1.1 + .75 * cos(q), .75 * sin(q)) for q in lin(a, a + tau / n, 8)], c, .85, 1.5, 2)
    w = tau * .75 / n
    for k in range(n): x = .05 + k * w / 2 + .1; s = 1 if k % 2 else -1; poly([(x, s * .37)] + [(x + .75 * sin(q), s * (.37 - .75 * cos(q))) for q in lin(-pi / n, pi / n, 8)], 0 if k % 2 else 3, .85, 1.5, 2)
    tx(.85, -.68, "$\\pi r$", 26); tx(-.15, 0, "$r$", 26)


@d("radian")
def _():
    cam(1.05); circ(0, 0, .85, 3, .1, 3); arc(0, 0, .85, 0, 1, 0, 9, .35); arr((0, 0), (.85, 0), 1, 6, hs=20); seg((0, 0), (.85 * cos(1), .85 * sin(1)), c=1, w=5); tx(.45, -.15, "$r$", 28, 1); tx(.95, .5, "$r$", 30, 0); tx(.34, .2, "$1$", 26)


@d("teorema-del-angulo-inscrito")
def _():
    cam(1.05); r = .9; p = lambda a: np.array([r * cos(a), r * sin(a)]); A, B = p(-2.45), p(-.6); circ(0, 0, r, 3, .08, 4); C = p(1.9); seg(A, (0, 0), B, c=1, w=4.5); seg(A, C, B, c=0, w=4.5); seg(A, p(.9), B, c=2, w=2, a=.6); ang((0, 0), A, B, .24, 1); ang(C, A, B, .3, 0); pts(A, B, C); tx(0, -.42, "$2\\alpha$", 26, 1); tx(-.2, .42, "$\\alpha$", 26, 0)


@d("teorema-de-tales-de-la-semicircunferencia")
def _():
    cam(1, 0, .35); r = 1.1; arc(0, -.25, r, 0, pi, 3, 5, .15); seg((-r, -.25), (r, -.25), c=2, w=4); A, B = P_((-r, -.25), (r, -.25))
    for t, c, w in ((2.2, 1, 3), (1.6, 4, 3), (.95, 0, 5.5)): C = np.array([r * cos(t), -.25 + r * sin(t)]); seg(A, C, B, c=c, w=w); recto(C, A, B, .11, 2, 2.5); dot(*C, c, 13)
    dot(0, -.25, 2, 10)


@d("teorema-de-las-cuerdas")
def _():
    cam(1.05); r = .92; p = lambda a: np.array([r * cos(a), r * sin(a)]); A, B, C, E = p(2.6), p(-.35), p(.95), p(-2.2); X = corte(A, B, C, E); circ(0, 0, r, 3, .1, 4); seg(A, X, c=0, w=6); seg(X, B, c=0, w=6); seg(C, X, c=1, w=6); seg(X, E, c=1, w=6); pts(A, B, C, E); dot(*X, 2, 15); tx(-.55, .42, "$a$", 22, 0); tx(.5, -.0, "$b$", 22, 0); tx(.42, .55, "$c$", 22, 1); tx(-.1, -.32, "$d$", 22, 1)


@d("teorema-de-ptolomeo")
def _():
    cam(1.05); p = [np.array([.95 * cos(a), .95 * sin(a)]) for a in (2.7, 4.0, 5.9, .9)]; circ(0, 0, .95, 2, .05, 2.5); [seg(p[i], p[(i + 1) % 4], c=c, w=5) for i, c in zip(range(4), (3, 4, 3, 4))]; seg(p[0], p[2], c=0, w=5); seg(p[1], p[3], c=1, w=5); pts(*p, s=13)


@d("teorema-de-la-mariposa")
def _():
    cam(1.05); r = .95; p = lambda a: np.array([r * cos(a), r * sin(a)]); y = -.1; h = sqrt(r * r - y * y); M = np.array([0., y]); circ(0, 0, r, 2, .05, 3)
    def otra(q): u = M - q; t = -2 * (q @ u) / (u @ u); return q + u * t
    A, C = p(2.25), p(1.0); B, E = otra(A), otra(C); poly([A, M, E], 0, .6, 3); poly([C, M, B], 1, .6, 3); seg((-h, y), (h, y), c=3, w=4); X, Y = corte(A, E, np.array([-h, y]), M), corte(C, B, np.array([h, y]), M); pts(X, Y, c=4, s=13); dot(*M, 2, 14)


@d("formula-de-brahmagupta")
def _():
    cam(1.05); p = [np.array([.95 * cos(a), .95 * sin(a)]) for a in (2.55, 3.9, 5.7, .7)]; circ(0, 0, .95, 3, 0, 3); poly(p, 4, .45, 5.5); let([(p[i] + p[(i + 1) % 4]) / 2 for i in range(4)], "abcd", 26, .15); tx(-.02, 0, "$A$", 38)


@d("teorema-de-descartes-sobre-circulos")
def _():
    cam(1.06); k = [-1, 2, 2, 3]; z = [0, -.5, .5, 2j / 3]; Q = [(a, b) for a, b in zip(k, z)]; F_ = []
    def gas(a, b, c, e, n):
        k_ = 2 * (a[0] + b[0] + c[0]) - e[0]; z_ = (2 * (a[0] * a[1] + b[0] * b[1] + c[0] * c[1]) - e[0] * e[1]) / k_; q = (k_, z_); F_.append((q, n))
        if n < 5 and k_ < 160: gas(a, b, q, c, n + 1); gas(a, c, q, b, n + 1); gas(b, c, q, a, n + 1)
    q = [(float(a), complex(b)) for a, b in Q]; gas(q[0], q[1], q[2], q[3], 1); gas(q[0], q[1], q[3], q[2], 1); gas(q[0], q[2], q[3], q[1], 1); gas(q[1], q[2], q[3], q[0], 1)
    circ(0, 0, 1, 2, .05, 4); [circ(b.real, b.imag, 1 / a, c, .75, 2, e=2) for (a, b), c in zip(q[1:], (0, 1, 3))]; [circ(b.real, b.imag, 1 / abs(a), (4, 5, 0, 1, 3)[n % 5], .75, 1) for (a, b), n in F_]


@d("porismo-de-poncelet")
def _():
    cam(1.05); R, r0 = .98, .0; o = np.array([.22, 0]); r = (R * R - o @ o) / (2 * R); circ(0, 0, R, 3, .06, 4); circ(*o, r, 1, .25, 4)
    for t, c in ((.3, 0), (1.1, 4), (1.9, 5)):
        p = np.array([R * cos(t), R * sin(t)]); P0 = [p]
        for _ in range(3): v = o - p; L_ = np.hypot(*v); a = np.arcsin(r / L_); u = rot(a) @ v / L_; p = p - 2 * (p @ u) * u; P0.append(p)
        poly(P0[:3], c, .08, 3.6); pts(*P0[:3], c=c, s=10)


@d("teorema-de-poncelet-steiner")
def _():
    cam(1.05); circ(0, 0, .85, 3, .1, 4); dot(0, 0, 1, 13); r = np.random.default_rng(6); p = [np.array([.85 * cos(a), .85 * sin(a)]) for a in (.3, 1.3, 2.4, 3.6, 4.6, 5.5)]; [prol(p[i], p[j], 2, c=(0, 4, 5, 2)[(i + j) % 4], w=2.6, a=.85) for i, j in ((0, 3), (1, 4), (2, 5), (0, 2), (1, 3), (3, 5))]; pts(*p, s=11)


@d("inversion-geometrica")
def _():
    cam(1.25); g = lin(-6, 6, 1500); r = .95; circ(0, 0, r, 1, 0, 4.5)
    for k in np.arange(-6, 7) * .28 + 1e-6: q = g ** 2 + k ** 2; ln(r * r * g / q, r * r * k / q, 3, 1.9); ln(r * r * k / q, r * r * g / q, 0, 1.9)


@d("cuadratura-del-circulo")
def _():
    cam(1); circ(-.75, 0, .58, 3, .6, 4.5); s = sqrt(pi) * .58; rect(.75 - s / 2, -s / 2, .75 + s / 2, s / 2, 0, .6, 4.5); tx(0, 0, "$=$", 40); tx(-.75, 0, "$\\pi$", 40); tx(.75, 0, "$\\sqrt{\\pi}$", 32)


@d("triseccion-del-angulo")
def _():
    cam(1, 0, .0); V_ = np.array([-.9, -.65]); a = 1.15; [arc(*V_, .95, a * k / 3, a * (k + 1) / 3, c, 0, .6) for k, c in enumerate((3, 0, 1))]; [arr(V_, V_ + 2.0 * np.array([cos(a * k / 3), sin(a * k / 3)]) * (1 if k in (0, 3) else .9), 2, 5 if k in (0, 3) else 3, a=1 if k in (0, 3) else .8) for k in range(4)]; dot(*V_, 2, 12)


@d("teorema-de-gauss-wantzel", "heptadecagono")
def _():
    cam(1.06); p = aro(17, .95); circ(0, 0, .95, 2, 0, 1.6, .6); poly(p, 3, .25, 4.5); [seg((0, 0), q, c=0, w=1.6, a=.7) for q in p]; [dot(*q, 1, 9) for q in p]; dot(0, 0, 7, 62); tx(0, 0, "$17$", 34, 0)


@d("numeros-constructibles")
def _():
    cam(1.05, .1, .1); A, B = P_((-.55, -.35), (.55, -.35)); circ(*A, 1.1, 3, .07, 3); circ(*B, 1.1, 1, .07, 3); C = np.array([0, -.35 + 1.1 * sqrt(3) / 2]); poly([A, B, C], 0, .3, 5); prol(A, B, 2, c=2, w=2); pts(A, B, C, s=13); tx(0, -.55, "$1$", 24)


@d("duplicacion-del-cubo")
def _():
    ver(32, 22, .62); k = 2 ** (1 / 3); v = np.array(solidos(6)) * sqrt(3) / 2; poliedro(v * .95 + (0, -.85, 0), (3,), rb=.022); poliedro(v * .95 * k + (0, .75, .12), (0,), rb=.022)


# ------------------------------------------------ proyectiva y configuraciones

@d("teorema-de-desargues")
def _():
    cam(1); O = np.array([-1.44, -.51]); a, b, c = P_((.48, -.31), (-.09, .01), (-1.08, -.39)); A, B, C = O + (a - O) * 1.3, O + (b - O) * 1.57, O + (c - O) * 2.55; [prol(O, q, .1, c=2, w=1.8, a=.6) for q in (A, B, C)]; tri([a, b, c], 3, .5, 3.5); tri([A, B, C], 1, .5, 3.5); q = [corte(a, b, A, B), corte(b, c, B, C), corte(a, c, A, C)]; pts(O, c=2, s=12)
    [(seg(x, z, c=3, w=1.5, a=.6), seg(y, z, c=1, w=1.5, a=.6)) for x, y, z in ((a, A, q[0]), (c, C, q[1]), (a, A, q[2]))]; s = sorted(q, key=lambda v: v[1]); prol(s[0], s[2], .5, c=0, w=5); pts(*q, c=0, s=14)


def _papo():
    a = [np.array([x, .62 + .1 * x]) for x in (-1.15, -.15, 1.1)]; b = [np.array([x, -.62 - .08 * x]) for x in (-1.0, .2, 1.15)]
    prol(a[0], a[2], .4, c=3, w=4); prol(b[0], b[2], .4, c=3, w=4); q = []
    for i, j, c in ((0, 1, 1), (0, 2, 4), (1, 2, 5)): seg(a[i], b[j], c=c, w=2.8); seg(a[j], b[i], c=c, w=2.8); q.append(corte(a[i], b[j], a[j], b[i]))
    prol(q[0], q[2], .7, c=0, w=5.5); pts(*a, *b, s=12); pts(*q, c=0, s=15)


@d("teorema-de-papo")
def _():
    cam(1); _papo()


@d("teorema-de-pascal")
def _():
    cam(1.1); e = lambda t: np.array([1.35 * cos(t), .9 * sin(t)]); p = [e(t) for t in (2.5, .95, 4.1, 1.75, 5.45, 3.6)]; p = [e(t) for t in (2.75, 5.2, 1.9, 4.2, .8, 3.65)]; ln(1.35 * cos(T), .9 * sin(T), 3, 4); poly(np.c_[1.35 * cos(T), .9 * sin(T)], 3, .1, 0); [seg(p[i], p[(i + 1) % 6], c=(1, 4, 5)[i % 3], w=3.2) for i in range(6)]; q = [corte(p[i], p[i + 1], p[i + 3], p[(i + 4) % 6]) for i in range(3)]; s = sorted(q, key=lambda v: v[0]); prol(s[0], s[2], .6, c=0, w=5); pts(*p, s=11); pts(*q, c=0, s=14)


@d("teorema-de-brianchon")
def _():
    cam(1.1); a, b = 1.05, .68; t = np.array([.35, 1.25, 2.3, 3.3, 4.25, 5.3]); L_ = lambda u: np.array([cos(u) / a, sin(u) / b]); p = [np.linalg.solve([L_(t[i]), L_(t[(i + 1) % 6])], [1, 1]) for i in range(6)]; poly(p, 3, .15, 4.5); poly(np.c_[a * cos(T), b * sin(T)], 1, .3, 4); [seg(p[i], p[i + 3], c=0, w=3.8) for i in range(3)]; pts(*p, s=11); dot(*corte(p[0], p[3], p[1], p[4]), 1, 16, e=2)


@d("geometria-proyectiva")
def _():
    cam(1, 0, .1); V_ = np.array([0, .55]); seg((-2, .55), (2, .55), c=1, w=3.5); [seg(V_, (x, -1.4), c=3, w=2.6) for x in np.arange(-9, 10) * .55]; [seg((-2, y), (2, y), c=0, w=2.2) for y in [.55 - 1.9 / k for k in (1, 1.25, 1.6, 2.1, 3, 4.6, 8)]]; dot(*V_, 1, 18)


@d("razon-doble")
def _():
    cam(1); O = np.array([-.1, .85]); [seg(O, (x, -1.1), c=c, w=3.4) for x, c in ((-1.15, 0), (-.4, 1), (.35, 4), (1.2, 5))]
    for (a, b) in (((-1.6, -.5), (1.6, -.75)), ((-1.6, .05), (1.6, .35))): a, b = P_(a, b); seg(a, b, c=3, w=4); [dot(*corte(a, b, O, np.array([x, -1.1])), c, 13) for x, c in ((-1.15, 0), (-.4, 1), (.35, 4), (1.2, 5))]
    dot(*O, 2, 13)


@d("coordenadas-homogeneas")
def _():
    ver(35, 18, .78, 0, -.35); ejes3(1.1, let=0); sur(lambda u, v: (u, v, 0 * u + .7), (-1, 1), (-1, 1), 3, 600, 600, .5, (8, 8)); [(s3seg((-.35 * a, -.35 * b, -.245), (a * 1.45, b * 1.45, 1.015), .018, c), esf(.06, c, (a, b, .7))) for a, b, c in ((.5, .55, 0), (-.45, .6, 1), (.3, -.65, 4))]; tx(*p3(1, 1.2, .7), "$w=1$", 20, 3)


@d("coordenadas-baricentricas")
def _():
    p = np.array(aro(3, 1.05, x=0, y=-.15)); X, Y = pix(1, 0, .1); M = np.linalg.inv(np.vstack([p.T, [1, 1, 1]])); l = np.einsum("ij,jkl->ikl", M, np.stack([X, Y, np.ones_like(X)])); C = np.einsum("ikl,ij->klj", np.clip(l, 0, 1), np.array([rgb(0), rgb(1), rgb(3)])); img(np.dstack([C, (l.min(0) > 0) * .95]), z=1); poly(p, 2, 0, 4.5); q = p.T @ [.5, .2, .3]; [seg(a, q, c=2, w=2.5) for a in p]; dot(*q, 2, 14, e=7)


@d("espacio-afin")
def _():
    cam(1); u, v = np.array([.42, .1]), np.array([.14, .4]); [seg(u * k - 4 * v + (0, 0), u * k + 4 * v, c=3, w=1.8, a=.6) for k in range(-6, 7)]; [seg(v * k - 6 * u, v * k + 6 * u, c=3, w=1.8, a=.6) for k in range(-5, 6)]; P, Q = -2 * u - v, u * 1.6 + 1.2 * v; arr(P, Q, 0, 6, hs=22); dot(*P, 1, 15); dot(*Q, 1, 15); tx(P[0] - .1, P[1] - .2, "$P$", 26); tx(Q[0] + .12, Q[1] + .18, "$P+v$", 24)


# ------------------------------------------------ polígonos

def _pol(n, c=3, r=.9, extra=None):
    cam(1.04); p = aro(n, r, pi / 2 + (pi / n if n % 2 == 0 else 0), y=-.04 if n % 2 else 0); poly(p, c, .4, 6); return [np.array(q) for q in p]


@d("hexagono-regular")
def _():
    p = _pol(6, 0); [poly([(0, 0), p[i], p[(i + 1) % 6]], (0, 1)[i % 2], .35, 2, 2) for i in range(6)]; pts(*p, s=12)


@d("pentagono-regular")
def _():
    p = _pol(5, 5); [seg(p[i], p[(i + 2) % 5], c=0, w=3) for i in range(5)]; pts(*p, s=12); ang(p[0], p[1], p[4], .2, 1)


@d("poligono-regular")
def _():
    cam(1); [poly(aro(n, .36, pi / 2 + (pi / n if n % 2 == 0 else 0), x, y), c, .6, 3.5, 2) for n, x, y, c in ((3, -1.05, .42, 0), (4, 0, .46, 1), (5, 1.05, .44, 3), (6, -1.05, -.46, 4), (7, 0, -.46, 5), (8, 1.05, -.46, 0))]


@d("suma-de-angulos-de-un-poligono")
def _():
    cam(1.04); p = P_((-1.0, -.35), (-.3, -.85), (.75, -.65), (1.1, .3), (.2, .9), (-.8, .6)); [poly([p[0], p[i], p[i + 1]], (3, 4, 0, 1)[i - 1], .45, 2.5, 2) for i in range(1, 5)]; poly(p, 3, 0, 5, 2); pts(*p)


@d("diagonales-de-un-poligono")
def _():
    cam(1.04); p = aro(8, .92, pi / 8); [seg(p[i], p[j], c=(0, 1, 4, 5)[(j - i) % 4], w=2) for i in range(8) for j in range(i + 2, 8) if (j - i) % 8 not in (1, 7)]; poly(p, 3, 0, 5); [dot(*q, 2, 12) for q in p]


@d("poligono-estrellado")
def _():
    cam(1.05); p = aro(7, .95, y=-.03); poly([p[(3 * i) % 7] for i in range(7)], 0, .0, 5.5); poly([p[(2 * i) % 7] for i in range(7)], 1, .2, 3); pts(*p, s=12)


@d("cuadrado")
def _():
    cam(1); rect(-.68, -.68, .68, .68, 3, .4, 6.5); [recto(np.array([a * .68, b * .68]), np.array([0, b * .68]), np.array([a * .68, 0]), .15, 0, 3.5) for a in (1, -1) for b in (1, -1)]; seg((-.68, -.68), (.68, .68), c=1, w=3.5, s="--"); tx(0, -.85, "$a$", 28); tx(-.12, .2, "$a\\sqrt{2}$", 22, 1, rot=45)


@d("paralelogramo")
def _():
    cam(1); p = P_((-1.2, -.5), (.7, -.5), (1.2, .55), (-.7, .55)); poly(p, 3, .4, 6); seg(p[3], (-.7, -.5), c=0, w=4, s="--"); recto((-.7, -.5), p[1], p[3], .12, 0, 3); tx(-.55, .02, "$h$", 30, 0); tx(-.2, -.7, "$b$", 30)


@d("rombo")
def _():
    cam(1); p = P_((0, .85), (1.2, 0), (0, -.85), (-1.2, 0)); poly(p, 1, .4, 6); seg(p[0], p[2], c=2, w=3.2, s="--"); seg(p[1], p[3], c=2, w=3.2, s="--"); recto((0, 0), p[1], p[0], .13, 0, 3.5); tx(.16, -.45, "$d$", 26); tx(-.6, .14, "$D$", 26)


@d("trapecio")
def _():
    cam(1); p = P_((-1.2, -.55), (1.2, -.55), (.6, .55), (-.75, .55)); poly(p, 4, .4, 6); seg((-.75, .55), (-.75, -.55), c=0, w=4, s="--"); recto((-.75, -.55), p[1], (-.75, 1), .12, 0, 3); tx(0, -.75, "$B$", 30); tx(-.05, .73, "$b$", 30); tx(-.58, 0, "$h$", 30, 0)


@d("numero-aureo")
def _():
    f = (1 + sqrt(5)) / 2; W = 2.55; cam(1.0, W / 2, W / f / 2); x, y, w, h = 0, 0, W, W / f
    for k in range(9):
        s = min(w, h); c = (3, 0, 1, 4, 5)[k % 5]
        if k % 4 == 0: q = (x, y); o = (x + s, y); a0 = pi / 2; x += s; w -= s
        elif k % 4 == 1: q = (x, y + h - s); o = (x, y + h - s); a0 = 0; h -= s
        elif k % 4 == 2: q = (x + w - s, y); o = (x + w - s, y + h); a0 = 3 * pi / 2; w -= s
        else: q = (x, y); o = (x + w, y + s); a0 = pi; y += s; h -= s
        rect(q[0], q[1], q[0] + s, q[1] + s, c, .5, 2.2, e=2); arc(*o, s, a0, a0 + pi / 2, 2, 6)


@d("teorema-del-panal")
def _():
    cam(1); s = .3
    for i in range(-5, 6):
        for j in range(-3, 4): x, y = s * 1.5 * i, s * sqrt(3) * (j + (i % 2) / 2); poly(aro(6, s * .93, 0, x, y), mix(0, "#d67a12", ((i * 7 + j * 13) % 5) / 5), .9, 2.5, "#ffe9a8")


@d("teselacion")
def _():
    cam(1.1); s = .5; g = s * sqrt(3)
    H = [(i, j) for i in range(-3, 4) for j in range(-3, 4)]; D_ = s * (1 + sqrt(3))
    for i, j in H:
        x, y = D_ * (i + j / 2), D_ * j * sqrt(3) / 2; poly(aro(6, s, 0 + pi / 6 * 0 + pi / 2, x, y), 0, .75, 2, 2)
        for k in range(6): a = pi * k / 3; n = np.array([cos(a), sin(a)]); m = np.array([-n[1], n[0]]); c = np.array([x, y]) + n * g / 2; poly([c - m * s / 2, c + m * s / 2, c + m * s / 2 + n * s, c - m * s / 2 + n * s], 3, .7 if k < 3 else 0, 2 if k < 3 else 0, 2)


@d("teselacion-de-penrose")
def _():
    cam(1.0); g = (1 + sqrt(5)) / 2; E = [exp(1j * pi * k / 5) for k in range(10)]; S = []
    for i in range(10): b, c = 2.2 * E[i], 2.2 * E[(i + 1) % 10]; S.append((0, 0j, *((c, b) if i % 2 else (b, c))))
    for _ in range(5):
        R = []
        for c, A, B, C in S:
            if c == 0: p = A + (B - A) / g; R += [(0, C, p, B), (1, p, C, A)]
            else: q = B + (A - B) / g; r = B + (C - B) / g; R += [(1, r, C, A), (1, q, r, B), (0, r, q, A)]
        S = R
    for c, A, B, C in S:
        if abs(A.real) < 1.9 and abs(A.imag) < 1.3: poly([(z.real, z.imag) for z in (C, A, B)], (0, 3)[c], .85, 0); ln([C.real, A.real, B.real], [C.imag, A.imag, B.imag], 2, 1.8)


@d("grupos-cristalograficos-planos")
def _():
    cam(1.0); s = .52
    for i in range(-4, 5):
        for j in range(-3, 4):
            x, y = s * (i + (j % 2) / 2), s * j * sqrt(3) / 2
            for k in range(6): a = k * pi / 3; R = rot(a); q = np.array([(0, 0), (.1, .06), (.2, .02), (.24, .11), (.13, .13)]) @ R.T + (x, y); poly(q, (0, 1, 3)[k % 3], .9, 1, 2)


@d("teorema-de-la-galeria-de-arte")
def _():
    p = P_((-1.35, -.75), (-.5, -.75), (-.5, -.2), (.1, -.2), (.1, -.75), (1.35, -.75), (1.35, .1), (.75, .1), (.75, .75), (-.25, .75), (-.25, .3), (-.8, .3), (-.8, .75), (-1.35, .75)); cam(1.02)
    from matplotlib.path import Path
    X, Y = pix(1.02); M = Path(p).contains_points(np.c_[X.ravel(), Y.ravel()]).reshape(X.shape); Z = np.zeros(X.shape + (4,))
    for g, c in (((-.95, -.45), 0), ((.45, -.05), 3), ((1.05, -.35), 1)):
        v = M.copy()
        for t in lin(.02, .98, 90): v &= Path(p).contains_points(np.c_[(g[0] + (X - g[0]) * t).ravel(), (g[1] + (Y - g[1]) * t).ravel()]).reshape(X.shape)
        k = v & (Z[..., 3] < .7); Z[k] = [*rgb(c), .62]
    Z[M & (Z[..., 3] < .1)] = [*rgb(6), .3]; img(Z, z=1); poly(p, 2, 0, 5); [dot(*g, 2, 15, e=7) for g in ((-.95, -.45), (.45, -.05), (1.05, -.35))]


@d("teorema-de-pick")
def _():
    cam(1.05); s = .28; p = np.array([(-4, -2), (1, -3), (4, 0), (2, 1), (2, 3), (-2, 2)]) * s; from matplotlib.path import Path
    poly(p, 3, .35, 5); q = Path(p)
    for i in range(-6, 7):
        for j in range(-4, 5):
            z = np.array([i, j]) * s; b = any(abs((p[k] - z)[0] * (p[(k + 1) % 6] - z)[1] - (p[k] - z)[1] * (p[(k + 1) % 6] - z)[0]) < 1e-9 and (p[k] - z) @ (p[(k + 1) % 6] - z) <= 1e-9 for k in range(6)); dot(*z, 1 if b else 0 if q.contains_point(z) else 6, 11 if b or q.contains_point(z) else 6)


@d("conjunto-convexo")
def _():
    win(-2, 2, -1.256, 1.256); poly(np.c_[-1.02 + .75 * cos(T) + .05 * cos(2 * T), .72 * sin(T)], 4, .4, 5); r = .5 + .24 * cos(3 * T + pi); poly(np.c_[1.05 + r * cos(T) * 1.15, r * sin(T) * 1.15], 1, .4, 5); A, B = (-1.45, -.3), (-.6, .4); seg(A, B, c=0, w=5); dot(*A, 2, 13); dot(*B, 2, 13); A, B = (1.3, .58), (1.3, -.58); seg(A, B, c=0, w=5); dot(*A, 2, 13); dot(*B, 2, 13)


@d("envolvente-convexa")
def _():
    cam(1.02); r = np.random.default_rng(12); p = np.c_[r.normal(0, .52, 42), r.normal(0, .33, 42)]; from scipy.spatial import ConvexHull; h = ConvexHull(p).vertices; poly(p[h], 3, .25, 5.5, 0); [dot(*q, 1 if i in h else 2, 12 if i in h else 8) for i, q in enumerate(p)]


@d("teorema-de-helly")
def _():
    X, Y = pix(1.05); C = [(-.45, .22, .72, .5), (.45, .22, .72, .5), (0, -.35, .62, .58), (0, .25, .3, .85)]; m = np.ones(X.shape, bool)
    for (x, y, a, b) in C: m &= ((X - x) / a) ** 2 + ((Y - y) / b) ** 2 < 1
    [conj(x, y, a, b, c, .22, 4) for (x, y, a, b), c in zip(C, (3, 1, 4, 5))]; img(np.dstack([np.broadcast_to(rgb(0), X.shape + (3,)), m * .95]), z=4)


@d("diagrama-de-voronoi")
def _():
    X, Y = pix(1); r = np.random.default_rng(11); p = np.c_[r.uniform(-1.6, 1.6, 30), r.uniform(-1, 1, 30)]; Q = np.stack([np.hypot(X - a, Y - b) for a, b in p]); o = np.sort(Q, 0); k = Q.argmin(0); cs = np.array([mix(c, 7, t) for c in (3, 4, 5, 0, 1) for t in (.15, .35, .5)]); C = cs[(k * 7) % 15] * (1 - .35 * np.clip(o[0] / .35, 0, 1))[..., None]; i = np.argsort(Q, 0); D2 = np.hypot(*(p[i[0]] - p[i[1]]).transpose(2, 0, 1)); C[(o[1] ** 2 - o[0] ** 2) / D2 < .022] = rgb(2); img(C, z=1); [dot(*q, 2, 8, e=7) for q in p]


@d("triangulacion-de-delaunay")
def _():
    cam(1); r = np.random.default_rng(11); p = np.c_[r.uniform(-1.75, 1.75, 44), r.uniform(-1.15, 1.15, 44)]; from scipy.spatial import Delaunay; S = Delaunay(p).simplices; [poly(p[s], (3, 4, 5, 0, 1)[i % 5], .4, 2.2, 2) for i, s in enumerate(S)]; [dot(*q, 2, 9) for q in p]; s = min(S, key=lambda s: np.hypot(*p[s].mean(0))); o, R = circunc(*p[s]); circ(*o, R, 0, 0, 4, z=5)


@d("triangulo-de-reuleaux")
def _():
    cam(1.04); p = np.array(aro(3, .72, y=-.06)); s = np.hypot(*(p[0] - p[1])); q = np.vstack([np.c_[p[i][0] + s * cos(t), p[i][1] + s * sin(t)] for i in range(3) for t in [lin(*[(lambda a, b: (a, a + ((b - a + pi) % tau - pi)))(np.arctan2(*(p[(i + 1) % 3] - p[i])[::-1]), np.arctan2(*(p[(i + 2) % 3] - p[i])[::-1]))][0], 60)]]); h = p.mean(0); poly(p, 2, 0, 2, z=3); from scipy.spatial import ConvexHull; v = q[ConvexHull(q).vertices]; poly(v, 0, .55, 5.5); rect(v[:, 0].min(), v[:, 1].min(), v[:, 0].max(), v[:, 1].min() + s, 3, 0, 3.5); pts(*p, c=1, s=12)


@d("homotecia")
def _():
    cam(1.05, .1); O = np.array([-1.35, -.55]); p = P_((-.75, -.45), (-.45, -.5), (-.35, -.2), (-.62, -.02)); [seg(O, O + (q - O) * 2.5, c=2, w=1.8, s="--", a=.7) for q in p]; [poly([O + (q - O) * k for q in p], c, .5, 4) for k, c in ((1, 0), (1.65, 1), (2.5, 3))]; dot(*O, 2, 14)


@d("isometria")
def _():
    cam(1); F_ = np.array([(0, 0), (.2, 0), (.2, .28), (.42, .28), (.42, .46), (.2, .46), (.2, .62), (.52, .62), (.52, .82), (0, .82)]) - (.2, .4); poly(F_ + (-1.05, .3), 0, .8, 3, 2); poly(F_ @ rot(-.9) + (-.05, -.35), 1, .8, 3, 2); poly(F_ * (-1, 1) + (1.05, .3), 3, .8, 3, 2); arr((-.75, .55), (-.25, .15), 2, 3.5, cv=-.3); arr((.25, .1), (.7, .5), 2, 3.5, cv=-.3)


@d("rotacion")
def _():
    cam(1.05); F_ = np.array([(.35, -.13), (.95, -.2), (.95, .2), (.5, .13)]); [poly(F_ @ rot(-a), c, .3 + .6 * k, 3, 2) for a, c, k in ((0, 0, 1), (.8, 1, .75), (1.6, 5, .5), (2.4, 3, .4), (3.2, 4, .3))]; arc(0, 0, .28, .1, 3.0, 2, 4); arr((.28 * cos(2.95), .28 * sin(2.95)), (.28 * cos(3.25), .28 * sin(3.25)), 2, 4); dot(0, 0, 2, 14)


@d("reflexion")
def _():
    cam(1); p = np.array([(-.2, -.6), (-1.25, -.35), (-.9, .05), (-1.1, .7), (-.35, .45)]); poly(p, 0, .7, 4, 2); poly(p * (-1, 1), 3, .7, 4, 2); seg((0, -1.2), (0, 1.2), c=1, w=5, s="--"); [seg(q, q * (-1, 1), c=2, w=1.6, s=":") for q in p]


@d("simetria")
def _():
    cam(1.05); n = 8
    for k in range(n):
        a = tau * k / n; R = rot(a)
        for s in (1, -1): q = np.array([(.12, 0), (.45, .02 * s), (.62, .2 * s), (.9, .0), (.98, .16 * s), (.6, .33 * s), (.3, .12 * s)]) @ R.T; poly(q, (0, 1)[k % 2] if s > 0 else (3, 4)[k % 2], .75, 1.5, 2)
        seg((0, 0), np.array([1.12, 0]) @ R.T, c=2, w=1.5, s=":", a=.8)


# ------------------------------------------------ vectores, coordenadas y trigonometría

@d("punto")
def _():
    cam(1); grid(.25, .16); seg((.25, -2), (.25, 2), c=3, w=2, a=.8, s="--"); seg((-2, .1), (2, .1), c=3, w=2, a=.8, s="--"); [dot(.25, .1, 0, s, a=a) for s, a in ((70, .12), (48, .2), (30, 1))]; tx(.55, .38, "$P$", 38)


@d("recta")
def _():
    cam(1); grid(.25); ejes(0, -.3); f = lambda x: .55 * x + .1; seg((-2, f(-2)), (2, f(2)), c=0, w=6.5); A, B = (-.85, f(-.85)), (.75, f(.75)); dot(*A, 1, 15); dot(*B, 1, 15); seg(A, (B[0], A[1]), B, c=3, w=3.5, s="--"); tx(.95, .0, "$m$", 28, 3)


@d("distancia-entre-dos-puntos")
def _():
    cam(1, .1, .1); grid(.25); ejes(-1.2, -.7); A, B = P_((-.85, -.4), (.95, .75)); seg(A, (B[0], A[1]), c=3, w=4.5, s="--"); seg((B[0], A[1]), B, c=4, w=4.5, s="--"); recto((B[0], A[1]), A, B, .11); seg(A, B, c=0, w=6.5); dot(*A, 1, 15); dot(*B, 1, 15); tx(0, .38, "$d$", 32, 0); tx(.1, -.57, "$\\Delta x$", 22, 3); tx(1.18, .15, "$\\Delta y$", 22, 4)


@d("vector")
def _():
    cam(1, .3, .25); grid(.25); ejes(); v = (1.15, .8); seg((v[0], 0), v, (0, v[1]), c=2, w=2, s=":"); arr((0, 0), (v[0], 0), 3, 4.5); arr((0, 0), (0, v[1]), 4, 4.5); arr((0, 0), v, 0, 7.5, hs=26); tx(.5, .6, "$\\vec v$", 36, 0); tx(.6, -.17, "$v_x$", 22, 3); tx(-.2, .45, "$v_y$", 22, 4)


@d("producto-escalar")
def _():
    cam(1); o, u, v = P_((-1.05, -.45), (2.05, 0), (1.2, 1.15)); arr(o, o + u, 3, 6, hs=22); p = o + (1.2, 0); seg(o, p, c=1, w=10, a=.85); arr(o, o + v, 0, 6, hs=22); seg(o + v, p, c=2, w=3, s=":"); recto(p, o, o + v, .12); ang(o, o + u, o + v, .33, 4); tx(.95, -.25, "$b$", 28, 3); tx(-.55, .45, "$a$", 28, 0); tx(-.45, -.65, "$a\\cdot b$", 22, 1)


@d("producto-vectorial")
def _():
    ver(38, 24, .85, 0, -.3); a, b = np.array([1.0, .15, 0]), np.array([.1, .95, 0]); cara([(0, 0, 0), a, a + b, b], 3, .6, None); s3arr((0, 0, 0), a, 1, .035); s3arr((0, 0, 0), b, 4, .035); s3arr((0, 0, 0), (0, 0, 1.15), 0, .042); [tx(*p3(*q), t, 24, c) for q, t, c in (((1.15, .1, 0), "$a$", 1), ((.1, 1.12, 0), "$b$", 4), ((-.0, .38, 1.05), "$a\\times b$", 0))]


@d("coordenadas-cartesianas")
def _():
    cam(1.1); grid(.25, .2); arr((-1.7, 0), (1.65, 0), 2, 3.5); arr((0, -1.1), (0, 1.02), 2, 3.5); p = (1.0, .5); seg((p[0], 0), p, (0, p[1]), c=0, w=3.5, s="--"); dot(*p, 1, 18); tx(1.2, .7, "$(x,y)$", 22); tx(1.55, -.15, "$x$", 22); tx(-.13, .95, "$y$", 22)


@d("coordenadas-polares")
def _():
    cam(1.05); [circ(0, 0, r, 3, 0, 1.6, .55) for r in (.25, .5, .75, 1, 1.25, 1.5)]; [seg((0, 0), (2 * cos(a), 2 * sin(a)), c=3, w=1.4, a=.5) for a in lin(0, tau, 13)]; a = .85; arc(0, 0, .3, 0, a, 1, 5, .4); p = (1.0 * cos(a), 1.0 * sin(a)); arr((0, 0), p, 0, 6); dot(*p, 1, 16); tx(.25, .55, "$r$", 32, 0); tx(.48, .2, "$\\theta$", 30, 1)


@d("coordenadas-esfericas")
def _():
    ver(38, 20, .8, 0, -.15); ejes3(1.15); esf(.95, 3, a=.22, malla=(16, 10)); a, t = 1.05, .75; p = np.array([.95 * sin(t) * cos(a), .95 * sin(t) * sin(a), .95 * cos(t)]); s3arr((0, 0, 0), p, 0, .03); q = p * (1, 1, 0); s3seg((0, 0, 0), q, .014, 2); s3seg(q, p, .014, 2); s = lin(0, a, 60); tubo(.45 * cos(s), .45 * sin(s), 0 * s, .02, 1); s = lin(0, t, 60); tubo(.45 * sin(s) * cos(a), .45 * sin(s) * sin(a), .45 * cos(s), .02, 4); esf(.055, 1, tuple(p))


def _tri(f, c, m=None, y=1.5, xs=()):
    V(-tau, tau, -y, y, (pi / 2, .5)); f()


@d("seno")
def _():
    win(-2.2, 5.3, -2.36, 2.36); grid(.5); t = .85; circ(-.95, 0, 1, 3, .1, 3); seg((-2.2, 0), (5.3, 0), c=2, w=2, a=.7); p = (-.95 + cos(t), sin(t)); seg((-.95, 0), p, c=2, w=3); seg((p[0], 0), p, c=1, w=5.5); x = lin(0, 5, 500); ln(.35 + x, sin(x), 0, 5.5); seg(p, (.35 + t, sin(t)), c=1, w=2.5, s=":"); dot(*p, 1, 13); dot(.35 + t, sin(t), 1, 13)


@d("coseno")
def _():
    win(-2.2, 5.3, -2.36, 2.36); grid(.5); t = .85; circ(-.95, 0, 1, 3, .1, 3); seg((-2.2, 0), (5.3, 0), c=2, w=2, a=.7); p = (-.95 + cos(t), sin(t)); seg((-.95, 0), p, c=2, w=3); seg((-.95, 0), (p[0], 0), c=4, w=6.5); seg((p[0], 0), p, c=2, w=2, s=":"); x = lin(0, 5, 500); ln(.35 + x, cos(x), 4, 5.5); seg((.35 + t, 0), (.35 + t, cos(t)), c=4, w=5); dot(*p, 1, 13); dot(.35 + t, cos(t), 1, 13)


@d("tangente")
def _():
    V(-4.7, 4.7, -4, 4, (pi / 4, 1)); [F(tan, a + .05, a + pi - .05, w=5.5) for a in (-1.5 * pi, -pi / 2, pi / 2)]; [seg((a, -4), (a, 4), c=1, w=3, s="--") for a in (-1.5 * pi, -pi / 2, pi / 2, 1.5 * pi)]


@d("identidad-trigonometrica-fundamental")
def _():
    cam(1.12); grid(.25); ejes(); circ(0, 0, .95, 3, .08, 3.5); t = .75; p = np.array([.95 * cos(t), .95 * sin(t)]); poly([(0, 0), (p[0], 0), p], 2, .2, 0); seg((0, 0), p, c=0, w=6); seg((0, 0), (p[0], 0), c=4, w=6); seg((p[0], 0), p, c=1, w=6); recto((p[0], 0), (0, 0), p, .09); tx(.27, .45, "$1$", 28, 0); tx(.35, -.15, "$\\cos$", 22, 4); tx(.92, .25, "$\\sin$", 22, 1)


@d("formula-del-angulo-suma")
def _():
    cam(1, .35, .42); a, b = .5, .55; k = 1.35; O = np.zeros(2); B = k * cos(b) * np.array([cos(a), sin(a)]); C = k * np.array([cos(a + b), sin(a + b)]); seg(O, (1.4, 0), c=2, w=3); poly([O, (B[0], 0), B], 3, .5, 4); poly([O, B, C], 0, .45, 4); seg(C, (C[0], 0), c=1, w=5, s="--"); recto(B, O, C, .08); recto((B[0], 0), O, B, .08); ang(O, (1, 0), B, .34, 3, .3); ang(O, B, C, .42, 0, .3); tx(.45, .1, "$\\alpha$", 22); tx(.37, .37, "$\\beta$", 22)


@d("formula-del-angulo-doble")
def _():
    cam(1.02, 0, .38); t = .55; r = 1.05; P = np.array([r * cos(2 * t), r * sin(2 * t)]); arc(0, 0, r, 0, pi, 3, 4, .12); seg((-r, 0), (r, 0), c=2, w=3.5); A = np.array([-r, 0]); seg(A, P, c=0, w=5); seg((0, 0), P, c=1, w=5); seg(P, (P[0], 0), c=2, w=3, s="--"); seg(P, (r, 0), c=2, w=2.5); ang(A, (r, 0), P, .42, 0); ang((0, 0), (r, 0), P, .27, 1); tx(-.45, .13, "$\\theta$", 26, 0); tx(.42, .18, "$2\\theta$", 26, 1)


@d("formulas-de-prostaferesis")
def _():
    V(0, 12, -2.2, 2.2, (1, .5)); F(lambda x: sin(5.5 * x) + sin(4.5 * x), w=3.8, n=3000); [F(lambda x: s * 2 * cos(x / 2), c=1, w=3.5, s="--") for s in (1, -1)]


# ------------------------------------------------ curvas

@d("elipse")
def _():
    cam(1); a, b = 1.3, .8; c = sqrt(a * a - b * b); poly(np.c_[a * cos(T), b * sin(T)], 3, .18, 6); t = 1.1; p = (a * cos(t), b * sin(t)); seg((-c, 0), p, c=0, w=4.5); seg(p, (c, 0), c=1, w=4.5); [dot(s * c, 0, 2, 14) for s in (1, -1)]; dot(*p, 4, 15); tx(-c, -.2, "$F_1$", 20); tx(c, -.2, "$F_2$", 20)


@d("parabola")
def _():
    cam(1.02, 0, .25); p = .28; f = lambda x: x * x / 4 / p; x = lin(-2, 2, 400); ln(x, f(x) - .35, 0, 6.5); seg((-2, -.35 - p), (2, -.35 - p), c=1, w=4); q = .85; Q = (q, f(q) - .35); seg((0, p - .35), Q, c=3, w=4.5); seg(Q, (q, -.35 - p), c=3, w=4.5); dot(0, p - .35, 2, 15); dot(*Q, 4, 14); tx(-.18, p - .22, "$F$", 24)


@d("hiperbola")
def _():
    cam(1.1); a, b = .55, .42; t = lin(-2.3, 2.3, 300); [seg((-3 * a, -3 * b * s), (3 * a, 3 * b * s), c=2, w=2.2, s="--", a=.8) for s in (1, -1)]; [ln(s * a * np.cosh(t), b * np.sinh(t), 0, 6.5) for s in (1, -1)]; c = np.hypot(a, b); [dot(s * c, 0, 1, 14) for s in (1, -1)]


@d("conica")
def _():
    ver(30, 14, .62); [sur(lambda u, v: (v * cos(u), v * sin(u), s * v * 1.35), (0, tau), (0, 1), 3, 900, 500, .42) for s in (1, -1)]
    t = lin(0, tau, 400); r = .8; tubo(r * .62 * cos(t), r * .62 * sin(t), 0 * t + .62 * .8 * 1.35, .025, 0);
    u = lin(0, tau, 400); w = .72 / (1.35 - .6 * cos(u)); tubo(w * cos(u), w * sin(u), 1.35 * w * -1, .025, 1); u = lin(-1.12, 1.12, 300); h = .38 / cos(u); tubo(h * 0 + .38, .38 * tan(u), -1.35 * h, .025, 4)


@d("excentricidad")
def _():
    win(-1.1, 2.1, -1.005, 1.005); t = lin(-pi + .001, pi - .001, 3000)
    for e, c in ((0, 5), (.5, 3), (.8, 4), (1, 0), (1.6, 1)): r = .42 / (1 + e * cos(t)); r = np.where((r > 0) & (r < 4), r, np.nan); ln(-.1 - r * cos(t), r * sin(t), c, 4.5)
    dot(-.1, 0, 2, 14); tx(1.7, -.75, "$e$", 40)


@d("cicloide")
def _():
    cam(1, 0, .1); R = .3; t = lin(-.3, 12, 900); X = lambda t: -1.55 + R * (t - sin(t)); Y = lambda t: -.35 + R * (1 - cos(t)); seg((-2, -.35), (2, -.35), c=2, w=3); ln(X(t), Y(t), 0, 6.5); [(circ(-1.55 + R * q, -.35 + R, R, 3, .18, 3), seg((-1.55 + R * q, -.35 + R), (X(q), Y(q)), c=2, w=2.5), dot(X(q), Y(q), 1, 13)) for q in (2.2, 4.8, 8.6)]


@d("cardioide")
def _():
    cam(1.05); n = 90; p = [(.95 * cos(tau * k / n + pi), .95 * sin(tau * k / n + pi)) for k in range(n)]; [seg(p[k], p[2 * k % n], c=(0, 1, 5)[k * 3 // n], w=1.7) for k in range(n)]; circ(0, 0, .95, 2, 0, 3)


@d("lemniscata")
def _():
    cam(1); r = 1.35; ln(r * cos(T) / (1 + sin(T) ** 2), r * sin(T) * cos(T) / (1 + sin(T) ** 2) * 1.25, 0, 9); [dot(s * r / sqrt(2), 0, 1, 14) for s in (1, -1)]


@d("astroide")
def _():
    cam(1.08); [seg((cos(a), 0), (0, sin(a)), c=3, w=1.8, a=.8) for a in lin(0, tau, 49)]; poly(np.c_[cos(T) ** 3, sin(T) ** 3], 0, .25, 6)


@d("curva-de-agnesi")
def _():
    cam(1, 0, .42); R = .5; x = lin(-2, 2, 500); circ(0, R, R, 3, .12, 3.5); seg((-2, 2 * R), (2, 2 * R), c=2, w=2.5); seg((-2, 0), (2, 0), c=2, w=2.5); ln(x, 8 * R ** 3 / (x * x + 4 * R * R), 0, 6.5); a = .9; A = (a, 2 * R); y = 8 * R ** 3 / (a * a + 4 * R * R); seg((0, 0), A, c=1, w=3.5); seg(A, (a, y), c=1, w=3, s=":"); k = y; xc = a * k / (2 * R); seg((xc, y), (a, y), c=1, w=3, s=":"); dot(a, y, 1, 14); dot(xc, y, 2, 10)


@d("folium-de-descartes")
def _():
    cam(1.35, .15, .15); ejes(); impl(lambda x, y: x ** 3 + y ** 3 - 2.4 * x * y, 0, 6.5); seg((-3, 2.2), (2.2, -3), c=1, w=3, s="--")


@d("clotoide")
def _():
    from scipy.special import fresnel
    cam(.95); t = lin(-5.2, 5.2, 4000); s, c = fresnel(t); ln(c * 1.5, s * 1.05, 0, 4.5); [dot(q * .5 * 1.5, q * .5 * 1.05, 1, 9) for q in (1, -1)]


@d("tractriz")
def _():
    cam(1, 0, .35); a = .95; t = lin(-3.2, 3.2, 600); ln(a * (t - np.tanh(t)), a / np.cosh(t) - .1, 0, 6.5); seg((-2, -.1), (2, -.1), c=2, w=3)
    for q in (.55, .95, 1.4, 2.0): seg((a * (q - np.tanh(q)), a / np.cosh(q) - .1), (a * q, -.1), c=3, w=3); dot(a * (q - np.tanh(q)), a / np.cosh(q) - .1, 1, 11); dot(a * q, -.1, 3, 9)


@d("helice")
def _():
    ver(30, 14, .72); sur(lambda u, v: (.55 * cos(u), .55 * sin(u), v), (0, tau), (-1.1, 1.1), 3, 500, 500, .22); t = lin(0, 8 * pi, 900); tubo(.57 * cos(t), .57 * sin(t), -1.05 + 2.1 * t / 8 / pi, .05, 0)


@d("espiral-de-arquimedes")
def _():
    cam(1.02); t = lin(0, 10 * pi, 2000); [seg((0, 0), (1.6 * cos(a), 1.6 * sin(a)), c=3, w=1.3, a=.4) for a in lin(0, tau, 17)]; ln(.031 * t * cos(t), .031 * t * sin(t), 0, 6)


@d("espiral-logaritmica")
def _():
    cam(1); t = lin(-9 * pi, 2.5 * pi, 3000); b = .18
    for k in range(6): r = .9 * exp(b * (t - 2 * pi)) ; ln(r * cos(t + k * pi / 3), r * sin(t + k * pi / 3), (0, 1, 3, 4, 5, 2)[k], 4.2)


@d("catenaria")
def _():
    cam(1); a = .55; x = lin(-1.25, 1.25, 400); y = .5 * np.cosh(x / .62) - 1.15; seg((-1.25, -1.2), (-1.25, y[0]), c=3, w=8); seg((1.25, -1.2), (1.25, y[-1]), c=3, w=8); s = np.r_[0, np.cumsum(np.hypot(np.diff(x), np.diff(y)))]; [dot(np.interp(q, s, x), np.interp(q, s, y), 0, 11) for q in lin(0, s[-1], 42)]


@d("longitud-de-arco")
def _():
    cam(1); f = lambda x: .55 * sin(1.9 * x + .3) + .12 * x; x = lin(-1.35, 1.35, 400); ln(x, f(x), 0, 4.5); q = lin(-1.35, 1.35, 7); ln(q, f(q), 1, 4.5); [dot(a, f(a), 2, 12) for a in q]; [seg((a, f(a)), (b, f(a)), (b, f(b)), c=3, w=1.8, s=":") for a, b in zip(q, q[1:])]


@d("circunferencia-osculatriz")
def _():
    cam(1.05, 0, .15); f = lambda x: .75 * x * x - .75; x = lin(-2, 2, 500); ln(x, f(x), 0, 6)
    for q, c in ((.0, 1), (.62, 3)): m = 1.5 * q; k = 1.5 / (1 + m * m) ** 1.5; n = np.array([-m, 1]) / np.hypot(m, 1); o = np.array([q, f(q)]) + n / k; circ(*o, 1 / k, c, .1 if q == 0 else 0, 3.5); seg(o, (q, f(q)), c=c, w=3); dot(*o, c, 9); dot(q, f(q), 2, 13)


@d("curvatura-de-una-curva")
def _():
    cam(1); t = lin(0, 1, 500); x = -1.4 + 2.8 * t; y = .5 * sin(tau * t) * (1 - .3 * t) + .0; dx, dy = np.gradient(x, t), np.gradient(y, t); k = (dx * np.gradient(dy, t) - dy * np.gradient(dx, t)) / np.hypot(dx, dy) ** 3; n = np.c_[-dy, dx] / np.hypot(dx, dy)[:, None]; p = np.c_[x, y]; e = p - n * (k * .1)[:, None]; [seg(p[i], e[i], c=3, w=2.2, a=.9) for i in range(0, 500, 9)]; ln(e[:, 0], e[:, 1], 1, 3); ln(x, y, 0, 6.5)


@d("evoluta")
def _():
    cam(1.12); a, b = 1.3, .95; ln(a * cos(T), b * sin(T), 0, 5.5); [(lambda p, q: seg(p, q, c=3, w=1.5, a=.75))((a * cos(t), b * sin(t)), ((a * a - b * b) / a * cos(t) ** 3, -(a * a - b * b) / b * sin(t) ** 3)) for t in lin(0, tau, 61)]; ln((a * a - b * b) / a * cos(T) ** 3, -(a * a - b * b) / b * sin(T) ** 3, 1, 5.5)


@d("teorema-de-holditch")
def _():
    cam(1.02); a, b, c = 1.25, .86, 1.25; pts0 = np.c_[a * cos(T), b * sin(T)]; H = []; from scipy.optimize import brentq
    for t in T[:-1]: g = lambda s: np.hypot(a * cos(t + s) - a * cos(t), b * sin(t + s) - b * sin(t)) - c; s = brentq(g, 1e-3, pi * .9); p, q = np.array([a * cos(t), b * sin(t)]), np.array([a * cos(t + s), b * sin(t + s)]); H.append((p, q, p * .5 + q * .5))
    h = np.array([k[2] for k in H]); poly(pts0, 3, .5, 5); poly(h, "#1a2266", 1, 4, 0, z=2.6); [seg(H[i][0], H[i][1], c=2, w=1.5, a=.35) for i in range(0, 399, 22)]; i = 40; seg(H[i][0], H[i][1], c=1, w=6); dot(*H[i][2], 0, 13)


# ------------------------------------------------ cuerpos

def _sol(k, cs, sc=.95, az=30, el=20):
    ver(az, el, sc); poliedro(solidos(k), cs)


D["cubo"] = lambda: _sol(6, (0, 1, 3), .95, 32, 24)
D["tetraedro-regular"] = lambda: _sol(4, (0, 1, 3, 4), .9, 10, 14)
D["octaedro-regular"] = lambda: _sol(8, (0, 1, 3, 4), .95, 20, 16)
D["dodecaedro-regular"] = lambda: _sol(12, (0, 1, 3, 4, 5), .92)
D["icosaedro-regular"] = lambda: _sol(20, (0, 1, 3, 4, 5), .92)
D["icosaedro-truncado"] = lambda: _sol("balon", lambda n, i: 7 if n == 5 else 2, .92)


@d("solidos-platonicos")
def _():
    ver(22, 18, .42, 0, -.02); P = ((4, (0,), (-2.35, 1.0)), (6, (1,), (0, 1.1)), (8, (3,), (2.35, 1.1)), (12, (4,), (-1.25, -1.1)), (20, (5,), (1.25, -1.1)))
    for k, c, (y, z) in P: v = np.array(solidos(k)); a = np.radians(22); poliedro(v + np.array([-sin(a) * y, cos(a) * y, z]), c, rb=.025)


@d("solidos-arquimedianos")
def _():
    ver(26, 20, .56); from itertools import permutations, product
    a = np.radians(26); D3 = lambda y: np.array([-sin(a) * y, cos(a) * y, 0]); s = lambda V_: [tuple(np.array(v) * e) for v in V_ for e in product((1, -1), repeat=3)]
    q = np.array(sorted(set(s(permutations((1, 1, 0)))))); poliedro(q / 1.414 * .85 + D3(-1.75), lambda n, i: 0 if n == 4 else 1); q = np.array(sorted(set(s(permutations((1, 1, 1 + sqrt(2))))))); poliedro(q / np.linalg.norm(q[0]) * .85, lambda n, i: 3 if n == 4 else 0); q = np.array(sorted(set(s(permutations((0, 1, 2)))))); poliedro(q / np.linalg.norm(q[0]) * .85 + D3(1.75), lambda n, i: 1 if n == 4 else 4)


@d("esfera")
def _():
    ver(30, 22, .92); esf(.98, 1, malla=(18, 12))


@d("cono")
def _():
    ver(30, 16, .8); sur(lambda u, v: (v * cos(u) * .8, v * sin(u) * .8, 1.0 - 1.9 * v), (0, tau), (0, 1), 0, 900, 700, malla=(24, 6)); tubo(.8 * cos(T), .8 * sin(T), 0 * T - .9, .03, 1)


@d("cilindro")
def _():
    ver(30, 22, .78); sur(lambda u, v: (.75 * cos(u), .75 * sin(u), v), (0, tau), (-.9, .9), 4, 900, 700, malla=(24, 6)); sur(lambda u, v: (v * cos(u), v * sin(u), 0 * u + .9), (0, tau), (0, .75), 0, 600, 400); tubo(.75 * cos(T), .75 * sin(T), 0 * T + .9, .025, 2)


@d("piramide")
def _():
    ver(28, 14, .85, 0, -.05); b = [(-.85, -.85, -.7), (.85, -.85, -.7), (.85, .85, -.7), (-.85, .85, -.7)]; poliedro(b + [(0, 0, .85)], ("#f0b53a", "#e08a35", "#c8602f", "#f5cf70"), borde="#6b3d12", rb=.015); [s3seg(tuple(np.array(b[i]) * (1 - t) + np.array((0, 0, .85)) * t), tuple(np.array(b[(i + 1) % 4]) * (1 - t) + np.array((0, 0, .85)) * t), .008, "#8a5520") for i in (0, 1, 2) for t in lin(.1, .9, 9)]


@d("prisma")
def _():
    ver(25, 22, .85); p = aro(6, .72, 0); poliedro([(x, y, z) for x, y in p for z in (-.8, .8)], lambda n, i: 0 if n == 6 else (3, 5, 1)[i % 3])


@d("elipsoide")
def _():
    ver(35, 22, .85); sur(lambda u, v: (.8 * sin(v) * cos(u), 1.35 * sin(v) * sin(u), .7 * cos(v)), (0, tau), (0, pi), 5, 1200, 900, malla=(20, 12))


@d("paraboloide")
def _():
    ver(35, 28, .72, 0, -.1); sur(lambda u, v: (v * cos(u), v * sin(u), v * v * .9 - .7), (0, tau), (.001, 1.25), porz((5, 3, 4, 0), -.7, .7), 1100, 800, malla=(24, 8))


@d("hiperboloide")
def _():
    ver(30, 16, .72); sur(lambda u, v: (.55 * np.cosh(v) * cos(u), .55 * np.cosh(v) * sin(u), .72 * np.sinh(v)), (0, tau), (-1.15, 1.15), 3, 1100, 900, .4); [tubo(*(lambda s: (.55 * (cos(a) - s * sin(a)), .55 * (sin(a) + s * cos(a)), .72 * s * k))(lin(-1.42, 1.42, 20)), .014, c) for a in lin(0, tau, 19)[:-1] for k, c in ((1, 0), (-1, 1))]


@d("loxodromica")
def _():
    ver(25, 24, .9); esf(.96, 3, malla=(18, 12)); t = lin(-9, 9, 2500); f = 2 * np.arctan(exp(t * .28)) ; tubo(.98 * sin(f) * cos(t), .98 * sin(f) * sin(t), -.98 * cos(f), .03, 0)


@d("proyeccion-de-mercator")
def _():
    win(-pi, pi, -2.2, 2.2); Y = lambda f: log(tan(pi / 4 + np.radians(f) / 2)); [seg((-pi, Y(f)), (pi, Y(f)), c=3, w=3 if f == 0 else 1.6, a=.8) for f in range(-75, 76, 15)]; [seg((x, -3), (x, 3), c=3, w=1.6, a=.8) for x in lin(-pi, pi, 13)]
    for f in range(-60, 61, 30):
        for x in lin(-pi, pi, 7)[:-1] + pi / 6: r = .17 / cos(np.radians(f)); ln(x + r * cos(T), Y(f) + r * sin(T), 0, 0); poly(np.c_[x + r * cos(T), Y(f) + r * sin(T)], 1, .55, 2.2)
    seg((-pi, -1.9), (pi, 1.5), c=0, w=5)


@d("teorema-de-pappus-guldin")
def _():
    ver(35, 28, .7); sur(lambda u, v: ((.95 + .35 * cos(v)) * cos(u), (.95 + .35 * cos(v)) * sin(u), .35 * sin(v)), (.0, 4.9), (0, tau), 3, 1200, 600, .9, (20, 0)); sur(lambda u, v: ((.95 + u * cos(v)) * cos(4.9), (.95 + u * cos(v)) * sin(4.9), u * sin(v)), (0, .35), (0, tau), 0, 300, 400); tubo(.95 * cos(T), .95 * sin(T), 0 * T, .02, 1); s3arr((0, 0, -.7), (0, 0, .95), 2, .025)


@d("principio-de-cavalieri")
def _():
    ver(22, 16, .68); a = np.radians(22); n = 13
    for k in range(n):
        z = -.95 + k * 1.9 / n; h = 1.9 / n * .82
        for y, dx, c in ((-.95, 0, 3), (.95, .28 * sin(k * .55), 0)): o = np.array([-sin(a) * (y + dx), cos(a) * (y + dx)]); sur(lambda u, v: (o[0] + .55 * cos(u), o[1] + .55 * sin(u), z + h * v), (0, tau), (0, 1), c, 360, 40); sur(lambda u, v: (o[0] + v * cos(u), o[1] + v * sin(u), z + h + 0 * u), (0, tau), (0, .55), c, 360, 240)
