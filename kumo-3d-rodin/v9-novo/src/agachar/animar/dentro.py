"""Diz se um ponto está dentro do corpo, em qualquer profundidade (usado por maos.py e medir_animacao.py).
  A pele do corpo sem os braços tem um buraco em cada ombro; aqui os buracos são fechados com uma tampa. De cada ponto saem três raios, e em cada um
  contam-se as travessias da pele: sair vale +1, entrar vale -1. Dentro = dois dos três raios com soma positiva. Vale também onde duas partes do corpo se cruzam."""
from mathutils import Vector; from mathutils.bvhtree import BVHTree
RAIOS = [Vector(v).normalized() for v in ((.137, .291, .947), (-.613, -.271, .742), (.419, -.713, -.562))]


def aneis(faces):   # bordas abertas da pele
    a = {}; [a.setdefault(tuple(sorted((i, j))), []).append((i, j)) for f in faces for i, j in zip(f, (*f[1:], f[0]))]; p = {j: i for v in a.values() if len(v) == 1 for i, j in v}; r = []
    while p:
        k, x = p.popitem(); n = [k]
        while x in p: n.append(x); x = p.pop(x)
        r += [n] if len(n) > 2 else []
    return r


def fabrica(V, faces, bordas=None):
    V, F = [Vector(v) for v in V], list(faces)
    for n in bordas if bordas is not None else aneis(F): V.append(sum((V[i] for i in n), Vector()) / len(n)); c = len(V) - 1; F += [(i, j, c) for i, j in zip(n, n[1:] + n[:1])]
    T = BVHTree.FromPolygons(V, F)
    def raio(v, d):
        n, o = 0, v
        for _ in range(40):
            a, q, _, _ = T.ray_cast(o, d)
            if a is None: break
            n += 1 if q.dot(d) > 0 else -1; o = a + d * 1e-5
        return n > 0
    def dentro(v): a, b = raio(v, RAIOS[0]), raio(v, RAIOS[1]); return a if a == b else raio(v, RAIOS[2])
    return dentro
