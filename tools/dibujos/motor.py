"""Motor de las ilustraciones: lienzo 2D con brillo y sombra, y superficies 3D con luz.

Cada dibujo se escribe con órdenes cortas sobre el lienzo actual. El eje y va de -1 a 1
y los colores son índices de PAL. Las cartas con fórmula son apaisadas y las demás, casi
cuadradas.
"""
import io
import numpy as np
import matplotlib
matplotlib.use("agg")
import matplotlib.pyplot as plt
from matplotlib.colors import to_rgb
from matplotlib.patches import Polygon
from PIL import Image, ImageFilter

matplotlib.rcParams.update({"mathtext.fontset": "cm", "font.family": "DejaVu Sans"})
pi, sin, cos, tan, exp, sqrt, log, tau = np.pi, np.sin, np.cos, np.tan, np.exp, np.sqrt, np.log, 2 * np.pi
lin = np.linspace

# 0 oro, 1 coral, 2 crema, 3 cielo, 4 menta, 5 violeta, 6 gris azulado, 7 tinta
PAL = ["#ffc845", "#ff6f55", "#f8efdc", "#5db8f7", "#6fe0b0", "#b79bff", "#7f93b8", "#0b1226"]
FONDO = {  # por campo: centro iluminado y borde
    "ana": ("#1f5a7d", "#081b33"), "geo": ("#35408f", "#0e1136"), "alg": ("#5d3490", "#190b36"),
    "num": ("#8a3346", "#2a0a1b"), "top": ("#1c6a66", "#05232c"), "com": ("#375487", "#0d1830"),
    "pro": ("#7a3478", "#210a2b"), "log": ("#47566f", "#10172a"), "din": ("#17506a", "#04121f"),
    "apl": ("#2a5fa8", "#081a3c"), "anem": ("#8c2340", "#24081a"), "*": ("#6b3f9e", "#140826"),
}
SS = 2  # se dibuja al doble y se reduce


class L:  # lienzo actual
    fig = ax = None
    w = h = 0
    s3 = None


def rgb(c):
    return np.array(to_rgb(PAL[c] if isinstance(c, (int, np.integer)) else c))


def mix(a, b, t):
    return tuple(rgb(a) * (1 - t) + rgb(b) * t)


def empieza(tall=False):
    L.w, L.h = (560, 536) if tall else (560, 352)
    L.fig = plt.figure(figsize=(L.w / 100, L.h / 100), dpi=100 * SS)
    L.ax = L.fig.add_axes([0, 0, 1, 1])
    L.ax.axis("off")
    L.s3 = None
    cam()


def cam(h=1.0, cx=0.0, cy=0.0):
    """Vista con la misma escala en los dos ejes; h es la mitad de la altura."""
    r = L.w / L.h
    h = max(h, h * 1.3 / r)
    L.ax.set_xlim(cx - h * r, cx + h * r)
    L.ax.set_ylim(cy - h, cy + h)


def win(x0, x1, y0, y1):
    L.ax.set_xlim(x0, x1)
    L.ax.set_ylim(y0, y1)


def col(c):
    return PAL[c] if isinstance(c, (int, np.integer)) else c


def ln(x, y, c=0, w=3, a=1, s="-", z=3):
    x, y = np.broadcast_arrays(np.asarray(x, float), np.asarray(y, float))
    L.ax.plot(x, y, color=col(c), lw=w, alpha=a, ls=s, zorder=z, solid_capstyle="round", solid_joinstyle="round", dash_capstyle="round")


def seg(*ps, c=2, w=2.5, a=1, s="-", z=3):
    ln([p[0] for p in ps], [p[1] for p in ps], c, w, a, s, z)


def poly(ps, c=0, f=.35, w=2.5, e=None, z=2, a=1):
    """Polígono con relleno translúcido (f) y borde."""
    ps = np.asarray(ps, float)
    if f:
        L.ax.add_patch(Polygon(ps, closed=True, fc=col(c), alpha=f * a, lw=0, zorder=z))
    if w:
        L.ax.add_patch(Polygon(ps, closed=True, fill=False, ec=col(c if e is None else e), lw=w, alpha=a, zorder=z + .5, joinstyle="round"))


def circ(x=0, y=0, r=.7, c=3, f=0, w=3, a=1, z=2, e=None):
    t = lin(0, tau, 181)
    poly(np.c_[x + r * cos(t), y + r * sin(t)], c, f, w, e, z, a)


