"""Modelo rápido do braço direito em O_Acenar, fora do Blender (só leitura). Serve para procurar a pose; quem decide é o Blender e o Godot depois.
Cadeia: shoulder.R (não muda) → upper_arm.R → forearm.R → hand.R → dedos (não mudam). Giros constantes em cada osso: o balanço, os tempos e o fechamento do ciclo continuam os mesmos.
  antes[osso] gira a base do osso no espaço do repouso dele visto do pai; depois[osso] gira em torno do próprio osso (o que vem depois na cadeia vai junto)."""
import sys, os, json, numpy as np; sys.path[:0] = ['src/avaliacao_visual', 'src/auditoria_corpo', 'src/juntas_ombro']; from medir import *; from scipy.spatial.transform import Rotation as Ro; from scipy.ndimage import map_coordinates
AC = '/tmp/claude-0/s/812997477648/scratchpad/ac'; PA = '/tmp/claude-0/s/812997477648/scratchpad/pa'; ACAO = 'O_Acenar'; CAD = ('upper_arm.R', 'forearm.R', 'hand.R')
qx = lambda q: Ro.from_quat(np.r_[q[1:], q[0]])
class Braco:
    def __init__(s):
        s.c = c = Corpo(f'{AC}/c_g1.npz'); s.L = L = LBS(f'{AC}/m_g1.npz', f'{AC}/c_g1.npz'); s.js = np.where(L.fac == ACAO)[0]; s.Rep = json.load(open(f'{PA}/repouso.json')); s.nm = [str(x) for x in L.nomes]; s.pai = dict(zip(c.ossos, c.pai)); s.k = {b: [qx(q) for q in s.Rep['chaves'][b]] for b in CAD}
        r = {b: np.array(m) for b, m in s.Rep['repouso'].items()}; s.r = r; s.ri = {b: np.linalg.inv(m) for b, m in r.items()}; s.V = np.where(np.isin(c.pv, [I('mao.D'), I('antebraco.D'), I('braco.D')]) & c.corpo)[0]; s.mao = np.where(c.pv[s.V] == I('mao.D'))[0]; s.ant = np.where(c.pv[s.V] == I('antebraco.D'))[0]
        s.base = [L.base(j)[s.V] for j in s.js]; w = c.W[s.V][:, L.ix]; s.w = w / np.maximum(w.sum(1, keepdims=True), 1e-12)
        def dono(n):
            while n and n not in CAD: n = s.pai.get(n, '')
            return n
        s.don = [dono(n) for n in s.nm]; s.Mp = np.array([[s.L.M[j][s.nm.index('shoulder.R')] @ r['shoulder.R']] for j in s.js])[:, 0]; s.ihead = s.nm.index('head')
        s.loc = {b: s.ri[s.pai[b]] @ r[b] for b in CAD}
    fora = {'upper_arm.R': [0, 0, 95]}   # giro que tira o braço de perto da cabeça só para medir o volume dela
    def matrizes(s, antes={}, depois={}):   # antes/depois: rotvec em graus
        n = len(s.js); P = {}; pai = s.Mp
        for b in CAD:
            R_ = np.tile(np.eye(4), (n, 1, 1)); A = Ro.from_rotvec(np.radians(antes.get(b, [0, 0, 0]))); D = Ro.from_rotvec(np.radians(depois.get(b, [0, 0, 0]))); q = Ro.from_quat(np.array([k.as_quat() for k in s.k[b]])); R_[:, :3, :3] = (A * q * D).as_matrix(); pai = P[b] = pai @ s.loc[b] @ R_
        M = s.L.M[s.js].copy(); N = {b: P[b] @ s.ri[b] for b in CAD}
        for b in CAD:
            i0 = s.nm.index(b); T = N[b] @ np.linalg.inv(s.L.M[s.js][:, i0])   # os dedos acompanham
            for i, d in enumerate(s.don):
                if d == b: M[:, i] = T @ s.L.M[s.js][:, i]
        return M, P
    def chaves(s, b, antes={}, depois={}): return [Ro.from_rotvec(np.radians(antes.get(b, [0, 0, 0]))) * k * Ro.from_rotvec(np.radians(depois.get(b, [0, 0, 0]))) for k in s.k[b]]
    def pele(s, M): h = np.stack([np.c_[b, np.ones(len(b))] for b in s.base]); return np.einsum('vb,fbij,fvj->fvi', s.w, M, h, optimize=True)[..., :3]
    def sdf(s, arq=f'{PA}/sdf.npz', h=.01):   # distância com sinal até a cabeça, no espaço do osso da cabeça
        if not os.path.exists(arq):
            c, j = s.c, s.js[0]; X = s.L.deform(c.W, j, np.arange(c.nv)); M, _ = s.matrizes(antes=s.fora); X[s.V] = s.pele(M)[0]   # braço direito para baixo, longe da cabeça
            Hi = np.linalg.inv(s.L.M[j][s.ihead]); Y = X @ Hi[:3, :3].T + Hi[:3, 3]; cab = np.isin(c.pf[c.dono], [I('cabeca'), I('pescoco')]); cv = np.isin(c.pv, [I('cabeca')]) & c.corpo; lo = Y[cv].min(0) - .12; hi = Y[cv].max(0) + .12; hi[0] = min(hi[0], .05); lo[0] -= .15; g = [np.arange(a, b, h) for a, b in zip(lo, hi)]; Q = np.stack(np.meshgrid(*g, indexing='ij'), -1).reshape(-1, 3); boca = np.isin(c.T, np.where(c.w0[:c.nv] != 0)[0]).any(1); d = np.concatenate([c.perto(Y, cab & ~boca, q)[0] for q in np.array_split(Q, 8)]); sem = np.isin(c.pf[c.dono], [I(x) for x in ('braco.D', 'antebraco.D', 'mao.D')]); w = c.voltas(Y, Q); np.savez_compressed(arq, lo=lo, h=h, S=np.where(w > 0, -d, d).reshape([len(x) for x in g]).astype(np.float32))
        z = np.load(arq); return z['lo'], float(z['h']), z['S']
    def folga(s, X, vs):
        if not hasattr(s, '_s'): s._s = s.sdf()
        lo, h, G = s._s; Hi = np.linalg.inv(s.L.M[s.js][:, s.ihead]); Y = np.einsum('fij,fvj->fvi', Hi[:, :3, :3], X[:, vs]) + Hi[:, None, :3, 3]; return 1000 * map_coordinates(G, np.moveaxis((Y - lo) / h, -1, 0), order=1, mode='nearest')
