"""Fotos de malhas já deformadas (não abre nenhum .blend do Kumo). blender -b --factory-startup --python src/auditoria_corpo/fotos.py -- <tarefas.npz> <pasta> [parte/total]
  tarefas: X (n,nv,3), cor (n,nv,3), alvo (n,3), dir (n,3), escala (n), nome (n), raio (n: 1 = raio X), flat, nf"""
import bpy, sys
import numpy as np
from mathutils import Vector
a = sys.argv[sys.argv.index('--') + 1:]; z = np.load(a[0]); k0, k1 = (int(x) for x in (a[2] if len(a) > 2 else '0/1').split('/')); X, cor, alvo, di, es, nome, raio, flat, nf = (z[k] for k in ('X', 'cor', 'alvo', 'dir', 'escala', 'nome', 'raio', 'flat', 'nf'))
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
st = np.r_[0, np.cumsum(nf)]; me = bpy.data.meshes.new('m'); me.from_pydata(X[0].tolist(), [], [flat[st[i]:st[i + 1]].tolist() for i in range(len(nf))]); me.polygons.foreach_set('use_smooth', [True] * len(nf)); ob = bpy.data.objects.new('m', me); sc = bpy.context.scene; sc.collection.objects.link(ob)
ca = me.color_attributes.new('c', 'FLOAT_COLOR', 'POINT'); me.color_attributes.active_color = ca; cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); sc.collection.objects.link(cam); sc.camera = cam; cam.data.type = 'ORTHO'
sc.render.engine = 'BLENDER_WORKBENCH'; sh = sc.display.shading; sh.light = 'STUDIO'; sh.show_cavity = True; sh.color_type = 'VERTEX'; sc.render.resolution_x = sc.render.resolution_y = 520; sc.view_settings.view_transform = 'Standard'; sc.display.render_aa = '8'; sc.render.image_settings.file_format = 'JPEG'; sc.render.image_settings.quality = 92
sc.world = bpy.data.worlds.new('w'); sc.world.color = (.055, .055, .06); NV = X.shape[1]
for k in range(k0, len(X), k1):
    me.vertices.foreach_set('co', X[k].astype(np.float32).ravel()); c = np.ones((NV, 4), np.float32); c[:, :3] = cor[k]; ca.data.foreach_set('color', c.ravel()); me.update(); d = Vector(di[k]).normalized(); cam.data.ortho_scale = float(es[k]); cam.location = Vector(alvo[k]) + d * 5; cam.rotation_euler = d.to_track_quat('Z', 'Y').to_euler()
    sh.show_xray = bool(raio[k]); sh.xray_alpha = .35; sc.render.filepath = f'{a[1]}/{nome[k]}.jpg'; bpy.ops.render.render(write_still=True)
print('FOTOS_OK', len(range(k0, len(X), k1)))