def arc(x, y, r, t0, t1, c=0, w=3, f=0, z=3, s="-", a=1):
    t = lin(t0, t1, 90)
    if f:
        poly(np.vstack([[x, y], np.c_[x + r * cos(t), y + r * sin(t)]]), c, f, 0, z=z - .5)
    if w:
        ln(x + r * cos(t), y + r * sin(t), c, w, a, s, z)


def dot(x, y, c=1, s=9, z=6, e=None, a=1):
    L.ax.plot(x, y, "o", color=col(c), ms=s, zorder=z, mec=col(e) if e is not None else "none", mew=1.6 if e is not None else 0, alpha=a, ls="none")


def tx(x, y, s, size=20, c=2, z=8, ha="center", va="center", rot=0, a=1, b=False):
    s = str(s)
    L.ax.text(x, y, s, fontsize=size, color=col(c), ha=ha, va=va, zorder=z, rotation=rot, alpha=a, fontweight="bold" if b else "normal")


def arr(p, q, c=0, w=3, z=4, a=1, hs=14, cv=0):
    L.ax.annotate("", xy=q, xytext=p, zorder=z, arrowprops=dict(arrowstyle=f"-|>,head_length={hs / 22:.2f},head_width={hs / 45:.2f}", mutation_scale=13,
                  color=col(c), lw=w, alpha=a, shrinkA=0, shrinkB=0, connectionstyle=f"arc3,rad={cv}", joinstyle="miter"))


def para(f, t0, t1, c=0, w=3.5, n=900, a=1, z=3):
    ln(*f(lin(t0, t1, n)), c, w, a, z=z)


def ang(v, p, q, r=.2, c=1, f=.5, w=2):
    """Marca el ángulo pvq por el lado corto."""
    a0, a1 = (np.arctan2(u[1] - v[1], u[0] - v[0]) for u in (p, q))
    d = (a1 - a0 + pi) % tau - pi
    arc(v[0], v[1], r, a0, a0 + d, c, w, f)


def recto(v, p, q, r=.12, c=2, w=2):
    v, p, q = map(np.array, (v, p, q))
    a, b = (p - v) / np.hypot(*(p - v)) * r, (q - v) / np.hypot(*(q - v)) * r
    seg(v + a, v + a + b, v + b, c=c, w=w)


def grid(step=.25, a=.13, c=2):
    (x0, x1), (y0, y1) = L.ax.get_xlim(), L.ax.get_ylim()
    sx, sy = step if isinstance(step, tuple) else (step, step)
    for x in np.arange(np.ceil(x0 / sx), x1 / sx) * sx:
        L.ax.plot([x, x], [y0, y1], color=col(c), lw=.7, alpha=a, zorder=.5)
    for y in np.arange(np.ceil(y0 / sy), y1 / sy) * sy:
        L.ax.plot([x0, x1], [y, y], color=col(c), lw=.7, alpha=a, zorder=.5)


def ejes(x=0, y=0, c=2, a=.65, w=1.8):
    (x0, x1), (y0, y1) = L.ax.get_xlim(), L.ax.get_ylim()
    if y is not None:
        L.ax.plot([x0, x1], [y, y], color=col(c), lw=w, alpha=a, zorder=1)
    if x is not None:
        L.ax.plot([x, x], [y0, y1], color=col(c), lw=w, alpha=a, zorder=1)


def img(arr_, ext=None, z=1, smooth=True, a=1):
    """Imagen (filas de arriba abajo); sin ext ocupa todo el lienzo."""
    xl, yl = L.ax.get_xlim(), L.ax.get_ylim()
    ext = ext or (*xl, *yl)
    L.ax.imshow(np.clip(arr_, 0, 1), extent=ext, zorder=z, aspect="auto", interpolation="bilinear" if smooth else "nearest", alpha=a)
    L.ax.set_xlim(xl)
    L.ax.set_ylim(yl)


def pix(h=1.0, cx=0.0, cy=0.0, ss=SS):
    """Coordenadas de cada píxel en la vista, para dibujos por punto."""
    cam(h, cx, cy)
    (x0, x1), (y0, y1) = L.ax.get_xlim(), L.ax.get_ylim()
    return np.meshgrid(lin(x0, x1, L.w * ss), lin(y1, y0, L.h * ss))


def rampa(v, cs):
    """Colorea valores 0..1 con una lista de colores."""
    cs = np.array([rgb(c) for c in cs])
    v = np.clip(np.nan_to_num(v), 0, 1) * (len(cs) - 1)
    i = np.minimum(v.astype(int), len(cs) - 2)
    t = (v - i)[..., None]
    return cs[i] * (1 - t) + cs[i + 1] * t


