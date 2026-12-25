"""Inspeção visual da inclinação lateral do pescoço (24°, cabeça estabilizada): e1e5 × teste hc (só leitura; não salva o .blend).
blender -b <arquivo.blend> --python src/inclinacao_pescoco_hc.py -- <pasta_saida> <rotulo>
  fotos em argila, repouso e inclinação de 24° para a esquerda do Kumo (a pose medida antes, −4,8% → −8,2% em z 1,09):
    frente, trás, lado direito, lado esquerdo e close em z 1,09 dos dois lados;
    uma faixa vermelha fina marca a altura z 1,09 (no mundo, como o corte medido)
  as mesmas vistas de perto com a cabeça transparente (só na foto), porque a cabeça cobre o pescoço;
  mapas de esticamento no close; cortes horizontais da malha em z 1,03 a 1,12 (segmentos face a face) para os contornos;
  perímetros de 1 em 1 cm, com a inclinação para os dois lados."""
import bpy, sys, math, json, os
import numpy as np
from mathutils import Matrix, Vector
a = sys.argv[sys.argv.index('--') + 1:]; PASTA, ROT = a[0], a[1]; os.makedirs(PASTA, exist_ok=True)
ob = bpy.data.objects['Kumo']; rig = bpy.data.objects['Kumo_Rig']; me = ob.data; NV = len(me.vertices); sc = bpy.context.scene
if rig.animation_data: rig.animation_data.action = None


def estab():   # só o estabilizador da cabeça ligado, como na medida anterior
    for pb in rig.pose.bones:
        for c in pb.constraints: c.mute = not (pb.name == 'head' and c.type == 'COPY_ROTATION')


def zerar():
    for pb in rig.pose.bones: pb.rotation_quaternion = (1, 0, 0, 0); pb.location = (0, 0, 0); pb.scale = (1, 1, 1)
    bpy.context.view_layer.update()


def inclinar(g):   # em volta do eixo y do mundo; g > 0 leva a cabeça para +x, a esquerda do Kumo (ele olha para −y)
    zerar(); pb = rig.pose.bones['neck']; h = pb.head.copy()
    pb.matrix = Matrix.Translation(h) @ Matrix.Rotation(math.radians(g), 4, Vector((0, 1, 0))) @ Matrix.Translation(-h) @ pb.matrix
    bpy.context.view_layer.update()


def deform():
    dg = bpy.context.evaluated_depsgraph_get(); eo = ob.evaluated_get(dg); m = eo.to_mesh()
    c = np.empty(len(m.vertices) * 3); m.vertices.foreach_get('co', c); eo.to_mesh_clear(); return c.reshape(-1, 3)


estab(); zerar(); R0 = deform()
E = np.array([e.vertices[:] for e in me.edges]); ek = {tuple(sorted(e)): i for i, e in enumerate(E)}
FE = [[ek[tuple(sorted(k))] for k in p.edge_keys] for p in me.polygons]
eixo = np.array(rig.data.bones['neck'].head_local)


def corte(C, zz):   # segmentos do corte horizontal em z = zz, só o pescoço (perto do eixo)
    A, B = C[E[:, 0]], C[E[:, 1]]; s = (A[:, 2] - zz) * (B[:, 2] - zz) < 0
    t = np.zeros(len(E)); t[s] = (zz - A[s, 2]) / (B[s, 2] - A[s, 2]); P = A + (B - A) * t[:, None]
    seg = []
    for fe in FE:
        x = [i for i in fe if s[i]]
        if len(x) == 2: seg.append((P[x[0], :2], P[x[1], :2]))
    seg = np.array(seg)
    if not len(seg): return seg
    c = C[(np.abs(C[:, 2] - zz) < 0.04) & (np.linalg.norm(R0[:, :2] - eixo[:2], axis=1) < 0.2)][:, :2].mean(0)
    keep = (np.linalg.norm(seg[:, 0] - c, axis=1) < 0.20) & (np.linalg.norm(seg[:, 1] - c, axis=1) < 0.20)
    return seg[keep]


def perim(seg): return float(np.linalg.norm(seg[:, 0] - seg[:, 1], axis=1).sum()) if len(seg) else None


