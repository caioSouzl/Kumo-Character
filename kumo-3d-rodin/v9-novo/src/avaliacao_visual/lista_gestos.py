"""Lista de fotos dos gestos: corpo de frente, três quartos do lado da mão e a mão de perto. python3 src/avaliacao_visual/lista_gestos.py <pasta av> <Acao[:q],...>"""
import sys, json, numpy as np
D = sys.argv[1]; Q = json.load(open(f'{D}/quadros.json'))
for v in ('orig', 'G25', 'g1'):
    Z = np.load(f'{D}/{v}.npz'); fac = Z['fac']; L = []
    for x in sys.argv[2].split(','):
        a, *q = x.split(':'); q = int(q[0]) if q else Q[a]['q']; l = Q[a]['mao']; j = np.where(fac == a)[0][q]; t = q / 24 + (1 / 24 if a == 'Pose_Apresentacao' else 0); m = Z['mao'][j, 'ED'.index(l)]; s = 1 if l == 'E' else -1; b = dict(acao=a, t=t)
        L += [dict(b, nome=f'{v}_{a}_f', ang=0, alvo=[0, 0, 1.0], tam=2.15), dict(b, nome=f'{v}_{a}_q', ang=s * 40, alvo=[0, 0, 1.0], tam=2.15), dict(b, nome=f'{v}_{a}_m', ang=0, alvo=[float(y) for y in m], tam=.55), dict(b, nome=f'{v}_{a}_n', ang=s * 40, alvo=[float(y) for y in m], tam=.55)]
    json.dump(L, open(f'{D}/lista_{v}.json', 'w')); print(len(L))