def rueda(t, l=.62, s=.75):
    """Color según un ángulo (para funciones complejas)."""
    t = np.asarray(t)[..., None] / tau
    k = np.clip(np.abs((t + np.array([0, 2 / 3, 1 / 3])) % 1 * 6 - 3) - 1, 0, 1)
    return l + s * (k - .5) * (1 - abs(2 * l - 1))


# ---------------------------------------------------------------- 3D

class S3:
    pass


def ver(az=35, el=25, sc=1.0, cx=0, cy=0, d=7.0):
    """Empieza una escena 3D vista desde az, el (grados). z apunta hacia arriba."""
    s = L.s3 = S3()
    a, e = np.radians(az), np.radians(el)
    s.R = np.array([[-sin(a), cos(a), 0], [-sin(e) * cos(a), -sin(e) * sin(a), cos(e)], [cos(e) * cos(a), cos(e) * sin(a), sin(e)]])
    s.sc, s.c, s.d = sc, (cx, cy), d
    s.W, s.H = L.w * SS, L.h * SS
    s.z = np.full(s.W * s.H, -1e9)
    s.im = np.zeros((s.W * s.H, 3))
    s.tr = []


def _cam(P):
    s = L.s3
    Q = np.tensordot(np.asarray(P, float), s.R.T, axes=1)
    k = s.sc * s.d / (s.d - Q[..., 2])
    return Q[..., 0] * k + s.c[0], Q[..., 1] * k + s.c[1], Q


def p3(x, y, z):
    """Punto 3D en coordenadas del lienzo, para poner letras y líneas encima."""
    X, Y, _ = _cam(np.stack(np.broadcast_arrays(*map(lambda v: np.asarray(v, float), (x, y, z))), -1))
    return X, Y


def _pinta(P, N, C, a=1, brillo=.55, plana=0):
    s = L.s3
    X, Y, Q = _cam(P)
    N = np.tensordot(N, s.R.T, axes=1)
    n = np.linalg.norm(N, axis=-1, keepdims=True)
    N = N / np.where(n < 1e-12, 1, n)
    frente = N[..., 2] >= 0
    N = np.where(frente[..., None], N, -N)
    luz = np.array([-.45, .62, .64])
    dif = np.clip(N @ luz, 0, 1)
    med = luz + np.array([0, 0, 1])
    esp = np.clip(N @ (med / np.linalg.norm(med)), 0, 1) ** 42 * brillo
    borde = (1 - np.clip(N[..., 2], 0, 1)) ** 3 * .28
    lum = .3 + .82 * dif
    if plana:
        lum, esp, borde = lum * (1 - plana) + plana, esp * (1 - plana), borde * (1 - plana)
    RGB = np.clip(C * lum[..., None] + esp[..., None] + borde[..., None] * np.array([.55, .7, 1]), 0, 1)
    (x0, x1), (y0, y1) = L.ax.get_xlim(), L.ax.get_ylim()
    i = ((X - x0) / (x1 - x0) * s.W).ravel()
    j = ((y1 - Y) / (y1 - y0) * s.H).ravel()
    z, RGB, frente = Q[..., 2].ravel(), RGB.reshape(-1, 3), frente.ravel()
    ok = np.isfinite(i) & np.isfinite(j) & np.isfinite(z)

    def vuelca(m, zb, im):
        for dx, dy in ((0, 0), (1, 0), (0, 1), (1, 1)):
            u, v = (i[m] + dx).astype(int), (j[m] + dy).astype(int)
            k = (u >= 0) & (u < s.W) & (v >= 0) & (v < s.H)
            q, zz, cc = (v * s.W + u)[k], z[m][k], RGB[m][k]
            k = zz > zb[q]
            q, zz, cc = q[k], zz[k], cc[k]
            o = np.argsort(zz, kind="stable")  # el último en escribir es el más cercano
            zb[q[o]], im[q[o]] = zz[o], cc[o]
    if a >= 1:
        vuelca(ok, s.z, s.im)
    else:
        for m in (~frente, frente):
            zb, im = np.full(s.W * s.H, -1e9), np.zeros((s.W * s.H, 3))
            vuelca(ok & m, zb, im)
            s.tr.append((zb, im, a))


