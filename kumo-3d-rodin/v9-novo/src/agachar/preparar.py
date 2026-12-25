"""Prepara o que as poses precisam para medir o peso (só leitura). ENTERRADO_SO=<enterrado.so> python3 src/agachar/preparar.py <c_versao.npz (src/auditoria_corpo/extrair.py)> <saida.npz>
  Mesmo método de src/manual_animacao/peso.py: enche o corpo de cubinhos de 12 mm e prende cada um aos pesos do vértice mais perto. Guarda a soma por osso, então o centro do peso de uma pose sai de uma conta só.
  apoio = casco convexo dos pontos do pé até 15 mm do chão, em repouso (os pés não saem do lugar nas poses)."""
import sys; sys.path[:0] = ['src/auditoria_corpo', 'src/juntas_ombro']; from corpo import *; from scipy.spatial import ConvexHull, cKDTree
cf, out = sys.argv[1:3]; h = .012; c = Corpo(cf); X = c.co; I = PARTES.index; B = X[c.corpo]; g = [np.arange(B[:, i].min() + h / 2, B[:, i].max(), h) for i in range(3)]; Q = np.stack(np.meshgrid(*g, indexing='ij'), -1).reshape(-1, 3); den = c.voltas(X, Q) >= 1
_, comp = connected_components(coo_matrix((np.ones(len(c.edges)), c.edges.T), (c.nv, c.nv)), False); olho = np.zeros(len(Q), bool)
for k in np.unique(comp[~c.corpo]):
    P_ = X[comp == k]; ce = (P_.max(0) + P_.min(0)) / 2; r = np.linalg.norm(P_ - ce, axis=1)
    if len(P_) > 60 and r.max() > .08 and r.std() / r.mean() < .12: olho |= np.linalg.norm(Q - ce, axis=1) < r.mean()
q = Q[den | olho]; so = np.where(c.corpo)[0]; i = so[cKDTree(X[so]).query(q)[1]]; cab = c.pv[i] == I('cabeca'); ix = [k for k, n in enumerate(c.gn) if n in c.ossos]; w = c.W[i][:, ix]; w = w / np.maximum(w.sum(1, keepdims=True), 1e-12); qh = np.c_[q, np.ones(len(q))]
DEN = (1., .5, .2); A = np.stack([np.einsum('v,vb,vi->bi', np.where(cab, d, 1.), w, qh) / np.where(cab, d, 1.).sum() for d in DEN]); PE = np.where(np.isin(c.pv, [I('pe.E'), I('pe.D')]) & c.corpo)[0]; ap = X[PE][X[PE][:, 2] < .015]; H = ConvexHull(ap[:, :2])
np.savez(out, ossos=np.array([c.gn[k] for k in ix]), A=A, den=np.array(DEN), casco=H.equations, contorno=ap[H.vertices][:, :2], pes=PE, cabeca=np.where((c.pv == I('cabeca')) & c.corpo)[0], cauda=np.where(c.pv == I('cauda'))[0]); p = A[0].sum(0)[:2]
print('PREPARAR_OK blocos', len(q), '| cabeça % do volume', round(100 * cab.mean()), '| centro do peso', p.round(3), '| folga', round(-1000 * float((H.equations[:, :2] @ p + H.equations[:, 2]).max())), 'mm | apoio y', ap[:, 1].min().round(3), ap[:, 1].max().round(3))
