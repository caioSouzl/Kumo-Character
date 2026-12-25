"""Trocas de ação: Blender (NLA) × Godot (play com mistura). python3 src/validacao_passo1/comparar_trocas.py <blender.npz> <godot.npz> <c_versao.npz> <saida.json>"""
import sys, json; sys.path[:0] = ['src/auditoria_corpo', 'src/juntas_ombro']; from corpo import *; from lbs import LBS; from scipy.spatial.transform import Rotation as Ro
A, B, CV, out = sys.argv[1:5]; a, b = LBS(A, CV), LBS(B, CV); fa = a.fac.astype(str); assert (fa == b.fac.astype(str)).all() and a.nomes == b.nomes; c = Corpo(CV); ix = np.where(c.corpo)[0][::3]; pv = c.pv[ix]; N = [str(x) for x in a.nomes]; nr = lambda M: Ro.from_matrix(M / np.linalg.norm(M, axis=-2, keepdims=True)); R = {}
G = {'braços': ('braco', 'antebraco', 'mao'), 'pernas': ('coxa', 'canela', 'pe'), 'tronco e cabeça': ('tronco', 'pescoco', 'cabeca'), 'cauda': ('cauda',)}; sel = {g: np.isin(pv, [i for i, p in enumerate(PARTES) if p.split('.')[0] in x]) for g, x in G.items()}
semb = lambda n: n.startswith('Cauda_') or n in ('Boca_Abrir', 'Lingua_Lancar', 'Piscar')
for t in dict.fromkeys(fa):
    k = np.where(fa == t)[0]; E = np.array([np.linalg.norm(a.deform(c.W, j, ix) - b.deform(c.W, j, ix), axis=1) * 1000 for j in k[::2]]); R[t] = {g: [round(float(E[:, s].max()), 1), int(E[:, s].max(1).argmax()) * 2] for g, s in sel.items()} | {'fim': round(float(E[-1].max()), 1), 'so_parte_do_corpo': any(semb(x) for x in t.split(' > '))}
    # tremida: maior giro de um osso do braço entre duas imagens de 1/60 s
    for v, L in (('blender', a), ('godot', b)): r = {n: float(np.degrees((nr(L.M[k[:-1], N.index(n), :3, :3]).inv() * nr(L.M[k[1:], N.index(n), :3, :3])).magnitude()).max()) for n in ('upper_arm.L', 'upper_arm.R', 'forearm.L', 'forearm.R', 'hand.L', 'hand.R')}; m = max(r, key=r.get); R[t]['passo_' + v] = [m, round(r[m], 1)]
json.dump(R, open(out, 'w'), ensure_ascii=False, indent=1)
for nome, f in (('corpo inteiro nas duas', False), ('uma delas só mexe rosto ou cauda', True)):
    r = {t: x for t, x in R.items() if x['so_parte_do_corpo'] == f}; print('##', nome, len(r)); [print(' ', g, 'mediana', np.median([x[g][0] for x in r.values()]), 'pior', max((x[g][0], t) for t, x in r.items())) for g in G]
    [print('   ', t, x) for t, x in sorted(r.items(), key=lambda y: -y[1]['braços'][0])[:6]]
