"""Conta os dedos na imagem: as três mãos abertas, uma cor por dedo. Só leitura.
  blender -b <montagem.blend> --python src/mao_montagem/contagem.py -- <saida.png>"""
import bpy, sys, math, numpy as np; sys.path.insert(0, 'src/mao_montagem'); from mao5 import Kumo
ob = bpy.data.objects['Kumo']; rig = bpy.data.objects['Kumo_Rig']; me = ob.data; W = np.zeros((len(me.vertices), len(ob.vertex_groups)))
for v in me.vertices:
    for g in v.groups: W[v.index, g.group] = g.weight
co = np.empty(len(W) * 3); me.shape_keys.key_blocks[0].data.foreach_get('co', co); co = co.reshape(-1, 3); F = [list(p.vertices) for p in me.polygons]; A = (F, W, [g.name for g in ob.vertex_groups], {b.name: np.array(b.matrix_local) for b in rig.data.bones}); K = Kumo(co, *A); e, d = K.mao('L'), K.mao('R')
c5 = co.copy(); c5[e.R] = [v.co[:] for v in bpy.data.objects['Mao5_esquerda'].data.vertices]; o = Kumo(c5, *A).mao('L'); COR = np.array([[.95, .5, .1], [.15, .45, .95], [.2, .7, .25], [.9, .2, .4], [.55, .3, .85]]); CINZA = np.array([.78, .8, .82]); V, FF, C, n = [], [], [], 0
for x, m in enumerate((o, e, d)):
    Z = m.abre(leque=7 if m is not e else 4)
    for y, M in enumerate((np.diag([-1., -1, 1]), np.diag([1., -1, -1]))):   # palma e dorso
        q = Z @ M.T; V.append(q - (q.min(0) + q.max(0)) / 2 + [(x - 1) * .4, .19 - y * .38, 0]); k = m.dono; f = np.clip((.062 - m.D[np.arange(len(k)), k]) / .012, 0, 1)[:, None]; C.append(COR[k] * f + CINZA * (1 - f)); FF += [[i + n for i in p] for p in m.F]; n += len(q)
for o_ in list(bpy.data.objects): o_.hide_render = True
z = bpy.data.meshes.new('m'); z.from_pydata(np.concatenate(V).tolist(), [], FF); z.polygons.foreach_set('use_smooth', [True] * len(FF)); a = z.color_attributes.new('C', 'FLOAT_COLOR', 'POINT'); a.data.foreach_set('color', np.c_[np.concatenate(C), np.ones(n)].ravel()); sc = bpy.context.scene; ob = bpy.data.objects.new('m', z); sc.collection.objects.link(ob)
m = bpy.data.materials.new('m'); m.use_nodes = True; nt = m.node_tree; b = next(x for x in nt.nodes if x.type == 'BSDF_PRINCIPLED'); q = nt.nodes.new('ShaderNodeVertexColor'); q.layer_name = 'C'; nt.links.new(q.outputs[0], b.inputs['Base Color']); b.inputs['Roughness'].default_value = .8; z.materials.append(m)
r = sc.render; r.engine = 'CYCLES'; sc.cycles.samples = 24; sc.cycles.use_denoising = True; sc.cycles.max_bounces = 2; r.resolution_x, r.resolution_y, r.resolution_percentage = 1260, 800, 100; r.film_transparent = True; r.image_settings.color_mode = 'RGBA'; sc.view_settings.view_transform = 'Standard'; w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; bg = w.node_tree.nodes.get('Background') or w.node_tree.nodes.new('ShaderNodeBackground'); bg.inputs[0].default_value = (.8, .85, .92, 1); bg.inputs[1].default_value = .8
cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); sc.collection.objects.link(cam); sc.camera = cam; cam.data.type = 'ORTHO'; cam.data.ortho_scale = 1.24; cam.location = (0, 0, 5); l = bpy.data.objects.new('s', bpy.data.lights.new('s', 'SUN')); l.data.energy = 2.4; l.data.angle = .3; l.rotation_euler = (math.radians(-35), math.radians(-30), 0); sc.collection.objects.link(l); r.filepath = sys.argv[-1]; bpy.ops.render.render(write_still=True); print('CONTAGEM_OK', [len(x.pontas) for x in (o, e, d)])
