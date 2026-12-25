"""Põe a gravação do Godot no formato de matrizes.py, para medir com as mesmas ferramentas do Blender.
python3 src/validacao_passo1/godot_para_npz.py <godot sem extensão> <m_versao.npz> <saida.npz> tudo|meios|1/2     meios = só entre um quadro e outro, nas ações que têm chave de braço"""
import sys, json, numpy as np
G, R, out, q = sys.argv[1:5]; J = json.load(open(G + '.json')); X = np.fromfile(G + '.f32', '<f4').reshape(len(J['amostras']), len(J['ossos']), 3, 4).astype(float); B = dict(np.load(R)); N = [str(x) for x in B['nomes']]; Q = np.array([[1, 0, 0, 0], [0, 0, 1, 0], [0, -1, 0, 0], [0, 0, 0, 1.]]); Y = np.zeros(X.shape[:2] + (4, 4)); Y[..., :3, :] = X; Y[..., 3, 3] = 1; Y = (np.linalg.inv(Q) @ Y @ Q)[:, [J['ossos'].index(n) for n in N]]
fa = np.array([a[0] for a in J['amostras']]); t = np.array([a[1] for a in J['amostras']]); m = fa != 'repouso'
if q == 'meios': semb = {a for a in dict.fromkeys(fa) if a.startswith('Cauda_') or a in ('Boca_Abrir', 'Lingua_Lancar', 'Piscar')}; m &= (np.round(t * 48).astype(int) % 2 == 1) & ~np.isin(fa, list(semb))
if q == '1/2': m &= np.round(t * 60).astype(int) % 2 == 1
sn = [str(x) for x in B['sknome']]; V = np.zeros((len(fa), len(sn)), np.float32); V[:, 0] = B['skv'][0, 0]
for i, k in enumerate(['frente', 'tras', 'lado_E', 'lado_D', 'giro_E', 'giro_D']): V[:, sn.index('Corr_cabeca_' + k)] = [a[2][i] for a in J['amostras']]
B.update(M=Y[m].astype(np.float32), fac=fa[m], skv=V[m]); np.savez(out, tempo=t[m], **B); print('NPZ_OK', m.sum())
