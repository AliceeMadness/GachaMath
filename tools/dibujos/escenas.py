"""Piezas que comparten muchos dibujos: gráficas, campos, grafos, matrices, diagramas..."""
from motor import *
import networkx as nx

D = {}  # id de la carta -> función que la dibuja


def d(*ids):
    def pon(f):
        for i in ids:
            D[i] = f
        return f
    return pon


def V(x0, x1, y0, y1, g=None, e=(0, 0)):
    """Ventana con cuadrícula y ejes."""
    win(x0, x1, y0, y1)
    if g != 0:
        grid(g or (max(1, round((x1 - x0) / 10)) if x1 - x0 > 6 else .5, (y1 - y0) / 8))
    if e:
        ejes(*e)


def F(f, a=None, b=None, c=0, w=4.5, al=1, s="-", z=3, n=1200):
    x0, x1 = L.ax.get_xlim()
    x = lin(x0 if a is None else a, x1 if b is None else b, n)
    with np.errstate(all="ignore"):
        y = np.broadcast_to(np.asarray(f(x), float), x.shape)
    ln(x, y, c, w, al, s, z)


def area(f, a, b, c=0, al=.32, g=0, z=1.5):
    x = lin(a, b, 800)
    with np.errstate(all="ignore"):
        L.ax.fill_between(x, np.broadcast_to(f(x), x.shape), g(x) if callable(g) else g, color=col(c), alpha=al, lw=0, zorder=z)


def rect(x0, y0, x1, y1, c=0, f=.4, w=1.8, z=2, e=None, a=1):
    poly([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], c, f, w, e, z, a)


def rie(f, a, b, n, c=3, m=.5, al=.4):
    h = (b - a) / n
    for i in range(n):
        rect(a + i * h, 0, a + i * h + h, f(a + (i + m) * h), c, al, 1.6)


def tg(f, x, r=1, c=1, w=3.5):
    """Recta tangente a f en x."""
    e = 1e-4
    m = (f(x + e) - f(x - e)) / 2 / e
    seg((x - r, f(x) - m * r), (x + r, f(x) + m * r), c=c, w=w)
    dot(x, f(x), 2, 11)


def dom(f, h=2.0, cx=0.0, cy=0.0, rad=1):
    """Coloreado de una función compleja: el color es el argumento y los anillos, el módulo."""
    X, Y = pix(h, cx, cy)
    with np.errstate(all="ignore"):
        w = f(X + 1j * Y)
        m = np.log2(np.abs(w) + 1e-300)
        l = .40 + (.18 * (m % 1) if rad else .1)
        l = np.where(m < -6, .1, np.where(m > 14, .95, l))
        A = np.nan_to_num(np.angle(w))
    C = rueda(A % tau, l[..., None], .62) * .95
    img(np.nan_to_num(C), z=.6)


def campo(u, v, c=3, dens=1.1, w=1.8, color=None, z=2, n=60):
    (x0, x1), (y0, y1) = L.ax.get_xlim(), L.ax.get_ylim()
    x, y = lin(x0, x1, n), lin(y0, y1, n)
    X, Y = np.meshgrid(x, y)
    U, W = np.broadcast_to(u(X, Y), X.shape) * 1.0, np.broadcast_to(v(X, Y), X.shape) * 1.0
    k = {}
    if color:
        from matplotlib.colors import LinearSegmentedColormap
        k = dict(color=np.log1p(np.hypot(U, W)), cmap=LinearSegmentedColormap.from_list("x", [col(q) for q in color]))
    else:
        k = dict(color=col(c))
    L.ax.streamplot(x, y, U, W, density=dens, linewidth=w, arrowsize=1.5, zorder=z, **k)
    win(x0, x1, y0, y1)


def flechas(u, v, n=11, c=3, w=2.2, k=.8, norm=True):
    (x0, x1), (y0, y1) = L.ax.get_xlim(), L.ax.get_ylim()
    h = (x1 - x0) / n
    for x in np.arange(x0 + h / 2, x1, h):
        for y in np.arange(y0 + h / 2 + ((y1 - y0) % h) / 2 - h * .5 * 0, y1, h):
            a, b = float(u(x, y)), float(v(x, y))
            m = np.hypot(a, b)
            if m > 1e-9:
                q = h * k * (1 if norm else min(1, m)) / m
                arr((x - a * q / 2, y - b * q / 2), (x + a * q / 2, y + b * q / 2), c(x, y) if callable(c) else c, w, hs=9)


