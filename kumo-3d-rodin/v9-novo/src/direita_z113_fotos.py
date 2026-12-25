"""Fotos da inclinação do pescoço para a direita do Kumo, região z 1,13 do lado direito (só leitura; não salva o .blend).
blender -b <arquivo.blend> --python src/direita_z113_fotos.py -- <pasta_saida> <rotulo>
  poses: repouso e inclinação de 8, 16 e 24° para a direita (cabeça estabilizada, como nas medidas);
  uma faixa vermelha pintada NA PELE, nos vértices com z de repouso entre 1,125 e 1,135 (acompanha a pele, como a medida por vértice);
  vistas: close do lado direito, lado direito e frente com a cabeça transparente (só na foto, a cabeça cobre esse lado), e frente inteira;
  mapa de esticamento do close a 24°."""
import bpy, sys, math, os
import numpy as np
from mathutils import Matrix, Vector
a = sys.argv[sys.argv.index('--') + 1:]; PASTA, ROT = a[0], a[1]; os.makedirs(PASTA, exist_ok=True)
ob = bpy.data.objects['Kumo']; rig = bpy.data.objects['Kumo_Rig']; me = ob.data; NV = len(me.vertices); sc = bpy.context.scene
if rig.animation_data: rig.animation_data.action = None
for pb in rig.pose.bones:
    for c in pb.constraints: c.mute = not (pb.name == 'head' and c.type == 'COPY_ROTATION')


def zerar():
    for pb in rig.pose.bones: pb.rotation_quaternion = (1, 0, 0, 0); pb.location = (0, 0, 0); pb.scale = (1, 1, 1)
    bpy.context.view_layer.update()


def inclinar(g):   # g < 0: cabeça para −x, a direita do Kumo
    zerar(); pb = rig.pose.bones['neck']; h = pb.head.copy()
    pb.matrix = Matrix.Translation(h) @ Matrix.Rotation(math.radians(g), 4, Vector((0, 1, 0))) @ Matrix.Translation(-h) @ pb.matrix
    bpy.context.view_layer.update()


def deform():
    dg = bpy.context.evaluated_depsgraph_get(); eo = ob.evaluated_get(dg); m = eo.to_mesh()
    c = np.empty(len(m.vertices) * 3); m.vertices.foreach_get('co', c); eo.to_mesh_clear(); return c.reshape(-1, 3)


zerar(); R0 = deform(); E = np.array([e.vertices[:] for e in me.edges])
for o in list(bpy.data.objects):
    if o.type in ('CAMERA', 'LIGHT'): bpy.data.objects.remove(o)
sc.render.engine = 'CYCLES'; sc.cycles.samples = 32; sc.cycles.device = 'CPU'; sc.view_settings.view_transform = 'AgX'
sc.render.resolution_x = 420; sc.render.resolution_y = 440
w = bpy.data.worlds.new('w'); w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (0.93, 0.93, 0.93, 1)
w.node_tree.nodes['Background'].inputs[1].default_value = 0.25; sc.world = w
for e, rot in [(2.2, (0.9, 0.15, 0.7)), (0.5, (1.1, 0, -2.4)), (0.8, (1.7, 0, 3.0)), (0.9, (2.5, 0, 0.3)), (0.6, (2.4, 0, 2.6)), (0.7, (1.3, 0, -1.4))]:
    Lg = bpy.data.objects.new('l', bpy.data.lights.new('l', 'SUN')); Lg.data.energy = e; Lg.rotation_euler = rot; sc.collection.objects.link(Lg)
cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); sc.collection.objects.link(cam); sc.camera = cam; cam.data.type = 'ORTHO'
# atributos: faixa (z de repouso 1,125–1,135, na pele) e cabeça (z de repouso > 1,15 ou peso de head > 0,5)
gi = {g.name: g.index for g in ob.vertex_groups}; hd = np.zeros(NV)
for v in me.vertices:
    for g in v.groups:
        if g.group == gi['head']: hd[v.index] = g.weight
