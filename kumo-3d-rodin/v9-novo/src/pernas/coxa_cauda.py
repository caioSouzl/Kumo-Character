"""Medidas da passagem coxa → virilha → cauda, fora do Blender (só leitura). Usado por etapa1_medir.py e pelas simulações.
  Regiões: 'travados' (arestas com algum dos 15 vértices de thigh.L da cauda), 'cauda' (base da cauda, z < 0,65),
  'virilha E/D' (faixa em volta do alto da coxa, sem cauda e sem mãos).
  dobra: faces vizinhas que fecham mais de 60 graus a mais que no repouso. desl: deslocamento dos 15 em relação ao quadril (mm)."""
import sys, os, collections
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'juntas_ombro')); from lbs import LBS
T15 = np.array([1629, 1630, 1631, 1632, 1633, 1634, 1635, 1852, 1854, 1932, 1936, 1937, 1943, 1948, 2142])


class Medidor:
    def __init__(s, L, W, polys):
        s.L, s.W = L, W; co = s.co = L.co; gn = L.gn; z = co[:, 2]; soma = lambda *p: W[:, [i for i, n in enumerate(gn) if n.startswith(p)]].sum(1)
        ct = soma('tail'); mao = soma('hand', 'dedo', 'polegar', 'metacarpo', 'forearm') > .05; R = {'cauda': (ct > .05) & (z < .65)}
        for k, n in (('L', 'E'), ('R', 'D')):
            c = W[:, gn.index('thigh.' + k)]; m = (c > .02) & (ct < .05) & ~mao & (z > .33); R['virilha ' + n] = m
        E = L.edges; l0 = np.linalg.norm(co[E[:, 0]] - co[E[:, 1]], axis=1); k = l0 >= .005; s.E, s.l0 = E[k], l0[k]
        adj = collections.defaultdict(set); [(adj[a].add(b), adj[b].add(a)) for a, b in E]
        for n in ('virilha E', 'virilha D'):   # mais um anel, para pegar o lado do quadril
            m = R[n].copy()
            for v in np.where(R[n])[0]: m[list(adj[v])] = True
            R[n] = m & (ct < .05) & ~mao
        s.V = R; s.rE = {n: m[s.E].all(1) for n, m in R.items()}; s.rE['travados'] = np.isin(s.E, T15).any(1)
        Z = np.load(polys); st = np.r_[0, np.cumsum(Z['n'])]; F = [Z['flat'][st[i]:st[i + 1]] for i in range(len(Z['n']))]; F = [f for f in F if (z[f] < .8).all()]; t, dono, ed = [], [], collections.defaultdict(list)
        for q, f in enumerate(F):
            for i in range(1, len(f) - 1): t.append((f[0], f[i], f[i + 1])); dono.append(q)
            for u, v in zip(f, np.roll(f, -1)): ed[(min(u, v), max(u, v))].append(q)
        s.t, s.dono, s.nF = np.array(t), np.array(dono), len(F); s.K = np.array([e for e, q in ed.items() if len(q) == 2]); s.Q = np.array([q for q in ed.values() if len(q) == 2])
        s.rK = {n: m[s.K].all(1) for n, m in R.items()}; s.rK['travados'] = np.isin(s.K, T15).any(1); s.A0 = s.ang(co); s.hip = [str(x) for x in L.nomes].index('hips'); s.idx = np.arange(len(co))

    def ang(s, X):
        t = s.t; n = np.cross(X[t[:, 1]] - X[t[:, 0]], X[t[:, 2]] - X[t[:, 0]]); N = np.stack([np.bincount(s.dono, n[:, i], s.nF) for i in range(3)], 1); N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-12)
        return np.degrees(np.arccos(np.clip((N[s.Q[:, 0]] * N[s.Q[:, 1]]).sum(1), -1, 1)))

    def malha(s, j, M=None):
        if M is None: return s.L.deform(s.W, j, s.idx)
        g = s.L.M[j].copy(); s.L.M[j] = M
        try: return s.L.deform(s.W, j, s.idx)
        finally: s.L.M[j] = g

    def medir(s, X, H):
        l = np.linalg.norm(X[s.E[:, 0]] - X[s.E[:, 1]], axis=1) / s.l0 - 1; d = s.ang(X) - s.A0; I = np.linalg.inv(H); r = {}
        for n in ('travados', 'cauda', 'virilha E', 'virilha D'):
            a = l[s.rE[n]]; r[n] = (int((a > .3).sum()), int((a > 1).sum()), round(100 * float(a.max())), int((d[s.rK[n]] > 60).sum()), round(float(d[s.rK[n]].max())))
        r['desl'] = float(np.linalg.norm(X[T15] @ I[:3, :3].T + I[:3, 3] - s.co[T15], axis=1).max() * 1000); return r
