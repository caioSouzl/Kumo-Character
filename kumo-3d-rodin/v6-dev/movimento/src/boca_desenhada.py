"""Boca desenhada (protótipo, 10/12): a boca das expressões é uma peça fina, colada na frente do focinho, com a
borda de cima e a de baixo controladas por shape keys, como a boca da folha de modelo (traço marrom).

Formas (shape keys): Neutra (traço), Sorriso, Triste, Ondulada (confuso), Surpresa (o pequeno), Sorriso_Aberto
(meia-lua escura, "feliz"/"animado"). Cada ponto é posto sobre a pele por um raio vindo de frente.

  blender --background <entrada.blend> --python boca_desenhada.py -- <saída.blend> <relatório.json>"""
import bpy, bmesh, sys, json, math, os
from mathutils import Vector
from mathutils.bvhtree import BVHTree
A = sys.argv[sys.argv.index('--') + 1:]; SAIDA, REL = A[0], A[1]
N = 64; ACIMA = float(os.environ.get('ACIMA', 0.012)); ESP = 0.010; DESCE = float(os.environ.get('DESCE', 0.015))            # pontos ao longo, distância da pele, espessura do traço
o = bpy.data.objects['Kumo']; rig = bpy.data.objects['Kumo_Rig']; me = o.data
gi = {g.name: g.index for g in o.vertex_groups}
cost = [v.co.copy() for v in me.vertices if any(g.group == gi['labio_costura'] and g.weight > 0.5 for g in v.groups)]
Cm = sum(cost, Vector()) / len(cost); centro = Vector((Cm.x, Cm.y + 0.18, Cm.z))
ang = lambda p: math.atan2(p.x - centro.x, -(p.y - centro.y))
pts = sorted(cost, key=ang); a0, a1 = ang(pts[0]), ang(pts[-1])
C = []
for b in range(20):
    lo = a0 + (a1 - a0) * b / 20; hi = a0 + (a1 - a0) * (b + 1) / 20
    g = [p for p in pts if lo <= ang(p) <= hi]
    if g: C.append(sum(g, Vector()) / len(g))
for _ in range(8): C = [C[0]] + [(C[i - 1] + C[i] * 2 + C[i + 1]) / 4 for i in range(1, len(C) - 1)] + [C[-1]]
L = [0.0]
for i in range(len(C) - 1): L.append(L[-1] + (C[i + 1] - C[i]).length)
def em(u):
    alvo = u * L[-1]
    for i in range(len(C) - 1):
        if L[i + 1] >= alvo - 1e-12: return C[i].lerp(C[i + 1], (alvo - L[i]) / max(1e-12, L[i + 1] - L[i]))
    return C[-1]
polys = [p.vertices for p in me.polygons if not all(any(g.group == gi['labio_costura'] and g.weight > 0.5 for g in me.vertices[i].groups) for i in p.vertices)]
bvh = BVHTree.FromPolygons([v.co for v in me.vertices], polys)
def na_pele(u, dz):
    """ponto da linha da boca em u, deslocado dz na vertical, posto sobre a pele de fora (raio de frente)"""
    p = em(u) + Vector((0, 0, dz - DESCE))
    hit = bvh.ray_cast(Vector((p.x, p.y - 1, p.z)), Vector((0, 1, 0)), 2.0)
    if hit[0] is None: return p
    return hit[0]
