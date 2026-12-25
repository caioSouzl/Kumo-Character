"""Gravação do Godot (gravar_piloto.gd) → o mesmo npz das ferramentas do Blender. python3 src/piloto_acenar/godot_npz.py <gravação sem extensão> <m_versao.npz> <saida.npz>"""
import sys, json, numpy as np
G, R, out = sys.argv[1:4]; J = json.load(open(G + '.json')); X = np.fromfile(G + '.f32', '<f4').reshape(len(J['amostras']), len(J['ossos']), 3, 4).astype(float); B = dict(np.load(R)); N = [str(x) for x in B['nomes']]; Q = np.array([[1, 0, 0, 0], [0, 0, 1, 0], [0, -1, 0, 0], [0, 0, 0, 1.]]); Y = np.zeros(X.shape[:2] + (4, 4)); Y[..., :3, :] = X; Y[..., 3, 3] = 1; Y = np.linalg.inv(Q) @ Y @ Q; M = np.tile(np.eye(4), (len(Y), len(N), 1, 1)); falta = [n for n in N if n not in J['ossos']]
for i, n in enumerate(N):
    if n in J['ossos']: M[:, i] = Y[:, J['ossos'].index(n)]
fa = np.array([a[0] for a in J['amostras']]); sn = [str(x) for x in B['sknome']]; V = np.zeros((len(fa), len(sn)), np.float32); V[:, 0] = B['skv'][0, 0]
for i, k in enumerate(['frente', 'tras', 'lado_E', 'lado_D', 'giro_E', 'giro_D']):
    if 'Corr_cabeca_' + k in sn: V[:, sn.index('Corr_cabeca_' + k)] = [a[2][i] for a in J['amostras']]
B.update(M=M.astype(np.float32), fac=fa, skv=V); np.savez(out, tempo=np.array([a[1] for a in J['amostras']]), **B); print('NPZ_OK', len(fa), 'ossos sem par', falta)
