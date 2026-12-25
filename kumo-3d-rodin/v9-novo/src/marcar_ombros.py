"""Marca no repouso os focos dos ombros (só leitura; não salva o .blend).
blender -b <arquivo.blend> --python src/marcar_ombros.py -- <focos.json> <pasta_saida>
  focos.json: {"nome": {"cor": [r, g, b], "vertices": [...]}, ...}; cada foco pintado na argila.
  Vistas: frente, trás, axila D por trás e axila E pela frente (cabeça transparente só na foto)."""
import bpy, sys, os, json
import numpy as np
from mathutils import Matrix, Vector
a = sys.argv[sys.argv.index('--') + 1:]; FOC, PASTA = json.load(open(a[0])), a[1]; os.makedirs(PASTA, exist_ok=True)
ob = bpy.data.objects['Kumo']; rig = bpy.data.objects['Kumo_Rig']; me = ob.data; NV = len(me.vertices); sc = bpy.context.scene
if rig.animation_data: rig.animation_data.action = None
for pb in rig.pose.bones: pb.rotation_quaternion = (1, 0, 0, 0); pb.location = (0, 0, 0); pb.scale = (1, 1, 1)
bpy.context.view_layer.update()
co = np.array([v.co[:] for v in me.vertices]); gi = {g.name: g.index for g in ob.vertex_groups}; hd = np.zeros(NV)
for v in me.vertices:
    for g in v.groups:
        if g.group == gi['head']: hd[v.index] = g.weight
col = np.zeros((NV, 4)); col[:, :3] = (0.42, 0.38, 0.35); col[:, 3] = 1
E = np.array([e.vertices[:] for e in me.edges])
for f in FOC.values():
    m = np.zeros(NV, bool); m[f['vertices']] = True
    viz = m.copy(); viz[E[m[E[:, 0]], 1]] = True; viz[E[m[E[:, 1]], 0]] = True   # um anel em volta, para a cor aparecer
    col[viz, :3] = np.array(f['cor']) * 0.6 + 0.4 * col[viz, :3]; col[m, :3] = f['cor']
ca = me.color_attributes.new('mk', 'FLOAT_COLOR', 'POINT'); ca.data.foreach_set('color', col.ravel())
cab = me.color_attributes.new('cab', 'FLOAT_COLOR', 'POINT'); cc = np.zeros((NV, 4)); cc[:, :3] = ((co[:, 2] > 1.15) | (hd > 0.5))[:, None]; cc[:, 3] = 1
cab.data.foreach_set('color', cc.ravel())
m = bpy.data.materials.new('m'); m.use_nodes = True; nt = m.node_tree; bs = nt.nodes['Principled BSDF']; bs.inputs['Roughness'].default_value = 0.45
at = nt.nodes.new('ShaderNodeAttribute'); at.attribute_name = 'mk'; nt.links.new(at.outputs['Color'], bs.inputs['Base Color'])
a2 = nt.nodes.new('ShaderNodeAttribute'); a2.attribute_name = 'cab'; tr = nt.nodes.new('ShaderNodeBsdfTransparent'); ms = nt.nodes.new('ShaderNodeMixShader')
nt.links.new(a2.outputs['Fac'], ms.inputs[0]); nt.links.new(bs.outputs[0], ms.inputs[1]); nt.links.new(tr.outputs[0], ms.inputs[2])
nt.links.new(ms.outputs[0], nt.nodes['Material Output'].inputs['Surface'])
for s in ob.material_slots: s.material = m
for o in list(bpy.data.objects):
    if o.type in ('CAMERA', 'LIGHT'): bpy.data.objects.remove(o)
sc.render.engine = 'CYCLES'; sc.cycles.samples = 32; sc.cycles.device = 'CPU'; sc.view_settings.view_transform = 'AgX'
sc.render.resolution_x = 520; sc.render.resolution_y = 520
w = bpy.data.worlds.new('w'); w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (0.93, 0.93, 0.93, 1)
w.node_tree.nodes['Background'].inputs[1].default_value = 0.25; sc.world = w
for e, rot in [(2.2, (0.9, 0.15, 0.7)), (0.5, (1.1, 0, -2.4)), (0.8, (1.7, 0, 3.0)), (0.9, (2.5, 0, 0.3)), (0.6, (2.4, 0, 2.6)), (0.7, (1.3, 0, -1.4)), (0.7, (1.3, 0, 1.4))]:
    Lg = bpy.data.objects.new('l', bpy.data.lights.new('l', 'SUN')); Lg.data.energy = e; Lg.rotation_euler = rot; sc.collection.objects.link(Lg)
cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); sc.collection.objects.link(cam); sc.camera = cam; cam.data.type = 'ORTHO'
VIS = {'frente': (Vector((0, -1, 0.05)), Vector((-0.07, -0.01, 0.97)), 0.75), 'tras': (Vector((0, 1, 0.05)), Vector((-0.07, -0.01, 0.97)), 0.75),
       'axila_D_tras': (Vector((-0.8, 1, -0.15)), Vector((-0.27, 0.04, 0.95)), 0.40), 'axila_E_frente': (Vector((0.8, -1, -0.15)), Vector((0.06, -0.03, 0.95)), 0.40)}
for vis, (d, t, s) in VIS.items():
    d = d.normalized(); cam.data.ortho_scale = s; cam.location = t + d * 3; cam.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler()
    sc.render.filepath = f'{PASTA}/focos_{vis}.png'; bpy.ops.render.render(write_still=True)
print('MARCAR_OK')
