"""Fotos dos ombros e axilas em quadros de animação (só leitura; não salva o .blend).
blender -b <arquivo.blend> --python src/fotos_ombros.py -- <pasta_saida> <rotulo> <pose> [<pose> ...]
  pose: 'repouso' ou '<Animacao>:<k>', em que k conta a partir do primeiro quadro da ação (como em conferir_pescoco_peito.py);
  rig como está no arquivo (estabilizador, drivers e corretivas ligados);
  vistas (a câmera acompanha o peito): frente (com a cabeça), tras, axila_D e axila_E (de lado, um pouco de baixo e da frente),
  essas três com a cabeça transparente (só na foto); closes junta_D (atrás da axila D) e junta_E (frente da axila E),
  onde a malha do braço se une ao corpo; alto_D (de cima, alto do ombro D) e frente_D (frente da axila D);
  pescoco_D e pescoco_D_tras (base do pescoço D, pela frente e por trás); alto_E, pescoco_E e pescoco_E_tras (o mesmo do lado E); costas_E (atrás do ombro E, onde a malha do braço dobra);
  e o mapa de esticamento nas axilas, atrás e nos closes.
  Opcional: vis=junta_D,alto_D,... limita as vistas (as fotos e os mapas)."""
import bpy, sys, os
import numpy as np
from mathutils import Matrix, Vector
a = sys.argv[sys.argv.index('--') + 1:]; SO = next((x[4:].split(',') for x in a if x.startswith('vis=')), None)
a = [x for x in a if not x.startswith('vis=')]; PASTA, ROT, POSES = a[0], a[1], a[2:]; os.makedirs(PASTA, exist_ok=True)
ob = bpy.data.objects['Kumo']; rig = bpy.data.objects['Kumo_Rig']; me = ob.data; NV = len(me.vertices); sc = bpy.context.scene
rig.animation_data_create()


def zerar():
    rig.animation_data.action = None
    for pb in rig.pose.bones: pb.rotation_quaternion = (1, 0, 0, 0); pb.location = (0, 0, 0); pb.scale = (1, 1, 1)
    bpy.context.view_layer.update()


def pose(p):
    zerar()
    if p == 'repouso': return
    nome, k = p.split(':'); ac = bpy.data.actions[nome]; rig.animation_data.action = ac
    try: rig.animation_data.action_slot = ac.slots[0]
    except Exception: pass
    sc.frame_set(int(ac.frame_range[0]) + int(k))


def deform():
    dg = bpy.context.evaluated_depsgraph_get(); eo = ob.evaluated_get(dg); m = eo.to_mesh()
    c = np.empty(len(m.vertices) * 3); m.vertices.foreach_get('co', c); eo.to_mesh_clear(); return c.reshape(-1, 3)


zerar(); R0 = deform(); E = np.array([e.vertices[:] for e in me.edges]); L0 = np.linalg.norm(R0[E[:, 0]] - R0[E[:, 1]], axis=1)
OK = L0 >= 0.005   # arestas muito curtas exageram a porcentagem
for o in list(bpy.data.objects):
    if o.type in ('CAMERA', 'LIGHT'): bpy.data.objects.remove(o)
sc.render.engine = 'CYCLES'; sc.cycles.samples = 32; sc.cycles.device = 'CPU'; sc.view_settings.view_transform = 'AgX'
sc.render.resolution_x = 440; sc.render.resolution_y = 440
w = bpy.data.worlds.new('w'); w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (0.93, 0.93, 0.93, 1)
w.node_tree.nodes['Background'].inputs[1].default_value = 0.25; sc.world = w
for e, rot in [(2.2, (0.9, 0.15, 0.7)), (0.5, (1.1, 0, -2.4)), (0.8, (1.7, 0, 3.0)), (0.9, (2.5, 0, 0.3)), (0.6, (2.4, 0, 2.6)), (0.7, (1.3, 0, -1.4)), (0.7, (1.3, 0, 1.4))]:
    Lg = bpy.data.objects.new('l', bpy.data.lights.new('l', 'SUN')); Lg.data.energy = e; Lg.rotation_euler = rot; sc.collection.objects.link(Lg)
cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); sc.collection.objects.link(cam); sc.camera = cam; cam.data.type = 'ORTHO'
gi = {g.name: g.index for g in ob.vertex_groups}; hd = np.zeros(NV)
for v in me.vertices:
    for g in v.groups:
        if g.group == gi['head']: hd[v.index] = g.weight
cab = me.color_attributes.new('cab', 'FLOAT_COLOR', 'POINT'); cc = np.zeros((NV, 4)); cc[:, :3] = ((R0[:, 2] > 1.15) | (hd > 0.5))[:, None]; cc[:, 3] = 1
cab.data.foreach_set('color', cc.ravel())
ca = me.color_attributes.new('mk', 'FLOAT_COLOR', 'POINT')


def mat(nome, mapa, sem):
    m = bpy.data.materials.new(nome); m.use_nodes = True; nt = m.node_tree; bs = nt.nodes['Principled BSDF']; bs.inputs['Roughness'].default_value = 0.45
    if mapa:
        at = nt.nodes.new('ShaderNodeAttribute'); at.attribute_name = 'mk'; nt.links.new(at.outputs['Color'], bs.inputs['Base Color'])
    else: bs.inputs['Base Color'].default_value = (0.42, 0.38, 0.35, 1)
    if sem:
        a2 = nt.nodes.new('ShaderNodeAttribute'); a2.attribute_name = 'cab'; tr = nt.nodes.new('ShaderNodeBsdfTransparent'); ms = nt.nodes.new('ShaderNodeMixShader')
        nt.links.new(a2.outputs['Fac'], ms.inputs[0]); nt.links.new(bs.outputs[0], ms.inputs[1]); nt.links.new(tr.outputs[0], ms.inputs[2])
        nt.links.new(ms.outputs[0], nt.nodes['Material Output'].inputs['Surface'])
    return m


