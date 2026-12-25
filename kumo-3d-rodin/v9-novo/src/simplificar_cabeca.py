"""Tira triângulos da cabeça onde ela é quase plana, para o corpo caber no limite do Roblox.

A boca aberta acrescenta a bolsa (céu, garganta e língua); o corpo passa de 10.742 triângulos.
Aqui se dissolvem só vértices que:
  - pertencem só ao osso head (nada que dobra numa animação);
  - estão longe dos olhos (0,34) e da boca (0,30);
  - ficam numa região quase plana (dissolve_limit, ângulo pequeno), sem atravessar costura de UV,
    aresta dura ou material.
O ângulo cresce de 0,5 em 0,5 grau até o total caber no limite (com folga).
As normais personalizadas dos vértices que ficam são as mesmas de antes.

  blender -b entrada.blend --python src/simplificar_cabeca.py -- <saida.blend> [limite]
"""
import bpy, bmesh, sys, math
import numpy as np
from mathutils import Vector

a = sys.argv[sys.argv.index('--') + 1:]
OUT = a[0]; LIMITE = int(a[1]) if len(a) > 1 else 10742
FOLGA = 40
o = bpy.data.objects['Kumo']; me = o.data; mw = o.matrix_world
vg = {g.index: g.name for g in o.vertex_groups}
CENTROS = [(Vector((0.058, -0.048, 1.455)), 0.34), (Vector((-0.258, -0.068, 1.452)), 0.34),
           (Vector((-0.09, -0.30, 1.25)), 0.30)]


def tris(m): return sum(len(p.vertices) - 2 for p in m.polygons)


t0 = tris(me)
if t0 <= LIMITE - FOLGA:
    print('SIMPLIFICAR nada a fazer', t0); bpy.ops.wm.save_as_mainfile(filepath=OUT); sys.exit(0)

# normal personalizada de cada vértice (soma dos cantos), guardada pelo índice original
cn_v = {}
for l in me.loops:
    cn_v.setdefault(l.vertex_index, Vector()); cn_v[l.vertex_index] += Vector(me.corner_normals[l.index].vector)
pode = []
for v in me.vertices:
    ws = {vg[g.group] for g in v.groups if g.weight > 0.001}
    p = mw @ v.co
    pode.append(ws == {'head'} and all((p - c).length > r for c, r in CENTROS))


def dissolver(ang):
    bm = bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table()
    orig = bm.verts.layers.int.new('orig')
    for v in bm.verts: v[orig] = v.index
    sel = [v for v in bm.verts if pode[v.index]]
    eds = [e for e in bm.edges if all(pode[v.index] for v in e.verts)]
    bmesh.ops.dissolve_limit(bm, angle_limit=math.radians(ang), verts=sel, edges=eds,
                             delimit={'UV', 'SEAM', 'SHARP', 'MATERIAL'})
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4], quad_method='BEAUTY', ngon_method='BEAUTY')
    return bm, orig, sum(len(f.verts) - 2 for f in bm.faces)


ang = 0.5
while True:
    bm, orig, t1 = dissolver(ang)
    if t1 <= LIMITE - FOLGA or ang >= 4: break
    bm.free(); ang += 0.5
ids = [v[orig] for v in bm.verts]
bm.to_mesh(me); bm.free(); me.update()
cn = []
for l in me.loops:
    vi = ids[l.vertex_index]
    cn.append(cn_v[vi].normalized() if vi in cn_v else Vector(me.vertices[l.vertex_index].normal))
me.normals_split_custom_set(cn); me.update()
print('SIMPLIFICAR angulo', ang, 'triangulos', t0, '->', tris(me), 'vertices', len(me.vertices))
bpy.ops.wm.save_as_mainfile(filepath=OUT)
