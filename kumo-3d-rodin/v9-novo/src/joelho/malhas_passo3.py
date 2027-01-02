"""Corpos para as fotos do passo 3 (malha= de agachar/poses.py). python3 src/joelho/malhas_passo3.py <poses.json do passo 3> <cA.npz (fundo/caminho.py na cópia)> <c_oficial> <m_oficial> <c_p2> <m_p2> <c_p3> <m_p3> <pasta de saida>
  tA00 a tA24: descida até a pose Agachado. tW, tR, tP: Caminhar, Correr, Pular a cada 2 quadros. hK, dK, tK 0 a 7: oficial, passo 2 e passo 3 no quadro que mais muda de cada ação de K."""
import sys, json, numpy as np; sys.path.insert(0, 'src/juntas_ombro'); from lbs import LBS
CFG, CAM, *F, OUT = sys.argv[1:]; pose = json.load(open(CFG))['Agachado']; V = np.load(CAM)['V']; o = {f'tA{i:02d}': V[i].astype('f4') for i in range(25)}; cfg = {k: pose for k in o}; K = ['KQ_Andar', 'KQ_Trotar', 'KQ_Levantar', 'KQ_Pousar', 'KQ_Sentar', 'O_Agachar', 'O_Correr', 'Comemorar']
L = [LBS(m, c) for c, m in zip(F[::2], F[1::2])]; W = [np.load(c)['W'] for c in F[::2]]; al = np.arange(len(L[0].co)); pele = lambda v, j: L[v].deform(W[v], j, al).astype('f4'); qua = []
for q, a in (('W', 'Caminhar'), ('R', 'Correr'), ('P', 'Pular')):
    for i, j in enumerate(np.where(L[2].fac == a)[0][::2]): o[f't{q}{i:02d}'] = pele(2, j)
for i, a in enumerate(K):
    js = np.where(L[2].fac == a)[0]; j = max(js, key=lambda j: np.linalg.norm(pele(1, j) - pele(2, j), axis=1).max()); qua.append([a, int(j - js[0])]); o.update({f'{k}K{i}': pele(v, j) for v, k in enumerate('hdt')})
for k in o: cfg.setdefault(k, {'acao': 'Parado:0'})
np.savez(OUT + '/malhas_v.npz', **o); json.dump(cfg, open(OUT + '/cfg.json', 'w')); json.dump(qua, open(OUT + '/quadros.json', 'w')); print('MALHAS_OK', len(o), qua)
