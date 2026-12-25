"""Foco G: dobras em volta dos 4 vértices, sem corte de região, nas 43 animações.

    python3 src/juntas_ombro/dobras_g.py <mat_anim.npz> <conf.npz> <polys.npz> <saida.json> rotulo=pesos.npz ...

Mede todas as arestas entre faces que tocam os 4 vértices ou seus vizinhos de face. Dobra = o ângulo entre as duas faces
cresce mais de 60° (ou 45°) desde o repouso. O primeiro caso é a base das comparações por animação e por aresta."""
import sys, os, json, collections
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from lbs import LBS
a = sys.argv[1:]; L = LBS(a[0], a[1]); co = L.co; z = np.load(a[2]); fac = np.array([str(f) for f in L.fac])
st = np.concatenate([[0], np.cumsum(z['n'])]); F = [z['flat'][st[i]:st[i + 1]] for i in range(len(z['n']))]
G = {646, 660, 2589, 2590}; viz = set(G)
for f in F:
    if G & set(f.tolist()): viz |= set(f.tolist())
FS = [f for f in F if set(f.tolist()) & viz]; vs = np.unique(np.concatenate(FS)); pos = -np.ones(len(co), int); pos[vs] = np.arange(len(vs))
T, dono = [], []
for q, f in enumerate(FS):
    p = pos[f]
    for i in range(1, len(p) - 1): T.append((p[0], p[i], p[i + 1])); dono.append(q)
T = np.array(T); dono = np.array(dono)
ed = collections.defaultdict(list)
for q, f in enumerate(FS):
    for u, v in zip(f, np.roll(f, -1)): ed[tuple(sorted((int(u), int(v))))].append(q)
K = [e for e, q in ed.items() if len(q) == 2 and (e[0] in viz or e[1] in viz)]; Q = np.array([ed[e] for e in K])


def ang(X):
    N = np.zeros((len(FS), 3)); np.add.at(N, dono, np.cross(X[T[:, 1]] - X[T[:, 0]], X[T[:, 2]] - X[T[:, 0]]))
    N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-12)
    return np.degrees(np.arccos(np.clip((N[Q[:, 0]] * N[Q[:, 1]]).sum(1), -1, 1)))


A0 = ang(co[vs]); D, R = {}, {'arestas_medidas': len(K), 'casos': {}}
for s in a[4:]:
    nm, f = s.split('='); W = np.load(f)['W']; D[nm] = np.array([ang(L.deform(W, j, vs)) - A0 for j in range(len(fac))])
b = next(iter(D)); B = D[b]
for nm, d in D.items():
    pa = {an: [int((B[fac == an] > 60).sum()), int((d[fac == an] > 60).sum())] for an in sorted(set(fac))}
    ar = (d > 60).sum(0) - (B > 60).sum(0)
    R['casos'][nm] = {'acima_60': int((d > 60).sum()), 'acima_45': int((d > 45).sum()), 'maior': round(float(d.max()), 1),
                      'animacoes_com_mais': {k: v for k, v in pa.items() if v[1] > v[0]},
                      'animacoes_com_menos': {k: v for k, v in pa.items() if v[1] < v[0]},
                      'arestas_com_mais': {f'{K[t][0]}-{K[t][1]}': {'quadros': [int((B[:, t] > 60).sum()), int((d[:, t] > 60).sum())],
                                                                 'pico': [round(float(B[:, t].max()), 1), round(float(d[:, t].max()), 1)]} for t in np.where(ar > 0)[0]}}
    r = R['casos'][nm]; print(nm, r['acima_60'], r['acima_45'], r['maior'], '| mais:', r['animacoes_com_mais'], '| menos:', len(r['animacoes_com_menos']), '| arestas:', r['arestas_com_mais'])
json.dump(R, open(a[3], 'w'), indent=1, ensure_ascii=False)
