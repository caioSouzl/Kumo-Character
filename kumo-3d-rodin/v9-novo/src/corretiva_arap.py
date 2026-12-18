"""Shape key corretiva da cabeça, passo 2 (python3 com numpy e scipy, fora do Blender).
Para cada direção, na pose a 40°: só a pele da coluna do pescoço (distância do eixo < RF, z entre 1,06 e 1,21, para o tronco nunca mexer com a cabeça) se
move; a casca da cabeça, os ombros e o tronco ficam onde o armature os põe. A pele livre é relaxada por ARAP (cada
pedaço tenta voltar à forma de repouso, só girando), presa à pose atual por uma mola LAMBDA (quanto maior, menor a
correção). A diferença, levada ao espaço de repouso (A⁻¹), é a shape key.
python3 src/corretiva_arap.py <dump.npz> <regiao.json> <saida.npz> [RF=0.24] [LAMBDA=0.2]"""
import sys, json, numpy as np
from scipy.sparse import coo_matrix, diags
from scipy.sparse.linalg import factorized
DUMP, REG, OUT = sys.argv[1:4]
RF = float(sys.argv[4]) if len(sys.argv) > 4 else 0.24; LAM = float(sys.argv[5]) if len(sys.argv) > 5 else 0.2
d = np.load(DUMP); R0 = d['rest']; E = d['edges']; NV = len(R0)
regiao = np.zeros(NV, bool); regiao[json.load(open(REG))['indices']] = True
EIXO = np.array([-0.07, -0.02]); rr = np.linalg.norm(R0[:, :2] - EIXO, axis=1)
reg = regiao & (rr < RF) & (R0[:, 2] > 1.06) & (R0[:, 2] < 1.21)
E = E[reg[E[:, 0]] | reg[E[:, 1]]]
viz = [[] for _ in range(NV)]
for a, b in E: viz[a].append(b); viz[b].append(a)
ativos = np.unique(E.ravel()); livre = np.where(reg)[0]; idx = -np.ones(NV, int); idx[livre] = np.arange(len(livre))
li, lj, lv = [], [], []
for i in livre:
    li.append(idx[i]); lj.append(idx[i]); lv.append(len(viz[i]) + LAM)
    for j in viz[i]:
        if reg[j]: li.append(idx[i]); lj.append(idx[j]); lv.append(-1)
resolver = factorized(coo_matrix((lv, (li, lj)), shape=(len(livre),) * 2).tocsc())
def rotacoes(X):
    R = np.tile(np.eye(3), (NV, 1, 1))
    for i in ativos:
        j = viz[i]; U, _, Vt = np.linalg.svd((R0[i] - R0[j]).T @ (X[i] - X[j])); r = Vt.T @ U.T
        if np.linalg.det(r) < 0: Vt[-1] *= -1; r = Vt.T @ U.T
        R[i] = r
    return R
res = {'livre': reg, 'RF': RF, 'LAMBDA': LAM}
for nome in ('frente', 'tras', 'lado_E', 'lado_D', 'giro_E', 'giro_D'):
    P = d['P_' + nome]; A = d['A_' + nome]; X = P.copy()
    for it in range(60):
        R = rotacoes(X); b = LAM * P[livre]
        for i in livre:
            for j in viz[i]:
                b[idx[i]] += 0.5 * (R[i] + R[j]) @ (R0[i] - R0[j])
                if not reg[j]: b[idx[i]] += X[j]
        Xn = X.copy(); Xn[livre] = np.column_stack([resolver(b[:, k]) for k in range(3)])
        mov = np.abs(Xn - X).max(); X = Xn
        if mov < 2e-6: break
    dP = X - P; D = np.zeros_like(R0); D[reg] = np.linalg.solve(A[reg], dP[reg][:, :, None])[:, :, 0]
    res['D_' + nome] = D; res['X_' + nome] = X
    print(nome, 'iter', it + 1, 'desloc max mm', round(np.linalg.norm(dP, axis=1).max() * 1000, 1),
          'p95 mm', round(np.percentile(np.linalg.norm(dP[reg], axis=1), 95) * 1000, 1))
np.savez(OUT, **res); print('ARAP_OK', reg.sum(), 'vértices livres')
