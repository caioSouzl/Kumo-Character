"""Detector de corpo dentro de corpo (só leitura, fora do Blender).
  A malha do corpo é fechada: um ponto logo fora da pele deve estar envolvido 0 vezes por ela. Se estiver 1 vez ou mais, aquela pele está
  DENTRO de outra parte do corpo. 'fundo' = distância (m) desse ponto até a pele visível mais próxima. Pontos medidos: vértices e centros das faces.
  Partes: cabeca, pescoco, tronco, braco/antebraco/mao .E/.D, coxa/canela/pe .E/.D, cauda. Fora da conta: pálpebras, boca por dentro e o que já é interno no repouso."""
import os, ctypes, collections
import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components, dijkstra
SO = os.environ.get('ENTERRADO_SO', '/tmp/claude-0/s/812997477648/scratchpad/ac/enterrado.so'); _c = ctypes.CDLL(SO)
P = lambda a: a.ctypes.data_as(ctypes.c_void_p)
PARTES = ['cabeca', 'pescoco', 'tronco', 'braco.E', 'braco.D', 'antebraco.E', 'antebraco.D', 'mao.E', 'mao.D', 'coxa.E', 'coxa.D', 'canela.E', 'canela.D', 'pe.E', 'pe.D', 'cauda']


def parte_do_osso(n):
    l = {'L': 'E', 'R': 'D'}.get(n[-1]) if n[-2:-1] == '.' else None
    for p, r in (('upper_arm', 'braco'), ('forearm', 'antebraco'), ('hand', 'mao'), ('metacarpo', 'mao'), ('dedo', 'mao'), ('polegar', 'mao'), ('thigh', 'coxa'), ('shin', 'canela'), ('foot', 'pe')):
        if n.startswith(p): return f'{r}.{l}'
    if n.startswith('tail'): return 'cauda'
    if n in ('neck', 'corr_garganta', 'corr_nuca') or n.startswith('corr_borda'): return 'pescoco'
    if n in ('hips', 'spine', 'chest', 'corr_lombar') or n.startswith(('shoulder', 'corr_trapezio')): return 'tronco'
    return 'cabeca'


class Corpo:
    def __init__(s, conf):
        C = np.load(conf); s.co = C['co']; s.W = C['W']; s.gn = [str(x) for x in C['gnomes']]; s.edges = C['edges']; n = s.nv = len(s.co)
        s.ossos = [str(x) for x in C['ossos']]; s.pai = [str(x) for x in C['pai']]; s.cab = dict(zip(s.ossos, C['cab'])); s.pon = dict(zip(s.ossos, C['pon']))
        _, comp = connected_components(coo_matrix((np.ones(len(s.edges)), s.edges.T), (n, n)), False); s.corpo = comp == np.bincount(comp).argmax()
        st = np.r_[0, np.cumsum(C['n'])]; fl = C['flat']; s.F = [fl[st[i]:st[i + 1]] for i in range(len(st) - 1) if s.corpo[fl[st[i]]]]
        t, d = [], []
        for q, f in enumerate(s.F):
            for i in range(1, len(f) - 1): t.append((f[0], f[i], f[i + 1])); d.append(q)
        s.T = np.array(t, np.int32); s.dono = np.array(d); s.nF = len(s.F); s.fl = np.concatenate(s.F); s.fi = np.repeat(np.arange(s.nF), [len(f) for f in s.F]); s.fn = np.bincount(s.fi)
        P4 = [parte_do_osso(g) for g in s.gn]; A = np.zeros((n, len(PARTES)))
        for k, p in enumerate(P4): A[:, PARTES.index(p)] += s.W[:, k]
        s.pv = A.argmax(1); Af = np.stack([np.bincount(s.fi, A[s.fl, k], s.nF) for k in range(len(PARTES))], 1); s.pf = Af.argmax(1)
        s.pq = np.r_[s.pv, s.pf]; s.nq = n + s.nF
        _, _, a = s.normais(s.co); s.af = a; s.av = np.bincount(s.fl, (a / s.fn)[s.fi], n); s.aq = np.r_[s.av, a] / 2   # área de cada ponto (m²)
        w0, _, _ = s.medir(s.co, so_voltas=True); s.w0 = w0; bom = np.r_[s.corpo, np.ones(s.nF, bool)]
        s.valido = bom & (w0 == 0)

    def normais(s, X):
        t = s.T; n = np.cross(X[t[:, 1]] - X[t[:, 0]], X[t[:, 2]] - X[t[:, 0]]) / 2; N = np.stack([np.bincount(s.dono, n[:, i], s.nF) for i in range(3)], 1); a = np.linalg.norm(N, axis=1)
        V = np.stack([np.bincount(s.fl, N[s.fi, i], s.nv) for i in range(3)], 1); u = lambda x: x / np.maximum(np.linalg.norm(x, axis=1, keepdims=True), 1e-15); return u(V), u(N), a

    def pontos(s, X):
        return np.r_[X, np.stack([np.bincount(s.fi, X[s.fl, i], s.nF) for i in range(3)], 1) / s.fn[:, None]]

    def voltas(s, X, Q, T=None):
        T = s.T if T is None else T; X = np.ascontiguousarray(X, float); Q = np.ascontiguousarray(Q, float); r = []
        for k in range(3): o = np.zeros(len(Q), np.int32); _c.voltas(P(X), len(X), P(T), len(T), P(Q), len(Q), k, P(o)); r.append(o)
        return np.median(np.stack(r), 0).astype(int)

    def perto(s, X, ok, Q):
        X = np.ascontiguousarray(X, float); Q = np.ascontiguousarray(Q, float); d = np.zeros(len(Q)); q = np.zeros(len(Q), np.int32); ok = ok.astype(np.uint8); _c.perto(P(X), P(s.T), len(s.T), P(ok), P(Q), len(Q), P(d), P(q)); return d, q

    def medir(s, X, so_voltas=False):
        """devolve (voltas, fundo, face da pele visível mais próxima) por ponto."""
        nv, nf, _ = s.normais(X); Q = s.pontos(X); w = s.voltas(X, Q + np.r_[nv, nf] * 3e-4); w[:s.nv][~s.corpo] = 0
        if so_voltas: return w, None, None
        e = (w > 0) & s.valido; f = np.zeros(s.nq); q = np.full(s.nq, -1); i = np.where(e)[0]
        if len(i):
            v = (w <= 0)   # pele visível: triângulos com os 3 vértices e a face de fora
            ok = v[:s.nv][s.T].all(1) & v[s.nv:][s.dono]; f[i], t = s.perto(X, ok, Q[i]); q[i] = s.dono[t]
        return np.where(e, w, 0), f, q

    def geodesica(s, lim=.30):
        l = np.linalg.norm(s.co[s.edges[:, 0]] - s.co[s.edges[:, 1]], axis=1); g = coo_matrix((l, s.edges.T), (s.nv, s.nv)); return dijkstra(g, False, limit=lim).astype(np.float32)
