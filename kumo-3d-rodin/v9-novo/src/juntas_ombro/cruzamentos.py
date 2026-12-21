"""Cruzamentos e contatos de faces no tronco de cima, quadro a quadro nas 43 animações (só leitura).
blender -b <arquivo.blend> --python src/juntas_ombro/cruzamentos.py -- <matrizes.npz> <conferir.npz> <saida.json> [pesos.npz ...]
  O .blend só fornece as faces. A deformação vem de lbs.LBS com os pesos do conferir.npz (rótulo "base") e,
  para cada pesos.npz extra, com aqueles pesos (rótulo = nome do arquivo).
Faces: todos os vértices com z de repouso entre 0,78 e 1,25 (ombros, axilas, peito, costas, base da cabeça).
Um par conta quando as faces se cruzam no quadro, não se cruzam em repouso e não dividem vértice. Classe pela distância
pela malha, em repouso, entre as duas faces (como investigar_cruzamentos.py):
  dobra_local < 5 cm   a pele da própria junta dobra sobre si mesma
  dobra_larga 5-15 cm  pele próxima, não da mesma dobra
  contato     > 15 cm  partes diferentes do corpo se encostam (limite de pose)
Também separa os pares com pelo menos um vértice cujo peso mudou (perto das junções)."""
import bpy, sys, os, json, heapq, collections
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
a = sys.argv[sys.argv.index('--') + 1:]
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lbs import LBS
L = LBS(a[0], a[1]); OUT = a[2]; extras = a[3:]
me = bpy.data.objects['Kumo'].data
co = L.co; z = co[:, 2]
POLY = [tuple(p.vertices) for p in me.polygons]
reg = (z > 0.78) & (z < 1.25)
FS = [k for k, p in enumerate(POLY) if all(reg[i] for i in p)]
VS = np.unique([i for k in FS for i in POLY[k]]); pos = {v: i for i, v in enumerate(VS)}
PL = [[pos[i] for i in POLY[k]] for k in FS]
viz = collections.defaultdict(list)
for x, y in L.edges:
    l = float(np.linalg.norm(co[x] - co[y])); viz[x].append((y, l)); viz[y].append((x, l))
_dc = {}
def geo(fa, fb, lim=0.16):
    if fa not in _dc:
        d = {v: 0.0 for v in POLY[FS[fa]]}; h = [(0.0, v) for v in d]
        while h:
            x, v = heapq.heappop(h)
            if x > d.get(v, 9): continue
            for u, l in viz[v]:
                y = x + l
                if y <= lim and y < d.get(u, 9): d[u] = y; heapq.heappush(h, (y, u))
        _dc[fa] = d
    return min((_dc[fa].get(v, 9) for v in POLY[FS[fb]]), default=9)
def classe(g): return 'dobra_local' if g < 0.05 else ('dobra_larga' if g < 0.15 else 'contato')
def pares(X):
    t = BVHTree.FromPolygons([Vector(v) for v in X], PL, all_triangles=False)
    return {(i, j) if i < j else (j, i) for i, j in t.overlap(t) if i != j and not set(PL[i]) & set(PL[j])}
REST0 = pares(co[VS])
C = np.load(a[1]); W0 = C['W']
casos = [('base', W0)] + [(os.path.splitext(os.path.basename(p))[0], np.load(p)['W']) for p in extras]
R = {}
for nome, W in casos:
    mud = np.zeros(len(co), bool); mud[np.where(np.abs(W - W0).max(1) > 1e-4)[0]] = True
    perto = np.array([any(mud[i] for i in POLY[k]) for k in FS])
    porA = collections.defaultdict(lambda: collections.Counter()); total = collections.Counter(); piores = []
    cls_cache = {}
    for j in range(len(L.fac)):
        X = L.deform(W, j, VS)   # mesma ordem de VS
        # deform devolve na ordem de idx; idx = VS
        P = pares(X) - REST0
        c = collections.Counter()
        for p in P:
            if p not in cls_cache: cls_cache[p] = classe(geo(*p))
            k = cls_cache[p]; c[k] += 1
            if perto[p[0]] or perto[p[1]]: c[k + '_junto_juncao'] += 1
        an = str(L.fac[j])
        for k, n in c.items():
            porA[an][k + '_quadros'] += 1; porA[an][k + '_pares'] += n; total[k + '_quadros'] += 1; total[k + '_pares'] += n
        if c.get('dobra_local', 0): piores.append((c['dobra_local'], an, j))
    R[nome] = {'total': dict(total), 'vertices_com_peso_mudado': int(mud.sum()),
               'piores_quadros_dobra_local': [dict(pares=p, animacao=an, quadro_global=j) for p, an, j in sorted(piores, reverse=True)[:8]],
               'por_animacao': {k: dict(v) for k, v in porA.items()}}
    print('CASO', nome, dict(total), flush=True)
R['_info'] = {'faces': len(FS), 'pares_ja_cruzados_em_repouso': len(REST0), 'quadros': int(len(L.fac))}
json.dump(R, open(OUT, 'w'), indent=1); print('CRUZ_OK')
