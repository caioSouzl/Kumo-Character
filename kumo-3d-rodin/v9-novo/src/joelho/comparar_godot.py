"""A pele no Godot é a mesma do Blender? (só leitura) python3 src/joelho/comparar_godot.py <gravação sem extensão (gravar_godot.gd)> <m_versao.npz> <c_versao.npz> <saida.json>"""
import sys, json, numpy as np; sys.path.insert(0, 'src/juntas_ombro'); from lbs import LBS
G, MF, CF, OUT = sys.argv[1:5]; J = json.load(open(G + '.json')); X = np.fromfile(G + '.f32', '<f4').reshape(len(J['amostras']), len(J['ossos']), 3, 4).astype(float); L = LBS(MF, CF); W = np.load(CF)['W']; Z = np.load(MF); sn = [str(x) for x in Z['sknome']]; Q = np.array([[1, 0, 0, 0], [0, 0, 1, 0], [0, -1, 0, 0], [0, 0, 0, 1.]]); Y = np.zeros(X.shape[:2] + (4, 4)); Y[..., :3, :] = X; Y[..., 3, 3] = 1; Y = (np.linalg.inv(Q) @ Y @ Q)[:, [J['ossos'].index(n) for n in L.nomes]]
al = np.arange(len(L.co)); nome = np.array([a[0] for a in J['amostras']]); MB, SB = L.M.copy(), L.skv.copy(); R = {}; fora = []
for a in dict.fromkeys(str(x) for x in L.fac):
    ib = np.where(L.fac == a)[0]; ig = np.where(nome == a)[0]
    if len(ig) not in (len(ib), len(ib) + 1): fora.append([a, len(ib), len(ig)]); continue
    ig = ig[-len(ib):]; p = [0., 0.]   # ação que começa no quadro 1: o Godot tem um quadro a mais no começo
    for j, g in zip(ib, ig):
        L.M, L.skv = MB, SB; x = L.deform(W, j, al); s = SB[j].copy(); s[[sn.index(n) for n in J['formas']]] = J['amostras'][g][2]; p[1] = max(p[1], float(np.abs(s - SB[j]).max())); L.M = {j: Y[g]}; L.skv = {j: s}; p[0] = max(p[0], float(np.linalg.norm(L.deform(W, j, al) - x, axis=1).max() * 1000))
    R[a] = {'pele (mm)': round(p[0], 3), 'formas': round(p[1], 5)}
T = {'godot': J['godot'], 'ossos': len(J['ossos']), 'formas': J['formas'], 'ações': len(R), 'contagem diferente': fora, 'pior diferença da pele (mm)': max(r['pele (mm)'] for r in R.values()), 'pior diferença de forma': max(r['formas'] for r in R.values()), 'por ação': R}; json.dump(T, open(OUT, 'w'), ensure_ascii=False, indent=1); print({k: v for k, v in T.items() if k != 'por ação'}); print('piores', sorted(((r['pele (mm)'], a) for a, r in R.items()), reverse=True)[:4]); print('GODOT_OK')
