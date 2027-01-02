"""Etapa 5: a cauda como acessório rígido (fechada, um material, origem no encaixe da cintura).
   blender -b <metade.blend> --python cauda.py -- <pasta das texturas> <pasta de saida> [lado]"""
import bpy, bmesh, sys, math, numpy as np
from mathutils import Vector, Matrix
TEX, OUT, N = sys.argv[-3:]; N = int(N); ESC, LT = 2.75, Vector((0, 0, .47)); o = bpy.data.objects['cauda']; sc = bpy.context.scene; bm = bmesh.new(); bm.from_mesh(o.data); uv = bm.loops.layers.uv['velha']
e0 = next(e for e in bm.edges if e.is_boundary); L, e, v = [e0.verts[0]], e0, e0.verts[1]
while v != L[0]: L.append(v); e = next(x for x in v.link_edges if x.is_boundary and x != e); v = e.other_vert(v)
for _ in range(8):   # borda lisa
    q = [v.co.copy() for v in L]
    for i, v in enumerate(L): v.co = q[i] * .5 + (q[i - 1] + q[(i + 1) % len(L)]) * .25
# endireita: a base vai para o meio e a cauda aponta para trás
c = sum((v.co for v in L), Vector()) / len(L); far = [v.co for v in bm.verts if v.co.y > .5]; f = sum(far, Vector()) / len(far); g = math.atan2(f.x - c.x, f.y - c.y); R = Matrix.Rotation(g, 4, 'Z'); print('CAUDA endireitada', round(math.degrees(g), 1), 'graus')
for v in bm.verts: v.co = R @ (v.co - c) + Vector((0, c.y, c.z))
c = Vector((0, c.y, c.z)); d = Vector((0, -.9, .44)).normalized(); cuv = {v: next(l[uv].uv.copy() for l in v.link_loops) for v in L}; ant = L
for s, h in ((.90, .03), (.60, .07)):   # entra no corpo e fecha
    nv = [bm.verts.new(c + (v.co - c) * s + d * h) for v in L]
    for i in range(len(L)):
        j = (i + 1) % len(L); q = bm.faces.new((ant[i], ant[j], nv[j], nv[i])); q.smooth = True
        for l, k in zip(q.loops, (i, j, j, i)): l[uv].uv = cuv[L[k]]
    ant = nv
m = bm.verts.new(c + d * .08)
for i in range(len(L)):
    j = (i + 1) % len(L); q = bm.faces.new((ant[i], ant[j], m)); q.smooth = True
    for l, k in zip(q.loops, (i, j, i)): l[uv].uv = cuv[L[k]]
bmesh.ops.recalc_face_normals(bm, faces=bm.faces); ORI = Vector((0, .15, .435))   # costas do corpo na altura da cauda
for v in bm.verts: v.co = (v.co + Vector((0, -.012, .004)) - ORI) * ESC   # a base entra no corpo
me = bpy.data.meshes.new('Kumo_Cauda'); bm.to_mesh(me)
for x in list(bpy.data.objects): bpy.data.objects.remove(x)
o = bpy.data.objects.new('Kumo_Cauda', me); sc.collection.objects.link(o); o.select_set(True); bpy.context.view_layer.objects.active = o; me.uv_layers.active = me.uv_layers.new(name='UVMap')
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=math.radians(40), island_margin=.006); bpy.ops.object.mode_set(mode='OBJECT')
mt = bpy.data.materials.new('assar'); mt.use_nodes = True; nt = mt.node_tree; n, K = nt.nodes, nt.links.new; n.clear(); sai, em, bs, nm, sp, alvo = (n.new('ShaderNode' + x) for x in ('OutputMaterial', 'Emission', 'BsdfPrincipled', 'NormalMap', 'SeparateColor', 'TexImage')); nm.uv_map = 'velha'; u = n.new('ShaderNodeUVMap'); u.uv_map = 'velha'
def tx(a, cs): t = n.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(f'{TEX}/{a}.png'); t.image.colorspace_settings.name = cs; K(u.outputs[0], t.inputs[0]); return t.outputs[0]
dif = tx('texture_diffuse', 'sRGB'); K(tx('texture_normal', 'Non-Color'), nm.inputs['Color']); K(nm.outputs[0], bs.inputs['Normal']); K(tx('texture_metallic-texture_roughness', 'Non-Color'), sp.inputs[0]); me.materials.append(mt); n.active = alvo; sc.render.engine = 'CYCLES'; sc.cycles.samples = 8; sc.render.bake.margin = 10; imgs = {}
for suf, tipo, fonte, cs in (('ALB', 'EMIT', dif, 'sRGB'), ('RGH', 'EMIT', sp.outputs[1], 'Non-Color'), ('MET', 'EMIT', sp.outputs[2], 'Non-Color'), ('NOR', 'NORMAL', None, 'Non-Color')):
    im = bpy.data.images.new('Kumo_Cauda_' + suf, N, N, alpha=False); im.colorspace_settings.name = cs; alvo.image = im
    if fonte: K(fonte, em.inputs[0]); K(em.outputs[0], sai.inputs[0])
    else: K(bs.outputs[0], sai.inputs[0])
    bpy.ops.object.bake(type=tipo); im.filepath_raw = f'{OUT}/Kumo_Cauda_{suf}.png'; im.file_format = 'PNG'; im.save(); imgs[suf] = im
mf = bpy.data.materials.new('Kumo_Cauda_Mat'); mf.use_nodes = True; n, K = mf.node_tree.nodes, mf.node_tree.links.new; b = n['Principled BSDF']; no = lambda s: (t := n.new('ShaderNodeTexImage'), setattr(t, 'image', imgs[s]))[0]
d = no('ALB'); K(d.outputs[0], b.inputs['Base Color']); K(no('RGH').outputs[0], b.inputs['Roughness']); K(no('MET').outputs[0], b.inputs['Metallic']); m = n.new('ShaderNodeNormalMap'); K(no('NOR').outputs[0], m.inputs['Color']); K(m.outputs[0], b.inputs['Normal']); n.active = d
me.materials.clear(); me.materials.append(mf); bpy.data.materials.remove(mt); me.uv_layers.remove(me.uv_layers['velha']); o.location = (ORI - LT) * ESC   # já no lugar certo em relação ao corpo
bpy.ops.wm.save_as_mainfile(filepath=f'{OUT}/Kumo_Cauda.blend'); bpy.ops.export_scene.fbx(filepath=f'{OUT}/Kumo_Cauda.fbx', use_selection=True, apply_scale_options='FBX_SCALE_UNITS', object_types={'MESH'}, mesh_smooth_type='FACE', bake_anim=False, path_mode='COPY', embed_textures=True)
me.calc_loop_triangles(); print('CAUDA_OK', len(me.loop_triangles), 't', [round(x, 2) for x in o.dimensions], 'encaixe', [round(x, 4) for x in o.location])