afina = lambda u: min(1.0, math.sin(math.pi * u) * 4)
# cada forma: (borda de cima, borda de baixo) em metros, em função de u (0 = canto esquerdo da tela? não importa)
S = lambda u: math.sin(math.pi * u)
FORMAS = {
    'Neutra':         (lambda u: ESP / 2 * afina(u),                    lambda u: -ESP / 2 * afina(u)),
    'Sorriso':        (lambda u: ESP / 2 * afina(u) - 0.035 * S(u) + 0.02, lambda u: -ESP / 2 * afina(u) - 0.035 * S(u) + 0.02),
    'Triste':         (lambda u: ESP / 2 * afina(u) + 0.03 * S(u) - 0.02,  lambda u: -ESP / 2 * afina(u) + 0.03 * S(u) - 0.02),
    'Ondulada':       (lambda u: ESP / 2 * afina(u) + 0.012 * math.sin(4 * math.pi * u) * S(u), lambda u: -ESP / 2 * afina(u) + 0.012 * math.sin(4 * math.pi * u) * S(u)),
    'Surpresa':       (lambda u: (0.03 * math.sqrt(max(0, 1 - ((u - 0.5) / 0.09) ** 2))) - 0.01, lambda u: (-0.03 * math.sqrt(max(0, 1 - ((u - 0.5) / 0.09) ** 2))) - 0.01),
    'Sorriso_Aberto': (lambda u: ESP / 2 * afina(u) - 0.01 * S(u) + 0.006, lambda u: -ESP / 2 * afina(u) - 0.09 * S(u)),
}
def borda(u, fc, fb, de_cima):
    """o meio da forma vai sobre a pele (raio de frente); a espessura sai na vertical a partir dali, e o traço
    fica um pouco à frente, para não sumir nas dobras da pele (como um desenho por cima do rosto)"""
    c_, b_ = fc(u), fb(u); meio = (c_ + b_) / 2; meia = (c_ - b_) / 2
    p = na_pele(u, meio)
    return p + Vector((0, 0, meia if de_cima else -meia)) + Vector((0, -ACIMA, 0))
bm = bmesh.new()
fc0, fb0 = FORMAS['Neutra']
cima = [bm.verts.new(borda(k / N, fc0, fb0, True)) for k in range(N + 1)]
baixo = [bm.verts.new(borda(k / N, fc0, fb0, False)) for k in range(N + 1)]
for k in range(N): bm.faces.new((baixo[k], baixo[k + 1], cima[k + 1], cima[k]))
for f in bm.faces:
    if f.normal.y > 0: f.normal_flip()
nome = 'Kumo_Boca_Desenhada'
if nome in bpy.data.objects: bpy.data.objects.remove(bpy.data.objects[nome])
mesh = bpy.data.meshes.new(nome); bm.to_mesh(mesh); bm.free()
ob = bpy.data.objects.new(nome, mesh); bpy.context.scene.collection.objects.link(ob)
ob.parent = rig
g = ob.vertex_groups.new(name='head'); g.add(list(range(len(mesh.vertices))), 1.0, 'REPLACE')
ob.modifiers.new('Armature', 'ARMATURE').object = rig
ob.shape_key_add(name='Basis', from_mix=False)
for nm, (fc, fb) in FORMAS.items():
    if nm == 'Neutra': continue
    sk = ob.shape_key_add(name=nm, from_mix=False)
    for k in range(N + 1):
        sk.data[k].co = borda(k / N, fc, fb, True); sk.data[N + 1 + k].co = borda(k / N, fc, fb, False)
lin = lambda c: c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
m = bpy.data.materials.get('Kumo_Boca_Traco') or bpy.data.materials.new('Kumo_Boca_Traco'); m.use_nodes = True
pr = m.node_tree.nodes.get('Principled BSDF'); pr.inputs['Base Color'].default_value = (0, 0, 0, 1)
pr.inputs['Emission Color'].default_value = tuple(lin(c / 255) for c in (0x5B, 0x3A, 0x2E)) + (1,); pr.inputs['Emission Strength'].default_value = 1.0
mesh.materials.append(m)
# a linha antiga (só da boca fechada) sai, se existir
if 'Kumo_Linha_Boca' in bpy.data.objects: bpy.data.objects['Kumo_Linha_Boca'].hide_render = True
REP = dict(formas=list(FORMAS), pontos=2 * (N + 1))
json.dump(REP, open(REL, 'w'), indent=1); print('DESENHADA', REP)
bpy.ops.wm.save_as_mainfile(filepath=SAIDA, copy=True)
