"""Quanto a pele ATRAVESSA de verdade (só leitura): para cada ponto dentro do corpo, a distância até a pele virada para ele (a outra face da dobra), visível ou não.
  A régua do manual (medir.py) mede até a pele visível e, no fundo de uma dobra fechada, conta como funda até a pele que só encosta. Mede também a distância da mão até a pele da perna do mesmo lado, face a face.
  ENTERRADO_SO=<enterrado.so> python3 src/agachar/fundo/atravessa.py <c_versao.npz> <malhas.npz> [saida.json]"""
import sys, json; sys.path.insert(0, 'src/auditoria_corpo'); from corpo import *; from scipy.spatial import cKDTree
c = Corpo(sys.argv[1]); Z = np.load(sys.argv[2]); T = c.T
def dist(p, A, B, C):   # ponto a triângulo (vetorizado em triângulos)
    ab, ac, ap = B - A, C - A, p - A; d1, d2 = (ab * ap).sum(1), (ac * ap).sum(1); bp = p - B; d3, d4 = (ab * bp).sum(1), (ac * bp).sum(1); cp = p - C; d5, d6 = (ab * cp).sum(1), (ac * cp).sum(1)
    va, vb, vc = d3 * d6 - d5 * d4, d5 * d2 - d1 * d6, d1 * d4 - d3 * d2; den = np.where(np.abs(va + vb + vc) < 1e-18, 1e-18, va + vb + vc); Q = A + ab * (vb / den)[:, None] + ac * (vc / den)[:, None]; e = lambda t: np.clip(t, 0, 1)[:, None]
    m = (vc <= 0) & (d1 >= 0) & (d3 <= 0); Q[m] = (A + ab * e(d1 / np.where(d1 - d3 == 0, 1, d1 - d3)))[m]; m = (vb <= 0) & (d2 >= 0) & (d6 <= 0); Q[m] = (A + ac * e(d2 / np.where(d2 - d6 == 0, 1, d2 - d6)))[m]
    den2 = (d4 - d3) + (d5 - d6); m = (va <= 0) & (d4 - d3 >= 0) & (d5 - d6 >= 0); Q[m] = (B + (C - B) * e((d4 - d3) / np.where(den2 == 0, 1, den2)))[m]
    m = (d1 <= 0) & (d2 <= 0); Q[m] = A[m]; m = (d3 >= 0) & (d4 <= d3); Q[m] = B[m]; m = (d6 >= 0) & (d5 <= d6); Q[m] = C[m]
    return np.linalg.norm(Q - p, axis=1)
def pele(X, partes, n): m = np.isin(c.pv, [PARTES.index(p) for p in partes]) & c.corpo; t = T[m[T].all(1)]; A, B, C = X[t[:, 0]], X[t[:, 1]], X[t[:, 2]]; return np.concatenate([A + (B - A) * i / n + (C - A) * j / n for i in range(n + 1) for j in range(n + 1 - i)])   # pontos espalhados sobre a pele
R = {}
for k in Z.files:
    X = Z[k].astype(float); w, f, q = c.medir(X); NV, _, _ = c.normais(X); A, B, C = X[T[:, 0]], X[T[:, 1]], X[T[:, 2]]; NT = np.cross(B - A, C - A); NT /= np.maximum(np.linalg.norm(NT, axis=1, keepdims=True), 1e-15); i = np.where((w[:c.nv] > 0) & c.corpo & (c.pv > 0) & (X[:, 2] < .62))[0]
    d, par = np.zeros(len(i)), []
    for j, a in enumerate(i): m = np.where(((NT @ NV[a]) < -.1) & (T != a).all(1))[0]; e = dist(X[a], A[m], B[m], C[m]); d[j] = e.min() * 1000; par.append(tuple(sorted((PARTES[c.pv[a]], PARTES[c.pf[c.dono[m[e.argmin()]]]]))))
    mao = np.array([any(p.startswith('mao') for p in x) for x in par]); r = {}
    for nome, sel in (('dobras das pernas', ~mao), ('mãos', mao)):
        if sel.any(): r[nome] = dict(pontos=int(sel.sum()), media_mm=round(float(np.average(d[sel], weights=c.av[i[sel]])), 1), pior_mm=round(float(d[sel].max()), 1), passa_de_10mm_cm2=round(float(c.av[i[sel & (d > 10)]].sum() * 1e4))); o = np.where(sel)[0][np.argsort(-d[sel])[:4]]; print(f'{k:9s} {nome:18s}', r[nome], [(par[z], round(d[z]), [round(1000 * u) for u in c.co[i[z]]]) for z in o])
        else: r[nome] = dict(pontos=0, media_mm=0, pior_mm=0, passa_de_10mm_cm2=0); print(f'{k:9s} {nome:18s} nada')
    r['mao_ate_a_pele_da_perna_mm'] = {l: round(float(cKDTree(pele(X, [f'{p}.{l}' for p in ('coxa', 'canela', 'pe')], 16)).query(pele(X, [f'mao.{l}'], 8))[0].min() * 1000), 1) for l in 'ED'}; print(f'{k:9s} mão até a pele da perna, mm', r['mao_ate_a_pele_da_perna_mm']); R[k] = r
if len(sys.argv) > 3: json.dump(R, open(sys.argv[3], 'w'), ensure_ascii=False, indent=1)
print('ATRAVESSA_OK')
