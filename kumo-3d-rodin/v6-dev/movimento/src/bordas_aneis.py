"""Borda de baixo dos anéis dos olhos lisa (10/12). Os anéis dos olhos (`KumoOlho_Anel`, `KumoOlho_Aro`) descem
até a mandíbula e a borda de baixo deles é dentada (dentes de 1 a 2 cm). Com a boca fechada os dentes se perdem
na pele da mesma cor; com a boca aberta eles ficam na frente do escuro da boca e aparecem como pontas.

Cada cadeia de borda desses objetos que passa perto da borda da mandíbula é alisada só de lado, deslizando sobre
a própria superfície, com limite de deslocamento.

  blender --background <entrada.blend> --python bordas_aneis.py -- <saída.blend> <relatório.json>"""
import bpy, bmesh, sys, json, os
from mathutils import Vector
from mathutils.bvhtree import BVHTree
A = sys.argv[sys.argv.index('--') + 1:]; SAIDA, REL = A[0], A[1]
PASSES = int(os.environ.get('PASSES', 25)); LIMITE = float(os.environ.get('LIMITE', 0.02)); PERTO = 0.07
pele = bpy.data.objects['Kumo']; gi = {g.name: g.index for g in pele.vertex_groups}
jaw_borda = []
bmp = bmesh.new(); bmp.from_mesh(pele.data); dlp = bmp.verts.layers.deform.active
jaw_borda = [v.co.copy() for v in bmp.verts if v.is_boundary and v[dlp].get(gi['jaw'], 0) >= 0.3]
bmp.free()
def perto_mand(p): return min((p - q).length for q in jaw_borda)
REP = {}
for nome in ('KumoOlho_Anel.L', 'KumoOlho_Anel.R', 'KumoOlho_Aro.L', 'KumoOlho_Aro.R'):
    o = bpy.data.objects.get(nome)
    if not o: continue
    bm = bmesh.new(); bm.from_mesh(o.data); bm.verts.ensure_lookup_table(); bm.verts.index_update()
    M = o.matrix_world; Mi = M.inverted()
    bvh = BVHTree.FromBMesh(bm)
    co0 = {v: v.co.copy() for v in bm.verts}
    sel = {v for v in bm.verts if v.is_boundary and perto_mand(M @ v.co) < PERTO}
    viz = {v: [e.other_vert(v) for e in v.link_edges if e.is_boundary and e.other_vert(v) in sel] for v in sel}
    feitos = set(); cads = []
    for p in sorted(sel, key=lambda v: len(viz[v])):
        if p in feitos: continue
        c = [p]; feitos.add(p); ant = None
        while True:
            prox = [u for u in viz[c[-1]] if u is not ant and u not in feitos]
            if not prox: break
            ant = c[-1]; c.append(prox[0]); feitos.add(prox[0])
        if len(c) >= 5: cads.append(c)
    for c in cads:
        for _ in range(PASSES):
            novo = {}
            for i in range(1, len(c) - 1):
                m = (c[i - 1].co + c[i].co * 2 + c[i + 1].co) / 4
                t = (c[i + 1].co - c[i - 1].co).normalized(); d = m - c[i].co; d -= t * d.dot(t)
                p = bvh.find_nearest(c[i].co + d)[0]; off = p - co0[c[i]]
                if off.length > LIMITE: p = bvh.find_nearest(co0[c[i]] + off.normalized() * LIMITE)[0]
                novo[c[i]] = p
            for v, p in novo.items(): v.co = p
    desl = [(v.co - co0[v]).length for v in bm.verts]
    REP[nome] = dict(cadeias=[len(c) for c in cads], desloc_max_mm=round(max(desl) * 1000, 1))
    bm.to_mesh(o.data); bm.free(); o.data.update()
json.dump(REP, open(REL, 'w'), indent=1); print('ANEIS', REP)
bpy.ops.wm.save_as_mainfile(filepath=SAIDA, copy=True)
