"""Confere as medidas do estudo por outro caminho (só leitura). Rode antes chaves.py, gravar e ler.
  python3 src/agachar/conferir.py <c_versao.npz> <pasta de poses.py> <copia temporaria.blend> <saida.json>
  corpo: a malha do Blender contra uma conta à parte, com pesos e matrizes dos ossos. peso: enche de blocos o corpo JÁ na pose; o script das poses leva para a pose os blocos do corpo em repouso. apoio: contorno das solas na própria pose, refeito aqui. tronco: pela pele da bacia e do pescoço; o script das poses usa os ossos."""
import sys, json, math; sys.path[:0] = ['src/auditoria_corpo', 'src/juntas_ombro']; from corpo import *; from scipy.spatial import ConvexHull
C_, P, COPIA, OUT = sys.argv[1:5]; c = Corpo(C_); Z = np.load(f'{P}/malhas.npz'); M = json.load(open(f'{P}/medidas.json')); sola = np.isin(c.pv, [PARTES.index('pe.E'), PARTES.index('pe.D')]) & c.corpo & (c.co[:, 2] < .015); RE = json.load(open(f'{COPIA}.reaberto.json')); W = c.W / np.maximum(c.W.sum(1, keepdims=True), 1e-12); g = c.gn.index; cabeca = c.pv == PARTES.index('cabeca'); R, Q0 = {}, None
_, comp = connected_components(coo_matrix((np.ones(len(c.edges)), c.edges.T), (c.nv, c.nv)), False); olhos = []
for k in np.unique(comp[~c.corpo]):
    p = c.co[comp == k]; r = np.linalg.norm(p - (p.max(0) + p.min(0)) / 2, axis=1)
    if len(p) > 60 and r.max() > .08 and r.std() / r.mean() < .12: olhos.append((comp == k, r.mean()))
for n in Z.files:
    X = Z[n].astype(float); m = M[n]; s = {}
    if n in RE: A = np.load(f'{COPIA}.{n}.npz'); Y = np.einsum('vij,vj->vi', np.einsum('vb,bij->vij', W, A['M']), np.c_[c.co, np.ones(c.nv)])[:, :3]; d = 1000 * np.linalg.norm(Y - X, axis=1); s = {'salvar_e_reabrir_mm': RE[n], 'corpo_por_conta_mm (sem as corretivas da cabeça)': {'fora da cabeça': round(float(d[~cabeca].max()), 2), 'cabeça': round(float(d[cabeca].max()), 2)}}
    B = X[c.corpo]; h = .012; Q = np.stack(np.meshgrid(*[np.arange(B[:, i].min() + h / 2, B[:, i].max(), h) for i in range(3)], indexing='ij'), -1).reshape(-1, 3); den = c.voltas(X, Q) >= 1
    for mk, r in olhos: p = X[mk]; den |= np.linalg.norm(Q - (p.max(0) + p.min(0)) / 2, axis=1) < r
    H = ConvexHull(X[sola][:, :2]).equations; ce = Q[den].mean(0); v = X[W[:, g('neck')] > .5].mean(0) - X[W[:, g('hips')] > .5].mean(0); an = math.degrees(math.atan2(-v[1], v[2])); cb = X[cabeca & c.corpo].mean(0); Q0 = Q0 or (an, cb)
    R[n] = s | {'folga_dos_pes_mm [aqui, poses.py]': [round(-1000 * float((H[:, :2] @ ce[:2] + H[:, 2]).max())), round(m['peso_folga_mm']['cabeça igual ao corpo'])], 'tronco_graus [pele, ossos]': [round(an - Q0[0], 1), m['tronco_inclina_graus']], 'cabeca_desce_mm [aqui, poses.py]': [round(1000 * float((Q0[1] - cb)[2])), round(m['cabeca_desce_mm'])], 'cabeca_avanca_mm [aqui, poses.py]': [round(1000 * float((Q0[1] - cb)[1])), round(m['cabeca_avanca_mm'])]}; print(n, R[n])
json.dump(R, open(OUT, 'w'), ensure_ascii=False, indent=1); print('CONFERIR_OK', len(R))
