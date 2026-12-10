"""Linha da boca fechada: uma faixa fina marrom-escura (#5B3A2E, a cor das linhas da folha de modelo) que corre
pela linha dos lábios, um pouco acima da pele. Presa ao osso `labio_costura`, que já encolhe a zero quando a
mandíbula abre (então a linha some dentro da boca aberta, como a costura).

A linha segue o centro da costura antiga, suavizado; as pontas afinam.

  blender --background <entrada.blend> --python linha_boca.py -- <saída.blend> <relatório.json>"""
import bpy, bmesh, sys, json, math, os
from mathutils import Vector
from mathutils.bvhtree import BVHTree
A = sys.argv[sys.argv.index('--') + 1:]; SAIDA, REL = A[0], A[1]
LARG = float(os.environ.get('LINHA_LARG', 0.012)); ACIMA = float(os.environ.get('LINHA_ACIMA', 0.003)); N = 60
COR = tuple(((c / 255) / 12.92) if c / 255 <= 0.04045 else (((c / 255) + 0.055) / 1.055) ** 2.4 for c in (0x5B, 0x3A, 0x2E))   # #5B3A2E em cor linear
o = bpy.data.objects['Kumo']; rig = bpy.data.objects['Kumo_Rig']
gi = {g.name: g.index for g in o.vertex_groups}
cost = [v.co.copy() for v in o.data.vertices if any(g.group == gi['labio_costura'] and g.weight > 0.5 for g in v.groups)]
Cm = sum(cost, Vector()) / len(cost); centro = Vector((Cm.x, Cm.y + 0.18, Cm.z))
ang = lambda p: math.atan2(p.x - centro.x, -(p.y - centro.y))
pts = sorted(cost, key=ang); a0, a1 = ang(pts[0]), ang(pts[-1])
C = []
for b in range(20):
    lo = a0 + (a1 - a0) * b / 20; hi = a0 + (a1 - a0) * (b + 1) / 20
    g = [p for p in pts if lo <= ang(p) <= hi]
    if g: C.append(sum(g, Vector()) / len(g))
for _ in range(6): C = [C[0]] + [(C[i - 1] + C[i] * 2 + C[i + 1]) / 4 for i in range(1, len(C) - 1)] + [C[-1]]
L = [0.0]
for i in range(len(C) - 1): L.append(L[-1] + (C[i + 1] - C[i]).length)
def em(u):
    alvo = u * L[-1]
    for i in range(len(C) - 1):
        if L[i + 1] >= alvo - 1e-12: return C[i].lerp(C[i + 1], (alvo - L[i]) / max(1e-12, L[i + 1] - L[i]))
    return C[-1]
# superfície da pele (sem a costura) para a normal
dg = bpy.context.evaluated_depsgraph_get(); me = o.data
bvh = BVHTree.FromPolygons([v.co for v in me.vertices], [p.vertices for p in me.polygons
                            if not all(any(g.group == gi['labio_costura'] and g.weight > 0.5 for g in me.vertices[i].groups) for i in p.vertices)])
bm = bmesh.new(); cima_, baixo_ = [], []
for k in range(N + 1):
    u = k / N; p = em(u); t = (em(min(1, u + 0.01)) - em(max(0, u - 0.01))).normalized()
    # a costura fica para dentro da dobra dos lábios: a linha vai na pele de fora, onde um raio vindo de frente
    # (como a câmera) bate primeiro
    hit = bvh.ray_cast(Vector((p.x, p.y - 1.0, p.z)), Vector((0, 1, 0)), 2.0)
    if hit[0] is not None and hit[0].y < p.y + 0.002: p = hit[0]; n = hit[1].normalized()
    else: loc, n, _, _ = bvh.find_nearest(p); n = n.normalized()
    if n.y > 0: n = -n
    # a faixa fica de frente (como um traço desenhado): a largura vai na vertical, perpendicular à linha
    lado = Vector((0, 0, 1)) - t * t.z; lado.normalize()
    n = t.cross(lado).normalized()
    if n.y > 0: n = -n
    w = LARG / 2 * min(1.0, math.sin(math.pi * u) * 3.0)      # afina nas pontas
    base = p + n * ACIMA
    cima_.append(bm.verts.new(base + lado * w)); baixo_.append(bm.verts.new(base - lado * w))
for k in range(N):
    f = bm.faces.new((baixo_[k], baixo_[k + 1], cima_[k + 1], cima_[k]))
    if f.normal.dot(bvh.find_nearest(f.calc_center_median())[1]) < 0: f.normal_flip()
nome = 'Kumo_Linha_Boca'
if nome in bpy.data.objects: bpy.data.objects.remove(bpy.data.objects[nome])
mesh = bpy.data.meshes.new(nome); bm.to_mesh(mesh); bm.free()
ob = bpy.data.objects.new(nome, mesh); bpy.context.scene.collection.objects.link(ob)
ob.parent = rig; ob.matrix_parent_inverse = rig.matrix_world.inverted()
g = ob.vertex_groups.new(name='labio_costura'); g.add(list(range(len(mesh.vertices))), 1.0, 'REPLACE')
mod = ob.modifiers.new('Armature', 'ARMATURE'); mod.object = rig
if 'Kumo_Labio' in bpy.data.materials: bpy.data.materials.remove(bpy.data.materials['Kumo_Labio'])
if True:
    m = bpy.data.materials.new('Kumo_Labio'); m.use_nodes = True
    pr = m.node_tree.nodes.get('Principled BSDF'); pr.inputs['Base Color'].default_value = (0, 0, 0, 1)
    pr.inputs['Emission Color'].default_value = COR + (1,); pr.inputs['Emission Strength'].default_value = 1.0
mesh.materials.append(bpy.data.materials['Kumo_Labio'])
for p in mesh.polygons: p.use_smooth = True
REP = dict(comprimento_m=round(L[-1], 4), largura_m=LARG, faces=N)
json.dump(REP, open(REL, 'w'), indent=1); print('LINHA', REP)
bpy.ops.wm.save_as_mainfile(filepath=SAIDA, copy=True)
