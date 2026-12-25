"""Outras formas de deformar, em memória, com os mesmos ossos e a mesma pose (nada é gravado em .blend).
  lbs     o que o Kumo usa hoje (Blender e Godot)
  dq      quatérnios duais ("preservar volume" do Blender); o Godot não tem isso pronto
  meio    osso auxiliar em cada junta, com metade do giro (só ossos e pesos: funciona no Godot)
  corr    alisa a pele deformada e devolve o relevo do repouso (o que uma shape key corretiva bem esculpida faria)
  meio_corr  os dois juntos"""
from corpo import *
from scipy.sparse import csr_matrix, diags
JUNTAS = [(f'{f}.{l}', f'{p}.{l}') for l in 'LR' for f, p in (('shin', 'thigh'), ('foot', 'shin'), ('forearm', 'upper_arm'), ('hand', 'forearm'), ('upper_arm', 'shoulder'))] + [(f'thigh.{l}', 'hips') for l in 'LR'] + [('neck', 'chest'), ('head', 'neck'), ('chest', 'spine'), ('spine', 'hips'), ('tail_01', 'hips')]


def quat(R):
    from scipy.spatial.transform import Rotation as Ro
    return Ro.from_matrix(R).as_quat()[..., [3, 0, 1, 2]]
def qm(a, b):
    w, x, y, z = np.moveaxis(a, -1, 0); W, X, Y, Z = np.moveaxis(b, -1, 0); return np.stack([w*W-x*X-y*Y-z*Z, w*X+x*W+y*Z-z*Y, w*Y-x*Z+y*W+z*X, w*Z+x*Y-y*X+z*W], -1)


class Metodos:
    def __init__(s, c, L):
        s.c, s.L = c, L; s.nm = [str(x) for x in L.nomes]; w = c.W[:, L.ix]; s.w = w / np.maximum(w.sum(1, keepdims=True), 1e-12); E = c.edges; A = csr_matrix((np.ones(2 * len(E)), (np.r_[E[:, 0], E[:, 1]], np.r_[E[:, 1], E[:, 0]])), (c.nv, c.nv)); s.P = diags(1 / np.maximum(np.asarray(A.sum(1)).ravel(), 1)) @ A
        s.viz = np.array([A.indices[A.indptr[i]] if A.indptr[i] < A.indptr[i + 1] else i for i in range(c.nv)]); cab = np.isin(c.pv, [0]) | ~c.corpo | np.isin(c.pv, [PARTES.index(x) for x in ('mao.E', 'mao.D')]); s.livre = ~cab
        s.w2, s.J = s.w.copy(), []; ex = []   # osso do meio: tira 4ab·0,8 da mistura das duas pontas
        for f, p in JUNTAS:
            if f in s.nm and p in s.nm:
                i, k = s.nm.index(f), s.nm.index(p); a, b = s.w[:, i], s.w[:, k]; t = a + b; h = np.where(t > 1e-6, 2 * np.minimum(a, b), 0) * .9; s.w2[:, i] -= h / 2; s.w2[:, k] -= h / 2; s.J.append((i, k, c.cab[f])); ex.append(h)
        s.w2 = np.clip(np.c_[s.w2, np.stack(ex, 1)], 0, None); s.w2 /= s.w2.sum(1, keepdims=True); s.S0, s.D0 = s._detalhe(c.co)

    def _quadro(s, S, N): t = S[s.viz] - S; t -= (t * N).sum(1, keepdims=True) * N; t /= np.maximum(np.linalg.norm(t, axis=1, keepdims=True), 1e-12); return np.stack([t, np.cross(N, t), N], 2)
    def _alisa(s, X, n=8):
        for _ in range(n): X = .4 * X + .6 * (s.P @ X)
        return X
    def _detalhe(s, X): S = s._alisa(X); F = s._quadro(S, s.c.normais(S)[0]); return S, np.einsum('vji,vj->vi', F, X - S)
    def base(s, j): return s.L.base(j)
    def _lbs(s, w, M, b): T = np.einsum('vb,bij->vij', w, M); return np.einsum('vij,vj->vi', T[:, :3, :3], b) + T[:, :3, 3]

    def deformar(s, j, m='lbs', M=None):
        M = s.L.M[j] if M is None else M; b = s.base(j)
        if m == 'lbs': return s._lbs(s.w, M, b)
        if m == 'dq':
            q = quat(M[:, :3, :3]); t = np.c_[np.zeros(len(M)), M[:, :3, 3]]; d = .5 * qm(t, q); piv = s.w.argmax(1); sg = np.sign((q[None] * q[piv][:, None]).sum(2)); sg[sg == 0] = 1; w = s.w * sg; Q = w @ q; Dq = w @ d; n = np.linalg.norm(Q, axis=1, keepdims=True); Q /= n; Dq /= n
            cj = Q * [1, -1, -1, -1]; v = qm(qm(Q, np.c_[np.zeros(len(b)), b]), cj)[:, 1:]; return v + 2 * qm(Dq, cj)[:, 1:]
        if m.startswith('meio'):
            from scipy.spatial.transform import Rotation as Ro
            H = []
            for i, k, h in s.J: R = M[k, :3, :3].T @ M[i, :3, :3]; r = Ro.from_rotvec(Ro.from_matrix(R).as_rotvec() / 2).as_matrix(); G = np.eye(4); G[:3, :3] = M[k, :3, :3] @ r; p = M[i, :3, :3] @ h + M[i, :3, 3]; G[:3, 3] = p - G[:3, :3] @ h; H.append(G)
            X = s._lbs(s.w2, np.concatenate([M, np.stack(H)]), b)
            return X if m == 'meio' else s.corrigir(X)
        if m == 'corr': return s.corrigir(s._lbs(s.w, M, b))

    def corrigir(s, X): S = s._alisa(X); F = s._quadro(S, s.c.normais(S)[0]); Y = S + np.einsum('vij,vj->vi', F, s.D0); return np.where(s.livre[:, None], Y, X)
