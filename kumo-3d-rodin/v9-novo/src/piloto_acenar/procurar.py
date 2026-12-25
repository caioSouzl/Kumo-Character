"""Procura os giros constantes (upper_arm.R, forearm.R, hand.R) que dão a palma da G25 sem a mão entrar na cabeça. python3 src/piloto_acenar/procurar.py <saida.json> [folga mm] [giro livre °] [peso do braço] [altura que a mão pode descer em relação à G25, mm] [peso do vaivém]
Custo: folga mínima até a cabeça em cada quadro, giro da mão em relação à G25 (com tolerância), tamanho da mudança em cada osso (quanto menos, melhor) e limites do rig com 5° de sobra."""
import sys, json; sys.path.insert(0, 'src/piloto_acenar'); from modelo import *; from scipy.optimize import least_squares
LIM = {'upper_arm.R': ((-102.3, 170), (-118.6, 126.3), (-150, 97.9)), 'forearm.R': ((-33, 145), (-80, 80), (-87.5, 54.2)), 'hand.R': ((-70, 70), (-60, 60), (-53.8, 40))}
b = Braco(); av = PA + '/../av/'; z = np.load(av + 'G25.npz'); G = z['maoR'][z['fac'] == ACAO, 1]; g1 = np.load(av + 'g1.npz'); H1 = g1['maoR'][g1['fac'] == ACAO, 1]; ih = b.nm.index('hand.R'); fs = slice(None, None, 2); b.js = b.js[fs]; b.base = b.base[fs]; b.Mp = b.Mp[fs]; b.k = {n: k[fs] for n, k in b.k.items()}; G = G[fs]; H1 = H1[fs]; Zg = z['mao'][z['fac'] == ACAO, 1][fs]; Zc = 1000 * (Zg - Zg.mean(0))
M0, P0 = b.matrizes(); fixo = np.einsum('fji,fjk->fik', M0[:, ih, :3, :3], H1)   # mão da malha em relação ao osso da mão
def partes(x): y = np.asarray(x[:9]).reshape(3, 3); return dict(antes={n: y[i] for i, n in enumerate(CAD)}, depois={'forearm.R': [0, x[9], 0]})   # o último giro é a pronação: em torno do próprio antebraço (y do osso), sem mudar o plano em que o cotovelo balança
def medir_(x):
    M, P = b.matrizes(**partes(x)); X = b.pele(M); return M, P, X, b.folga(X, b.mao).min(1), b.folga(X, b.ant).min(1), M[:, ih, :3, :3] @ fixo
def erro_giro(R): return (Ro.from_matrix(G).inv() * Ro.from_matrix(R)).as_rotvec(degrees=True)
def residuos(x, folga, tol, wb, desce, vai=0.):
    M, P, X, fm, fa, R = medir_(x); e = erro_giro(R); n = np.linalg.norm(e, axis=1); m = X[:, b.mao].mean(1); mc = 1000 * (m - m.mean(0)); r = [vai * (mc - Zc)[:, [0, 2]].ravel() / 12, np.maximum(1000 * (Zg[:, 2] - m[:, 2]) - desce, 0) / 12, np.maximum(folga - fm, 0) / 4, np.maximum(folga - 5 - fa, 0) / 4, np.maximum(n - tol, 0) / 6, np.asarray(x[:3]) / 9 * wb, np.asarray(x[3:6]) / 12 * wb, np.asarray(x[6:9]) / 7 * wb, [x[9] / 25 * wb]]
    for q in CAD:
        E = Ro.concatenate(b.chaves(q, **partes(x))).as_euler('xyz', degrees=True)
        for i in range(3): r += [np.maximum(E[:, i] - LIM[q][i][1] + 5, 0) / 2, np.maximum(LIM[q][i][0] + 5 - E[:, i], 0) / 2]
    return np.concatenate(r)
if __name__ == '__main__':
    folga, tol, wb, desce, vai = (float(a) for a in (sys.argv[2:7] + ['18', '15', '1', '999', '0'][len(sys.argv) - 2:])); m = None
    for s in range(3):
        rng = np.random.default_rng(s); x0 = rng.normal(0, 8 * s, 10); o = least_squares(residuos, x0, args=(folga, tol, wb, desce, vai), diff_step=1e-3, x_scale=10, max_nfev=40); m = o if m is None or o.cost < m.cost else m
    x = m.x; M, P, X, fm, fa, R = medir_(x); n = np.linalg.norm(erro_giro(R), axis=1); eu = {q: Ro.concatenate(b.chaves(q, **partes(x))).as_euler('xyz', degrees=True) for q in CAD}
    r = {**{k: {q: np.round(v, 3).tolist() for q, v in d.items()} for k, d in partes(x).items()}, 'tam': {q: round(float(max(np.degrees((k0.inv() * k1).magnitude()) for k0, k1 in zip(b.k[q], b.chaves(q, **partes(x))))), 1) for q in CAD}, 'custo': round(float(m.cost), 2), 'folga_mao': [round(float(fm.min())), round(float(np.median(fm))), round(float(fm.max()))], 'folga_ant': [round(float(fa.min())), round(float(np.median(fa)))], 'giro_vs_G25': [round(float(n.min()), 1), round(float(n.max()), 1)], 'euler': {q: [e.min(0).round().tolist(), e.max(0).round().tolist()] for q, e in eu.items()}, 'vaivem_xz': np.ptp(1000 * X[:, b.mao].mean(1), axis=0)[[0, 2]].round().tolist(), 'mao': X[:, b.mao].mean(1)[[0, 3, 6, 9]].round(2).tolist()}; json.dump(r, open(sys.argv[1], 'w'), indent=1); print(sys.argv[1:], json.dumps({k: v for k, v in r.items()}))
