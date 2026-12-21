"""Medidas do foco F (shoulder.R no pescoço), fora do Blender.
python3 src/juntas_ombro/metricas_f.py <mat_anim.npz> <mat_cabeca.npz> <conf.npz> <polys.npz> <saida.json> [regioes=E] rotulo=pesos.npz ...
Regiões (repouso; eixo do pescoço em x −0,07, y −0,02):
  pescoco    até 13 cm do eixo, z 1,00 a 1,20 (inclui a nuca e a base com peso de head);
  base_D/E   13 a 26 cm do eixo, z 1,00 a 1,16, lado direito (x < −0,07) ou esquerdo;
  ombro_D    x < −0,20, z 0,95 a 1,10;  axila_D  x < −0,20, z 0,84 a 0,95.
  Com regioes=E (foco G): pescoco, base_E, base_D, ombro_E (x > 0,06, z 0,95 a 1,10), axila_E (x > 0,06, z 0,84 a 0,95)
  e peito (frente, y < −0,06, x −0,20 a 0,06, z 0,85 a 1,00).
Por região, arestas de 5 mm ou mais: esticam >30% e >100%, encolhem mais de 25%, e dobras (ângulo entre faces vizinhas
cresce mais de 60° desde o repouso). Totais nas 43 animações, no KQ_Trotar, e por pose de cabeça/ombro.
  Atenção: uma dobra só conta se as duas faces estiverem inteiras dentro das regiões medidas. Por isso o total de dobras de uma
  região na borda muda entre o modo padrão e regioes=E; compare dobras só entre casos do mesmo modo."""
import sys, os, json
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from lbs import LBS
a = sys.argv[1:]; LADO_E = 'regioes=E' in a; a = [s_ for s_ in a if s_ != 'regioes=E']; LA = LBS(a[0], a[2]); LC = LBS(a[1], a[2]); co = LA.co; E = LA.edges
z = np.load(a[3]); fl, n = z['flat'], z['n']; st = np.concatenate([[0], np.cumsum(n)]); P = [fl[st[i]:st[i + 1]] for i in range(len(n))]
r = np.linalg.norm(co[:, :2] - [-0.07, -0.02], axis=1); x = co[:, 0]; zz = co[:, 2]
REG = {'pescoco': (r < 0.13) & (zz > 1.0) & (zz < 1.20), 'base_D': (r >= 0.13) & (r < 0.26) & (zz > 1.0) & (zz < 1.16) & (x < -0.07),
       'base_E': (r >= 0.13) & (r < 0.26) & (zz > 1.0) & (zz < 1.16) & (x >= -0.07),
       'ombro_D': (x < -0.20) & (zz > 0.95) & (zz < 1.10), 'axila_D': (x < -0.20) & (zz > 0.84) & (zz <= 0.95)}
if LADO_E:
    REG = {k: REG[k] for k in ('pescoco', 'base_E', 'base_D')}
    REG.update({'ombro_E': (x > 0.06) & (zz > 0.95) & (zz < 1.10), 'axila_E': (x > 0.06) & (zz > 0.84) & (zz <= 0.95),
                'peito': (co[:, 1] < -0.06) & (x > -0.20) & (x <= 0.06) & (zz > 0.85) & (zz <= 1.0)})
todo = np.zeros(len(co), bool)
for m in REG.values(): todo |= m
L0 = np.linalg.norm(co[E[:, 0]] - co[E[:, 1]], axis=1); ok = todo[E[:, 0]] & todo[E[:, 1]] & (L0 >= 0.005)
Es = E[ok]; L0s = L0[ok]
FS = [k for k, p in enumerate(P) if todo[p].all()]
vs = np.unique(np.concatenate([Es.ravel()] + [P[k] for k in FS])); pos = -np.ones(len(co), int); pos[vs] = np.arange(len(vs))
ea, eb = pos[Es[:, 0]], pos[Es[:, 1]]
PL = [pos[P[k]] for k in FS]
import collections
ed = collections.defaultdict(list)
for fi, p in enumerate(PL):
    for u, v in zip(p, np.roll(p, -1)): ed[(min(u, v), max(u, v))].append(fi)
adj = np.array([v for v in ed.values() if len(v) == 2]); adjv = np.array([k[0] for k, v in ed.items() if len(v) == 2])
regE = {k: m[Es[:, 0]] & m[Es[:, 1]] for k, m in REG.items()}; regA = {k: m[vs[adjv]] for k, m in REG.items()}


def normais(X):
    N = np.zeros((len(PL), 3))
    for i, p in enumerate(PL):
        q = X[p]
        for k in range(1, len(p) - 1): N[i] += np.cross(q[k] - q[0], q[k + 1] - q[0])
    return N / np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-12)


def ang(N): return np.degrees(np.arccos(np.clip((N[adj[:, 0]] * N[adj[:, 1]]).sum(1), -1, 1)))


A0 = ang(normais(co[vs]))


def medir(X):
    l = np.linalg.norm(X[ea] - X[eb], axis=1) / L0s - 1; d = ang(normais(X)) - A0
    return {k: [int((l[m] > 0.3).sum()), int((l[m] > 1).sum()), int((l[m] < -0.25).sum()), int((d[regA[k]] > 60).sum())] for k, m in regE.items()}


TROTE = 'KQ_Trotar'
CH = ['>30%', '>100%', 'encolhe>25%', 'dobras']
out = {'regioes': {k: int(m.sum()) for k, m in REG.items()}, 'colunas': CH, 'casos': {}}
for spec in a[5:]:
    nm, f = spec.split('='); W = np.load(f)['W']; tot = {k: np.zeros(4, int) for k in REG}; tro = {k: np.zeros(4, int) for k in REG}
    pico = {k: np.zeros(4, int) for k in REG}; poran = collections.defaultdict(lambda: np.zeros(4, int))
    for j in range(len(LA.fac)):
        R = medir(LA.deform(W, j, vs)); an = str(LA.fac[j])
        for k, v in R.items():
            v = np.array(v); tot[k] += v; pico[k] = np.maximum(pico[k], v); poran[(an, k)] += v
            if an == TROTE: tro[k] += v
    poses = {str(LC.fac[j]): medir(LC.deform(W, j, vs)) for j in range(len(LC.fac))}
    out['casos'][nm] = {'43_animacoes': {k: v.tolist() for k, v in tot.items()}, 'KQ_Trotar': {k: v.tolist() for k, v in tro.items()},
                        'pico_num_quadro': {k: v.tolist() for k, v in pico.items()}, 'poses': poses,
                        'por_animacao': {f'{an}|{k}': v.tolist() for (an, k), v in poran.items() if v.any()}}
    print(nm, 'anim', {k: v.tolist() for k, v in tot.items()}); print('   trote', {k: v.tolist() for k, v in tro.items()})
json.dump(out, open(a[4], 'w'), indent=1, ensure_ascii=False)
