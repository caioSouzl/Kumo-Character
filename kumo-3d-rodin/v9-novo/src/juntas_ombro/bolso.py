"""Forma da boca na frente da axila direita (fora do Blender, pela LBS).
python3 src/juntas_ombro/bolso.py <mat.npz> <conf.npz> <polys.npz> <saida.json> rotulo=pesos.npz ...
  Faces a até 6 cm do centro dos vértices 843, 844, 845, 929, 973 e 2288 a 2292.
  Em cada quadro das 43 animações: vincos (ângulo entre faces vizinhas que cresce mais de 90° ou 120° desde o repouso),
  faces esmagadas (área < 25% da de repouso) e esticadas (área > 250%). Também por animação."""
import sys, os, json, collections
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from lbs import LBS
a = sys.argv[1:]; L = LBS(a[0], a[1]); co = L.co
z = np.load(a[2]); fl, n = z['flat'], z['n']; st = np.concatenate([[0], np.cumsum(n)])
P = [fl[st[i]:st[i + 1]] for i in range(len(n))]
BOCA = [843, 844, 845, 929, 973, 2288, 2289, 2290, 2291, 2292]; cen = co[BOCA].mean(0)
FS = [k for k, p in enumerate(P) if np.linalg.norm(co[p].mean(0) - cen) < 0.06]
VS = np.unique(np.concatenate([P[k] for k in FS])); pos = {v: i for i, v in enumerate(VS)}
PL = [np.array([pos[i] for i in P[k]]) for k in FS]
ed = collections.defaultdict(list)
for fi, p in enumerate(PL):
    for u, v in zip(p, np.roll(p, -1)): ed[(min(u, v), max(u, v))].append(fi)
adj = np.array([v for v in ed.values() if len(v) == 2])


def geo(X):
    N = []; A = []
    for p in PL:
        q = X[p]; c = np.zeros(3)
        for i in range(1, len(p) - 1): c += np.cross(q[i] - q[0], q[i + 1] - q[0])
        s = np.linalg.norm(c); N.append(c / max(s, 1e-12)); A.append(s / 2)
    N = np.array(N); A = np.array(A)
    return A, np.degrees(np.arccos(np.clip((N[adj[:, 0]] * N[adj[:, 1]]).sum(1), -1, 1)))


A0, D0 = geo(co[VS]); CH = {('Parado', 0), ('O_Agachar', 15), ('Pular', 14), ('Comemorar', 14), ('O_Mostrar', 22), ('O_Duvida', 46), ('KQ_No_Ar', 0)}
out = {'faces': len(FS), 'raio_cm': 6, 'casos': {}}
for spec in a[4:]:
    nm, f = spec.split('='); W = np.load(f)['W']; r = collections.Counter(); ch = {}; pa = collections.Counter()
    for j in range(len(L.fac)):
        A, D = geo(L.deform(W, j, VS)); ra = A / np.maximum(A0, 1e-12)
        v = dict(vinco90=int((D - D0 > 90).sum()), vinco120=int((D - D0 > 120).sum()), esmagada=int((ra < 0.25).sum()), esticada=int((ra > 2.5).sum()))
        for k, x in v.items(): r[k] += x; r['quadros_' + k] += x > 0
        an = str(L.fac[j]); k = int(j - np.where(L.fac == an)[0][0]); pa[an + '|esmagada'] += v['esmagada']; pa[an + '|vinco90'] += v['vinco90']
        if (an, k) in CH: ch[f'{an} q{k}'] = v
    out['casos'][nm] = {'43_animacoes': dict(r), 'quadros': ch, 'por_animacao': {k: x for k, x in pa.items() if x}}
    print(nm, dict(r))
json.dump(out, open(a[3], 'w'), indent=1, ensure_ascii=False)
