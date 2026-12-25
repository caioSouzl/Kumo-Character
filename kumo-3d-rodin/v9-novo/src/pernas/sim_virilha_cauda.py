"""SIMULAÇÃO de pesos (nada é gravado em .blend): virilha suavizada e base da cauda sem peso de coxa.
    python3 src/pernas/sim_virilha_cauda.py <conf.npz> <pesos_G25.npz> <saida.npz> travados|livres
  virilha: média com os vizinhos, 20 vezes, em volta do alto das coxas (sem cauda e sem mãos).
  cauda:   o peso de thigh.L/R dos vértices com peso de cauda passa para hips; 'travados' mantém os 15 vértices como estão."""
import collections
from coxa_cauda import *
C, P, O, modo = sys.argv[1:5]; q = np.load(P); W = q['W'].astype(float); gn = [str(x) for x in q['gnomes']]; g = gn.index; Z = np.load(C); co = Z['co']; N = len(co); z = co[:, 2]
E = next(Z[k] for k in ('edges', 'arestas', 'E') if k in Z.files); adj = collections.defaultdict(list); [(adj[a].append(b), adj[b].append(a)) for a, b in E]
soma = lambda *p: W[:, [i for i, n in enumerate(gn) if n.startswith(p)]].sum(1); ct = soma('tail'); mao = soma('hand', 'dedo', 'polegar', 'metacarpo', 'forearm') > .05
c = (W[:, g('thigh.L')] > .02) & (ct < .05) & ~mao & (z > .33); m = c.copy(); [m.__setitem__(adj[v], True) for v in np.where(c)[0]]; idx = np.where(m & (ct < .05) & ~mao & (z > .36) & (z < .6))[0]; V = W.copy()
for _ in range(20):
    U = V.copy()
    for i in idx: U[i] = .5 * V[i] + .5 * V[adj[i]].mean(0)
    V = U
for i in idx: V[i, np.argsort(-V[i])[4:]] = 0; V[i] /= V[i].sum()
k = np.clip((ct - .02) / .25, 0, 1); k = k * k * (3 - 2 * k)
if modo == 'travados': k[T15] = 0
for s in 'LR': d = V[:, g('thigh.' + s)] * k; V[:, g('thigh.' + s)] -= d; V[:, g('hips')] += d
print('vértices que mudam', int((np.abs(V - W).max(1) > 1e-3).sum()), '| dos 15:', int((np.abs(V - W).max(1) > 1e-3)[T15].sum())); np.savez_compressed(O, W=V.astype(np.float32), gnomes=np.array(gn))