fx = me.color_attributes.new('faixa', 'FLOAT_COLOR', 'POINT'); cc = np.zeros((NV, 4)); cc[:, :3] = (np.abs(R0[:, 2] - 1.13) < 0.005)[:, None]; cc[:, 3] = 1
fx.data.foreach_set('color', cc.ravel())
cab = me.color_attributes.new('cab', 'FLOAT_COLOR', 'POINT'); cc = np.zeros((NV, 4)); cc[:, :3] = ((R0[:, 2] > 1.15) | (hd > 0.5))[:, None]; cc[:, 3] = 1
cab.data.foreach_set('color', cc.ravel())
argila = bpy.data.materials.new('argila'); argila.use_nodes = True; nt = argila.node_tree; bs = nt.nodes['Principled BSDF']; bs.inputs['Roughness'].default_value = 0.45
af = nt.nodes.new('ShaderNodeAttribute'); af.attribute_name = 'faixa'
mix = nt.nodes.new('ShaderNodeMix'); mix.data_type = 'RGBA'; nt.links.new(af.outputs['Fac'], mix.inputs['Factor'])
mix.inputs['A'].default_value = (0.42, 0.38, 0.35, 1); mix.inputs['B'].default_value = (0.75, 0.05, 0.03, 1); nt.links.new(mix.outputs['Result'], bs.inputs['Base Color'])
sem = argila.copy(); sem.name = 'argila_sem_cabeca'; ns = sem.node_tree; at2 = ns.nodes.new('ShaderNodeAttribute'); at2.attribute_name = 'cab'
tr = ns.nodes.new('ShaderNodeBsdfTransparent'); ms = ns.nodes.new('ShaderNodeMixShader'); out = ns.nodes['Material Output']
ns.links.new(at2.outputs['Fac'], ms.inputs[0]); ns.links.new(ns.nodes['Principled BSDF'].outputs[0], ms.inputs[1]); ns.links.new(tr.outputs[0], ms.inputs[2]); ns.links.new(ms.outputs[0], out.inputs['Surface'])
ca = me.color_attributes.new('mk', 'FLOAT_COLOR', 'POINT')
mapa = bpy.data.materials.new('mapa'); mapa.use_nodes = True; nm = mapa.node_tree; at = nm.nodes.new('ShaderNodeAttribute'); at.attribute_name = 'mk'
nm.links.new(at.outputs['Color'], nm.nodes['Principled BSDF'].inputs[0])
mapa_sem = mapa.copy(); nq = mapa_sem.node_tree; a3 = nq.nodes.new('ShaderNodeAttribute'); a3.attribute_name = 'cab'
t3 = nq.nodes.new('ShaderNodeBsdfTransparent'); m3 = nq.nodes.new('ShaderNodeMixShader')
nq.links.new(a3.outputs['Fac'], m3.inputs[0]); nq.links.new(nq.nodes['Principled BSDF'].outputs[0], m3.inputs[1]); nq.links.new(t3.outputs[0], m3.inputs[2]); nq.links.new(m3.outputs[0], nq.nodes['Material Output'].inputs['Surface'])


def material(m):
    for s in ob.material_slots: s.material = m


TC = Vector((-0.13, -0.01, 1.10)); T = Vector((-0.07, -0.01, 1.06))
VIS = {'close_dir': (Vector((-1, -0.3, -0.15)), TC, 0.24), 'sc_dir': (Vector((-1, 0, 0.05)), Vector((-0.09, -0.01, 1.10)), 0.32),
       'sc_frente': (Vector((0, -1, 0.05)), Vector((-0.07, -0.01, 1.10)), 0.34), 'frente': (Vector((0, -1, -0.30)), T, 0.52)}
SEM = ('close_dir', 'sc_dir', 'sc_frente')   # cabeça transparente só na foto


def foto(arq, vis):
    d, t, s = VIS[vis]; d = d.normalized(); cam.data.ortho_scale = s
    cam.location = t + d * 3; cam.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler()
    sc.render.filepath = arq; bpy.ops.render.render(write_still=True)


for g in (0, -8, -16, -24):
    nome = 'repouso' if g == 0 else f'incl_dir_{-g}'
    if g: inclinar(g)
    else: zerar()
    for vis in VIS:
        material(sem if vis in SEM else argila); foto(f'{PASTA}/{ROT}_{nome}_{vis}.png', vis)
    if g == -24:
        C = deform(); L = np.linalg.norm(C[E[:, 0]] - C[E[:, 1]], axis=1) / np.linalg.norm(R0[E[:, 0]] - R0[E[:, 1]], axis=1) - 1
        v = np.zeros(NV); np.maximum.at(v, E[:, 0], L); np.maximum.at(v, E[:, 1], L)
        vn = np.zeros(NV); np.minimum.at(vn, E[:, 0], L); np.minimum.at(vn, E[:, 1], L)
        t = np.where(v > -vn, np.clip(v / 0.6, 0, 1), -np.clip(-vn / 0.6, 0, 1))
        col = np.ones((NV, 4)); col[:, :3] = 0.85; p = t > 0.05; col[p, 0] = 0.85 + 0.15 * t[p]; col[p, 1] = 0.85 * (1 - t[p]); col[p, 2] = 0.85 * (1 - t[p])
        n = t < -0.05; col[n, 0] = 0.85 * (1 + t[n]); col[n, 1] = 0.85 * (1 + t[n]) * 0.9; col[n, 2] = 0.85 - 0.15 * t[n]
        ca.data.foreach_set('color', col.ravel()); me.update(); material(mapa_sem); foto(f'{PASTA}/{ROT}_{nome}_close_dir_mapa.png', 'close_dir')
zerar(); print('FOTOS_Z113_OK')
