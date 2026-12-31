"""O Kumo parece ter osso por dentro? Mede, quadro a quadro, quanto cada pedaço do corpo gira, torce e amassa (só leitura).
  python3 src/rigidez/medir.py <m.npz> <c.npz> <saida.json> [quadros.npz]      m: src/pernas/matrizes_limpas.py; c: src/auditoria_corpo/extrair.py
  Bloco: um pedaço que num corpo com osso quase não muda de forma (bacia, costelas, crânio, antebraço...).
  amassa = quanto a pele do bloco se afasta do encaixe rígido mais próximo (mm, média quadrática). torção = giro em volta do eixo comprido, entre dois blocos."""
import sys, json; sys.dont_write_bytecode = True; sys.path[:0] = ['src/juntas_ombro']; import numpy as np; from lbs import LBS
M, CO, OUT = sys.argv[1:4]; L = LBS(M, CO); C = np.load(CO); co = C['co'].astype(float); W = C['W']; g = [str(x) for x in C['gnomes']]; fac = L.fac.astype(str); al = np.arange(len(co)); W = W / np.maximum(W.sum(1, keepdims=True), 1e-12)
os_ = [str(x) for x in C['ossos']]; cab = dict(zip(os_, C['cab'])); pon = dict(zip(os_, C['pon'])); w = lambda *n: W[:, [g.index(x) for x in n]].sum(1); z = co[:, 2]
tronco = w('hips', 'spine', 'chest') + sum(w(x) for x in ('shoulder.L', 'shoulder.R')) + (w('corr_lombar') if 'corr_lombar' in g else 0)
BL = {'bacia': (tronco > .8) & (z > .42) & (z < .56), 'barriga': (tronco > .8) & (z > .60) & (z < .74), 'costelas': (tronco > .8) & (z > .80) & (z < 1.0), 'crânio': (w('head') > .98) & (z > 1.25)}
for l in 'LR': BL |= {'braço.' + l: (w('upper_arm.' + l) > .7), 'antebraço.' + l: (w('forearm.' + l) > .7), 'coxa.' + l: (w('thigh.' + l) > .7), 'canela.' + l: (w('shin.' + l, 'joelho_extra.' + l) > .7)}
BL = {k: np.where(v)[0] for k, v in BL.items()}; assert all(len(v) >= 12 for v in BL.values()), {k: len(v) for k, v in BL.items()}
def encaixe(A, B):
    """rotação que leva A em B e o que sobra (mm, média quadrática)"""
    a, b = A - A.mean(0), B - B.mean(0); U, _, V = np.linalg.svd(a.T @ b); d = np.sign(np.linalg.det(V.T @ U.T)); R = V.T @ np.diag([1, 1, d]) @ U.T; return R, 1000 * np.sqrt(((a @ R.T - b) ** 2).sum(1).mean())
def torce(R, e): 
    """graus de giro em volta do eixo e (swing-twist)"""
    q = np.array([1 + np.trace(R), R[2, 1] - R[1, 2], R[0, 2] - R[2, 0], R[1, 0] - R[0, 1]]); q = q / np.linalg.norm(q); a = np.degrees(2 * np.arctan2(q[1:] @ e, q[0])); return (a + 180) % 360 - 180
un = lambda v: v / np.linalg.norm(v); Z = np.array([0, 0, 1.]); eixo = {f'{n}.{l}': un(pon[f'{o}.{l}'] - cab[f'{o}.{l}']) for l in 'LR' for n, o in (('braço', 'upper_arm'), ('antebraço', 'forearm'), ('coxa', 'thigh'), ('canela', 'shin'))}
PAR = {'cintura (bacia → costelas)': ('bacia', 'costelas', Z), 'metade de baixo (bacia → barriga)': ('bacia', 'barriga', Z), 'pescoço (costelas → crânio)': ('costelas', 'crânio', Z)}
for l, n in (('L', 'esquerdo'), ('R', 'direito')): PAR |= {f'ombro {n}': ('costelas', 'braço.' + l, eixo['braço.' + l]), f'cotovelo {n}': ('braço.' + l, 'antebraço.' + l, eixo['antebraço.' + l]), f'quadril {n}': ('bacia', 'coxa.' + l, eixo['coxa.' + l]), f'joelho {n}': ('coxa.' + l, 'canela.' + l, eixo['canela.' + l])}
FORA = ('Cauda_', 'Boca_', 'Lingua_', 'Piscar', 'Pose_'); R = {}; Q = {}
for a in dict.fromkeys(fac):
    if a.startswith(FORA): continue
    J = np.where(fac == a)[0]; am = {b: [] for b in BL}; to = {p: [] for p in PAR}; gi = {b: [] for b in ('bacia', 'costelas', 'crânio')}
    for j in J:
        X = L.deform(W, j, al); E = {b: encaixe(co[i], X[i]) for b, i in BL.items()}
        for b in BL: am[b].append(E[b][1])
        for p, (u, v, e) in PAR.items(): to[p].append(torce(E[u][0].T @ E[v][0], e))
        for b in gi: gi[b].append(torce(E[b][0], Z))
    f = lambda v: np.degrees(np.unwrap(np.radians(np.array(v)))); to = {p: f(v) for p, v in to.items()}; gi = {b: f(v) for b, v in gi.items()}; n = len(J)
    def mov(v): d = np.diff(v); s = np.sign(d[np.abs(d) > .15]); return {'menor': round(float(v.min()), 1), 'maior': round(float(v.max()), 1), 'vai e vem': int((np.diff(s) != 0).sum()), 'quadros mexendo (%)': round(100 * float((np.abs(d) > .15).mean())), 'mais rápido (graus por quadro)': round(float(np.abs(d).max()), 1)}
    R[a] = {'quadros': n, 'amassa (mm) [média, pior]': {b: [round(float(np.mean(v)), 1), round(float(np.max(v)), 1)] for b, v in am.items()}, 'torção (graus)': {p: mov(v) for p, v in to.items()}, 'giro no mundo (graus)': {b: mov(v) for b, v in gi.items()}}; Q[a] = np.array([*to.values(), *gi.values()])
json.dump({'pontos por bloco': {k: len(v) for k, v in BL.items()}, 'acoes': R}, open(OUT, 'w'), ensure_ascii=False, indent=1)
if len(sys.argv) > 4: np.savez(sys.argv[4], linhas=np.array([*PAR, *['giro ' + b for b in ('bacia', 'costelas', 'crânio')]]), **Q)
