"""Centro do peso por blocos de volume (só leitura). A versão 1.0 somava tetraedros e errava: 230 triângulos do interior da boca têm a orientação contrária à da pele, e o resultado mudava com a origem.
python3 src/manual_animacao/peso.py <pasta npz> <versao> <pasta de trabalho> <pasta medidas> [lado do bloco em mm]
  grava <trabalho>/peso.json.0 (centro por quadro) e <medidas>/peso.json (repouso e margens por densidade da cabeça)
  enche o corpo de cubinhos (dentro = envolvido pela pele em pelo menos 2 de 3 direções, ou dentro de um olho), prende cada um aos pesos do vértice mais perto e move com as matrizes de cada quadro.
  densidade: quanto a cabeça pesa em relação ao corpo por volume (1 = igual). apoio = casco convexo dos pontos do pé até 15 mm do chão, mais os da sola que subiram menos de 15 mm.
  Sem essa segunda parte (versão 1.1 do manual), bastava o pé inteiro subir 6 mm para o calcanhar sair da conta, e o O_Agachar parecia cair para trás: alarme falso de 41 mm."""
import sys, json; sys.path[:0] = ['src/auditoria_corpo', 'src/juntas_ombro']; from corpo import *; from lbs import LBS; from scipy.spatial import ConvexHull, cKDTree; from scipy.spatial.transform import Rotation as Ro
D, v, TR, out = sys.argv[1:5]; h = float(sys.argv[5]) / 1000 if len(sys.argv) > 5 else .012; c = Corpo(f'{D}/c_{v}.npz'); L = LBS(f'{D}/m_{v}.npz', f'{D}/c_{v}.npz'); I = PARTES.index; X = c.co; C = np.load(f'{D}/c_{v}.npz')
ed = collections.Counter(tuple(sorted(e)) for t in c.T for e in ((t[0], t[1]), (t[1], t[2]), (t[2], t[0]))); ab = [e for e, n in ed.items() if n == 1]; print('arestas abertas na pele:', len(ab), 'partes', collections.Counter(PARTES[c.pv[e[0]]] for e in ab))
B = X[c.corpo]; g = [np.arange(B[:, i].min() + h / 2, B[:, i].max(), h) for i in range(3)]; Q = np.stack(np.meshgrid(*g, indexing='ij'), -1).reshape(-1, 3); den = c.voltas(X, Q) >= 1
_, comp = connected_components(coo_matrix((np.ones(len(c.edges)), c.edges.T), (c.nv, c.nv)), False); olho = np.zeros(len(Q), bool)   # peças soltas grandes e redondas = globos dos olhos
for k in np.unique(comp[~c.corpo]):
    P_ = X[comp == k]; ce = (P_.max(0) + P_.min(0)) / 2; r = np.linalg.norm(P_ - ce, axis=1)
    if len(P_) > 60 and r.max() > .08 and r.std() / r.mean() < .12: olho |= np.linalg.norm(Q - ce, axis=1) < r.mean(); print('olho', ce.round(3), r.mean().round(3), len(P_))
q = Q[den | olho]; so = np.where(c.corpo)[0]; i = so[cKDTree(X[so]).query(q)[1]]; pt = c.pv[i]; cab = pt == I('cabeca'); w = c.W[i][:, L.ix]; w = w / np.maximum(w.sum(1, keepdims=True), 1e-12); qh = np.c_[q, np.ones(len(q))]
PE = np.where(np.isin(c.pv, [I('pe.E'), I('pe.D')]) & c.corpo)[0]; DIR = {'frente': (0, -1.), 'tras': (0, 1.), 'esquerda_dele': (1., 0), 'direita_dele': (-1., 0)}
def casco(P):
    z = X[PE][:, 2]; P = P[(P[:, 2] < .015) | ((z < .015) & (P[:, 2] < z + .015))][:, :2]
    try: return ConvexHull(P).equations if len(P) >= 3 else None
    except Exception: return None
folga = lambda e, p, u: min(-(a[:2] @ p + a[2]) / (a[:2] @ np.array(u)) for a in e if a[:2] @ np.array(u) > 1e-9); margem = lambda e, p: float(-(e[:, :2] @ p + e[:, 2]).max())
e0 = casco(X[PE]); vol = np.bincount(pt, minlength=len(PARTES)); R = {'bloco_mm': h * 1000, 'blocos': len(q), 'volume_pct': {p: round(100 * vol[k] / vol.sum(), 1) for k, p in enumerate(PARTES)}, 'repouso': {}, 'acoes': {}}
DEN = (1, .75, .5, .35, .2); ma = {d: np.where(cab, d, 1.) for d in DEN}; A = {d: np.einsum('v,vb,vi->bi', m, w, qh) / m.sum() for d, m in ma.items()}   # centro no quadro = soma dos ossos (matriz x momento)
piv = c.cab['head']
for d, m in ma.items():
    p = (q * m[:, None]).sum(0) / m.sum(); mc = m[cab].sum() / m.sum(); gc = q[cab].mean(0); mv = lambda r: ((Ro.from_rotvec(r).apply(gc - piv) + piv - gc) * mc)[:2]
    gr = lambda ax, s, al: next((a / 10 for a in range(1, 600) if margem(e0, p[:2] + mv([s * np.radians(a / 10) * (k == ax) for k in range(3)])) < al), None)
    R['repouso'][str(d)] = {'cabeca_da_massa_pct': round(100 * mc), 'centro': p.round(3).tolist(), 'altura_pct': round(100 * p[2] / B[:, 2].max()), 'margem_mm': round(1000 * margem(e0, p[:2])), 'folga_mm': {n: round(1000 * folga(e0, p[:2], u)) for n, u in DIR.items()}, '10_graus_desloca_mm': round(1000 * float(np.linalg.norm(mv([0, np.radians(10), 0])))), 'graus_ate_sair': {'tras': gr(0, -1, 0), 'esquerda_dele': gr(1, 1, 0), 'direita_dele': gr(1, -1, 0)}}
fac = L.fac.astype(str); r1 = R['repouso']['1']; Q_ = {'repouso': {'centro': r1['centro'], 'altura_pct': r1['altura_pct'], 'margem_mm': r1['margem_mm'], 'volume_pct': R['volume_pct']}}
for a in dict.fromkeys(fac):
    js = np.where(fac == a)[0]; Z = {d: np.einsum('jbkl,bl->jk', L.M[js][:, :, :3], A[d]) for d in DEN}; E_ = [casco(L.deform(c.W, j, PE)) for j in js]
    mg = {d: [None if e is None else round(1000 * margem(e, z[:2]), 1) for e, z in zip(E_, Z[d])] for d in DEN}; R['acoes'][a] = {str(d): min((x for x in m if x is not None), default=None) for d, m in mg.items()}
    for j, z, x in zip(js, Z[1], mg[1]): Q_[str(j)] = [a, *z.round(4).tolist(), x]
json.dump(Q_, open(f'{TR}/peso.json.0', 'w'), ensure_ascii=False); json.dump(R, open(f'{out}/peso.json', 'w'), ensure_ascii=False, indent=1); print(json.dumps({k: R[k] for k in ('blocos', 'volume_pct', 'repouso')}, ensure_ascii=False))