def sur(f, u=(0, tau), v=(0, tau), c=0, n=900, m=900, a=1, malla=None, cm=2, brillo=.55, gr=.035, corte=None):
    """Superficie paramétrica. c: índice o función (u, v, x, y, z) -> rgb. malla=(nu, nv) le dibuja líneas."""
    U, V = np.meshgrid(lin(*u, n), lin(*v, m), indexing="ij")
    P = np.stack(np.broadcast_arrays(*[np.asarray(k, float) for k in f(U, V)]), -1).astype(float)
    with np.errstate(all="ignore"):
        N = np.cross(np.gradient(P, axis=0), np.gradient(P, axis=1))
    C = c(U, V, *np.moveaxis(P, -1, 0)) if callable(c) else np.broadcast_to(rgb(c), P.shape).copy()
    C = np.array(C, float)
    if malla:
        for q, (lo, hi), k in ((U, u, malla[0]), (V, v, malla[1])):
            if k:
                t = (q - lo) / (hi - lo) * k
                C[np.abs(t - np.round(t)) < gr] = rgb(cm)
    if corte is not None:
        P[~corte(U, V, *np.moveaxis(P, -1, 0))] = np.nan
    _pinta(P, np.nan_to_num(N), C, a, brillo)


def ajedrez(nu, nv, c1=0, c2=3, u=(0, tau), v=(0, tau)):
    def f(U, V, *_):
        k = (np.floor((U - u[0]) / (u[1] - u[0]) * nu + 1e-9) + np.floor((V - v[0]) / (v[1] - v[0]) * nv + 1e-9)) % 2
        return np.where(k[..., None] > 0, rgb(c1), rgb(c2))
    return f


def porz(cs, lo=-1, hi=1):
    return lambda U, V, x, y, z: rampa((z - lo) / (hi - lo), cs)


