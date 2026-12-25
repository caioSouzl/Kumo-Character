"""Blender × Godot, osso por osso e vértice por vértice, nos quadros e nos meios quadros (só leitura).
python3 src/validacao_passo1/comparar_godot.py <blender meio.npz> <c_versao.npz> <godot sem extensão> <saida.json>"""
import sys, json; sys.path[:0] = ['src/auditoria_corpo', 'src/juntas_ombro']; from corpo import *; from lbs import LBS; from scipy.spatial.transform import Rotation as Ro
B, CV, G, out = sys.argv[1:5]; z = np.load(B); N = [str(x) for x in z['nomes']]; fac = z['fac'].astype(str); M = z['M'].astype(float); J = json.load(open(G + '.json')); X = np.fromfile(G + '.f32', '<f4').reshape(len(J['amostras']), len(J['ossos']), 3, 4).astype(float); Q = np.array([[1, 0, 0, 0], [0, 0, 1, 0], [0, -1, 0, 0], [0, 0, 0, 1.]]); Y = np.zeros(X.shape[:2] + (4, 4)); Y[..., :3, :] = X; Y[..., 3, 3] = 1; Y = np.linalg.inv(Q) @ Y @ Q; ig = [J['ossos'].index(n) for n in N]
R = {'godot': J['godot'], 'duracao': {}, 'acoes': {}}; ga = np.array([a[0] for a in J['amostras']]); gt = np.array([a[1] for a in J['amostras']]); c = Corpo(CV); L = LBS(B, CV); bra = [i for i, n in enumerate(N) if n.split('.')[0] in ('shoulder', 'upper_arm', 'forearm', 'hand')]; Er, Ep, Ev = [], [], []
par = np.zeros(len(fac), int); inteiro = np.zeros(len(fac), bool)
for a in dict.fromkeys(fac): k = np.where(fac == a)[0]; h = np.where(ga == a)[0]; d = J['animacoes'][a]; R['duracao'][a] = [round((len(k) - 1) / 48, 4), round(d['duracao'], 4), d['loop']]; ini = int(round((d['duracao'] - (len(k) - 1) / 48) * 48)); assert ini in (0, 2), (a, ini); par[k] = h[ini:ini + len(k)]; inteiro[k[::2]] = True
H = par; D = Y[H][:, ig]; Er = np.degrees((Ro.from_matrix(D[..., :3, :3].reshape(-1, 3, 3) / np.linalg.norm(D[..., :3, :3].reshape(-1, 3, 3), axis=1, keepdims=True)).inv() * Ro.from_matrix(M[..., :3, :3].reshape(-1, 3, 3) / np.linalg.norm(M[..., :3, :3].reshape(-1, 3, 3), axis=1, keepdims=True))).magnitude()).reshape(len(fac), -1)
Ev = np.zeros(len(fac))
R['vertices'] = 'corpo inteiro, 1 a cada 3'; ix = np.arange(0, c.nv, 3)
W = c.W[ix][:, L.ix]; W = W / W.sum(1, keepdims=True); DM = D - M   # diferença das matrizes da pele: Σ peso × (Mgodot − Mblender) × posição de repouso
for j in range(len(fac)): Ev[j] = np.linalg.norm(np.einsum('vb,bij,vj->vi', W, DM[j][:, :3], np.c_[L.base(j)[ix], np.ones(len(ix))], optimize=True), axis=1).max() * 1000
for a in dict.fromkeys(fac):
    k = fac == a; r = {}
    for n, m in (('quadro', k & inteiro), ('meio', k & ~inteiro)):
        if not m.any(): continue
        e = Er[m]; b = np.unravel_index(e.argmax(), e.shape); eb = e[:, bra]; r[n] = {'graus': round(float(e.max()), 3), 'osso': N[b[1]], 'braco_graus': round(float(eb.max()), 3), 'pele_mm': round(float(Ev[m].max()), 3), 'amostra': int(np.where(m)[0][Ev[m].argmax()] - np.where(k)[0][0]) / 2}
    R['acoes'][a] = r
for n, m in (('quadro', inteiro), ('meio', ~inteiro)): R[n] = {'amostras': int(m.sum()), 'graus_max': round(float(Er[m].max()), 3), 'pele_mm_max': round(float(Ev[m].max()), 3), 'pele_mm_mediana': round(float(np.median(Ev[m])), 4), 'amostras_com_mais_de_1_mm': int((Ev[m] > 1).sum()), 'braco_graus_max': round(float(Er[m][:, bra].max()), 3)}
json.dump(R, open(out, 'w'), ensure_ascii=False, indent=1); print({k: R[k] for k in ('godot', 'quadro', 'meio')}); print('duração diferente', {a: d for a, d in R['duracao'].items() if abs(d[0] - d[1]) > 1e-3}, 'loops', {d[2] for d in R['duracao'].values()}); [print(a, r) for a, r in sorted(R['acoes'].items(), key=lambda x: -max(v['pele_mm'] for v in x[1].values()))[:14]]
