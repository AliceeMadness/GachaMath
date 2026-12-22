"""Combinatoria, grafos, lógica y conjuntos."""
from itertools import combinations, permutations, product
from math import comb, factorial
from pathlib import Path

from escenas import *
from algebra import CG, flecha, perm
from geometria2 import S, bola
from numeros import bolas, ficha, poligonal

T = lin(0, tau, 400)
A2 = lambda *a: np.array(a, float)
PET = [(i, (i + 1) % 5) for i in range(5)] + [(i, i + 5) for i in range(5)] + [(5 + i, 5 + (i + 2) % 5) for i in range(5)]


def petersen(r=.9, x=0, y=-.04):
    return aro(5, r, x=x, y=y) + aro(5, r * .48, x=x, y=y)


def completo(n):
    return list(combinations(range(n), 2))


def lado(p, q, r=.1):
    """Recorta un segmento r por cada extremo."""
    p, q = A2(*p), A2(*q)
    u = (q - p) / np.hypot(*(q - p))
    return p + r * u, q - r * u


def dirig(P, E, c=2, w=3.5, r=.12, hs=16, cv=0):
    for e in E:
        arr(*lado(P[e[0]], P[e[1]], r), e[2] if len(e) > 2 else c, w, hs=hs, cv=cv)


def nodo(x, y, t, c=3, s=44, ts=22):
    dot(x, y, c, s, e=2)
    tx(x, y, t, ts, 7)


# ---------------------------------------------------------------- grafos

@d("grafo")
def _():
    cam(1.02); P = A2((-1.2, .2), (-.6, .7), (-.55, -.45), (.05, .15), (.65, .7), (.6, -.6), (1.25, .05)); grafo(P, [(0, 1), (0, 2), (1, 3), (2, 3), (1, 4), (3, 4), (3, 5), (2, 5), (4, 6), (5, 6)], 3, CG, 27, 5, e=2)


@d("grafo-completo")
def _():
    cam(1.05); P = aro(9, .88); E = completo(9); grafo(P, [(i, j, CG[(j - i if j - i < 5 else 9 - j + i) - 1]) for i, j in E], cn=2, s=18, w=2.6)


@d("grafo-bipartito")
def _():
    cam(1); X = [(x, .58) for x in lin(-1.05, 1.05, 4)] + [(x, -.58) for x in lin(-1.2, 1.2, 5)]; grafo(X, [(0, 4), (0, 5), (0, 6), (1, 4), (1, 6), (1, 7), (2, 5), (2, 8), (2, 6), (3, 7), (3, 8)], 2, lambda i: 0 if i < 4 else 3, 28, 4, e=2)


@d("grafo-dirigido")
def _():
    cam(1.02); P = [(-1.1, 0), (-.35, .65), (-.35, -.65), (.45, .0), (1.2, .55), (1.2, -.55)]; dirig(P, [(0, 1), (2, 0), (1, 2), (1, 3), (3, 2), (3, 4), (5, 3), (4, 5)], 0, 4.5, .13, 20); [dot(*p, 3, 28, e=2) for p in P]


@d("grafo-plano")
def _():
    cam(1.05); from scipy.spatial import Delaunay; r = np.random.default_rng(5); P = np.r_[A2(*aro(7, .92, ex=1.4)), A2(*aro(4, .4, .3, ex=1.4)), [[0, 0]]]; s = Delaunay(P).simplices; [poly(P[t], CG[i % 5], .28, 0) for i, t in enumerate(s)]; E = {tuple(sorted((t[a], t[b]))) for t in s for a, b in ((0, 1), (1, 2), (0, 2))}; grafo(P, E, 2, 0, 17, 3)


@d("arbol")
def _():
    cam(1.05)
    def r(x, y, a, l, n):
        q = (x + l * cos(a), y + l * sin(a)); seg((x, y), q, c=mix("#b9794a", 4, n / 6), w=13 * .68 ** n)
        if n < 7: r(*q, a + .42, l * .76, n + 1); r(*q, a - .38, l * .78, n + 1)
        else: dot(*q, 4 if (int(q[0] * 100) % 3) else 0, 7)
    r(0, -1.0, pi / 2, .46, 0)


@d("arbol-generador")
def _():
    cam(1); import networkx as nx; r = np.random.default_rng(9); P = {(i, j): (-1.3 + .52 * i + r.uniform(-.06, .06), -.75 + .5 * j + r.uniform(-.06, .06)) for i in range(6) for j in range(4)}; G = nx.grid_2d_graph(6, 4); [G.edges[e].__setitem__("weight", r.uniform()) for e in G.edges]; M = nx.minimum_spanning_tree(G); grafo(P, G.edges, 6, 3, 15, 2.5); [seg(P[a], P[b], c=0, w=7) for a, b in M.edges]; [dot(*p, 3, 16, e=2) for p in P.values()]


@d("grafo-dual")
def _():
    cam(1.02); P = A2((-1.2, -.6), (-1.0, .65), (0, .85), (1.1, .6), (1.2, -.6), (0, -.8), (-.1, .05)); F_ = [(0, 1, 6), (1, 2, 6), (2, 3, 6), (3, 4, 6), (4, 5, 6), (5, 0, 6)]; C = [P[list(f)].mean(0) for f in F_]; [poly(P[list(f)], 3, .14, 0) for f in F_]; [seg(C[i], C[(i + 1) % 6], c=0, w=4.5) for i in range(6)]; grafo(P, [(i, (i + 1) % 6) for i in range(6)] + [(i, 6) for i in range(6)], 3, 3, 15, 3); [dot(*c, 0, 18, e=2) for c in C]


@d("matriz-de-adyacencia")
def _():
    cam(1); E = [(0, 1), (1, 2), (2, 3), (3, 4), (4, 0), (1, 3)]; P = aro(5, .55, x=-.9, y=-.02); grafo(P, E, 2, 3, 36, 4, "12345", 20, e=2); M = np.zeros((5, 5), int)
    for a, b in E: M[a, b] = M[b, a] = 1
    mat(M, None, .26, .8, 0, lambda i, j, v: 0 if v else 6, 20, al=.85, paren=1)


@d("matriz-laplaciana")
def _():
    cam(1); E = [(0, 1), (1, 2), (2, 3), (3, 0), (0, 2)]; M = np.zeros((4, 4), int)
    for a, b in E: M[a, b] = M[b, a] = -1
    np.fill_diagonal(M, -M.sum(1)); grafo(aro(4, .52, pi / 4 + pi / 2, x=-.95), E, 2, 3, 40, 4.5, ["3", "2", "3", "2"], 22, e=2); mat(M, None, .33, .78, 0, lambda i, j, v: 0 if i == j else 1 if v else 6, 24, paren=1)


@d("grafo-de-petersen")
def _():
    cam(1.06); grafo(petersen(.95), [(a, b, 3 if a < 5 and b < 5 else 2 if a < 5 else 1) for a, b in PET], cn=0, s=27, w=5, e=2)


@d("camino-hamiltoniano")
def _():
    ver(28, 18, .0001); cam(1.05); r3 = aro(5, .98, y=-.02) + aro(5, .66, y=-.02) + aro(5, .5, pi / 2 + pi / 5, y=-.02) + aro(5, .24, pi / 2 + pi / 5, y=-.02); E = [(i, (i + 1) % 5) for i in range(5)] + [(i, 5 + i) for i in range(5)] + [(5 + i, 10 + i) for i in range(5)] + [(5 + i, 10 + (i + 1) % 5) for i in range(5)] + [(10 + i, 15 + i) for i in range(5)] + [(15 + i, 15 + (i + 1) % 5) for i in range(5)]
    L.s3 = None; A = {i: set() for i in range(20)}; [(A[a].add(b), A[b].add(a)) for a, b in E]
    def b(c): return c if len(c) == 20 and c[0] in A[c[-1]] else None if len(c) == 20 else next((x for n in sorted(A[c[-1]] - set(c)) for x in [b(c + [n])] if x), None)
    c = b([0]); grafo(r3, E, 6, 3, 13, 2.5); [seg(r3[u], r3[v], c=0, w=7) for u, v in zip(c, c[1:] + c[:1])]; [dot(*p, 3, 16, e=2) for p in r3]


@d("camino-euleriano")
def _():
    cam(1.08, 0, .08); P = [(-.55, -.8), (.55, -.8), (.55, .25), (-.55, .25), (0, .95)]; C = [0, 1, 2, 0, 3, 2, 4, 3, 1]; [arr(*lado(P[a], P[b], .1), CG[i % 5], 5.5, hs=20) for i, (a, b) in enumerate(zip(C, C[1:]))]; [tx(*(A2(*P[a]) * .63 + A2(*P[b]) * .37 + A2(.11, .06)), str(i + 1), 20) for i, (a, b) in enumerate(zip(C, C[1:]))]; [dot(*p, 2, 22, e=7) for p in P]


@d("problema-de-los-siete-puentes-de-konigsberg")
def _():
    cam(1.02); rect(-2, -2, 2, 2, "#2f7fb8", .75, 0, z=.8); t = lin(-2, 2, 200); poly(np.r_[np.c_[t, .62 + .05 * sin(4 * t)], [(2, 2), (-2, 2)]], "#4e9a5a", 1, 3, 2); poly(np.r_[np.c_[t, -.62 + .05 * sin(3 * t + 1)], [(2, -2), (-2, -2)]], "#4e9a5a", 1, 3, 2); conj(-.55, 0, .52, .3, "#4e9a5a", 1, 3); poly(np.r_[[(2, .34)], np.c_[.85 - .35 * cos(lin(-pi / 2, pi / 2, 60)) + .25, -.33 * sin(lin(-pi / 2, pi / 2, 60))], [(2, -.34)]], "#4e9a5a", 1, 3, 2)
    for a, b in (((-.85, .18), (-.85, .68)), ((-.3, .18), (-.3, .68)), ((-.85, -.18), (-.85, -.68)), ((-.3, -.18), (-.3, -.7)), ((-.08, 0), (.82, 0)), ((1.2, .25), (1.2, .68)), ((1.2, -.25), (1.2, -.72))): seg(a, b, c="#5a3517", w=15, z=4); seg(a, b, c="#f0c27a", w=9, z=4.1)


@d("teorema-de-los-cuatro-colores")
def _():
    X, Y = pix(1); r = np.random.default_rng(23); n = 34; p = np.c_[r.uniform(-1.6, 1.6, n), r.uniform(-1, 1, n)]
    for _ in range(6): q = np.c_[r.uniform(-1.7, 1.7, 6000), r.uniform(-1.05, 1.05, 6000)]; k = np.hypot(*(q[:, None] - p[None]).transpose(2, 0, 1)).argmin(1); p = np.array([q[k == i].mean(0) if (k == i).any() else p[i] for i in range(n)])
    Xw, Yw = X + .05 * sin(7 * Y + 1) + .025 * sin(17 * X), Y + .05 * sin(6 * X) + .025 * cos(19 * Y); Q = np.stack([np.hypot(Xw - a, Yw - b) for a, b in p]); i = np.argpartition(Q, 1, 0)[:2]; o = np.sort(Q, 0)[:2]; K = Q.argmin(0); V_ = {(a, b) for a, b in zip(K[:, :-1].ravel(), K[:, 1:].ravel()) if a != b} | {(a, b) for a, b in zip(K[:-1].ravel(), K[1:].ravel()) if a != b}; A = {k: set() for k in range(n)}; [(A[a].add(b), A[b].add(a)) for a, b in V_]
    orden = sorted(A, key=lambda k: -len(A[k]))
    def b(c, j):
        if j == n: return c
        for q in range(4):
            if all(c.get(v) != q for v in A[orden[j]]):
                x = b({**c, orden[j]: q}, j + 1)
                if x: return x
    c = b({}, 0); P = np.array([rgb((0, 3, 1, 4)[c[k]]) for k in range(n)]); I = P[K] * .92; I[(o[1] - o[0]) < .016] = rgb(7); img(I, z=1)


@d("coloracion-de-grafos")
def _():
    cam(1.05); P = aro(6, .92, 0) + aro(6, .52, pi / 6) + [(0, 0)]; E = [(i, (i + 1) % 6) for i in range(6)] + [(i, 6 + i) for i in range(6)] + [(i, 6 + (i + 5) % 6) for i in range(6)] + [(6 + i, 6 + (i + 1) % 6) for i in range(6)] + [(6 + i, 12) for i in range(0, 6)]; import networkx as nx; G = nx.Graph(E); c = nx.greedy_color(G, "DSATUR"); grafo(P, E, 2, lambda k: (0, 3, 1, 4)[c[k]], 30, 3.2, e=2)


