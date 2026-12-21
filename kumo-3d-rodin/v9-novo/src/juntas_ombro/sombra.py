"""Dobra escura: quanto cada vértice do ombro e da axila direitos fica fechado pela própria malha (oclusão), quadro a quadro.
blender -b <arquivo.blend> --python src/juntas_ombro/sombra.py -- <matrizes.npz> <conferir.npz> <saida.json> <rótulo=pesos.npz> ...
  O .blend só fornece as faces; a deformação vem de lbs.LBS com cada conjunto de pesos (rótulo 'base' = pesos do conferir).
Para cada vértice da região (x < -0,15, z de repouso 0,85 a 1,10), 32 raios no hemisfério da normal, até 4 cm:
  oclusão = fração dos raios que batem na malha. Uma dobra que vira bolso escuro tem oclusão alta.
  escuro = oclusão >= 0,5; conta só o que passa do repouso (a axila já é côncava em repouso).
Também conta dobras vivas: arestas cujo ângulo entre as faces sobe mais de 60° em relação ao repouso."""
import bpy, sys, os, json, collections
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
a = sys.argv[sys.argv.index('--') + 1:]
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lbs import LBS
L = LBS(a[0], a[1]); OUT = a[2]
casos = [('base', np.load(a[1])['W'])] + [(x.split('=')[0], np.load(x.split('=')[1])['W']) for x in a[3:]]
me = bpy.data.objects['Kumo'].data; co = L.co; z = co[:, 2]
POLY = [tuple(p.vertices) for p in me.polygons]
zona_f = (z > 0.75) & (z < 1.25) & (co[:, 0] < -0.05)
FS = [k for k, p in enumerate(POLY) if all(zona_f[i] for i in p)]
VS = np.unique([i for k in FS for i in POLY[k]]); pos = {v: i for i, v in enumerate(VS)}
PL = [[pos[i] for i in POLY[k]] for k in FS]
alvo = np.array([pos[v] for v in VS if co[v, 0] < -0.15 and 0.85 < co[v, 2] < 1.10])
ed = collections.defaultdict(list)
for k, p in enumerate(PL):
    for i in range(len(p)): ed[tuple(sorted((p[i], p[(i + 1) % len(p)])))].append(k)
PAR = np.array([(f[0], f[1]) for f in ed.values() if len(f) == 2]); EV = np.array([e for e, f in ed.items() if len(f) == 2])
par_zona = np.isin(EV[:, 0], alvo) | np.isin(EV[:, 1], alvo)
rng = np.random.default_rng(7); D = rng.normal(size=(32, 3)); D /= np.linalg.norm(D, axis=1, keepdims=True); D[:, 2] = np.abs(D[:, 2])


def normais_faces(X):
    N = np.zeros((len(PL), 3))
    for k, p in enumerate(PL):
        c = X[p]; N[k] = np.cross(c[1] - c[0], c[2] - c[0]) if len(p) == 3 else np.cross(c[2] - c[0], c[3] - c[1])
    return N / np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-12)


VF = collections.defaultdict(list)
for k, p in enumerate(PL):
    for i in p: VF[i].append(k)


def medir(X):
    N = normais_faces(X); t = BVHTree.FromPolygons([Vector(v) for v in X], PL, all_triangles=False)
    oc = np.zeros(len(alvo))
    for n_, i in enumerate(alvo):
        nv = N[VF[i]].sum(0); nv /= max(np.linalg.norm(nv), 1e-12)
        u = np.cross(nv, [0, 0, 1] if abs(nv[2]) < 0.9 else [1, 0, 0]); u /= np.linalg.norm(u); w = np.cross(nv, u)
        o = Vector(X[i] + nv * 0.001); h = 0
        for d in D:
            r = t.ray_cast(o, Vector(u * d[0] + w * d[1] + nv * d[2]), 0.04)
            if r[0] is not None: h += 1
        oc[n_] = h / len(D)
    ang = np.degrees(np.arccos(np.clip((N[PAR[:, 0]] * N[PAR[:, 1]]).sum(1), -1, 1)))
    return oc, ang


oc0, ang0 = medir(co[VS])
QUADROS = {'O_Agachar': None, 'Pular': None, 'Parado': None}
R = {'_info': {'vertices_medidos': int(len(alvo)), 'escuros_em_repouso': int((oc0 >= 0.5).sum())}}
for nome, W in casos:
    tot = collections.Counter(); porA = collections.defaultdict(collections.Counter); pior = (0, '', 0); vpior = collections.Counter()
    for j in range(len(L.fac)):
        X = L.deform(W, j, VS); oc, ang = medir(X)
        esc = (oc >= 0.5) & (oc0 < 0.5); viva = ((ang - ang0) > 60) & par_zona
        an = str(L.fac[j]); k = j - int(np.where(L.fac == L.fac[j])[0][0])
        porA[an]['vertices_escuros'] += int(esc.sum()); porA[an]['dobras_vivas'] += int(viva.sum()); porA[an]['oclusao_media_x1000'] += int(oc.mean() * 1000)
        tot['vertices_escuros'] += int(esc.sum()); tot['dobras_vivas'] += int(viva.sum())
        for v in VS[alvo[esc]]: vpior[int(v)] += 1
        if esc.sum() > pior[0]: pior = (int(esc.sum()), an, k)
        if an == 'O_Agachar' and k == 15 or an == 'Pular' and k == 14:
            porA[an][f'q{k}_vertices_escuros'] = int(esc.sum()); porA[an][f'q{k}_dobras_vivas'] = int(viva.sum())
    R[nome] = {'total': dict(tot), 'pior_quadro': dict(escuros=pior[0], animacao=pior[1], quadro=pior[2]),
               'vertices_mais_escuros': vpior.most_common(15), 'por_animacao': {k: dict(v) for k, v in porA.items()}}
    print('CASO', nome, dict(tot), 'Agachar15', porA['O_Agachar'].get('q15_vertices_escuros'), 'Pular14', porA['Pular'].get('q14_vertices_escuros'), flush=True)
json.dump(R, open(OUT, 'w'), indent=1); print('SOMBRA_OK')
