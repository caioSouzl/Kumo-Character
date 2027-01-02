"""Lê o Kumo oficial (só leitura) e guarda malha, pesos, UV, ossos e texturas.   blender -b <oficial.blend> --python extrair.py -- <saida.npz> <pasta das texturas>"""
import bpy, sys, numpy as np
d = {}
for n in ('Kumo', 'Kumo_Iris', 'Kumo_Brilho', 'Kumo_Lingua'):
    o = bpy.data.objects[n]; m = o.data; m.calc_loop_triangles(); M = o.matrix_world
    co = (m.shape_keys.key_blocks['Basis'].data if m.shape_keys else m.vertices); gn = [g.name for g in o.vertex_groups]; W = np.zeros((len(m.vertices), len(gn)), np.float32)
    for v in m.vertices:
        for g in v.groups: W[v.index, g.group] = g.weight
    d.update({f'{n}.co': np.array([M @ v.co for v in co]), f'{n}.W': W, f'{n}.gn': np.array(gn), f'{n}.tri': np.array([t.vertices[:] for t in m.loop_triangles]), f'{n}.uv': np.array([[m.uv_layers[0].data[l].uv[:] for l in t.loops] for t in m.loop_triangles]), f'{n}.mat': np.array([t.material_index for t in m.loop_triangles])})
r = bpy.data.objects['Kumo_Rig']; B = [b for b in r.data.bones]; d.update(ossos=np.array([b.name for b in B]), cab=np.array([r.matrix_world @ b.head_local for b in B]), pon=np.array([r.matrix_world @ b.tail_local for b in B])); np.savez(sys.argv[-2], **d)
for n in ('texture_diffuse', 'texture_normal', 'texture_metallic-texture_roughness', 'iris_L', 'iris_R', 'brilho_L', 'brilho_R'):
    i = bpy.data.images[n]; a = np.empty(len(i.pixels), np.float32); i.pixels.foreach_get(a); j = bpy.data.images.new('copia_' + n, *i.size, alpha=True); j.colorspace_settings.name = i.colorspace_settings.name; j.alpha_mode = i.alpha_mode; j.pixels.foreach_set(a); j.filepath_raw = f'{sys.argv[-1]}/{n}.png'; j.file_format = 'PNG'; j.save()
print('EXTRAIR_OK')