ZS = [round(1.00 + 0.01 * k, 2) for k in range(13)]
R = {'rotulo': ROT, 'perimetro_%': {}, 'contornos': {}}
P_rep = {z: perim(corte(R0, z)) for z in ZS}
R['perimetro_repouso_cm'] = {f'{z:.2f}': round(P_rep[z] * 100, 2) for z in ZS}
POSES = {'repouso': None, 'incl_esq_24': 24, 'incl_dir_24': -24}
CS = {}
for nome, g in POSES.items():
    if g is None: zerar()
    else: inclinar(g)
    C = deform(); CS[nome] = C
    if g is not None:
        R['perimetro_%'][nome] = {f'{z:.2f}': round((perim(corte(C, z)) / P_rep[z] - 1) * 100, 1) for z in ZS}
        L = np.linalg.norm(C[E[:, 0]] - C[E[:, 1]], axis=1) / np.linalg.norm(R0[E[:, 0]] - R0[E[:, 1]], axis=1) - 1
        r0 = np.linalg.norm(R0[:, :2] - eixo[:2], axis=1); reg = (R0[:, 2] > 0.97) & (R0[:, 2] < 1.16) & (r0 < 0.22)
        er = reg[E[:, 0]] & reg[E[:, 1]]
        R[nome] = {'arestas_>30%': int((L[er] > 0.3).sum()), 'esticamento_max_%': round(float(L[er].max() * 100), 1),
                   'encolhimento_max_%': round(float(L[er].min() * 100), 1),
                   'encolhimento_<-30%': int((L[er] < -0.3).sum())}
    R['contornos'][nome] = {f'{z:.2f}': corte(C, z).round(5).tolist() for z in (1.03, 1.06, 1.09, 1.12)}

# fotos -------------------------------------------------------------------
for o in list(bpy.data.objects):
    if o.type in ('CAMERA', 'LIGHT'): bpy.data.objects.remove(o)
sc.render.engine = 'CYCLES'; sc.cycles.samples = 32; sc.cycles.device = 'CPU'; sc.view_settings.view_transform = 'AgX'
sc.render.resolution_x = 420; sc.render.resolution_y = 440
w = bpy.data.worlds.new('w'); w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (0.93, 0.93, 0.93, 1)
w.node_tree.nodes['Background'].inputs[1].default_value = 0.25; sc.world = w
for e, rot in [(2.2, (0.9, 0.15, 0.7)), (0.5, (1.1, 0, -2.4)), (0.8, (1.7, 0, 3.0)), (0.9, (2.5, 0, 0.3)), (0.6, (2.4, 0, 2.6))]:   # as duas últimas vêm de baixo
    Lg = bpy.data.objects.new('l', bpy.data.lights.new('l', 'SUN')); Lg.data.energy = e; Lg.rotation_euler = rot; sc.collection.objects.link(Lg)
cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); sc.collection.objects.link(cam); sc.camera = cam; cam.data.type = 'ORTHO'
# argila com uma faixa vermelha fina em z = 1,09 do mundo (a altura do corte medido)
argila = bpy.data.materials.new('argila'); argila.use_nodes = True; nt = argila.node_tree; bs = nt.nodes['Principled BSDF']
bs.inputs['Roughness'].default_value = 0.45
geo = nt.nodes.new('ShaderNodeNewGeometry'); sep = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(geo.outputs['Position'], sep.inputs[0])
sub = nt.nodes.new('ShaderNodeMath'); sub.operation = 'SUBTRACT'; sub.inputs[1].default_value = 1.09; nt.links.new(sep.outputs['Z'], sub.inputs[0])
ab = nt.nodes.new('ShaderNodeMath'); ab.operation = 'ABSOLUTE'; nt.links.new(sub.outputs[0], ab.inputs[0])
lt = nt.nodes.new('ShaderNodeMath'); lt.operation = 'LESS_THAN'; lt.inputs[1].default_value = 0.0018; nt.links.new(ab.outputs[0], lt.inputs[0])
mix = nt.nodes.new('ShaderNodeMix'); mix.data_type = 'RGBA'; nt.links.new(lt.outputs[0], mix.inputs['Factor'])
mix.inputs['A'].default_value = (0.42, 0.38, 0.35, 1); mix.inputs['B'].default_value = (0.75, 0.05, 0.03, 1); nt.links.new(mix.outputs['Result'], bs.inputs['Base Color'])
gi = {g.name: g.index for g in ob.vertex_groups}; hd = np.zeros(NV)
for v in me.vertices:
    for g in v.groups:
        if g.group == gi['head']: hd[v.index] = g.weight