ARG, ARG_S, MAP_S = mat('argila', False, False), mat('argila_s', False, True), mat('mapa_s', True, True)


def material(m):
    for s in ob.material_slots: s.material = m


T = Vector((-0.07, -0.01, 0.95))
VIS = {'frente': (Vector((0, -1, -0.20)), 0.95), 'tras': (Vector((0, 1, 0.05)), 0.80),
       'axila_D': (Vector((-1, -0.35, -0.30)), 0.62), 'axila_E': (Vector((1, -0.35, -0.30)), 0.62),
       'junta_D': (Vector((-0.8, 1, -0.15)), 0.30), 'junta_E': (Vector((0.8, -1, -0.15)), 0.30),   # close onde braço e corpo se unem
       'alto_D': (Vector((-0.6, -0.5, 1.0)), 0.45), 'frente_D': (Vector((-0.6, -1, -0.1)), 0.42),
       'pescoco_D': (Vector((-0.6, -0.9, 0.45)), 0.40), 'pescoco_D_tras': (Vector((-0.6, 0.9, 0.45)), 0.40),   # base do pescoço D
       'alto_E': (Vector((0.6, -0.5, 1.0)), 0.40), 'pescoco_E': (Vector((0.6, -0.9, 0.45)), 0.40),
       'pescoco_E_tras': (Vector((0.6, 0.9, 0.45)), 0.40), 'costas_E': (Vector((0.8, 0.9, 0.25)), 0.30)}   # alto do ombro E e base do pescoço E (foco G)
ALVO = {'frente': T, 'tras': T, 'axila_D': Vector((-0.26, 0.0, 0.93)), 'axila_E': Vector((0.10, -0.03, 0.93)),
        'junta_D': Vector((-0.28, 0.07, 0.91)), 'junta_E': Vector((0.055, -0.03, 0.925)),
        'alto_D': Vector((-0.28, -0.045, 1.01)), 'frente_D': Vector((-0.29, 0.0, 0.958)),
        'pescoco_D': Vector((-0.17, 0.0, 1.08)), 'pescoco_D_tras': Vector((-0.17, 0.04, 1.08)),
        'alto_E': Vector((0.08, -0.04, 1.02)), 'pescoco_E': Vector((0.03, 0.0, 1.08)), 'pescoco_E_tras': Vector((0.03, 0.04, 1.08)),
        'costas_E': Vector((0.09, 0.02, 1.0))}
CH0 = (rig.matrix_world @ rig.data.bones['chest'].matrix_local)


def foto(arq, vis):   # a câmera acompanha o peito
    M = (rig.matrix_world @ rig.pose.bones['chest'].matrix) @ CH0.inverted(); rc = M.to_3x3().normalized()
    d, s = VIS[vis]; t = M @ ALVO[vis]
    z = (rc @ d).normalized(); x = (rc @ Vector((0, 0, 1))).cross(z).normalized(); y = z.cross(x)
    m = Matrix.Identity(3); m.col[0], m.col[1], m.col[2] = x, y, z
    cam.data.ortho_scale = s; cam.location = t + z * 3; cam.rotation_euler = m.to_euler()
    sc.render.filepath = arq; bpy.ops.render.render(write_still=True)


for p in POSES:
    pose(p); nome = p.replace(':', '_'); C = deform()
    for vis in (v_ for v_ in VIS if not SO or v_ in SO): material(ARG if vis == 'frente' else ARG_S); foto(f'{PASTA}/{ROT}_{nome}_{vis}.png', vis)
    L = np.where(OK, np.linalg.norm(C[E[:, 0]] - C[E[:, 1]], axis=1) / np.maximum(L0, 1e-9) - 1, 0)
    v = np.zeros(NV); np.maximum.at(v, E[:, 0], L); np.maximum.at(v, E[:, 1], L)
    vn = np.zeros(NV); np.minimum.at(vn, E[:, 0], L); np.minimum.at(vn, E[:, 1], L)
    t = np.where(v > -vn, np.clip(v / 1.0, 0, 1), -np.clip(-vn / 0.6, 0, 1))   # vermelho cheio = 100% de esticamento; azul cheio = 60% de encolhimento
    col = np.ones((NV, 4)); col[:, :3] = 0.85; q = t > 0.05; col[q, 0] = 0.85 + 0.15 * t[q]; col[q, 1] = 0.85 * (1 - t[q]); col[q, 2] = 0.85 * (1 - t[q])
    n = t < -0.05; col[n, 0] = 0.85 * (1 + t[n]); col[n, 1] = 0.85 * (1 + t[n]) * 0.9; col[n, 2] = 0.85 - 0.15 * t[n]
    ca.data.foreach_set('color', col.ravel()); me.update(); material(MAP_S)
    for vis in (v_ for v_ in ('axila_D', 'axila_E', 'tras', 'junta_D', 'junta_E', 'alto_D', 'frente_D', 'pescoco_D', 'pescoco_D_tras', 'alto_E', 'pescoco_E', 'pescoco_E_tras', 'costas_E') if not SO or v_ in SO): foto(f'{PASTA}/{ROT}_{nome}_{vis}_mapa.png', vis)
zerar(); print('FOTOS_OMBROS_OK', len(POSES))