def niveles(f, n=9, cs=(3, 4, 0, 1), w=2.2, relleno=.35, lv=None):
    (x0, x1), (y0, y1) = L.ax.get_xlim(), L.ax.get_ylim()
    X, Y = np.meshgrid(lin(x0, x1, 300), lin(y0, y1, 200))
    from matplotlib.colors import LinearSegmentedColormap
    cm = LinearSegmentedColormap.from_list("x", [col(q) for q in cs])
    Z = f(X, Y)
    lv = n if lv is None else lv
    if relleno:
        L.ax.contourf(X, Y, Z, lv, cmap=cm, alpha=relleno, zorder=1, extend="both")
    L.ax.contour(X, Y, Z, lv, cmap=cm, linewidths=w, zorder=2)
    win(x0, x1, y0, y1)


def impl(f, c=0, w=4, lv=0.0, z=3, s="-", n=500):
    """Curva f(x,y)=lv."""
    (x0, x1), (y0, y1) = L.ax.get_xlim(), L.ax.get_ylim()
    X, Y = np.meshgrid(lin(x0, x1, n), lin(y0, y1, n))
    with np.errstate(all="ignore"):
        L.ax.contour(X, Y, f(X, Y), [lv], colors=[col(c)], linewidths=w, zorder=z, linestyles=s)
    win(x0, x1, y0, y1)


def grafo(P, E, c=3, cn=0, s=15, w=3, et=None, ts=13, a=.9, e=7):
    """Grafo: P posiciones (lista o dict), E aristas (i, j[, color])."""
    for q in E:
        i, j = q[:2]
        seg(P[i], P[j], c=q[2] if len(q) > 2 else c, w=w, a=a, z=3)
    for k in (P if isinstance(P, dict) else range(len(P))):
        dot(*P[k], cn(k) if callable(cn) else cn[k] if isinstance(cn, (list, dict)) else cn, s, e=e)
        if et is not None:
            tx(P[k][0], P[k][1], et[k] if not callable(et) else et(k), ts, 7, z=9)


def aro(n, r=.75, t=pi / 2, x=0, y=0, ex=1):
    return [(x + ex * r * cos(t - tau * i / n), y + r * sin(t - tau * i / n)) for i in range(n)]


def mat(M, t=None, s=None, cx=0, cy=0, cs=None, ts=18, hueco=.06, al=.85, tc=7, paren=0):
    """Matriz de celdas. M: números; cs(i, j, v) -> color o None; t(i, j, v) -> texto."""
    M = np.atleast_2d(np.array(M, dtype=object))
    n, m = M.shape
    s = s or 1.7 / max(n, m * .65)
    X0, Y0 = cx - m * s / 2, cy + n * s / 2
    for i in range(n):
        for j in range(m):
            k = cs(i, j, M[i, j]) if cs else 3
            if k is not None:
                g = s * hueco
                rect(X0 + j * s + g, Y0 - (i + 1) * s + g, X0 + (j + 1) * s - g, Y0 - i * s - g, k, al, 0)
            q = t(i, j, M[i, j]) if callable(t) else (str(M[i, j]) if t is None else "")
            if q not in ("", None):
                tx(X0 + (j + .5) * s, Y0 - (i + .5) * s, q, ts, 2 if k is None or k in (6, 7) else tc)
    if paren:
        for k in (-1, 1):
            x = cx + k * (m * s / 2 + .07)
            seg((x - k * .09, Y0 + .05), (x, Y0 + .05), (x, Y0 - n * s - .05), (x - k * .09, Y0 - n * s - .05), c=2, w=3.5)


def diag(N, A, ts=26, as_=17, c=0, w=3, r=.17):
    """Diagrama de flechas: N {nombre: (x, y)}, A [(de, a, texto[, color, dx, dy])]."""
    for k, p in N.items():
        tx(*p, f"${k}$", ts)
    for q in A:
        p0, p1 = np.array(N[q[0]], float), np.array(N[q[1]], float)
        u = (p1 - p0) / np.hypot(*(p1 - p0))
        e = np.array([r + .05 * (len(q[0]) > 2), r]) if abs(u[0]) > .5 else np.array([r, r])
        a, b = p0 + u * e[0] * 1.15, p1 - u * e[0] * 1.15
        k = q[3] if len(q) > 3 and q[3] is not None else c
        arr(a, b, k, w)
        if len(q) > 2 and q[2]:
            m = (a + b) / 2 + (np.array(q[4:6]) if len(q) > 5 else np.array([-u[1], u[0]]) * .14)
            tx(*m, f"${q[2]}$", as_, k)


def conj(x, y, rx, ry, c=3, f=.22, w=3, t=None, ty=None, ts=22):
    u = lin(0, tau, 160)
    poly(np.c_[x + rx * cos(u), y + ry * sin(u)], c, f, w)
    if t:
        tx(x, y + ry + .13 if ty is None else ty, t, ts, c)