cab = me.color_attributes.new('cab', 'FLOAT_COLOR', 'POINT'); cc = np.zeros((NV, 4)); cc[:, 0] = cc[:, 1] = cc[:, 2] = (R0[:, 2] > 1.15) | (hd > 0.5); cc[:, 3] = 1; cab.data.foreach_set('color', cc.ravel())   # cabeça: acima de z 1,15 no repouso
sem = argila.copy(); sem.name = 'argila_sem_cabeca'; ns = sem.node_tree; at2 = ns.nodes.new('ShaderNodeAttribute'); at2.attribute_name = 'cab'
tr = ns.nodes.new('ShaderNodeBsdfTransparent'); ms = ns.nodes.new('ShaderNodeMixShader'); out = ns.nodes['Material Output']
ns.links.new(at2.outputs['Fac'], ms.inputs[0]); ns.links.new(ns.nodes['Principled BSDF'].outputs[0], ms.inputs[1]); ns.links.new(tr.outputs[0], ms.inputs[2]); ns.links.new(ms.outputs[0], out.inputs['Surface'])
ca = me.color_attributes.new('mk', 'FLOAT_COLOR', 'POINT')
mapa = bpy.data.materials.new('mapa'); mapa.use_nodes = True; nm = mapa.node_tree; at = nm.nodes.new('ShaderNodeAttribute'); at.attribute_name = 'mk'
nm.links.new(at.outputs['Color'], nm.nodes['Principled BSDF'].inputs[0])
def material(m):
    for s in ob.material_slots: s.material = m
T = Vector((-0.07, -0.01, 1.06)); TC = Vector((-0.07, -0.01, 1.09))
VIS = {'frente': (Vector((0, -1, -0.30)), T, 0.52), 'tras': (Vector((0, 1, -0.15)), T, 0.52),
       'lado_dir': (Vector((-1, 0, -0.25)), T, 0.52), 'lado_esq': (Vector((1, 0, -0.25)), T, 0.52),
       'close_dir': (Vector((-1, 0.15, -0.35)), TC, 0.28), 'close_esq': (Vector((1, 0.15, -0.35)), TC, 0.28)}
SEM = {'sc_frente': (Vector((0, -1, 0.05)), TC, 0.34), 'sc_tras': (Vector((0, 1, 0.05)), TC, 0.34),
       'sc_dir': (Vector((-1, 0, 0.05)), TC, 0.34), 'sc_esq': (Vector((1, 0, 0.05)), TC, 0.34)}   # cabeça transparente
VIS.update(SEM)
def foto(arq, vis):
    d, t, s = VIS[vis]; d = d.normalized(); cam.data.ortho_scale = s
    cam.location = t + d * 3; cam.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler()
    sc.render.filepath = arq; bpy.ops.render.render(write_still=True)
for nome in ('repouso', 'incl_esq_24'):
    if nome == 'repouso': zerar()
    else: inclinar(POSES[nome])
    for vis in VIS:
        material(sem if vis in SEM else argila); foto(f'{PASTA}/{ROT}_{nome}_{vis}.png', vis)
    if nome != 'repouso':
        C = CS[nome]; L = np.linalg.norm(C[E[:, 0]] - C[E[:, 1]], axis=1) / np.linalg.norm(R0[E[:, 0]] - R0[E[:, 1]], axis=1) - 1
        v = np.zeros(NV); np.maximum.at(v, E[:, 0], L); np.maximum.at(v, E[:, 1], L)
        vn = np.zeros(NV); np.minimum.at(vn, E[:, 0], L); np.minimum.at(vn, E[:, 1], L)
        t = np.where(v > -vn, np.clip(v / 0.6, 0, 1), -np.clip(-vn / 0.6, 0, 1))
        col = np.ones((NV, 4)); col[:, :3] = 0.85; p = t > 0.05; col[p, 0] = 0.85 + 0.15 * t[p]; col[p, 1] = 0.85 * (1 - t[p]); col[p, 2] = 0.85 * (1 - t[p])
        n = t < -0.05; col[n, 0] = 0.85 * (1 + t[n]); col[n, 1] = 0.85 * (1 + t[n]) * 0.9; col[n, 2] = 0.85 - 0.15 * t[n]
        ca.data.foreach_set('color', col.ravel()); me.update(); material(mapa)
        for vis in ('close_dir', 'close_esq'): foto(f'{PASTA}/{ROT}_{nome}_{vis}_mapa.png', vis)
json.dump(R, open(f'{PASTA}/{ROT}_inclinacao.json', 'w'), indent=1, ensure_ascii=False); print('INCL_OK')
