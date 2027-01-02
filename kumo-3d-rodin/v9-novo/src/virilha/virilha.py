"""Virilha direita: uma forma que deixa mais rasa a dobra entre a coxa e a barriga, quando ele agacha fundo. Fora do Blender, não grava .blend.
  ENTERRADO_SO=<enterrado.so> python3 src/virilha/virilha.py <c_e1e9.npz> <m_e1e9.npz> <caminho.npz> <saida.json> [opção=valor]
  c_: auditoria_corpo/extrair.py; m_: pernas/matrizes_limpas.py; caminho: agachar/fundo/caminho.py, do Parado até a pose Agachado.
  Em cada passo da descida, os pontos em volta da dobra vão um pouco para o meio dos vizinhos (voltas): o fundo da dobra sobe e as duas paredes deixam de se cruzar. O efeito some a `raio` m da dobra, e quem está à vista na pose mexe pouco (`vista`), para a coxa não ganhar quinas.
  Quem move a forma é o giro da coxa para a frente, em relação ao quadril. Ela vale zero até `de` graus; o script para se alguma das 43 animações passar daí.
  Não mudam: cauda, os 15 travados e os vizinhos deles."""
import sys, json; sys.path[:0] = ['src/auditoria_corpo', 'src/juntas_ombro']; from corpo import *; from lbs import LBS; from scipy.spatial.transform import Rotation as Ro; from scipy.sparse import diags
T15 = [1629, 1630, 1631, 1632, 1633, 1634, 1635, 1852, 1854, 1932, 1936, 1937, 1943, 1948, 2142]; FUNDO = [557, 2219, 2221, 2222]; s3 = lambda x: (lambda y: y * y * (3 - 2 * y))(np.clip(x, 0, 1))   # FUNDO: a linha do fundo da dobra
CO, MA, CAM, OUT = sys.argv[1:5]; op = dict(raio=.10, some=.05, voltas=3, vista=.25, de=83, ate=99) | {k: float(v) for k, v in (x.split('=') for x in sys.argv[5:])}; c = Corpo(CO); n = c.nv; W = c.W / c.W.sum(1, keepdims=True); z = np.load(CAM); nm = [str(x) for x in z['nomes']]
A, B = c.edges.T; g = coo_matrix((np.linalg.norm(c.co[A] - c.co[B], axis=1), (A, B)), (n, n)).tocsr(); v = coo_matrix((np.ones(2 * len(A)), (np.r_[A, B], np.r_[B, A])), (n, n)).tocsr(); viz = diags(1 / np.maximum(np.asarray(v.sum(1)).ravel(), 1)) @ v
trava = (W[:, [i for i, x in enumerate(c.gn) if x.startswith('tail')]].sum(1) > 1e-6) | ~c.corpo; trava[T15] = True; dist = lambda i: dijkstra(g, False, indices=i, min_only=True)
ok = s3((op['raio'] - dist(FUNDO)) / op['some']) * s3((dist(np.where(trava & c.corpo)[0]) - .01) / .05); ok[trava | (c.co[:, 0] > -.11)] = 0; av = (c.medir(z['V'][-1].astype(float))[0][:n] <= 0) & c.corpo; o2 = ok * np.where(av, op['vista'], 1); ok = np.minimum(ok, .5 * o2 + .5 * (viz @ o2)); ok[trava | (c.co[:, 0] > -.11)] = 0


def suave(X, voltas):
    Y = X.copy()
    for i in range(int(np.ceil(voltas))): Y += .5 * min(1, voltas - i) * ok[:, None] * (viz @ Y - Y)
    return Y


giro = lambda M, h, t: Ro.from_matrix(np.swapaxes(M[:, h, :3, :3], 1, 2) @ M[:, t, :3, :3]).as_quat(); ang = lambda q, e: np.degrees(2 * np.arctan2(q[:, :3] @ e * np.sign(q[:, 3]), np.abs(q[:, 3])))   # giro em volta de um eixo só, como o driver mede
MM, VV = z['M'].astype(float), z['V'].astype(float); q = giro(MM, nm.index('hips'), nm.index('thigh.R')); eixo = q[-1, :3] * np.sign(q[-1, 3]); eixo /= np.linalg.norm(eixo); th = ang(q, eixo)
L = LBS(MA, CO); ta = ang(giro(L.M, L.nomes.index('hips'), L.nomes.index('thigh.R')), eixo); fac = L.fac.astype(str); top = sorted(((round(float(ta[fac == a].max()), 1), a) for a in dict.fromkeys(fac) if (fac == a).any()), reverse=True)[:4]; print('coxa direita mais dobrada nas animações', top, '| na descida', th.round(0).astype(int).tolist())
if top[0][0] >= op['de']: sys.exit('PARADO: uma animação passa do ponto em que a forma liga')
P = np.einsum('vb,fbij->fvij', W, MM[:, [nm.index(x) for x in c.gn], :3, :3]); u = s3((th - op['de']) / (op['ate'] - op['de'])); k = len(MM) - 1; D = np.linalg.solve(P[k], (suave(VV[k], op['voltas']) - VV[k])[..., None])[..., 0]; vl = np.where(np.linalg.norm(D, axis=1) > 2e-4)[0]
gr = np.linspace(op['de'], op['ate'], 7); json.dump({'base': 'kumo_v9_O_corrigido_e1e9.blend', 'nome': 'Corr_virilha', 'opções': op, 'coxa mais dobrada nas animações (graus)': top[0], 'formas': {'R': {'eixo_do_giro': eixo.tolist(), 'dobra_graus': gr.round(3).tolist(), 'curvas': [s3((gr - op['de']) / (op['ate'] - op['de'])).round(6).tolist()], 'vertices': vl.tolist(), 'formas': [D[vl].round(7).tolist()]}}}, open(OUT, 'w'))
print('VIRILHA_OK', len(vl), 'pontos, maior', round(np.linalg.norm(D, axis=1).max() * 1000), 'mm;', len(set(T15) & set(vl.tolist())), 'travados')