def esf(r=1, c=3, at=(0, 0, 0), a=1, malla=None, cm=2, n=700, gr=.03):
    sur(lambda u, v: (at[0] + r * sin(v) * cos(u), at[1] + r * sin(v) * sin(u), at[2] + r * cos(v)), (0, tau), (0, pi), c, n, n // 2 + 100, a, malla, cm, gr=gr)


def graf(f, r=1.2, c=None, n=900, a=1, malla=(16, 16), cm=2, lo=None, hi=None, r2=None, gr=.035):
    """Gráfica z=f(x,y) sobre un cuadrado."""
    r2 = r2 or r
    if c is None:
        g = np.meshgrid(lin(-r, r, 60), lin(-r2, r2, 60))
        with np.errstate(all="ignore"):
            q = f(*g)
        c = porz((5, 3, 4, 0, 1), np.nanmin(q) if lo is None else lo, np.nanmax(q) if hi is None else hi)
    sur(lambda u, v: (u, v, f(u, v)), (-r, r), (-r2, r2), c, n, n, a, malla, cm, .25, gr)


def tubo(x, y, z, r=.05, c=0, m=40, n=None, plana=0):
    """Tubo alrededor de una curva."""
    P = np.stack(np.broadcast_arrays(*[np.asarray(k, float) for k in (x, y, z)]), -1)
    largo = np.linalg.norm(np.diff(P, axis=0), axis=1).sum()
    n = n or int(min(4000, max(60, largo * 420 * L.s3.sc)))
    t0 = lin(0, 1, len(P))
    t = lin(0, 1, n)
    P = np.stack([np.interp(t, t0, P[:, k]) for k in range(3)], -1)
    T = np.gradient(P, axis=0)
    T /= np.linalg.norm(T, axis=1, keepdims=True) + 1e-12
    k = np.array([.137, .291, .947])
    A = np.cross(T, k)
    A /= np.linalg.norm(A, axis=1, keepdims=True) + 1e-12
    B = np.cross(T, A)
    f = lin(0, tau, m)
    N = A[:, None] * cos(f)[None, :, None] + B[:, None] * sin(f)[None, :, None]
    C = c(t)[:, None] if callable(c) else rgb(c)
    _pinta(P[:, None] + r * N, N, np.broadcast_to(C, N.shape), plana=plana)


def s3seg(p, q, r=.03, c=2, plana=0):
    tubo(lin(p[0], q[0], 8), lin(p[1], q[1], 8), lin(p[2], q[2], 8), r, c, plana=plana)


def s3arr(p, q, c=0, r=.03):
    p, q = np.array(p, float), np.array(q, float)
    d = (q - p) / np.linalg.norm(q - p)
    k = np.cross(d, [.3, .2, .9])
    k /= np.linalg.norm(k)
    j = np.cross(d, k)
    s3seg(p, q - d * r * 5, r, c)
    b = q - d * r * 6

    def cono(u, v):
        return [b[i] + d[i] * r * 6 * v + (1 - v) * r * 2.6 * (k[i] * cos(u) + j[i] * sin(u)) for i in range(3)]
    sur(cono, (0, tau), (0, 1), c, 90, 60)


def cara(ps, c=0, a=1, borde=2, rb=.018, n=None):
    """Cara plana convexa de un poliedro."""
    ps = np.array(ps, float)
    o = ps.mean(0)
    N = np.cross(ps[1] - ps[0], ps[2] - ps[0])
    tam = max(np.linalg.norm(ps - o, axis=1)) * L.s3.sc
    n = n or int(max(60, 520 * tam))
    for i in range(len(ps)):
        u, v = np.meshgrid(lin(0, 1, n), lin(0, 1, n), indexing="ij")
        A, B = ps[i], ps[(i + 1) % len(ps)]
        P = o + u[..., None] * ((A - o) + v[..., None] * (B - A))
        _pinta(P, np.broadcast_to(N, P.shape), np.broadcast_to(rgb(c), P.shape), a, .25)
    if borde is not None:
        for i in range(len(ps)):
            s3seg(ps[i], ps[(i + 1) % len(ps)], rb, borde)


def poliedro(vs, cs=(0, 1, 3), a=1, borde=2, rb=.018):
    """Envolvente convexa de los vértices, con las caras coplanares unidas."""
    from scipy.spatial import ConvexHull
    vs = np.array(vs, float)
    H = ConvexHull(vs)
    caras = {}
    for s, e in zip(H.simplices, H.equations):
        caras.setdefault(tuple(np.round(e, 4) + 0.0), set()).update(s)
    for i, (e, k) in enumerate(sorted(caras.items())):
        k = sorted(k)
        n, o = np.array(e[:3]), vs[k].mean(0)
        b1 = vs[k[0]] - o
        b2 = np.cross(n, b1)
        k.sort(key=lambda q: np.arctan2((vs[q] - o) @ b2, (vs[q] - o) @ b1))
        c = cs(len(k), i) if callable(cs) else cs[i % len(cs)]
        cara(vs[k], c, a, borde, rb)


def _cierra3():
    s = L.s3
    A = (s.z > -1e8).astype(float)
    im = s.im * A[:, None]
    for zb, c, a in s.tr:
        m = (zb > s.z)
        k = (m * a)[:, None]
        im = im * (1 - k) + c * k
        A = A * (1 - k[:, 0]) + k[:, 0]
    L.s3 = None
    o = np.dstack([(im / np.maximum(A, 1e-6)[:, None]).reshape(s.H, s.W, 3), A.reshape(s.H, s.W)])
    img(o, z=2)


def termina(campo, semilla=0):
    """Compone fondo, sombra, brillo y figura. Devuelve la imagen final."""
    if L.s3 is not None:
        _cierra3()
    W, H = L.w * SS, L.h * SS
    L.fig.patch.set_alpha(0)
    L.ax.patch.set_alpha(0)
    L.fig.canvas.draw()
    F = np.asarray(L.fig.canvas.buffer_rgba()).astype(np.float32) / 255
    plt.close(L.fig)
    F = F[:H, :W]
    A = F[..., 3:]
    rgbp = F[..., :3] * A
    rnd = np.random.default_rng(semilla)
    cen, bor = (rgb(c) for c in FONDO[campo])
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    ux, uy = .3 + .3 * rnd.random(), .16 + .24 * rnd.random()
    d = np.hypot((x / W - ux), (y / H - uy) * .85) / .95
    d = np.clip(d, 0, 1)[..., None] ** .85
    B = cen * (1 - d) + bor * d
    B = B * (1 + (rnd.random(3) - .5) * .12)

    def borra(m, r):
        # El desenfoque se hace en pequeño, que es igual de suave y mucho más rápido.
        i = Image.fromarray((np.clip(m, 0, 1) * 255).astype(np.uint8)).resize((W // 4, H // 4), Image.BOX)
        return np.asarray(i.filter(ImageFilter.GaussianBlur(r / 4)).resize((W, H), Image.BILINEAR)).astype(np.float32) / 255
    som = borra(A[..., 0], 14)
    B = B * (1 - .5 * np.roll(som, 12, 0))[..., None]
    halo = borra(rgbp, 26)
    B = 1 - (1 - np.clip(B, 0, 1)) * (1 - .42 * halo)
    O = B * (1 - A) + rgbp
    v = np.clip(1.12 - .42 * np.hypot((x / W - .5) * 1.25, (y / H - .47) * 1.3) ** 2 * 2, 0, 1.04)
    O = O * v[..., None]
    O = O + rnd.normal(0, .009, (H, W, 1))
    return Image.fromarray((np.clip(O, 0, 1) * 255).astype(np.uint8)).resize((L.w, L.h), Image.LANCZOS)