def venn(f, n=2, r=.52, sep=.34, c=0, ts=24, et="ABC"):
    """Diagrama de Venn con la zona f(a, b, c) encendida."""
    X, Y = pix(1)
    P = [(-sep, 0), (sep, 0)] if n == 2 else [(-.34, .22), (.34, .22), (0, -.34)]
    I = [np.hypot(X - x, Y - y) < r for x, y in P]
    z = f(*I)
    img(np.dstack([np.broadcast_to(rgb(c), X.shape + (3,)), z * .85]), z=1)
    for k, (x, y) in enumerate(P):
        circ(x, y, r, 2, 0, 3.5)
        q = np.array([x, y - (0 if n == 2 else .03)])
        u = q / (np.hypot(*q) or 1) * (r + .15) + q
        if et:
            tx(u[0], u[1], f"${et[k]}$", ts)


def barras(v, c=3, x0=-1.35, x1=1.35, y0=-.75, h=1.45, g=.12, al=.85, base=1, m=None):
    m = m or max(np.abs(v))
    q = (x1 - x0) / len(v)
    for i, k in enumerate(v):
        rect(x0 + i * q + g * q / 2, y0, x0 + (i + 1) * q - g * q / 2, y0 + h * k / m, c(i) if callable(c) else c, al, 0)
    if base:
        seg((x0 - .1, y0), (x1 + .1, y0), c=2, w=2)


def recta(a, b, f=str, marcas=None, y=0, c=2, ts=16):
    """Recta numérica de a a b; devuelve la función que coloca un número."""
    X = lambda v: -1.3 + 2.6 * (v - a) / (b - a)
    arr((-1.48, y), (1.5, y), c, 2.5)
    for k in (marcas if marcas is not None else range(int(np.ceil(a)), int(b) + 1)):
        seg((X(k), y - .05), (X(k), y + .05), c=c, w=2)
        if f:
            tx(X(k), y - .17, f(k), ts)
    return X


def solidos(k):
    p = (1 + 5 ** .5) / 2
    s = [-1, 1]
    if k == 4:
        v = [(1, 1, 1), (1, -1, -1), (-1, 1, -1), (-1, -1, 1)]
    elif k == 6:
        v = [(a, b, c) for a in s for b in s for c in s]
    elif k == 8:
        v = [q for a in s for q in ((a, 0, 0), (0, a, 0), (0, 0, a))]
    elif k == 12:
        v = [(a, b, c) for a in s for b in s for c in s] + [tuple(np.roll((0, a / p, b * p), i)) for a in s for b in s for i in range(3)]
    elif k == 20:
        v = [tuple(np.roll((0, a, b * p), i)) for a in s for b in s for i in range(3)]
    elif k == "balon":
        ic = np.array(solidos(20))
        v = []
        for a in ic:
            for b in ic:
                if 0 < np.linalg.norm(a - b) < .62 * 2:
                    v.append((2 * a + b) / 3)
    v = np.array(v, float)
    return v / np.linalg.norm(v, axis=1).max()


def toro(R=.95, r=.42, c=0, a=1, malla=None, cm=2, n=1300, m=800, at=(0, 0, 0)):
    sur(lambda u, v: (at[0] + (R + r * cos(v)) * cos(u), at[1] + (R + r * cos(v)) * sin(u), at[2] + r * sin(v)), c=c, a=a, malla=malla, cm=cm, n=n, m=m)


def ejes3(r=1.2, g=.016, let=1, c=2, neg=0):
    for k, p in enumerate(np.eye(3)):
        s3arr(-p * neg * r, p * r, c, g)
    if let:
        for p, t in zip(np.eye(3) * (r + .14), "xyz"):
            tx(*p3(*p), f"${t}$", 18)


def primos(n):
    s = np.ones(n + 1, bool)
    s[:2] = 0
    for i in range(2, int(n ** .5) + 1):
        if s[i]:
            s[i * i::i] = 0
    return s


def cuad(n, m, f, s=None, cx=0, cy=0, forma="o", t=None, ts=11, g=.1):
    """Rejilla de n columnas y m filas; f(k, i, j) -> color o None."""
    s = s or min(2.8 / n, 1.8 / m)
    for j in range(m):
        for i in range(n):
            k = f(j * n + i, i, j)
            if k is None:
                continue
            x, y = cx + (i - (n - 1) / 2) * s, cy - (j - (m - 1) / 2) * s
            if forma == "o":
                circ(x, y, s * (.5 - g), k, .92, 0)
            else:
                rect(x - s * (.5 - g), y - s * (.5 - g), x + s * (.5 - g), y + s * (.5 - g), k, .9, 0)
            if t:
                tx(x, y, t(j * n + i, i, j), ts, 2 if k in (6, 7) else 7)
