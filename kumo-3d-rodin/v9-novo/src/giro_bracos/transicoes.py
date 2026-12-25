"""Transições entre ações como o Godot faz (mistura local osso a osso, quatérnio + posição). Só simulação.
  python3 src/giro_bracos/transicoes.py <pasta> <repouso.json> <versao> <saida m.npz>   → matrizes das misturas; mede o salto do braço"""
import sys, json; sys.path.insert(0, 'src/auditoria_corpo'); from corpo import *
from scipy.spatial.transform import Rotation as Ro, Slerp
D, REP, V, OUT = sys.argv[1:5]; c = Corpo(f'{D}/c_{V}.npz'); B = dict(np.load(f'{D}/m_{V}.npz')); rep = {k: np.array(v) for k, v in json.load(open(REP)).items()}; nm = [str(x) for x in B['nomes']]; fac = B['fac'].astype(str); ac = list(dict.fromkeys(fac)); M = B['M'].astype(float); ini = {a: int(np.where(fac == a)[0][0]) for a in ac}; fim = {a: int(np.where(fac == a)[0][-1]) for a in ac}
pai = {b: str(p) for b, p in zip(c.ossos, c.pai)}
def sobe(b):
    p = pai.get(b, '')
    while p and p not in nm: p = pai.get(p, '')
    return p
ordem = [b for b in map(str, c.ossos) if b in nm]; P = {b: sobe(b) for b in ordem}; Rm = np.stack([rep[b] for b in nm]); Ri = np.linalg.inv(Rm)
def loc(j): A = M[j] @ Rm; return {b: (np.linalg.inv(A[nm.index(P[b])]) @ A[nm.index(b)] if P[b] else A[nm.index(b)]) for b in ordem}
def mistura(a, b, t):
    A, B_ = loc(a), loc(b); o = np.zeros((len(nm), 4, 4)); G = {}
    for n in ordem:
        x, y = A[n], B_[n]; sx, sy = np.linalg.norm(x[:3, :3], axis=0), np.linalg.norm(y[:3, :3], axis=0); m = np.eye(4); m[:3, :3] = Slerp([0, 1], Ro.from_matrix(np.stack([x[:3, :3] / sx, y[:3, :3] / sy])))([t]).as_matrix()[0] * (sx * (1 - t) + sy * t); m[:3, 3] = x[:3, 3] * (1 - t) + y[:3, 3] * t; G[n] = G[P[n]] @ m if P[n] else m; o[nm.index(n)] = G[n] @ Ri[nm.index(n)]
    return o
loop = 'Parado'; pares = [(loop, a) for a in ac if a != loop] + [(a, loop) for a in ac if a != loop] + [('Caminhar', 'Correr'), ('Correr', 'Pular'), ('Pular', 'Caminhar'), ('Caminhar', 'Piscar'), ('KQ_Parado', 'KQ_Sentar'), ('KQ_Sentar', 'KQ_Sentado'), ('KQ_Sentado', 'KQ_Levantar'), ('KQ_Levantar', 'KQ_Parado'), ('KQ_Parado', 'KQ_Andar'), ('KQ_Andar', 'KQ_Trotar'), ('KQ_Trotar', 'KQ_No_Ar'), ('KQ_No_Ar', 'KQ_Pousar'), ('KQ_Pousar', 'KQ_Parado'), ('KQ_Parado', 'KQ_Conversar'), ('KQ_Parado', 'KQ_Mexer'), ('KQ_Parado', 'KQ_Levar_Golpe'), ('O_Andar', 'O_Correr'), ('O_Andar', 'O_Acenar'), ('O_Pensando', 'O_Duvida'), ('Piscar', 'KQ_Parado')]
TS = (.25, .5, .75); mm, nf, sk, salto = [], [], [], {}; BR = [f'{x}.{l}' for l in 'LR' for x in ('upper_arm', 'forearm', 'hand')]
for a, b in pares:
    i, j = fim[a], ini[b]
    for t in TS: mm.append(mistura(i, j, t)); nf.append(f'{a} > {b}'); sk.append(B['skv'][i] * (1 - t) + B['skv'][j] * t)
    salto[f'{a} > {b}'] = {n: round(float(np.degrees((Ro.from_matrix(M[i, nm.index(n), :3, :3]) * Ro.from_matrix(M[j, nm.index(n), :3, :3]).inv()).magnitude())), 1) for n in BR}
chk = np.abs(mistura(ini['Correr'] + 3, ini['Correr'] + 3, .5) - M[ini['Correr'] + 3]).max(); assert chk < 1e-3, chk
B.update(M=np.array(mm, np.float32), fac=np.array(nf), skv=np.array(sk, np.float32)); np.savez_compressed(OUT, **B); json.dump(salto, open(OUT.replace('.npz', '_salto.json'), 'w')); print('TRANS_OK', V, len(pares), len(mm), 'conferência', chk)
