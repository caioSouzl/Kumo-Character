"""Até onde cada braço vai sem entrar no corpo (só leitura, na memória, corpo em repouso).
python3 src/manual_animacao/zona_braco.py <pasta npz> <versao> <saida.npz> k/n
  direção do braço: az 0 = frente, 90 = lado de fora, 180 = trás, negativo = cruzando para dentro; el -90 = caído, 0 = horizontal, 90 = para cima.
  O ombro leva 25% do giro. Cotovelo: graus a mais que no repouso. fundo = mm que mão ou antebraço entram no corpo; onde = tronco, cabeça ou outro."""
import sys; sys.path[:0] = ['src/auditoria_corpo', 'src/juntas_ombro']; from corpo import *; from scipy.spatial.transform import Rotation as Ro, Slerp
D, v, out, kn = sys.argv[1:5]; k0, kn = map(int, kn.split('/')); c = Corpo(f'{D}/c_{v}.npz'); W = c.W / np.maximum(c.W.sum(1, keepdims=True), 1e-12); P = PARTES.index
AZ, EL, CO = [-45, -20, 0, 25, 50, 75, 90, 115, 140], [-75, -60, -45, -30, -15, 0, 15, 30, 45, 60, 75], [0, 30, 60, 90]
filhos = {}
for o, p in zip(c.ossos, c.pai): filhos.setdefault(p, []).append(o)
def desc(o): return [o] + [y for x in filhos.get(o, []) for y in desc(x)]
def giro(R, p): M = np.eye(4); M[:3, :3] = R; M[:3, 3] = p - R @ p; return M
G = [(l, a, e, q) for l in 'LR' for a in AZ for e in EL for q in CO]; R = []
for l, a, e, q in G[k0::kn]:
    s = 1 if l == 'L' else -1; n = {'L': 'E', 'R': 'D'}[l]; om, br, an = (f'{x}.{l}' for x in ('shoulder', 'upper_arm', 'forearm'))
    d0 = c.pon[br] - c.cab[br]; d0 /= np.linalg.norm(d0); a_, e_ = np.radians([a, e]); d1 = np.array([s * np.sin(a_) * np.cos(e_), -np.cos(a_) * np.cos(e_), np.sin(e_)])
    x = np.cross(d0, d1); t = np.arctan2(np.linalg.norm(x), d0 @ d1); x = x / max(np.linalg.norm(x), 1e-9); Rt = Ro.from_rotvec(x * t).as_matrix(); Rs = Ro.from_rotvec(x * t * .25).as_matrix()
    Ms = giro(Rs, c.cab[om]); pb = (Ms @ np.r_[c.cab[br], 1])[:3]; Mb = np.eye(4); Mb[:3, :3] = Rt; Mb[:3, 3] = pb - Rt @ c.cab[br]; Ma = Mb @ giro(Ro.from_rotvec([-np.radians(q), 0, 0]).as_matrix(), c.cab[an])
    M = np.tile(np.eye(4), (len(c.gn), 1, 1)); sa, sb = set(desc(an)), set(desc(br))
    for i, g in enumerate(c.gn):
        if g in sa: M[i] = Ma
        elif g in sb: M[i] = Mb
        elif g == om: M[i] = Ms
    X = np.einsum('vij,vj->vi', np.einsum('vb,bij->vij', W, M), np.c_[c.co, np.ones(c.nv)])[:, :3]; _, f, qf = c.medir(X)
    m = np.isin(c.pq, [P(f'mao.{n}'), P(f'antebraco.{n}')]); cab, tro = np.isin(c.pf, [P('cabeca'), P('pescoco')]), np.isin(c.pf, [P('tronco'), P(f'coxa.{n}')]); o = lambda w: float((f * (m & (qf >= 0) & w[qf])).max() * 1000)
    mao = X[(c.pv == P(f'mao.{n}')) & c.corpo].mean(0); R.append([l == 'R', a, e, q, o(cab), o(tro), *mao])
np.save(f'{out}.{k0}.npy', np.array(R)); print('ZONA_OK', len(R))
