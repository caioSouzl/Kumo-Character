"""Bordas dos lábios lisas (pedido do Caio, 10/12): a borda da mandíbula e a do lábio de cima vinham do corte do
Rodin em zigue-zague, e a boca aberta mostrava pontinhas.

Sem criar nem apagar faces: cada borda é alisada ao longo dela mesma (média com os vizinhos da própria borda,
várias passadas), e os pontos voltam para a superfície antiga; depois o anel de faces logo atrás é relaxado do
mesmo jeito. Os pontos só deslizam sobre a pele, então a forma do Kumo não muda; o que some é o serrilhado.
As shape keys antigas levam o mesmo deslocamento.

  blender --background <entrada.blend> --python bordas_labios.py -- <saída.blend> <relatório.json>"""
import bpy, bmesh, sys, json, os
from mathutils import Vector
from mathutils.bvhtree import BVHTree

A = sys.argv[sys.argv.index('--') + 1:]; SAIDA, REL = A[0], A[1]
PASSES = int(os.environ.get('BORDA_PASSES', 12)); PASSES_ANEL = int(os.environ.get('ANEL_PASSES', 4))
o = bpy.data.objects['Kumo']; me = o.data
gi = {g.name: g.index for g in o.vertex_groups}; JAW, COST = gi['jaw'], gi['labio_costura']
bm = bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table()
dl = bm.verts.layers.deform.active; shape_layers = list(bm.verts.layers.shape.values())
jw = lambda v: v[dl].get(JAW, 0.0)
cost = {v for v in bm.verts if v[dl].get(COST, 0) > 0.5}
bm.verts.index_update()
tris = [[l.vert.index for l in t] for t in bm.calc_loop_triangles() if not all(l.vert in cost for l in t)]
bvh = BVHTree.FromPolygons([v.co.copy() for v in bm.verts], tris)
co0 = {v: v.co.copy() for v in bm.verts}
REP = {}

def cadeias(sel):
    """cadeias de vértices ligadas por arestas de borda, dentro de sel"""
    viz = {v: [e.other_vert(v) for e in v.link_edges if e.is_boundary and e.other_vert(v) in sel] for v in sel}
    feitos = set(); out = []
    for p in sorted(sel, key=lambda v: len(viz[v])):
        if p in feitos: continue
        c = [p]; feitos.add(p); ant = None
        while True:
            prox = [u for u in viz[c[-1]] if u is not ant and u not in feitos]
            if not prox: break
            ant = c[-1]; c.append(prox[0]); feitos.add(prox[0])
        if len(c) >= 4: out.append(c)
    return out

borda = {v for v in bm.verts if v.is_boundary and v not in cost}
perto_cost = lambda v: min((v.co - c.co).length for c in cost) if cost else 1
sel_baixo = {v for v in borda if jw(v) >= 0.3}
sel_cima = {v for v in borda if jw(v) < 0.3 and perto_cost(v) < 0.05}
grupos = {'baixo': cadeias(sel_baixo), 'cima': cadeias(sel_cima)}
REP['cadeias'] = {k: [len(c) for c in v] for k, v in grupos.items()}

LIMITE = float(os.environ.get('BORDA_LIMITE', 0.004))   # cada ponto anda no máximo isto
def alisa_cadeia(c):
    for _ in range(PASSES):
        novo = {}
        for i in range(1, len(c) - 1):
            m = (c[i - 1].co + c[i].co * 2 + c[i + 1].co) / 4
            t = (c[i + 1].co - c[i - 1].co).normalized()
            d = m - c[i].co; d -= t * d.dot(t)                 # só de lado (o ponto não escorrega ao longo da borda)
            p = bvh.find_nearest(c[i].co + d)[0]
            off = p - co0[c[i]]
            if off.length > LIMITE: p = bvh.find_nearest(co0[c[i]] + off.normalized() * LIMITE)[0]
            novo[c[i]] = p
        for v, p in novo.items(): v.co = p
movidos = set()
for nome, cs in grupos.items():
    for c in cs: alisa_cadeia(c); movidos |= set(c[1:-1])
# anel logo atrás das bordas: relaxa (média dos vizinhos), também sobre a superfície
fixos = {v for cs in grupos.values() for c in cs for v in c}
anel = {e.other_vert(v) for v in fixos for e in v.link_edges} - fixos
anel = {v for v in anel if not v.is_boundary and v not in cost}
for _ in range(PASSES_ANEL):
    novo = {}
    for v in anel:
        m = sum((e.other_vert(v).co for e in v.link_edges), Vector()) / len(v.link_edges)
        p = bvh.find_nearest(v.co.lerp(m, 0.5))[0]; off = p - co0[v]
        if off.length > LIMITE: p = bvh.find_nearest(co0[v] + off.normalized() * LIMITE)[0]
        novo[v] = p
    for v, p in novo.items(): v.co = p
REP['borda_alisados'] = len(movidos); REP['anel_relaxado'] = len(anel)
desl = [(v.co - co0[v]).length for v in bm.verts if (v.co - co0[v]).length > 1e-7]
REP['deslocamento_max_mm'] = round(max(desl) * 1000, 1) if desl else 0
REP['deslocamento_medio_mm'] = round(sum(desl) / len(desl) * 1000, 2) if desl else 0
for v, p0 in co0.items():
    d = v.co - p0
    if d.length > 1e-7:
        for sl in shape_layers: v[sl] = v[sl] + d
bm.to_mesh(me); bm.free(); me.update()
json.dump(REP, open(REL, 'w'), indent=1, ensure_ascii=False); print('BORDAS', json.dumps(REP, ensure_ascii=False))
bpy.ops.wm.save_as_mainfile(filepath=SAIDA, copy=True)