@d("polinomio-cromatico")
def _():
    cam(1.03)
    for k, (a, b, c) in enumerate(permutations((0, 1, 3))): x, y = (-1.05, 0, 1.05)[k % 3], (.45, -.5)[k // 3]; p = aro(3, .34, x=x, y=y); grafo(p, completo(3), 2, [a, b, c], 28, 4.5, e=2)


@d("teorema-de-vizing")
def _():
    cam(1.06); P = aro(6, .88); R = [[(5, k)] + [((k + i) % 5, (k - i) % 5) for i in (1, 2)] for k in range(5)]; P = aro(5, .9, y=-.05) + [(0, -.05)]; [seg(P[a], P[b], c=CG[k], w=7) for k, r in enumerate(R) for a, b in r]; [dot(*p, 2, 24, e=7) for p in P]


@d("teorema-de-kuratowski")
def _():
    cam(1); P = aro(5, .68, x=-.82, y=-.03); grafo(P, completo(5), 0, 2, 22, 3.8); Q = [(x, y) for y in (.6, -.6) for x in (.25, .82, 1.39)]; grafo(Q, [(i, 3 + j) for i in range(3) for j in range(3)], 1, 2, 22, 3.8)


@d("teorema-de-wagner")
def _():
    cam(1); P = petersen(.62, -.9); [seg(P[i], P[i + 5], c=1, w=11, a=.8) for i in range(5)]; grafo(P, PET, 2, 3, 15, 2.8); arr((-.12, 0), (.24, 0), 2, 5, hs=20); grafo(aro(5, .6, x=.92, y=-.02), completo(5), 0, 1, 24, 4, e=2)


@d("menor-de-un-grafo")
def _():
    cam(1); P = A2((-1.35, .4), (-1.0, -.45), (-.75, .25), (-.35, .55), (-.4, -.2)); conj(-.56, .4, .36, .3, 1, .35, 3); grafo(P, [(0, 1), (0, 2), (1, 2), (2, 3), (3, 4), (2, 4), (1, 4)], 2, [3, 3, 1, 1, 3], 22, 4.5, e=2); flecha(0, .4, 0, 0); Q = A2((.62, .4), (.95, -.45), (1.2, .42), (1.4, -.2)); grafo(Q, [(0, 1), (0, 2), (1, 2), (2, 3), (1, 3)], 2, [3, 3, 1, 3], 25, 4.5, e=2)


@d("teorema-de-robertson-seymour")
def _():
    cam(1.02)
    for n, r, x in ((3, .16, -1.32), (4, .22, -.72), (5, .3, .05), (6, .4, 1.05)): P = aro(n, r, x=x, y=0); grafo(P, completo(n), CG[n - 3], 2, 10 + n, 3)
    [tx(x, 0, "$\\preceq$", 30) for x in (-1.04, -.37, .5)]


@d("conjetura-de-hadwiger")
def _():
    cam(1.04); P = aro(8, .9, pi / 8) + [(0, 0)]; E = [(i, (i + 1) % 8) for i in range(8)] + [(i, 8) for i in range(8)] + [(0, 3), (2, 5), (4, 7), (6, 1)]; G = ((0, 1), (2, 3), (4, 5), (6, 7), (8,)); [seg(P[a], P[b], c=CG[k], w=30, a=.45) for k, g in enumerate(G) if len(g) > 1 for a, b in [g]]; grafo(P, E, 2, lambda i: CG[next(k for k, g in enumerate(G) if i in g)], 27, 3, e=2)


@d("teorema-de-ramsey")
def _():
    cam(1.05); P = aro(6, .9, 0); [seg(P[a], P[b], c=0 if (b - a) in (1, 2, 4, 5) and (a * b + a) % 3 != 1 else 3, w=4.5) for a, b in completo(6)]; [dot(*p, 2, 22, e=7) for p in P]


@d("numero-de-ramsey")
def _():
    cam(1.06); P = aro(17, .94); R = {1, 2, 4, 8, 9, 13, 15, 16}; [seg(P[a], P[b], c=0 if (b - a) in R else 1, w=1.6) for a, b in completo(17)]; [dot(*p, 2, 13) for p in P]


@d("teorema-de-los-amigos-y-los-extranos")
def _():
    cam(1.08); P = [A2(*p) for p in aro(6, .74)]; M = {(0, 1), (1, 2), (2, 3), (3, 4), (4, 5), (0, 5), (0, 2)}; [seg(P[a], P[b], c=0 if (a, b) in M else 6, w=6 if (a, b) in M else 2) for a, b in completo(6)]; poly([P[0], P[1], P[2]], 0, .4, 0)
    for i, p in enumerate(P): c = CG[i % 6]; circ(*(p + (0, .1)), .1, c, 1, 2.5, z=5, e=2); poly(np.c_[p[0] + .17 * cos(lin(0, pi, 40)), p[1] - .17 + .17 * sin(lin(0, pi, 40))], c, 1, 2.5, 2, z=5)


@d("teorema-de-turan")
def _():
    cam(1.06); n = 9; a = [pi / 2 - tau * k / n for k in range(n)]; P = [(.9 * cos(t), .9 * sin(t)) for t in a]; g = lambda i: i // 3; [seg(P[i], P[j], c=2, w=2, a=.7) for i, j in completo(n) if g(i) != g(j)]; [dot(*p, (0, 1, 3)[g(i)], 29, e=2) for i, p in enumerate(P)]


@d("teorema-de-hall")
def _():
    cam(1); X = [(-.75, y) for y in lin(.75, -.75, 5)]; Y = [(.75, y) for y in lin(.75, -.75, 5)]; E = [(0, 0), (0, 1), (1, 0), (1, 2), (2, 1), (2, 3), (3, 2), (3, 4), (4, 3), (4, 4), (2, 0)]; M = {(0, 1), (1, 0), (2, 3), (3, 2), (4, 4)}; [seg(X[a], Y[b], c=0 if (a, b) in M else 6, w=8 if (a, b) in M else 2.5) for a, b in E]; [dot(*p, 3, 30, e=2) for p in X]; [dot(*p, 1, 30, e=2) for p in Y]


@d("teorema-de-konig")
def _():
    cam(1); X = [(x, .58) for x in lin(-1.2, 1.2, 5)]; Y = [(x, -.58) for x in lin(-1.2, 1.2, 5)]; E = [(0, 1), (1, 1), (1, 0), (2, 1), (2, 3), (3, 3), (4, 3), (1, 2), (3, 4)]; M = {(0, 1), (1, 0), (2, 3), (3, 4)}; C = {("y", 1), ("x", 1), ("y", 3), ("x", 3)}; [seg(X[a], Y[b], c=0 if (a, b) in M else 2, w=8 if (a, b) in M else 2.5) for a, b in E]; [dot(*p, 1 if (k, i) in C else 6, 33 if (k, i) in C else 22, e=2) for k, Q in (("x", X), ("y", Y)) for i, p in enumerate(Q)]


@d("teorema-de-menger")
def _():
    cam(1); u, v = (-1.35, 0), (1.35, 0); C = [[(-.75, .62), (0, .75), (.75, .6)], [(-.6, .02), (.1, .1), (.7, -.05)], [(-.75, -.6), (0, -.72), (.7, -.62)]]; [seg(p, q, c=6, w=2.5) for a, b in zip(C, C[1:]) for p, q in zip(a, b)]; [(seg(u, *p, v, c=c, w=7), [dot(*q, 2, 17, e=7) for q in p]) for p, c in zip(C, (0, 1, 4))]; nodo(*u, "$u$", 3, 46, 26); nodo(*v, "$v$", 3, 46, 26)


@d("teorema-de-dirac-sobre-ciclos")
def _():
    cam(1.06); P = aro(8, .9); E = [(a, b) for a, b in completo(8) if (b - a) % 2 == 1 or (b - a) == 4]; C = [0, 3, 6, 1, 4, 7, 2, 5]; grafo(P, E, 6, 3, 24, 2.2); [seg(P[a], P[b], c=0, w=6.5) for a, b in zip(C, C[1:] + C[:1])]; [dot(*p, 3, 26, e=2) for p in P]


@d("teorema-de-kirchhoff")
def _():
    cam(1.02); E = [(0, 1), (1, 2), (2, 3), (3, 0), (0, 2)]; import networkx as nx; T_ = [t for t in combinations(E, 3) if nx.is_connected(nx.Graph(list(t))) and len(nx.Graph(list(t))) == 4]
    for k, t in enumerate(T_): x, y = -1.17 + .78 * (k % 4), (.45, -.45)[k // 4]; p = aro(4, .33, 3 * pi / 4, x, y); [seg(p[a], p[b], c=6, w=1.8, a=.5) for a, b in E]; [seg(p[a], p[b], c=CG[k % 5], w=6) for a, b in t]; [dot(*q, 2, 13) for q in p]


@d("formula-de-cayley-para-arboles")
def _():
    cam(1.02); n = 4; k = 0
    for pr in product(range(4), repeat=2):
        g = [1 + pr.count(i) for i in range(4)]; E = []
        for v in pr: h = g.index(1); E.append((h, v)); g[h] -= 1; g[v] -= 1
        E.append(tuple(i for i in range(4) if g[i] == 1)); x, y = -1.33 + .38 * (k % 8), (.4, -.4)[k // 8]; p = aro(4, .15, 3 * pi / 4, x, y); [seg(p[a], p[b], c=CG[k % 5], w=4.5) for a, b in E]; [dot(*q, 2, 10) for q in p]; k += 1


@d("lema-del-apreton-de-manos")
def _():
    cam(1.04); P = [(-1.05, .45), (0, .75), (1.05, .45), (.75, -.6), (-.75, -.6)]; E = [(0, 1), (1, 2), (2, 3), (3, 4), (4, 0), (1, 3), (1, 4)]; g = [sum(i in e for e in E) for i in range(5)]; [seg(P[a], P[b], c=0, w=5.5) for a, b in E]; [nodo(*p, str(v), 3, 50, 28) for p, v in zip(P, g)]; tx(0, -.88, "$16=2\\cdot8$" if sum(g) == 16 else f"${sum(g)}=2\\cdot{len(E)}$", 28)


@d("teorema-del-flujo-maximo-y-corte-minimo")
def _():
    cam(1.02); P = [(-1.35, 0), (-.5, .6), (-.5, -.6), (.5, .6), (.5, -.6), (1.35, 0)]; E = ((0, 1, 5), (0, 2, 3), (1, 3, 4), (2, 4, 3), (1, 4, 1), (3, 5, 4), (4, 5, 4)); [arr(*lado(P[a], P[b], .13), 3, 2.2 * f, hs=12 + 3 * f) for a, b, f in E]; seg((.0, -.95), (.0, .95), c=1, w=5, s="--"); [dot(*p, 2, 22, e=7) for p in P[1:-1]]; nodo(*P[0], "$s$", 0, 44, 26); nodo(*P[5], "$t$", 0, 44, 26)


@d("teorema-de-los-grafos-perfectos")
def _():
    cam(1); P, Q = aro(6, .65, 0, -.82), aro(6, .65, 0, .82); E = {(0, 1), (1, 2), (2, 3), (3, 4), (4, 5), (0, 5), (1, 3), (1, 5), (3, 5)}; c = (0, 1, 3, 4, 3, 4); c = (3, 0, 3, 1, 0, 4); grafo(P, E, 2, [3, 0, 3, 1, 3, 4][0:6], 24, 3.8, e=2); grafo(Q, [e for e in completo(6) if e not in E], 1, 0, 24, 3.8, e=2); seg((0, -.8), (0, .8), c=2, w=2, s="--")


@d("grafo-aleatorio")
def _():
    cam(1.04); r = np.random.default_rng(4); n = 90; P = np.c_[r.uniform(-1.5, 1.5, n), r.uniform(-.93, .93, n)]; import networkx as nx; G = nx.gnp_random_graph(n, .017, seed=5); C = sorted(nx.connected_components(G), key=len, reverse=True); co = {v: (0 if k == 0 else CG[1 + k % 4]) for k, c in enumerate(C) for v in c}; [seg(P[a], P[b], c=co[a], w=2.2, a=.8) for a, b in G.edges]; [dot(*P[v], co[v] if G.degree[v] else 6, 10 if G.degree[v] else 6) for v in range(n)]


@d("grafo-expansor")
def _():
    cam(1.06); p = 61; P = aro(p, .94); [seg(P[i], P[(i + 1) % p], c=3, w=2.5) for i in range(p)]; [seg(P[i], P[pow(i, -1, p)], c=0, w=1.8, a=.85) for i in range(1, p) if i < pow(i, -1, p)]; [dot(*q, 2, 8) for q in P]


@d("problema-del-viajante")
def _():
    cam(1.03); r = np.random.default_rng(14); n = 30; P = np.c_[r.uniform(-1.48, 1.48, n), r.uniform(-.9, .9, n)]; o = list(range(n)); d_ = lambda o: sum(np.hypot(*(P[o[i]] - P[o[i - 1]])) for i in range(n)); ok = True
    while ok:
        ok = False
        for i in range(n - 1):
            for j in range(i + 2, n + (i > 0)):
                a, b, c, e = o[i], o[i + 1], o[j - 1], o[j % n]
                if np.hypot(*(P[a] - P[c])) + np.hypot(*(P[b] - P[e])) < np.hypot(*(P[a] - P[b])) + np.hypot(*(P[c] - P[e])) - 1e-9: o[i + 1:j] = o[i + 1:j][::-1]; ok = True
    poly(P[o], 0, .1, 5); [dot(*p, 1, 15, e=2) for p in P]


@d("numero-de-erdos")
def _():
    cam(1.05); r = np.random.default_rng(3); N = {0: [(0, 0)]}; [circ(0, 0, q, 2, 0, 1.4, .3) for q in (.34, .64, .94)]
    for k, (n, R) in enumerate(((7, .34), (15, .64), (26, .94)), 1):
        a = np.arange(n) * tau / n + r.uniform(-.06, .06, n); N[k] = [(R * cos(t) * (1.0 if k < 3 else 1.0), R * sin(t)) for t in a]
        [seg(p, min(N[k - 1], key=lambda q: np.hypot(q[0] - p[0], q[1] - p[1])), c=CG[k], w=2.6, a=.85) for p in N[k]]
    [dot(*p, CG[k], (0, 17, 12, 8)[k], e=2 if k < 3 else None) for k in (3, 2, 1) for p in N[k]]; nodo(0, 0, "0", 0, 40, 24)


@d("lema-local-de-lovasz")
def _():
    cam(1.02); r = np.random.default_rng(8); P = [(x + .06 * (j % 2), y) for j, y in enumerate(lin(-.65, .65, 4)) for x in lin(-1.2, 1.15, 6)]; [seg(P[i], P[j], c=2, w=2, a=.7) for i, j in completo(24) if .1 < np.hypot(P[i][0] - P[j][0], P[i][1] - P[j][1]) < .5 and (i * 7 + j) % 3 != 1]; [circ(*p, .17, 4, .3, 3) for p in P]; [dot(*p, 4, 9) for p in P]


# ---------------------------------------------------------------- conjeturas y extremal

@d("teorema-de-szemeredi")
def _():
    cam(1); r = np.random.default_rng(12); A = r.uniform(size=160) < .36; Q = [19 + 23 * k for k in range(6)]; A[Q] = 1; cuad(20, 8, lambda k, i, j: 1 if k in Q else 3 if A[k] else 6, .15, forma="o", g=.1); P = [((k % 20 - 9.5) * .15, -(k // 20 - 3.5) * .15) for k in Q]; [dot(*p, 1, 24, e=2) for p in P]


@d("teorema-de-van-der-waerden")
def _():
    cam(1); c = "011001101"; c = [0, 3, 0, 0, 3, 3, 0, 3, 3]; c = [0, 0, 3, 3, 0, 0, 3, 3, 0]; X = lin(-1.3, 1.3, 9); [nodo(x, -.05, str(i + 1), q, 46, 24) for i, (x, q) in enumerate(zip(X, c))]; [arc((X[a] + X[b]) / 2, .1, (X[b] - X[a]) / 2, .12, pi - .12, 1, 4.5) for a, b in ((0, 4), (4, 8))]


@d("conjetura-de-los-conjuntos-cerrados-por-uniones")
def _():
    cam(1.04); N = {(): (0, -.85), (0,): (-.75, -.3), (1,): (.75, -.3), (0, 1): (0, .2), (0, 2): (-1.1, .3), (0, 1, 2): (0, .82)}; [seg(N[a], N[b], c=2, w=3) for a, b in (((), (0,)), ((), (1,)), ((0,), (0, 1)), ((1,), (0, 1)), ((0,), (0, 2)), ((0, 2), (0, 1, 2)), ((0, 1), (0, 1, 2)))]; [(conj(*p, .24, .14, 0 if 0 in s else 6, .95, 2.5), [dot(p[0] + (i - (len(s) - 1) / 2) * .13, p[1], (1, 3, 4)[q], 13, e=2) for i, q in enumerate(s)]) for s, p in N.items()]


@d("conjetura-de-reconstruccion")
def _():
    cam(1.02); E = [(0, 1), (1, 2), (2, 3), (3, 4), (4, 0), (1, 4)]; P = aro(5, .42, x=-1.05); grafo(P, E, 0, 1, 18, 5)
    for k in range(5): x, y = -.1 + .58 * (k % 3) + (.29 if k > 2 else 0), (.42, -.42)[k // 3]; p = aro(5, .24, x=x + .1, y=y); [seg(p[a], p[b], c=3, w=3.5) for a, b in E if k not in (a, b)]; [dot(*q, 2, 10) for i, q in enumerate(p) if i != k]; circ(*p[k], .035, 6, 0, 1.5)
    tx(-.52, 0, "?", 44)


@d("conjetura-de-los-arboles-elegantes")
def _():
    cam(1.02); P = {0: (0, .05), 6: (-.75, .55), 5: (.75, .55), 4: (-.75, -.5), 1: (-1.35, .0), 2: (1.3, .05), 3: (.65, -.6)}; E = [(0, 6), (0, 5), (0, 4), (6, 3), (5, 3), (3, 1)]; P = {0: (-.1, .1), 6: (-.85, .6), 5: (.55, .7), 4: (-.5, -.6), 3: (1.25, .3), 1: (.6, -.45), 2: (-1.3, -.05)}; E = [(0, 6), (0, 5), (0, 4), (5, 3), (3, 1), (2, 3)]
    P = {0: (0, .0), 6: (-.95, .6), 5: (-1.0, -.45), 4: (.0, .8), 1: (.85, .25), 3: (1.3, -.45), 2: (.35, -.75)}; E = [(0, 6), (0, 5), (0, 4), (4, 1), (1, 3), (3, 2)]; [(seg(P[a], P[b], c=CG[abs(a - b) - 1], w=7), dot(*((A2(*P[a]) + P[b]) / 2), 7, 25, e=CG[abs(a - b) - 1]), tx(*((A2(*P[a]) + P[b]) / 2), str(abs(a - b)), 16, CG[abs(a - b) - 1])) for a, b in E]; [nodo(*p, str(k), 2, 44, 24) for k, p in P.items()]


@d("conjetura-de-barnette")
def _():
    cam(1.05); P = aro(8, .95, pi / 8) + aro(8, .55, pi / 8); E = [(i, (i + 1) % 8) for i in range(8)] + [(8 + i, 8 + (i + 1) % 8) for i in range(8)] + [(i, i + 8) for i in range(8)]; C = [0, 1, 9, 10, 2, 3, 11, 12, 4, 5, 13, 14, 6, 7, 15, 8]; grafo(P, E, 6, 0, 18, 3); [seg(P[a], P[b], c=1, w=7) for a, b in zip(C, C[1:] + C[:1])]; [dot(*p, 0 if (i + i // 8) % 2 else 3, 22, e=2) for i, p in enumerate(P)]


@d("conjetura-de-hadamard")
def _():
    cam(1.02); H = np.array([[1]]);
    for _ in range(4): H = np.block([[H, H], [H, -H]])
    mat(H, lambda *_: "", .118, cs=lambda i, j, v: 0 if v > 0 else 7, hueco=.04, al=.95); rect(-.95, -.95, .95, .95, 2, 0, 3)


@d("problema-de-hadwiger-nelson")
def _():
    cam(1.0); s = .34; cs = (0, 1, 3, 4, 5, 2, mix(0, 1, .5))
    for i in range(-5, 6):
        for j in range(-4, 5): x, y = s * 1.5 * i, s * sqrt(3) * (j + (i % 2) / 2); a = i; b = j - (i - (i & 1)) // 2; poly(aro(6, s, 0, x, y), cs[(b + 3 * a + 0) % 7], .85, 2.5, "#2a1746")
    seg((-.5, -.3), (.25, .25), c=7, w=7); seg((-.5, -.3), (.25, .25), c=2, w=3.5); dot(-.5, -.3, 2, 15, e=7); dot(.25, .25, 2, 15, e=7); tx(-.2, .12, "1", 28, 7)


@d("teorema-de-dilworth")
def _():
    cam(1.04); N = {(i, j): ((j - i) * .42, -.82 + (i + j) * .33) for i in range(4) for j in range(3)}; cad = {0: 0, 1: 3, 2: 1}; [seg(N[a], N[b], c=6, w=2.5) for a in N for b in N if (b[0] - a[0], b[1] - a[1]) in ((1, 0), (0, 1))]; [seg(N[(i, j)], N[(i + 1, j)], c=cad[j], w=8) for i in range(3) for j in range(3)]; [dot(*p, cad[k[1]], 26, e=2) for k, p in N.items()]; seg((-.95, N[(1, 1)][1]), (.95, N[(1, 1)][1]), c=2, w=3, s="--", a=.8)


def bool_(n, r=1.0, dy=.42, y0=-.85, esc=.5):
    P = {}
    for k in range(n + 1):
        S_ = list(combinations(range(n), k))
        for i, s in enumerate(S_): P[s] = ((i - (len(S_) - 1) / 2) * esc, y0 + k * dy)
    E = [(a, b) for a in P for b in P if len(b) == len(a) + 1 and set(a) < set(b)]
    return P, E


@d("teorema-de-sperner")
def _():
    cam(1.04); P, E = bool_(4, y0=-.88, dy=.44, esc=.48); [seg(P[a], P[b], c=3, w=1.8, a=.7) for a, b in E]; seg((-1.45, 0), (1.45, 0), c=0, w=40, a=.25, z=1); [dot(*p, 0 if len(s) == 2 else 3, 28 if len(s) == 2 else 19, e=2) for s, p in P.items()]


@d("conjunto-potencia")
def _():
    cam(1.04); P, E = bool_(3, y0=-.85, dy=.57, esc=.85); [seg(P[a], P[b], c=2, w=3) for a, b in E]; [(conj(*p, .26, .15, 3 if s else 6, .95, 2.5), [dot(p[0] + (i - (len(s) - 1) / 2) * .14, p[1], (0, 1, 2)[q], 15) for i, q in enumerate(s)], tx(*p, "$\\varnothing$", 22) if not s else None) for s, p in P.items()]


@d("lema-de-sperner")
def _():
    cam(1.04, 0, .0); n = 7; V_ = [A2(*q) for q in aro(3, 1.18, y=-.28)]; P = {(i, j): (V_[0] * (n - i - j) + V_[1] * i + V_[2] * j) / n for i in range(n + 1) for j in range(n + 1 - i)}; r = np.random.default_rng(6); cs = (0, 1, 3); C = {}
    for (i, j) in P: k = n - i - j; ok = [q for q, v in enumerate((k, i, j)) if v > 0]; C[(i, j)] = int(r.choice(ok))
    for i, j in P:
        for t in (((i, j), (i + 1, j), (i, j + 1)), ((i + 1, j), (i, j + 1), (i + 1, j + 1))):
            if all(q in P for q in t): poly([P[q] for q in t], 2, .75 if len({C[q] for q in t}) == 3 else 0, 2, 2)
    [dot(*p, cs[C[q]], 18, e=7) for q, p in P.items()]


@d("teorema-de-erdos-ko-rado")
def _():
    cam(1.06); P = aro(6, .85, 0); F_ = [s for s in combinations(range(6), 2) if 0 in s]; [seg(P[a], P[b], c=6, w=2) for a, b in completo(6)]; [seg(P[a], P[b], c=CG[b - 1], w=11, a=.85) for a, b in F_]; [dot(*p, 2, 22, e=7) for p in P]; dot(*P[0], 0, 42, e=2)


@d("teorema-de-erdos-szekeres")
def _():
    win(-.2, 10.2, -.5, 10.5); grid((1, 1)); v = [3, 8, 1, 6, 2, 9, 4, 5, 7, 10]; X = lin(.5, 9.5, 10); I = [2, 4, 6, 7, 8, 9]; [seg((x, 0), (x, y), c=3, w=2.5, a=.7) for x, y in zip(X, v)]; ln([X[i] for i in I], [v[i] for i in I], 0, 6); [dot(x, y, 0 if i in I else 3, 20, e=2) for i, (x, y) in enumerate(zip(X, v))]


@d("teorema-de-enumeracion-de-polya")
def _():
    cam(1.03); C = []
    for c in product((0, 1), repeat=6):
        if c == min(c[i:] + c[:i] for i in range(6)): C.append(c)
    for k, c in enumerate(C): x, y = -1.29 + .43 * (k % 7), (.42, -.42)[k // 7]; p = aro(6, .14, x=x, y=y); circ(x, y, .14, 2, 0, 2.5); [dot(*q, (3, 0)[v], 11) for q, v in zip(p, c)]


@d("numero-de-graham")
def _():
    cam(1.02); tx(-.95, -.05, "3", 110, 0); [arr((-.5 + .22 * i, -.5), (-.5 + .22 * i, .5), (1, 3, 4, 5)[i], 8, hs=28) for i in range(4)]; tx(.85, -.05, "3", 110, 0); tx(1.35, .65, "$g_1$", 30)


# ---------------------------------------------------------------- contar

@d("principio-del-palomar")
def _():
    cam(1); X = lin(-1.12, 1.12, 4); N = [1, 2, 1, 1]
    for x, n in zip(X, N):
        rect(x - .32, -.62, x + .32, .1, "#8a5a33", .9, 4, e="#d9a066"); poly([(x - .38, .1), (x + .38, .1), (x, .48)], "#6d4325", 1, 4, "#d9a066"); circ(x, -.22, .23, 7, 1, 2.5, e="#d9a066")
        for i in range(n): dx = (i - (n - 1) / 2) * .22; c = 0 if n > 1 else 2; conj(x + dx, -.27, .105, .08, c, 1, 1.5); circ(x + dx + .07, -.16, .052, c, 1, 1, z=5); poly([(x + dx + .115, -.17), (x + dx + .165, -.155), (x + dx + .115, -.14)], 1, 1, 0, z=5); dot(x + dx + .08, -.15, 7, 3, z=6)


@d("principio-de-inclusion-exclusion")
def _():
    cam(1); conj(-.4, 0, .78, .7, 3, .45, 4.5); conj(.4, 0, .78, .7, 0, .45, 4.5); tx(-.75, 0, "+", 56); tx(.75, 0, "+", 56); tx(0, 0, "−", 56, 1, b=True); tx(-1.25, .75, "$A$", 34, 3); tx(1.25, .75, "$B$", 34, 0)


@d("principio-de-multiplicacion")
def _():
    cam(1.02); o = (-1.3, 0); A = [(-.2, y) for y in (.62, 0, -.62)]
    for i, a in enumerate(A): seg(o, a, c=CG[i], w=6); [(seg(a, (1.1, a[1] + dy), c=CG[i], w=4), dot(1.1, a[1] + dy, CG[3 + j], 18, e=2)) for j, dy in enumerate((.2, -.0 + .0, -.2))]; dot(*a, CG[i], 28, e=2)
    dot(*o, 2, 26, e=7)


@d("factorial")
def _():
    cam(1.02); P = list(permutations(range(4))); [rect(-1.4 + .355 * (k % 8) + .078 * i, .72 - .62 * (k // 8) - .32, -1.4 + .355 * (k % 8) + .078 * i + .07, .72 - .62 * (k // 8) + .08, (0, 1, 3, 4)[v], .92, 0) for k, p in enumerate(P) for i, v in enumerate(p)]


@d("permutacion")
def _():
    cam(1); perm([2, 4, 0, 5, 1, 3], -1.15, 1.15, (.62, -.62), w=6, s=26)


@d("combinacion")
def _():
    cam(1.04)
    for k, s in enumerate(combinations(range(5), 3)): x, y = -1.2 + .6 * (k % 5), (.45, -.45)[k // 5]; p = aro(5, .2, x=x, y=y); circ(x, y, .27, 2, .06, 1.5, .6); poly([p[i] for i in s], 0, .5, 3.5); [dot(*q, 0 if i in s else 6, 14, e=2) for i, q in enumerate(p)]


@d("triangulo-de-pascal", "identidad-de-pascal")
def _():
    cam(1.04, 0, -.02)
    for n in range(7):
        for k in range(n + 1): x, y = (k - n / 2) * .34, .84 - n * .285; dot(x, y, CG[min(k, n - k)], 44, e=2); tx(x, y, str(comb(n, k)), 20, 7)


@d("identidad-de-pascal")
def _():
    cam(1.02); P = {(5, 2): (-.5, .45), (5, 3): (.5, .45), (6, 3): (0, -.45)}; [arr(*lado(P[a], P[(6, 3)], .3), c, 6, hs=24) for a, c in (((5, 2), 3), ((5, 3), 1))]; [(dot(*p, c, 88, e=2), tx(*p, t, 40, 7)) for (k, p), c, t in zip(P.items(), (3, 1, 0), ("10", "10", "20"))]; [(dot(x, y, 6, 50, a=.5), tx(x, y, t, 24, 2)) for x, y, t in ((-1.2, .45, "5"), (1.2, .45, "5"), (-.95, -.45, "15"), (.95, -.45, "15"))]; tx(0, .45, "+", 40)


@d("identidad-de-vandermonde")
def _():
    cam(1); [dot(-1.0 + .22 * i, .1, 3, 30 if i in (0, 2) else 22, e=2 if i in (0, 2) else None) for i in range(5)]; [dot(.45 + .22 * i, .1, 1, 30 if i in (1,) else 22, e=2 if i == 1 else None) for i in range(4)]; conj(-.56, .1, .62, .26, 3, .15, 3.5); conj(.78, .1, .5, .26, 1, .15, 3.5); tx(-.56, .55, "$m$", 32, 3); tx(.78, .55, "$n$", 32, 1); [seg((x, -.02), (.05, -.55), c=0, w=3.5) for x in (-1.0, -.56, .67)]; dot(.05, -.6, 0, 42, e=2); tx(.05, -.6, "$r$", 26, 7)


@d("suma-de-los-binomios")
def _():
    cam(1); v = [comb(6, k) for k in range(7)]; barras(v, lambda i: CG[min(i, 6 - i)], y0=-.6, h=1.35); [tx(-1.35 + 2.7 * (i + .5) / 7, -.76, str(k), 24) for i, k in enumerate(v)]


@d("coeficiente-multinomial")
def _():
    cam(1); s = "BANANA"; X = lin(-1.15, 1.15, 6); c = {"B": 3, "A": 0, "N": 1}; [ficha(x, .3, k, c[k], .19, 34) for x, k in zip(X, s)]; tx(0, -.45, "$\\frac{6!}{3!\\,2!\\,1!}=60$", 44)


@d("combinaciones-con-repeticion")
def _():
    cam(1); s = "oo|o||ooo|o"; s = "oo|ooo|o|oo"; X = lin(-1.35, 1.35, len(s)); k = 0
    for x, q in zip(X, s):
        if q == "|": seg((x, -.45), (x, .45), c=2, w=7); k += 1
        else: dot(x, 0, (0, 3, 1, 4)[k], 31, e=2)


@d("desarreglo")
def _():
    cam(1); p = [2, 0, 4, 1, 3]; X = lin(-1.1, 1.1, 5)
    for i, j in enumerate(p): t = lin(0, 1, 60); q = t * t * (3 - 2 * t); ln(X[i] + (X[j] - X[i]) * q, .42 - .84 * t, CG[i], 5.5)
    for x, c in zip(X, CG): rect(x - .16, .42, x + .16, .78, c, .95, 3, e=2, z=4); rect(x - .16, -.78, x + .16, -.42, c, .25, 4, z=4)


@d("numeros-de-catalan")
def _():
    cam(1.03); W = [w for w in product((1, -1), repeat=6) if sum(w) == 0 and min(np.cumsum(w)) >= 0]
    for k, w in enumerate(W): x0, y0 = ((-1.38, -.42, .54)[k] if k < 3 else (-.9, .1)[k - 3]), (.2 if k < 3 else -.78); P = np.c_[x0 + .14 * np.arange(7), y0 + .19 * np.r_[0, np.cumsum(w)]]; poly(np.r_[P, [P[0]]], CG[k], .4, 0); ln(P[:, 0], P[:, 1], CG[k], 5.5); seg((x0, y0), (x0 + .84, y0), c=2, w=2); [dot(*q, 2, 9) for q in P]


@d("numeros-de-stirling")
def _():
    cam(1.02); P7 = [((0, 1, 2), (3,)), ((0, 1, 3), (2,)), ((0, 2, 3), (1,)), ((1, 2, 3), (0,)), ((0, 1), (2, 3)), ((0, 2), (1, 3)), ((0, 3), (1, 2))]
    for k, pa in enumerate(P7): x, y = (-1.17 + .78 * k, .45) if k < 4 else (-.78 + .78 * (k - 4), -.45); p = aro(4, .22, 3 * pi / 4, x, y); [(poly([p[i] for i in s], c, .4, 22, z=2, a=.55) if len(s) > 1 else circ(*p[s[0]], .075, c, .4, 4)) for s, c in zip(pa, (0, 3))]; [dot(*q, 2, 13) for q in p]


@d("numeros-de-bell")
def _():
    cam(1.02); P = [((0, 1, 2),), ((0, 1), (2,)), ((0, 2), (1,)), ((1, 2), (0,)), ((0,), (1,), (2,))]
    for k, pa in enumerate(P): x, y = ((-1.0, 0, 1.0)[k] if k < 3 else (-.5, .5)[k - 3]), (.42 if k < 3 else -.5); p = aro(3, .24, x=x, y=y - .04); circ(x, y, .4, 2, .05, 2.5); [(poly([p[i] for i in s], c, .6, 24, z=2, a=.6) if len(s) > 1 else circ(*p[s[0]], .08, c, .5, 4)) for s, c in zip(pa, (0, 1, 3))]; [dot(*q, 2, 14) for q in p]


@d("funcion-generatriz")
def _():
    cam(1); v = (1, 1, 2, 5, 14); X = lin(-1.2, 1.2, 5); [(nodo(x, .3, str(a), CG[i], 54, 28), tx(x, -.12, "1" if i == 0 else "$x$" if i == 1 else f"$x^{i}$", 30, CG[i])) for i, (x, a) in enumerate(zip(X, v))]; [tx((a + b) / 2, .3, "+", 30) for a, b in zip(X, X[1:])]; arr((-1.35, -.45), (1.4, -.45), 2, 4, hs=20); tx(0, -.7, "$\\sum a_nx^n$", 32, 0)


@d("relacion-de-recurrencia")
def _():
    cam(1); v = (1, 3, 7, 15, 31); X = lin(-1.2, 1.2, 5); [nodo(x, -.1, str(a), CG[i], 40 + 8 * i, 22 + i * 2) for i, (x, a) in enumerate(zip(X, v))]; [arr((a + .06, .16 + .02 * i), (b - .06, .18 + .02 * i), 2, 4, cv=-.55, hs=17) for i, (a, b) in enumerate(zip(X, X[1:]))]; tx(0, .72, "$2a_n+1$", 34)


@d("torres-de-hanoi")
def _():
    cam(1); X = (-1.0, 0, 1.0); seg((-1.5, -.7), (1.5, -.7), c="#b9794a", w=16); [seg((x, -.7), (x, .45), c="#b9794a", w=10) for x in X]; D_ = {0: (6, 5, 4), 1: (2, 1), 2: (3,)}; [rect(X[k] - .075 * n, -.64 + .2 * i, X[k] + .075 * n, -.64 + .2 * i + .18, CG[n - 1], 1, 2.5, e=2, z=5) for k, v in D_.items() for i, n in enumerate(v)]; arr((-.05, .62), (1.0, .58), 0, 4.5, cv=-.3, hs=20)


@d("poliomino")
def _():
    cam(1.04); F_ = ("XX/X /X ", " XX/XX / X ", "X/X/X/X/X", "X /X /X /XX", "XX/XX/X ", "XXX/ X / X ", "X X/XXX", "X  /X  /XXX", "X  /XX / XX", " X /XXX/ X ", " X/XX/ X/ X", "XX / X / XX"); s = .105
    for k, f in enumerate(F_): x0, y0 = -1.28 + .51 * (k % 6), (.5, -.45)[k // 6]; R = f.split("/"); w = max(map(len, R)); [rect(x0 + (i - w / 2) * s, y0 + (len(R) / 2 - j - 1) * s, x0 + (i - w / 2 + .94) * s, y0 + (len(R) / 2 - j - .06) * s, CG[k % 6] if k % 6 != 5 else mix(0, 1, .5), .95, 0) for j, r in enumerate(R) for i, q in enumerate(r) if q == "X"]


@d("plano-de-fano")
def _():
    cam(1.06, 0, .22); p = [A2(*q) for q in aro(3, 1.0)]; m = [(p[i] + p[(i + 1) % 3]) / 2 for i in range(3)]; [seg(p[i], p[(i + 1) % 3], c=CG[i], w=6) for i in range(3)]; [seg(p[i], m[(i + 1) % 3], c=CG[3 + i], w=6) for i in range(3)]; circ(0, 0, .5, mix(0, 1, .5), 0, 6); [dot(*q, 2, 26, e=7) for q in p + m + [(0, 0)]]


@d("matroide")
def _():
    cam(1.02); P = {0: (-.9, .55), 1: (-.9, -.55), 2: (.1, .55), 3: (.1, -.55), 4: (1.0, 0)}; E = [(0, 1), (0, 2), (1, 3), (2, 3), (0, 3), (2, 4), (3, 4)]; B = {(0, 1), (0, 2), (0, 3), (2, 4)}; [seg(P[a], P[b], c=0 if (a, b) in B else 6, w=9 if (a, b) in B else 3) for a, b in E]; [dot(*p, 3, 24, e=2) for p in P.values()]


@d("tabla-de-young")
def _():
    cam(1.02); R = (5, 4, 2, 1); s = .37; co = [sum(r > j for r in R) for j in range(5)]
    for i, r in enumerate(R):
        for j in range(r): h = r - j + co[j] - i - 1; x, y = -.92 + j * s, .78 - i * s; rect(x, y - s * .93, x + s * .93, y, rampa(np.array([(h - 1) / 7]), (3, 4, 0, 1))[0], .92, 0); tx(x + s * .46, y - s * .46, str(h), 28, 7)


@d("cuadrado-magico")
def _():
    cam(1.02); mat([[4, 9, 2], [3, 5, 7], [8, 1, 6]], None, .48, -.1, 0, lambda i, j, v: CG[(v - 1) % 5], 38); [tx(.95, .48 - .48 * i, "15", 30, 0) for i in range(3)]; [seg((.66, .48 - .48 * i), (.78, .48 - .48 * i), c=0, w=3) for i in range(3)]


@d("cuadrado-latino")
def _():
    cam(1.02); n = 6; M = [[(i * 1 + j) % n for j in range(n)] for i in (0, 3, 1, 4, 2, 5)]; mat(M, lambda i, j, v: "ABCDEF"[v], .295, cs=lambda i, j, v: CG[v], ts=24)


@d("sudoku")
def _():
    cam(1.02); S_ = "530070000600195000098000060800060003400803001700020006060000280000419005000080079"; R_ = "534678912672195348198342567859761423426853791713924856961537284287419635345286179"; s = .208; rect(-9 * s / 2, -9 * s / 2, 9 * s / 2, 9 * s / 2, 7, .6, 0); cuad(9, 9, lambda k, i, j: 3 if S_[k] != "0" else 6 if (i // 3 + j // 3) % 2 else mix(6, 7, .35), s, forma="q", t=lambda k, i, j: S_[k] if S_[k] != "0" else "", ts=20, g=.04); [(seg((-9 * s / 2 + k * 3 * s, -9 * s / 2), (-9 * s / 2 + k * 3 * s, 9 * s / 2), c=2, w=4.5), seg((-9 * s / 2, -9 * s / 2 + k * 3 * s), (9 * s / 2, -9 * s / 2 + k * 3 * s), c=2, w=4.5)) for k in range(4)]


def tablero(n=8, s=.232, c1="#f1dcb5", c2="#9c6238"):
    cuad(n, n, lambda k, i, j: c1 if (i + j) % 2 == 0 else c2, s, forma="q", g=0)
    rect(-n * s / 2, -n * s / 2, n * s / 2, n * s / 2, 2, 0, 4, z=3)
    return lambda i, j: ((i - (n - 1) / 2) * s, -(j - (n - 1) / 2) * s)


def reina(x, y, e=.1, c=7):
    poly([(x - .85 * e, y - .8 * e), (x + .85 * e, y - .8 * e), (x + 1.0 * e, y + .55 * e), (x + .5 * e, y - .05 * e), (x + .32 * e, y + .8 * e), (x, y), (x - .32 * e, y + .8 * e), (x - .5 * e, y - .05 * e), (x - 1.0 * e, y + .55 * e)], c, 1, 2, "#f4efe0", z=5)
    [dot(x + a * e, y + b * e, 0, 5.5, z=6) for a, b in ((-1.0, .62), (-.33, .9), (.33, .9), (1.0, .62))]


@d("problema-de-las-ocho-reinas")
def _():
    cam(1.02); P = tablero(); [reina(*P(i, j), .085) for i, j in enumerate((0, 4, 7, 5, 2, 6, 1, 3))]


@d("recorrido-del-caballo")
def _():
    cam(1.02); P = tablero(c1="#e9d3a6", c2="#7d5a3c"); M = ((1, 2), (2, 1), (-1, 2), (-2, 1), (1, -2), (2, -1), (-1, -2), (-2, -1)); v = {(0, 0)}; c = [(0, 0)]; lib = lambda p: [(p[0] + a, p[1] + b) for a, b in M if 0 <= p[0] + a < 8 and 0 <= p[1] + b < 8 and (p[0] + a, p[1] + b) not in v]
    while len(c) < 64:
        o = lib(c[-1])
        if not o: break
        q = min(o, key=lambda z: (len(lib(z)), -np.hypot(z[0] - 3.5, z[1] - 3.5))); v.add(q); c.append(q)
    for i, (a, b) in enumerate(zip(c, c[1:])): seg(P(*a), P(*b), c=7, w=5.5, z=4); seg(P(*a), P(*b), c=mix(1, 3, i / 63), w=3.2, z=4.1)
    [dot(*P(*q), 2, 6, e=7) for q in c]; dot(*P(*c[0]), 0, 15, e=7); dot(*P(*c[-1]), 1, 15, e=7)


@d("cubo-de-rubik")
def _():
    ver(38, 28, .82); r = np.random.default_rng(17); col3 = ("#e8413b", "#2f7de0", "#f8f4ea", "#ff9326", "#35b85a", "#ffd633"); poliedro(np.array(solidos(6)) * sqrt(3) * .72, ("#14161f",), borde="#14161f", rb=.02); g = .48
    for ax in range(3):
        for i in range(3):
            for j in range(3):
                o = np.zeros(3); o[ax] = .735; u, v = [k for k in range(3) if k != ax]; a = g * .43; P = []
                for du, dv in ((-a, -a), (a, -a), (a, a), (-a, a)): p = o.copy(); p[u] = (i - 1) * g + du; p[v] = (j - 1) * g + dv; P.append(p)
                cara(P, col3[ax] if (i, j) == (1, 1) else col3[int(r.integers(6))], 1, None, n=170)


@d("distancia-de-hamming")
def _():
    cam(1); A, B = "10110", "11100"; X = lin(-1.0, 1.0, 5); [(ficha(x, .36, a, 3 if a == b else 1, .19, 36), ficha(x, -.2, b, 3 if a == b else 1, .19, 36)) for x, a, b in zip(X, A, B)]; [arr((x, -.72), (x, -.46), 0, 5, hs=20) for x, a, b in zip(X, A, B) if a != b]; tx(1.38, .08, "2", 60, 0)


# ---------------------------------------------------------------- computación

@d("maquina-de-turing")
def _():
    cam(1); s = "011010011"; X = lin(-1.36, 1.36, 9); [(rect(x - .165, -.45, x + .165, -.1, 3 if i != 5 else 0, .9, 3, e=2), tx(x, -.275, q, 28, 7)) for i, (x, q) in enumerate(zip(X, s))]; x = X[5]; poly([(x - .15, .16), (x + .15, .16), (x, -.06)], 1, 1, 3, 2, z=5); rect(x - .34, .16, x + .34, .66, 1, .95, 4, e=2); tx(x, .41, "$q_3$", 36, 7); arr((x + .42, .41), (x + .85, .41), 2, 4, hs=18); arr((x - .42, .41), (x - .85, .41), 2, 4, hs=18)


@d("tesis-de-church-turing")
def _():
    cam(1); circ(-.95, .0, .4, 3, .4, 5); tx(-.95, 0, "$\\lambda$", 58); rect(.55, -.36, 1.35, .36, 0, .4, 5); [(rect(.63 + .165 * i, -.08, .63 + .165 * i + .15, .1, 2, .95, 0), tx(.705 + .165 * i, .01, q, 15, 7)) for i, q in enumerate("1011")]; poly([(.9, -.28), (1.0, -.28), (.95, -.12)], 1, 1, 0); tx(0, 0, "$\\equiv$", 60)


@d("calculo-lambda")
def _():
    cam(1.02); P = {"a": (0, .78), "b": (-.6, .25), "c": (.6, .25), "d": (-.6, -.3), "e": (-.92, -.8), "f": (-.28, -.8)}; [seg(P[a], P[b], c=2, w=4.5) for a, b in ("ab", "ac", "bd", "de", "df")]; arr((-.85, -.68), (-.82, .12), 1, 3, cv=-.4, hs=14); arr((-.35, -.68), (-.38, .12), 1, 3, cv=.4, hs=14); [nodo(*P[k], t, c, 48, 26) for k, t, c in (("a", "@", 0), ("b", "$\\lambda x$", 3), ("c", "$N$", 4), ("d", "@", 0), ("e", "$x$", 1), ("f", "$x$", 1))]


@d("automata-finito")
def _():
    cam(1.02); P = {0: (-1.0, 0), 1: (0, .42), 2: (1.0, 0)}; arr((-1.55, 0), (-1.22, 0), 2, 4.5, hs=18); dirig(P, [(0, 1, 0), (1, 2, 1)], r=.22, w=5, hs=20); arr((.82, -.16), (-.82, -.16), 3, 5, cv=-.3, hs=20); arc(0, .72, .17, -.7, pi + .7, 4, 5); arr((-.14, .62), (-.12, .58), 4, 5, hs=18); [circ(*p, .2, 3 if k < 2 else 0, .9, 4, e=2, z=5) for k, p in P.items()]; circ(1.0, 0, .155, 2, 0, 3, z=6); [tx(*p, f"$q_{k}$", 24, 7, z=9) for k, p in P.items()]; [tx(x, y, t, 24, c) for x, y, t, c in ((-.58, .36, "0", 0), (.6, .36, "1", 1), (0, -.62, "0", 3), (.28, .85, "0", 4))]


@d("clase-p")
def _():
    V(0, 10, 0, 10.5, (1, 1), (0, 0)); F(lambda x: .085 * x ** 2, w=6); F(lambda x: .5 * x, c=4, w=4); F(lambda x: .0082 * x ** 3, c=3, w=4); F(lambda x: 2 ** x * .03, c=1, w=3.5, s="--"); tx(5.6, 8.6, "$2^n$", 28, 1); tx(9.0, 8.6, "$n^2$", 28, 0); tx(9.2, 3.6, "$n$", 28, 4)


@d("clase-np")
def _():
    cam(1.04); r = np.random.default_rng(2); P = [[(0, .82)]]
    for n in range(5): w = 1.5 / 2 ** n; P.append([(x + s * w / 2 * 1.0, .82 - .34 * (n + 1)) for x, _y in P[-1] for s in (-1, 1)])
    c = [0, 1, 2, 5, 10, 21]; [seg(P[n][i // 2], P[n + 1][i], c=6, w=3 - .4 * n) for n in range(5) for i in range(len(P[n + 1]))]; [seg(P[n][c[n]], P[n + 1][c[n + 1]], c=0, w=7) for n in range(5)]; [dot(*p, 6, 8) for q in P for p in q]; [dot(*P[n][c[n]], 0, 15, e=2) for n in range(5)]; dot(*P[5][21], 4, 26, e=2); tx(P[5][21][0] + .0, P[5][21][1] - .0, "✓", 16, 7)


@d("p-versus-np")
def _():
    cam(1.02); conj(-.1, .0, 1.32, .88, 3, .3, 6); conj(-.62, -.18, .58, .5, 0, .65, 5); conj(.62, .1, .42, .46, 1, .6, 5); tx(-.62, -.18, "P", 70, 7, b=True); tx(.62, .1, "NPC", 32, 7, b=True); tx(-.1, .62, "NP", 44, 3, b=True); tx(1.38, -.55, "?", 80, 2)



# Legendary: máquinas que demuestran. Su dibujo es su logo (data/logos, de Wikimedia Commons).

def logo(nombre, alto, color=None, cy=0.0, grueso=0):
    from PIL import Image, ImageFilter
    im = Image.open(Path(__file__).resolve().parent.parent.parent / "data" / "logos" / f"{nombre}.png").convert("RGBA")
    if grueso:  # trazos finos: se engordan para que se vean en la carta pequeña
        im.putalpha(im.getchannel("A").filter(ImageFilter.MaxFilter(grueso)))
    a = np.asarray(im).astype(float) / 255
    if color is not None:
        a[..., :3] = rgb(color)
    ancho = alto * im.width / im.height
    img(a, (-ancho / 2, ancho / 2, cy - alto / 2, cy + alto / 2), z=4)


@d("claude")
def _():
    cam(1); logo("claude", 1.45)


@d("chatgpt")
def _():
    cam(1); logo("chatgpt", 1.4, 2)


@d("lean")
def _():
    cam(1); logo("lean", .8, 2, grueso=7)

@d("problema-np-completo")
def _():
    cam(1.04); nodo(0, 0, "SAT", 0, 80, 26); A = (("3SAT", 3), ("CLIQUE", 1), ("TSP", 4), ("COLOR", 5), ("SUMA", 2), ("SUDOKU", 3)); p = aro(6, .78, ex=1.45); [(arr(*lado((0, 0), q, .27), 2, 4, hs=16), rect(q[0] - .29, q[1] - .13, q[0] + .29, q[1] + .13, c, .95, 3, e=2, z=5), tx(*q, t, 14.5, 7, z=9, b=True)) for q, (t, c) in zip(p, A)]


@d("teorema-de-cook-levin")
def _():
    cam(1.02); s = .16; r = np.random.default_rng(1); [rect(-1.45 + i * s, .65 - j * s - s * .9, -1.45 + i * s + s * .9, .65 - j * s, 1 if i == 2 + (j * 3 % 5) // 2 else 3 if r.uniform() < .45 else 6, .9, 0) for i in range(7) for j in range(8)]; rect(-1.45 + 2 * s - .01, .65 - 4 * s - .01, -1.45 + 5 * s, .65 - 2 * s + .02, 0, 0, 5, z=5); flecha(-.2, .15, 0, 2); [tx(.92, y, t, 22, c) for y, t, c in ((.5, "$(x_1\\vee\\bar x_2\\vee x_3)$", 0), (.17, "$\\wedge\\,(\\bar x_1\\vee x_4\\vee x_2)$", 3), (-.16, "$\\wedge\\,(x_2\\vee\\bar x_3\\vee\\bar x_4)$", 4), (-.49, "$\\wedge\\,\\cdots$", 2))]


@d("teorema-de-la-jerarquia-temporal")
def _():
    cam(1.02); [conj(0, -.6 + h * .75, w, h * .98, c, .28, 4.5) for w, h, c in ((1.45, .9, 5), (1.12, .68, 1), (.8, .46, 0), (.45, .25, 4))]; [tx(0, y, t, 24, c) for y, t, c in ((-.4, "P", 4), (.02, "NP", 0), (.38, "PSPACE", 1), (.74, "EXP", 5))]


@d("indecidibilidad-del-problema-de-la-parada")
def _():
    cam(1.02); t = lin(.35, tau - .25, 200); ln(-.62 + .52 * cos(t), .52 * sin(t), 3, 9); arr((-.62 + .52 * cos(-.35), .52 * sin(-.35)), (-.62 + .52 * cos(-.2), .52 * sin(-.2)), 3, 9, hs=34); p = aro(8, .48, pi / 8, x=.75); poly(p, 1, .95, 5, 2); tx(.75, 0, "STOP", 32, 2, b=True); tx(-.62, 0, "?", 80, 0)


@d("conjunto-recursivamente-enumerable")
def _():
    cam(1); rect(-1.45, -.4, -.65, .4, 3, .6, 5, e=2); circ(-1.05, 0, .2, 2, 0, 5); [seg((-1.05 + .2 * cos(a), .2 * sin(a)), (-1.05 + .28 * cos(a), .28 * sin(a)), c=2, w=6) for a in np.arange(8) * tau / 8]; [nodo(x, .12 * sin(5 * x), str(v), CG[i], 40, 20) for i, (x, v) in enumerate(zip(lin(-.3, 1.35, 6), (3, 17, 8, 42, 5, 29)))]; arr((-.62, 0), (-.48, 0), 2, 4, hs=16)


@d("funcion-recursiva")
def _():
    cam(1.02); x, y, w, h = -1.45, -.88, 2.9, 1.76
    for k in range(11): rect(x, y, x + w, y + h, CG[k % 5], .3, 3.5, z=2 + .1 * k); tx(x + w * .13, y + h * .87, f"$f({10 - k})$" if k < 4 else "", max(6, 26 * .78 ** k), z=8); x += w * .2; y += h * .07; w *= .76; h *= .76


@d("funcion-de-ackermann")
def _():
    cam(1.02); M = [["1", "2", "3", "4", "5"], ["2", "3", "4", "5", "6"], ["3", "5", "7", "9", "11"], ["5", "13", "29", "61", "125"], ["13", "65533", "…", "…", "…"]]; mat(M, None, .36, 0, 0, lambda i, j, v: (3, 4, 5, 0, 1)[i], 20)
    L.ax.texts[-4].set_fontsize(15)


@d("castor-atareado")
def _():
    cam(1); T_ = {("A", 0): (1, 1, "B"), ("A", 1): (1, -1, "B"), ("B", 0): (1, -1, "A"), ("B", 1): (0, -1, "C"), ("C", 0): (1, 1, "H"), ("C", 1): (1, -1, "D"), ("D", 0): (1, 1, "D"), ("D", 1): (0, 1, "A")}; c = {}; p, q = 0, "A"; H = []
    while q != "H": H.append((dict(c), p)); w, m, n = T_[(q, c.get(p, 0))]; c[p] = w; p += m; q = n
    n = len(H); x0 = min(min(h[0], default=0) for h in H) - 2; x1 = max(max(h[0], default=0) for h in H) + 2; I = np.zeros((n, x1 - x0 + 1, 3)); I[:] = rgb(7)
    for k, (h, p) in enumerate(H):
        for a, v in h.items(): I[k, a - x0] = rgb(0) if v else rgb(7)
        I[k, p - x0] = rgb(1)
    img(I.transpose(1, 0, 2), (-1.5, 1.5, -.85, .85), smooth=False); rect(-1.5, -.85, 1.5, .85, 2, 0, 3.5)


@d("complejidad-de-kolmogorov")
def _():
    cam(1.02); r = np.random.default_rng(7); A = [(i % 2) for i in range(90)]; B = r.integers(0, 2, 90); [rect(x0 + .098 * (k % 10), .72 - .13 * (k // 10) - .11, x0 + .098 * (k % 10) + .088, .72 - .13 * (k // 10), (c if v else 7), .92, 0) for x0, V_, c in ((-1.25, A, 4), (.27, B, 1)) for k, v in enumerate(V_)]; rect(-.95, -.83, -.55, -.63, 4, .9, 2.5, e=2); rect(.27, -.83, 1.25, -.63, 1, .9, 2.5, e=2); tx(-.75, -.73, "45×01", 14, 7) ; tx(.76, -.73, "110100011010…", 14, 7)


@d("teorema-de-matiyasevich")
def _():
    cam(1); rect(-1.45, -.3, -.35, .3, 3, .75, 4, e=2); tx(-.9, 0, "$p(a,\\vec x)=0$", 23, 7); tx(0, 0, "$\\Leftrightarrow$", 46); rect(.38, -.42, 1.42, .42, 0, .3, 4); [(rect(.46 + .18 * i, -.05, .46 + .18 * i + .165, .17, 2, .95, 0), tx(.54 + .18 * i, .06, q, 18, 7)) for i, q in enumerate("10110")]; poly([(.83, -.33), (.97, -.33), (.9, -.1)], 1, 1, 0)


@d("teorema-de-rice")
def _():
    cam(1.02); rect(-.55, -.5, .55, .5, 7, 1, 6, e=2); tx(0, 0, "?", 100, 1); rect(-1.5, -.2, -.95, .2, 3, .85, 3, e=2); tx(-1.22, 0, "código", 18, 7); arr((-.92, 0), (-.6, 0), 2, 5, hs=18); [arr((.6, y * .4), (.95, y), 2, 4, hs=16) for y in (.4, -.4)]; tx(1.22, .42, "sí", 32, 4); tx(1.22, -.42, "no", 32, 1)


@d("asistente-de-demostracion")
def _():
    cam(1.02); rect(-1.35, -.8, 1.35, .8, "#10142c", 1, 4, 3); rect(-1.35, .62, 1.35, .8, 6, .9, 0); [dot(-1.25 + .11 * i, .71, c, 10) for i, c in enumerate((1, 0, 4))]; L_ = (("theorem", " suma_comm (a b : ℕ) :"), ("", "    a + b = b + a := by"), ("", "  induction b with"), ("", "  | zero => simp"), ("", "  | succ n ih => omega"))
    for k, (a, b) in enumerate(L_): tx(-1.2, .42 - .2 * k, (a + b), 17, (0, 2, 5, 3, 3)[k], ha="left")
    circ(1.05, -.5, .2, 4, .95, 3, e=2, z=7); seg((.95, -.5), (1.03, -.6), (1.17, -.38), c=7, w=7, z=8)


@d("teoria-de-tipos")
def _():
    cam(1.02); [conj(0, -.1 * k, 1.45 - .42 * k, .88 - .24 * k, c, .25, 4.5) for k, c in enumerate((5, 3, 0))]; tx(0, .62, "$\\mathcal{U}$", 36, 5); tx(0, .34, "$A$", 34, 3); tx(0, -.2, "$t:A$", 40)


# ---------------------------------------------------------------- lógica

def puerta(x, y, t, c, s=.3):
    rect(x - s, y - s * .7, x + s, y + s * .7, c, .9, 3, e=2, z=5)
    tx(x, y, t, 26, 7, z=9)


@d("modus-ponens")
def _():
    cam(1.02); puerta(-1.0, .42, "$p$", 3); puerta(.25, .42, "$p\\to q$", 0, .5); seg((-1.35, -.08), (1.1, -.08), c=2, w=5); puerta(-.1, -.52, "$q$", 4, .34)


@d("implicacion")
def _():
    cam(1); circ(-.85, 0, .42, 3, .85, 5, e=2); circ(.85, 0, .42, 0, .85, 5, e=2); tx(-.85, 0, "$p$", 54, 7); tx(.85, 0, "$q$", 54, 7); arr((-.36, 0), (.38, 0), 2, 8, hs=32)


@d("contrarreciproco")
def _():
    cam(1); [(circ(-.7, y, .25, a, .85, 4, e=2), circ(.7, y, .25, b, .85, 4, e=2), tx(-.7, y, t, 30, 7), tx(.7, y, u, 30, 7)) for y, t, u, a, b in ((.42, "$p$", "$q$", 3, 0), (-.42, "$\\neg p$", "$\\neg q$", 5, 1))]; arr((-.38, .42), (.38, .42), 2, 6, hs=24); arr((.38, -.42), (-.38, -.42), 2, 6, hs=24); tx(1.25, 0, "$\\equiv$", 44)


@d("tabla-de-verdad")
def _():
    cam(1.02); M = [["p", "q", "∧", "∨", "→"]] + [["V" if a else "F", "V" if b else "F", "V" if a and b else "F", "V" if a or b else "F", "V" if not a or b else "F"] for a in (1, 0) for b in (1, 0)]; mat(M, None, .35, cs=lambda i, j, v: 2 if i == 0 else 4 if v == "V" else 1, ts=26)


@d("tautologia")
def _():
    cam(1.02); mat([["V", "F", "V"], ["F", "V", "V"]], None, .56, 0, -.2, lambda i, j, v: 0 if j == 2 else 6, 40, al=.9); [tx((j - 1) * .56, .6, t, 25, c) for j, t, c in ((0, "$p$", 2), (1, "$\\neg p$", 2), (2, "$p\\vee\\neg p$", 0))]


@d("leyes-de-de-morgan")
def _():
    X, Y = pix(1); m = lambda x, s: np.hypot(X - x + s, Y) < .36
    for x, c in ((-.8, 3), (.8, 3)): A, B = m(x, .2), m(x, -.2); M = ~(A & B) & (np.abs(X - x) < .68) & (np.abs(Y) < .56); img(np.dstack([np.broadcast_to(rgb(c), X.shape + (3,)), M * .75]), z=1); rect(x - .68, -.56, x + .68, .56, 2, 0, 3.5); circ(x - .2, 0, .36, 2, 0, 3); circ(x + .2, 0, .36, 2, 0, 3)
    tx(0, 0, "=", 44); tx(-.8, -.78, "$\\overline{A\\cap B}$", 28); tx(.8, -.78, "$\\overline{A}\\cup\\overline{B}$", 28)


@d("ley-del-tercio-excluso")
def _():
    X, Y = pix(1); w = X < .12 * sin(5 * Y); C = np.where(w[..., None], rgb(2), rgb(7)); img(np.dstack([C, np.full(X.shape, .95)]), z=1); tx(-.8, 0, "$p$", 100, 7); tx(.82, 0, "$\\neg p$", 90, 2)


@d("logica-intuicionista")
def _():
    X, Y = pix(1); t = np.clip((X + .45) / .9, 0, 1); t = t * t * (3 - 2 * t); C = rgb(2) * (1 - t[..., None]) + rgb(7) * t[..., None]; img(np.dstack([C, np.full(X.shape, .95)]), z=1); tx(-.95, 0, "$p$", 90, 7); tx(.98, 0, "$\\neg p$", 80, 2); tx(0, 0, "?", 100, 1)


@d("principio-de-explosion")
def _():
    cam(1.02); r = np.random.default_rng(1); a = np.arange(24) * tau / 24; P = [((.95 if i % 2 else .42) * cos(t) * 1.45, (.95 if i % 2 else .42) * sin(t)) for i, t in enumerate(a)]; poly(P, 0, .9, 5, 1); P = [(.62 * x, .62 * y) for x, y in P]; poly(P, 1, .95, 3, 0); tx(0, 0, "$p\\wedge\\neg p$", 34, 2)


@d("reduccion-al-absurdo")
def _():
    cam(1.04); P = [(-1.05, .5), (-.1, .62), (.75, .25), (.55, -.5), (-.5, -.55)]; dirig(P, [(0, 1), (1, 2), (2, 3), (3, 4)], 2, 5, .2, 20); [nodo(*p, t, c, 52, 24) for p, t, c in zip(P, ("$\\neg p$", "$a$", "$b$", "$c$", "$\\bot$"), (1, 3, 3, 3, 7))]; tx(*P[4], "$\\bot$", 30, 1); seg((-1.32, .22), (-.78, .78), c=2, w=9, z=9); tx(1.3, -.5, "$p$", 60, 0)


@d("principio-de-induccion", "induccion-transfinita")
def _():
    cam(1.02); seg((-1.6, -.55), (1.6, -.55), c=2, w=3)
    for k in range(10): x = -1.3 + .29 * k; a = np.radians(max(0, 62 - 14 * k)); R = np.array([[cos(a), sin(a)], [-sin(a), cos(a)]]); q = np.array([(0, 0), (.085, 0), (.085, .75), (0, .75)]) - (.085, 0); poly(q @ R.T + (x + .085, -.55), CG[k % 5], .95, 2.5, 2, z=5 - .1 * k)


@d("induccion-transfinita")
def _():
    cam(1.02); seg((-1.6, -.55), (1.6, -.55), c=2, w=3)
    for b in range(4):
        for k in range(14): x = -1.45 + .75 * (b + 1 - .78 ** k); h = .95 * .8 ** 0 * (1 - .035 * k); w = .75 * .22 * .78 ** k * .55; poly([(x, -.55), (x + w, -.55), (x + w, -.55 + h * (1 - .0 * b)), (x, -.55 + h)], CG[b], .95, max(.4, 2 * .78 ** k), 2)
    [tx(-1.45 + .75 * b, -.74, t, 22, CG[b]) for b, t in enumerate(("0", "$\\omega$", "$\\omega2$", "$\\omega3$"))]


@d("cuantificadores")
def _():
    cam(1); tx(-.75, .0, "$\\forall$", 130, 0); tx(.75, .0, "$\\exists$", 130, 3)


@d("axioma")
def _():
    cam(1.02); P = {(0, 0): (0, -.72)}; rect(-.5, -.9, .5, -.55, 0, .95, 4, e=2); X = [(-.75, 0), (0, 0), (.75, 0)]; Y = [(-1.1, .62), (-.4, .62), (.35, .62), (1.05, .62)]; [arr((x * .4, -.53), (x * .95, -.17), 2, 4, hs=16) for x, _y in X]; [rect(x - .22, -.14, x + .22, .16, 3, .9, 3, e=2) for x, _y in X]; [arr((X[a][0], .18), (Y[b][0], .47), 2, 3.2, hs=14) for a, b in ((0, 0), (0, 1), (1, 1), (1, 2), (2, 2), (2, 3))]; [rect(x - .2, .49, x + .2, .77, 4, .9, 3, e=2) for x, _y in Y]; tx(0, -.725, "axioma", 24, 7)


@d("demostracion")
def _():
    cam(1.03); P = [(-1.15, .6), (-1.15, -.05), (-.2, .28), (-.2, -.5), (.65, -.1)]; dirig(P, [(0, 2), (1, 2), (1, 3), (2, 4), (3, 4)], 2, 4.5, .16, 18); [nodo(*p, t, c, 46, 24) for p, t, c in zip(P, ("$a$", "$b$", "$c$", "$d$", "$e$"), (3, 3, 4, 4, 0))]; rect(1.05, -.3, 1.42, .07, 2, 1, 0)


@d("contraejemplo")
def _():
    cam(1); r = np.random.default_rng(9); K = (4, 2)
    for i in range(7):
        for j in range(4):
            x, y = -1.2 + .4 * i, .62 - .42 * j; b = (i, j) == K; c = 7 if b else 2; conj(x, y, .13, .085, c, 1, 2.5 if b else 1.2); circ(x + .11, y + .075, .058, c, 1, 2 if b else 1); poly([(x - .1, y + .03), (x - .2, y + .09), (x - .12, y - .04)], c, 1, 0); poly([(x + .16, y + .085), (x + .21, y + .07), (x + .16, y + .055)], 0, 1, 0, z=5); dot(x + .12, y + .085, 1 if b else 7, 2.5); circ(x, y, .25, 1, 0, 5) if b else None


@d("paradoja-del-mentiroso")
def _():
    cam(1); a = lin(0, tau, 300); [arr((-.62 * s, .48 * s), (.62 * s, .48 * s), c, 6, cv=-.35, hs=26) for s, c in ((1, 0), (-1, 1))]; puerta(-.95, 0, "L", 3, .4); puerta(.95, 0, "$\\neg$ L", 5, .4); tx(0, 0, "?", 60)


@d("teorema-de-indefinibilidad-de-tarski")
def _():
    cam(1.02); conj(0, -.05, 1.3, .8, 3, .25, 4.5); conj(-.25, -.12, .62, .45, 4, .5, 4); tx(-.25, -.12, "$\\mathcal{L}$", 46); circ(.95, .55, .24, 1, .95, 4, e=2); tx(.95, .55, "V", 34, 7, b=True); [arr((.72, .42), (.35, .12), 1, 4, hs=18)]; seg((.4, .42), (.68, .1), c=2, w=7, z=8)


@d("paradoja-de-russell")
def _():
    cam(1.04); [conj(0, 0, 1.4 * .7 ** k, .9 * .7 ** k, (3, 0, 1)[k % 3], .16, 5 * .86 ** k) for k in range(9)]; arr((1.05, -.62), (.35, -.12), 2, 5, cv=-.5, hs=22); tx(1.35, .72, "$R$", 40); tx(0, 0, "?", 34)


@d("teoremas-de-incompletitud-de-godel")
def _():
    cam(1.02); r = np.random.default_rng(3); conj(0, 0, 1.45, .92, 3, .2, 5); X, Y = -.15, -.05; a = lin(0, tau, 60)[:-1]; q = .78 + .1 * sin(5 * a) + .06 * cos(9 * a); poly(np.c_[X + 1.2 * q * cos(a), Y + .78 * q * sin(a)], 4, .45, 4.5); n = [(X + 1.0 * u * cos(t), Y + .6 * u * sin(t)) for u, t in ((0, 0), (.45, .3), (.5, 1.9), (.5, 3.6), (.5, 5.2), (.85, 1.1), (.85, 2.7), (.82, 4.4), (.82, 5.9))]; [seg(n[0], n[i], c=2, w=2.5) for i in range(1, 5)]; [seg(n[a], n[b], c=2, w=2.5) for a, b in ((1, 5), (2, 6), (3, 7), (4, 8), (1, 8))]; [dot(*p, 2, 11) for p in n]; dot(1.17, .33, 0, 46, e=2); tx(1.17, .33, "$G$", 28, 7)


@d("teorema-de-completitud-de-godel")
def _():
    cam(1); circ(-.8, 0, .5, 3, .5, 5); circ(.8, 0, .5, 0, .5, 5); tx(-.8, 0, "$\\models$", 66); tx(.8, 0, "$\\vdash$", 66); arr((-.28, .14), (.28, .14), 2, 5.5, hs=22); arr((.28, -.14), (-.28, -.14), 2, 5.5, hs=22)


@d("teorema-de-deduccion")
def _():
    cam(1.02); rect(-1.4, .12, 1.4, .72, 3, .25, 4); rect(-1.4, -.72, 1.4, -.12, 0, .25, 4); tx(0, .42, "$\\Gamma,\\ \\varphi\\ \\vdash\\ \\psi$", 44); tx(0, -.42, "$\\Gamma\\ \\vdash\\ \\varphi\\to\\psi$", 44)


@d("teorema-de-compacidad")
def _():
    cam(1.02); r = np.random.default_rng(6); n = 40; P = np.c_[1.4 * np.sqrt(r.uniform(0, 1, n)) * cos(r.uniform(0, tau, n)), .88 * np.sqrt(r.uniform(0, 1, n)) * sin(r.uniform(0, tau, n))]; conj(0, 0, 1.5, .95, 3, .15, 4); [tx(*p, "$\\varphi$", 20, 6, a=.8) for p in P if np.hypot(*(p - (.1, .05)) / (1, .8)) > .5]; conj(.1, .05, .5, .4, 1, .45, 5); [tx(.1 + x, .05 + y, f"$\\varphi_{i}$", 26) for i, (x, y) in enumerate(((-.22, .12), (.2, .12), (0, -.18)), 1)]


@d("teorema-de-lowenheim-skolem")
def _():
    cam(1.02); conj(0, 0, 1.45, .92, 3, .4, 4.5); r = np.random.default_rng(1); [dot(1.35 * sqrt(u) * cos(t), .85 * sqrt(u) * sin(t), 3, 3, a=.7) for u, t in zip(r.uniform(0, 1, 900), r.uniform(0, tau, 900))]; conj(-.1, -.1, .85, .48, 7, .75, 4); [dot(-.75 + .16 * i, -.1 + .17 * j, 0, 13) for i in range(9) for j in (-1, 0, 1) if ((-.65 + .16 * i) / .78) ** 2 + (.17 * j / .42) ** 2 < 1]; tx(1.0, .58, "$\\mathcal{M}$", 36)


@d("modelo")
def _():
    cam(1.02); [tx(-.95, y, t, 26, 3) for y, t in ((.5, "$\\forall x\\,\\exists y\\,R(x,y)$"), (.05, "$\\forall x\\,\\neg R(x,x)$"))]; tx(-.95, -.5, "$\\mathcal{M}\\models\\varphi$", 36, 0); conj(.85, 0, .6, .85, 4, .2, 4.5); p = aro(5, .45, x=.85); dirig(p, [(i, (i + 1) % 5) for i in range(5)], 2, 4, .09, 16); [dot(*q, 0, 20, e=2) for q in p]


@d("logica-de-primer-orden")
def _():
    cam(1.03); P = {"A": (0, .8), "i": (0, .35), "P": (-.6, -.12), "E": (.6, -.12), "x": (-.6, -.62), "R": (.6, -.5), "a": (.28, -.87), "b": (.92, -.87)}; [seg(P[a], P[b], c=2, w=4) for a, b in ("Ai", "iP", "iE", "Px", "ER", "Ra", "Rb")]; [nodo(*P[k], t, c, 46, 23) for k, t, c in (("A", "$\\forall x$", 0), ("i", "$\\to$", 2), ("P", "$P$", 3), ("E", "$\\exists y$", 0), ("R", "$R$", 3))]; [nodo(*P[k], t, 1, 34, 20) for k, t in (("x", "$x$"), ("a", "$x$"), ("b", "$y$"))]


@d("numero-de-godel")
def _():
    cam(1); X = lin(-1.0, 1.0, 4); [(ficha(x, .5, s, c, .2, 32), arr((x, .25), (x, -.02), 2, 4, hs=16), tx(x, -.22, f"${p}^{{{e}}}$", 38, c)) for x, s, c, p, e in zip(X, ("$\\forall$", "$x$", "$=$", "$0$"), (0, 3, 1, 4), (2, 3, 5, 7), (9, 13, 5, 6))]; [tx((a + b) / 2, -.24, "$\\cdot$", 40) for a, b in zip(X, X[1:])]; seg((-1.2, -.45), (1.2, -.45), c=2, w=3); tx(0, -.68, "$2^9\\,3^{13}\\,5^5\\,7^6$", 34, 0)


# ---------------------------------------------------------------- conjuntos

def frut(x, y, k, s=1):
    """Pequeñas figuras distintas para los elementos de un conjunto."""
    c = CG[k % 6]
    f = (lambda: circ(x, y, .12 * s, c, 1, 2.5, e=2, z=5), lambda: poly(aro(3, .15 * s, x=x, y=y), c, 1, 2.5, 2, z=5), lambda: poly(aro(4, .15 * s, pi / 4, x, y), c, 1, 2.5, 2, z=5), lambda: poly([(x + (.16 if i % 2 == 0 else .07) * s * cos(pi / 2 + i * pi / 5), y + (.16 if i % 2 == 0 else .07) * s * sin(pi / 2 + i * pi / 5)) for i in range(10)], c, 1, 2.5, 2, z=5), lambda: poly(aro(6, .14 * s, x=x, y=y), c, 1, 2.5, 2, z=5), lambda: poly(aro(5, .14 * s, x=x, y=y), c, 1, 2.5, 2, z=5))
    f[k % 6]()


@d("conjunto")
def _():
    cam(1); conj(0, 0, 1.3, .82, 3, .22, 5.5); [frut(x, y, k, 1.35) for k, (x, y) in enumerate(((-.7, .3), (0, .5), (.7, .28), (-.5, -.4), (.1, -.1), (.65, -.42)))]


@d("conjunto-vacio")
def _():
    cam(1.02); ln(.62 * cos(T), .62 * sin(T), 0, 17); seg((-.62, -.82), (.62, .82), c=0, w=17)


@d("subconjunto")
def _():
    cam(1); conj(0, 0, 1.35, .88, 3, .22, 5); conj(-.3, -.1, .68, .5, 0, .5, 5); tx(-.3, -.1, "$A$", 50); tx(.85, .3, "$B$", 46, 3)


@d("complementario")
def _():
    X, Y = pix(1); m = (np.abs(X) < 1.35) & (np.abs(Y) < .8) & ((X / .62) ** 2 + (Y / .5) ** 2 > 1); img(np.dstack([np.broadcast_to(rgb(0), X.shape + (3,)), m * .75]), z=1); rect(-1.35, -.8, 1.35, .8, 2, 0, 5); ln(.62 * cos(T), .5 * sin(T), 2, 5); tx(0, 0, "$A$", 50); tx(1.0, .5, "$A^c$", 38, 7)


@d("union-e-interseccion")
def _():
    X, Y = pix(1)
    for x, f, c in ((-.8, np.logical_or, 3), (.8, np.logical_and, 0)): A, B = np.hypot(X - x + .22, Y - .08) < .42, np.hypot(X - x - .22, Y - .08) < .42; img(np.dstack([np.broadcast_to(rgb(c), X.shape + (3,)), f(A, B) * .85]), z=1); circ(x - .22, .08, .42, 2, 0, 4.5); circ(x + .22, .08, .42, 2, 0, 4.5); tx(x, -.66, "$A\\cup B$" if x < 0 else "$A\\cap B$", 34, c)


@d("diagrama-de-venn")
def _():
    X, Y = pix(1); P = [(-.36, .22), (.36, .22), (0, -.36)]; C = np.zeros(X.shape + (3,)); n = np.zeros(X.shape)
    for (x, y), c in zip(P, (1, 3, 0)): m = np.hypot(X - x, Y - y) < .58; C += m[..., None] * np.array(rgb(c)); n += m
    C = C / np.maximum(n, 1)[..., None]; C[n == 3] = rgb(2); img(np.dstack([C, (n > 0) * .88]), z=1); [circ(x, y, .58, 2, 0, 4) for x, y in P]


@d("distributividad-de-conjuntos")
def _():
    venn(lambda a, b, c: a & (b | c), 3, c=0, r=.55, et=None)


@d("producto-cartesiano")
def _():
    cam(1.02, 0, .12); [(frut(-.35 + .42 * i, .05 + .42 * j - .35, i, .75), circ(-.35 + .42 * i, .05 + .42 * j - .35, .185, (3, 1, 4)[j], .2, 3)) for i in range(4) for j in range(3)]; [frut(-.35 + .42 * i, .88, i, .85) for i in range(4)]; [circ(-.9, .05 + .42 * j - .35, .12, (3, 1, 4)[j], .9, 3) for j in range(3)]; seg((-1.1, .67), (1.15, .67), c=2, w=3); seg((-.64, -.6), (-.64, .95), c=2, w=3)


@d("relacion-de-equivalencia")
def _():
    cam(1.02); G = [((-.95, .25), 4, 0), ((.1, -.2), 5, 3), ((1.1, .3), 3, 1)]
    for (x, y), n, c in G: p = aro(n, .3, x=x, y=y); circ(x, y, .45, c, .18, 3.5); [seg(a, b, c=c, w=3) for a, b in combinations(p, 2)]; [dot(*q, c, 17, e=2) for q in p]


@d("particion-de-un-conjunto")
def _():
    X, Y = pix(1); m = (X / 1.4) ** 2 + (Y / .86) ** 2 < 1; p = A2((-.8, .3), (-.1, .5), (.75, .35), (-.5, -.45), (.35, -.35), (1.0, -.3)); Q = np.stack([np.hypot(X - a + .05 * sin(8 * Y), Y - b + .05 * sin(7 * X)) for a, b in p]); o = np.sort(Q, 0); C = np.array([rgb(c) for c in CG[:6]])[Q.argmin(0)] * .92; C[(o[1] - o[0]) < .025] = rgb(7); img(np.dstack([C, m * 1.0]), z=1); ln(1.4 * cos(T), .86 * sin(T), 2, 5)


@d("conjunto-cociente")
def _():
    cam(1); conj(-.65, 0, .85, .8, 2, .08, 4); Y = (.45, 0, -.45); [(conj(-.65, y, .58, .17, c, .4, 3), [dot(-.65 + dx, y, c, 15, e=2) for dx in (-.3, 0, .3)], arr((.02, y), (.82, y), c, 4.5, hs=18), dot(1.1, y, c, 40, e=2)) for y, c in zip(Y, (0, 1, 3))]


@d("relacion-de-orden")
def _():
    cam(1.02); H = lin(.25, 1.45, 6); [rect(-1.3 + .44 * i, -.75, -1.3 + .44 * i + .36, -.75 + h, CG[i], .9, 2.5, e=2) for i, h in enumerate(H)]; arr((-1.2, .05), (.7, .88), 2, 4.5, hs=20)


@d("conjunto-parcialmente-ordenado")
def _():
    cam(1.04); P, E = bool_(3, y0=-.85, dy=.57, esc=.8); [arr(*lado(P[a], P[b], .13), 3, 4, hs=16) for a, b in E]; [dot(*p, 0 if len(s) in (0, 3) else 1 if len(s) == 1 else 4, 30, e=2) for s, p in P.items()]


@d("reticulo")
def _():
    cam(1.04); P = {(i, j): ((j - i) * .38, -.86 + (i + j) * .29) for i in range(4) for j in range(4)}; [seg(P[a], P[b], c=3, w=3) for a in P for b in P if (b[0] - a[0], b[1] - a[1]) in ((1, 0), (0, 1))]; [dot(*p, 2, 15, e=7) for p in P.values()]; a, b = (2, 1), (1, 2); [dot(*P[k], c, 30, e=2) for k, c in ((a, 1), (b, 1), ((2, 2), 0), ((1, 1), 4))]; tx(1.28, .6, "$a\\vee b$", 30, 0); tx(1.28, -.6, "$a\\wedge b$", 30, 4)


@d("algebra-de-boole")
def _():
    cam(1.02)
    def y_(x, y, c): q = lin(-pi / 2, pi / 2, 60); poly(np.r_[[(x - .22, y - .22)], np.c_[x + .22 * cos(q), y + .22 * sin(q)], [(x - .22, y + .22)]], c, .95, 4, 2, z=5)
    def o_(x, y, c): q = lin(-1, 1, 60); poly(np.r_[np.c_[x - .24 + .1 * (1 - q * q), y + .22 * q], np.c_[x + .28 - .3 * q[::-1] ** 2 * 1.0 - .12 * np.abs(q[::-1]), y + .22 * q[::-1]]], c, .95, 4, 2, z=5)
    seg((-1.5, .6), (-.8, .6), c=3, w=5); seg((-1.5, .36), (-.8, .36), c=0, w=5); seg((-1.5, -.6), (-.8, -.6), c=3, w=5); seg((-1.5, -.36), (-.8, -.36), c=0, w=5); seg((-.3, .48), (.1, .48), (.1, .12), (.4, .12), c=4, w=5); seg((-.3, -.48), (.1, -.48), (.1, -.12), (.4, -.12), c=1, w=5); seg((.8, 0), (1.5, 0), c=2, w=5); y_(-.6, .48, 4); o_(-.6, -.48, 1); y_(.6, 0, 5); dot(1.4, 0, 0, 22, e=2)


@d("topos")
def _():
    cam(1.02); diag({"U": (-.85, .6), "1": (.85, .6), "X": (-.85, -.6), "\\Omega": (.85, -.6)}, [("U", "1", "!", 2), ("U", "X", "", 3), ("X", "\\Omega", "\\chi_U", 0, 0, -.2), ("1", "\\Omega", "\\top", 1, .2, 0)], 46, 32, w=5.5, r=.22); seg((-.62, .28), (-.45, .28), (-.45, .42), c=2, w=3.5)


# ---------------------------------------------------------------- infinito

@d("infinito")
def _():
    cam(1.0); t = lin(0, tau, 700); r = 1.28; X, Y = r * cos(t) / (1 + sin(t) ** 2), r * 1.35 * sin(t) * cos(t) / (1 + sin(t) ** 2); [ln(X, Y, c, w, a) for c, w, a in ((0, 30, .18), (0, 19, 1), (2, 4, .85))]


@d("aleph-cero")
def _():
    cam(1.04); tx(-.25, .02, "$\\aleph_0$", 190, 0)


@d("conjunto-numerable")
def _():
    cam(1.02); s = .33; n = 6; o = (-.83, .82); P = lambda i, j: (o[0] + j * s, o[1] - i * s); K = [(i, k - i) if k % 2 == 0 else (k - i, i) for k in range(2 * n - 1) for i in range(k, -1, -1) if max(i, k - i) < n]; ln(*zip(*[P(*k) for k in K]), 0, 4.5); [(dot(*P(i, j), 3, 33, e=2), tx(*P(i, j), f"$\\frac{{{j + 1}}}{{{i + 1}}}$", 18, 7)) for i in range(n) for j in range(n)]


@d("argumento-diagonal-de-cantor")
def _():
    cam(1.02); r = np.random.default_rng(5); M = r.integers(0, 2, (6, 8)); mat(M, None, .235, 0, .22, lambda i, j, v: 0 if i == j else 6, 20, al=.85); D_ = [1 - M[i, i] for i in range(6)]; [ficha(-.8225 + .235 * i, -.78, str(v), 1, .105, 20) for i, v in enumerate(D_)]; [arr((-.8225 + .235 * i, .22 + .705 - .1175 - .235 * i - .14), (-.8225 + .235 * i, -.66), 1, 2, hs=10, a=.7) for i in range(6)]


@d("teorema-de-cantor")
def _():
    cam(1.02); conj(-1.0, 0, .34, .78, 3, .3, 4.5); conj(.65, 0, .85, .88, 0, .25, 4.5); Y = (.5, 0, -.5); Q = {(): (.25, .5), (0,): (.75, .62), (1,): (.2, .0), (2,): (.65, .12), (0, 1): (1.12, .28), (1, 2): (1.1, -.22), (0, 2): (.35, -.45), (0, 1, 2): (.85, -.62)}; [arr((-.88, y), A2(*Q[s]) - (.17, 0), 2, 3, hs=13, a=.8) for y, s in zip(Y, ((), (1,), (0, 2)))]; [dot(-1.0, y, (1, 4, 5)[i], 22, e=2) for i, y in enumerate(Y)]; [(circ(*p, .15, 2, .12, 2), [dot(p[0] + (i - (len(s) - 1) / 2) * .09, p[1], (1, 4, 5)[q], 11) for i, q in enumerate(s)]) for s, p in Q.items()]


@d("hipotesis-del-continuo")
def _():
    cam(1); conj(-.95, 0, .42, .42, 3, .5, 4.5); conj(.9, 0, .62, .82, 0, .5, 4.5); tx(-.95, 0, "$\\aleph_0$", 44); tx(.9, 0, "$2^{\\aleph_0}$", 50); tx(0, 0, "?", 80, 1); circ(0, 0, .3, 1, 0, 3, a=.9); L.ax.patches[-1].set_linestyle("--")


@d("independencia-de-la-hipotesis-del-continuo")
def _():
    cam(1.02); P = [(0, -.75), (0, -.25), (-.85, .45), (.85, .45)]; [arr(*lado(P[a], P[b], .14), c, 6, hs=22) for a, b, c in ((0, 1, 2), (1, 2, 4), (1, 3, 1))]; nodo(*P[1], "ZFC", 0, 76, 26); nodo(*P[2], "HC", 4, 70, 28); nodo(*P[3], "¬HC", 1, 70, 26); dot(*P[0], 2, 14)


@d("hotel-de-hilbert")
def _():
    cam(1.02); X = -1.4; w = .5
    for k in range(9): s = .84 ** k; h = 1.15 * s; rect(X, -.6, X + w * s * .92, -.6 + h, "#a9502f", .95, 2.5, e=2); rect(X + w * s * .22, -.6, X + w * s * .7, -.6 + h * .62, 0, .95, 1.5, e=7); tx(X + w * s * .46, -.6 + h * .8, str(k + 1), 22 * s, 2); dot(X + w * s * .62, -.6 + h * .3, 7, 4 * s); (arr((X + w * s * .46, -.45 + h + .02), (X + w * s * .92 + w * s * .84 * .4, -.45 + h * .93), 4, 3.5 * s, cv=-.5, hs=15 * s) if k < 7 else None); X += w * s
    seg((-1.6, -.6), (1.6, -.6), c=2, w=3)


@d("numero-cardinal")
def _():
    cam(1); A, B = [(-.85, y) for y in (.6, .2, -.2, -.6)], [(.85, y) for y in (.6, .2, -.2, -.6)]; conj(-.85, 0, .4, .88, 3, .2, 4); conj(.85, 0, .4, .88, 0, .2, 4); [arr((a[0] + .16, a[1]), (b[0] - .16, b[1]), 2, 3.5, hs=14) for a, b in zip(A, B)]; [arr((b[0] - .16, b[1]), (a[0] + .16, a[1]), 2, 3.5, hs=14) for a, b in zip(A, B)]; [frut(*a, k, .9) for k, a in enumerate(A)]; [circ(*b, .11, CG[k + 1], 1, 2.5, e=2, z=5) for k, b in enumerate(B)]


@d("numero-ordinal")
def _():
    cam(1.04); t = []
    for b in range(5):
        for k in range(40): f = b + 1 - .86 ** k; a = pi / 2 - tau * f / 1.6; r = .8 * (1 - f / 5.6) ** 1.0; t.append((r * cos(a) * 1.15, r * sin(a), b, k))
    [seg((x, y), (x * (1 + (.2 if k == 0 else .11 * .95 ** k)), y * (1 + (.2 if k == 0 else .11 * .95 ** k))), c=CG[b], w=6 if k == 0 else max(1, 3.6 * .93 ** k)) for x, y, b, k in t]


@d("cardinal-inaccesible")
def _():
    cam(1.02); P = [(-1.5 + .15 * k, -.78 + 1.5 * (1 - .86 ** k) * .95) for k in range(21)]
    for k, (a, b) in enumerate(zip(P, P[1:])): rect(a[0], -.95, b[0] - .01, a[1], CG[(k // 4) % 5], .75, 0)
    seg((-1.6, .78), (1.6, .78), c=0, w=6); tx(1.35, .93 - .02, "$\\kappa$", 34, 0)


@d("teorema-de-goodstein")
def _():
    cam(1.02); t = lin(0, 1, 500); seg((-1.45, -.72), (1.5, -.72), c=2, w=3); seg((-1.45, -.72), (-1.45, .85), c=2, w=3); y = np.where(t < .12, exp(t * 26) / exp(.12 * 26), np.where(t < .7, 1, 1 - ((t - .7) / .3) ** 1.0)); n = 46; X = lin(-1.4, 1.4, n); h = np.interp(lin(0, 1, n), t, y); [rect(x - .025, -.72, x + .025, -.72 + 1.4 * v, rampa(np.array([i / n]), (3, 5, 1, 0))[0], .92, 0) for i, (x, v) in enumerate(zip(X, h))]; dot(1.43, -.72, 4, 19, e=2)


@d("numeros-hiperreales")
def _():
    cam(1.02); arr((-1.55, -.45), (1.55, -.45), 2, 4, hs=20); [(seg((x, -.52), (x, -.38), c=2, w=3), tx(x, -.7, t, 22)) for x, t in ((-1.0, "−1"), (0, "0"), (1.0, "1"))]; circ(0, -.45, .09, 0, 0, 3); circ(0, .38, .5, 0, .18, 5); [seg((s * .085, -.42), (s * .46, .18), c=0, w=2.5, s="--") for s in (1, -1)]; seg((-.48, .38), (.48, .38), c=2, w=3); [(dot(x, .38, c, 13), tx(x, .55, t, 20, c)) for x, t, c in ((-.31, "$-\\varepsilon$", 1), (0, "0", 2), (.31, "$\\varepsilon$", 4))]


@d("forcing")
def _():
    cam(1.04); conj(0, -.1, 1.45, .82, 1, .2, 5); conj(0, -.35, .95, .5, 3, .55, 5); tx(0, -.35, "$M$", 50); tx(.0, .42, "$M[G]$", 40, 1); p = [(-1.1, -.62), (-1.15, -.2), (-.98, .15), (-1.02, .45), (-.8, .78)]; ln(*zip(*p), 0, 5); [dot(*q, 0, 13, e=2) for q in p]; tx(-.6, .85, "$G$", 32, 0)


@d("ultrafiltro")
def _():
    cam(1.04); [(conj(0, 0, 1.45 - .16 * k, .95 - .105 * k, 3, .04, 2)) for k in range(3)]; [(conj(.35 + dx, .1 + dy, rx, ry, CG[i % 5], .22, 3.5)) for i, (dx, dy, rx, ry) in enumerate(((-.2, .0, .75, .5), (.12, -.1, .62, .55), (.0, .15, .5, .42), (-.1, -.05, .45, .3), (.05, 0, .25, .2)))]; dot(.36, .12, 2, 17, e=7); conj(-.95, -.25, .3, .3, 6, .2, 3)


@d("paradoja-de-banach-tarski")
def _():
    ver(90, 18, .53); esf(.75, 0, (2.1, 0, 0), malla=(14, 8)); [esf(.75, c, (x, 0, 0), malla=(14, 8)) for x, c in ((-.35, 3), (-2.05, 1))]; tx((p3(-.35, 0, 0)[0] + p3(2.1, 0, 0)[0]) / 2, 0, "=", 54)


@d("axioma-de-eleccion")
def _():
    cam(1); X = lin(-1.15, 1.15, 5); r = np.random.default_rng(4)
    for i, x in enumerate(X): poly([(x - .2, .1), (x + .2, .1), (x + .16, -.7), (x - .16, -.7)], 6, .5, 4, 2); P = [(x + dx, y) for dx, y in ((-.08, -.55), (.08, -.52), (-.02, -.32), (.1, -.22), (-.1, -.12))]; [dot(*p, CG[i], 13) for p in P[:4]]; arr((x, -.02), (x, .4), 2, 4, hs=16); dot(x, .58, CG[i], 30, e=2)


@d("axiomas-zfc")
def _():
    cam(1.02)
    def v(x, y, r, n):
        circ(x, y, r, CG[n], .35, 4.5 if r > .3 else 3)
        if n == 1: v(x, y, r * .45, 0)
        if n == 2: v(x - r * .42, y, r * .3, 0); v(x + r * .35, y, r * .45, 1)
        if n == 3: v(x - r * .62, y + r * .1, r * .16, 0); v(x - r * .18, y - r * .45, r * .27, 1); v(x + r * .36, y + r * .16, r * .5, 2)
    v(0, 0, .93, 3)


@d("axiomas-de-peano")
def _():
    cam(1); n = 7; X = lin(-1.3, 1.1, n); [arr((a + .13, 0), (b - .13, 0), 0, 5, hs=18) for a, b in zip(X, X[1:])]; arr((X[-1] + .13, 0), (1.5, 0), 0, 5, hs=18); [nodo(x, 0, str(i), 1 if i == 0 else 3, 50, 26) for i, x in enumerate(X)]; tx(0, .42, "$S$", 36, 0)


@d("buen-orden-de-los-naturales")
def _():
    cam(1); X = lin(-1.4, 1.4, 12); S_ = (3, 5, 6, 9, 11); seg((-1.55, 0), (1.55, 0), c=2, w=2.5); [nodo(x, 0, str(i), (0 if i == 3 else 3) if i in S_ else 6, 40 if i in S_ else 26, 20 if i in S_ else 14) for i, x in enumerate(X)]; arr((X[3], .62), (X[3], .2), 0, 6, hs=24); tx(X[3], .78, "mín", 28, 0)


@d("teorema-de-zermelo-del-buen-orden")
def _():
    cam(1.02); r = np.random.default_rng(10); P = np.c_[r.uniform(-1.35, 1.35, 9), r.uniform(.15, .8, 9)]; o = np.argsort(P[:, 0] * .3 + r.uniform(-1, 1, 9)); X = lin(-1.3, 1.3, 9); [arr(P[i] - (0, .08), (X[k], -.42), 6, 2.2, hs=12) for k, i in enumerate(o)]; [frut(*P[i], i, .8) for i in range(9)]; seg((-1.45, -.55), (1.45, -.55), c=2, w=2) ; [frut(X[k], -.55, i, .8) for k, i in enumerate(o)]; [tx(X[k], -.82, str(k), 18) for k in range(9)]


@d("lema-de-zorn")
def _():
    cam(1.04); P = {0: (0, -.85), 1: (-.55, -.4), 2: (.5, -.4), 3: (-1.0, .1), 4: (-.2, .1), 5: (.4, .15), 6: (1.0, .05), 7: (-.75, .68), 8: (.1, .6), 9: (.95, .72)}; E = [(0, 1), (0, 2), (1, 3), (1, 4), (2, 5), (2, 6), (3, 7), (4, 7), (4, 8), (5, 8), (6, 9)]; grafo(P, E, 3, 3, 18, 3.5); ch = [0, 1, 4, 7]; [seg(P[a], P[b], c=0, w=8) for a, b in zip(ch, ch[1:])]; [dot(*P[k], 1 if k in (7, 8, 9) else 0 if k in ch else 3, 30 if k in (7, 8, 9) else 19, e=2) for k in P]


@d("teorema-de-cantor-bernstein-schroder")
def _():
    cam(1.02); x0, x1 = -.85, .85; H = 1.7; y = lambda k: .85 - H * (1 - .7 ** k)
    for k in range(8): [rect(x - .32, y(k + 1), x + .32, y(k), CG[(0, 3)[(k + j) % 2] * 0 + (k % 5)], .75, 2, e=2) for j, x in enumerate((x0, x1))]
    [arr((x0 + .36, (y(k) + y(k + 1)) / 2), (x1 - .36, (y(k + 1) + y(k + 2)) / 2), 2, 3.8 - .5 * k, hs=16 - k) for k in (0, 2, 4)]; [arr((x1 - .36, (y(k) + y(k + 1)) / 2), (x0 + .36, (y(k + 1) + y(k + 2)) / 2), 2, 3.8 - .5 * k, hs=16 - k) for k in (0, 2, 4)]; tx(-1.38, .0, "$A$", 38); tx(1.38, 0, "$B$", 38)


@d("gemini")
def _():
    cam(1); logo("gemini", 1.4)
