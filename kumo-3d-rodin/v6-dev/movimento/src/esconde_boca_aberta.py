"""Com a boca aberta, as peças dos olhos que descem por dentro da cabeça (globo, íris, aro, anel) apareciam pela
fenda. Este script acha as faces dessas peças que aparecem com a boca aberta e que NINGUÉM vê de fora com a boca
fechada (raios de 260 pontos de vista em volta da cabeça, em repouso e piscando), e passa essas faces para o
material do interior da boca. De boca fechada a imagem não muda.

Diferença do hide_inner.py (pálpebras): lá o teste é "algum raio escapa da face"; aqui é "alguma câmera de fora
enxerga a face", que não se confunde com o globo visto pela abertura do olho.

  blender --background <entrada.blend> --python esconde_boca_aberta.py -- <saída.blend> <relatório.json>"""
import bpy, sys, json, math
from mathutils import Vector, Quaternion

A = sys.argv[sys.argv.index('--') + 1:]; SAIDA, REL = A[0], A[1]
ALVOS = ('KumoOlho_Globo', 'KumoOlho_Aro', 'KumoOlho_Iris', 'KumoOlho_Anel', 'KumoJogo_Palpebra')
sc = bpy.context.scene; rig = bpy.data.objects['Kumo_Rig']; pb = rig.pose.bones
if rig.animation_data: rig.animation_data.action = None
for p in pb: p.rotation_mode = 'QUATERNION'; p.rotation_quaternion = (1, 0, 0, 0)
cand = [o for o in sc.objects if o.type == 'MESH' and o.name.startswith(ALVOS)]
jaw0 = rig.matrix_world @ rig.data.bones['jaw'].head_local

def fib(n):
    g = math.pi * (3 - math.sqrt(5)); return [Vector((math.cos(g * i) * math.sqrt(1 - (1 - 2 * (i + .5) / n) ** 2), math.sin(g * i) * math.sqrt(1 - (1 - 2 * (i + .5) / n) ** 2), 1 - 2 * (i + .5) / n)) for i in range(n)]

def centros(o, dg):
    ev = o.evaluated_get(dg); me = ev.to_mesh(); c = [ev.matrix_world @ p.center for p in me.polygons]; ev.to_mesh_clear(); return c

def vistas(dist):
    return [jaw0 + d * dist for d in fib(260)]

def vis_de_fora(pose_fn):
    """faces de cada alvo que alguma câmera de fora enxerga (primeiro objeto atingido)"""
    pose_fn(); bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get()
    out = {o.name: set() for o in cand}
    cams = vistas(2.2)
    for o in cand:
        cs = centros(o, dg)
        for i, c in enumerate(cs):
            for cam in cams:
                d = (c - cam); L = d.length; d /= L
                ok, loc, n, idx, ob, _ = sc.ray_cast(dg, cam, d, distance=L + 0.01)
                if ok and ob.name == o.name and idx == i: out[o.name].add(i); break
    return out

def boca(ang):
    def f():
        for p in pb: p.rotation_quaternion = (1, 0, 0, 0)
        pb['jaw'].rotation_quaternion = Quaternion((1, 0, 0), math.radians(-ang))
        pb['controle_olhos'].location = (0, 0, 0)
    return f
def fechada_pisca(k):
    def f():
        boca(0)(); pb['controle_olhos'].location = (k, k, 0)
    return f

aberta = {o.name: set() for o in cand}
for ang in (12, 22, 32):
    for n, s in vis_de_fora(boca(ang)).items(): aberta[n] |= s
fechada = {o.name: set() for o in cand}
for k in (0.0, 0.5, 1.0):
    for n, s in vis_de_fora(fechada_pisca(k)).items(): fechada[n] |= s
for p in pb: p.rotation_quaternion = (1, 0, 0, 0)
pb['controle_olhos'].location = (0, 0, 0)

base = bpy.data.materials['Kumo_Boca_Interior']
mat = bpy.data.materials.get('Kumo_Boca_Interior_Oculto') or base.copy(); mat.name = 'Kumo_Boca_Interior_Oculto'
REP = {}
for o in cand:
    so = aberta[o.name] - fechada[o.name]
    if not so: continue
    if mat.name not in [m.name for m in o.data.materials if m]: o.data.materials.append(mat)
    mi = [m.name if m else None for m in o.data.materials].index(mat.name)
    for i in so: o.data.polygons[i].material_index = mi
    REP[o.name] = len(so)
json.dump(REP, open(REL, 'w'), indent=1); print('ESCONDE', REP)
bpy.ops.wm.save_as_mainfile(filepath=SAIDA, copy=True)
