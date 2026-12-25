"""Dream-loop: renderiza SÓ a cauda, sempre do mesmo jeito (plano da curva de frente, raiz à esquerda, enrolado para cima).
  blender -b x.blend --python dl_render.py -- piece|body <saida.png> [quadro]
piece = Peca_Esticada do estudo (alvo real do Rodin). body = cauda do modelo de corpo inteiro na pose Cauda_Esticar.
"""
import bpy, bmesh, sys, math, numpy as np
from mathutils import Vector, Matrix
a = sys.argv[sys.argv.index('--') + 1:]; modo, out = a[0], a[1]; fr = int(a[2]) if len(a) > 2 else 24
sc = bpy.context.scene
if modo == 'body':
    rig = bpy.data.objects['Kumo_Rig']; rig.animation_data_create(); rig.animation_data.action = bpy.data.actions['Cauda_Esticar']; sc.frame_set(fr)
    src = [o for o in bpy.data.objects if o.type == 'MESH' and o.find_armature()][0]
    b0 = bmesh.new(); b0.from_mesh(src.data); lc = b0.verts.layers.int.get('cauda'); lsv = b0.verts.layers.float.get('sv'); b0.verts.ensure_lookup_table()
    flag = [bool(v[lc]) for v in b0.verts]; svs = [v[lsv] for v in b0.verts]
    ev = src.evaluated_get(bpy.context.evaluated_depsgraph_get()); me = bpy.data.meshes.new_from_object(ev, preserve_all_data_layers=True, depsgraph=bpy.context.evaluated_depsgraph_get())
    bm = bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table(); lo_ = bm.verts.layers.int.new('orig')
    for v in bm.verts: v[lo_] = v.index
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not flag[v.index] or svs[v.index] < 0.1], context='VERTS')
    SVK = [svs[v[lo_]] for v in bm.verts]
    mats = [s.material for s in src.material_slots]; xf = src.matrix_world
    alvo = bpy.data.meshes.new('alvo'); bm.to_mesh(alvo)
    for m in mats: alvo.materials.append(m)
    obj = bpy.data.objects.new('alvo', alvo); sc.collection.objects.link(obj); obj.matrix_world = xf
    raiz_sv = True
elif modo == 'piece36':   # peça do estudo na pose toda reta (quadro 36 da ação do estudo)
    rig = bpy.data.objects['Estudo_Cauda']; rig.animation_data.action = bpy.data.actions['Cauda_Esticar']; sc.frame_set(36)
    src = bpy.data.objects['Peca_Enrolada']; dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(src.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg)
    obj = bpy.data.objects.new('alvo', me); sc.collection.objects.link(obj); obj.matrix_world = src.matrix_world.copy(); raiz_sv = False
    src.hide_render = True; src.hide_viewport = True
else:
    obj = bpy.data.objects['Peca_Esticada']; mats = None; raiz_sv = False
for o in list(bpy.data.objects):
    if o.type == 'MESH' and o is not obj: bpy.data.objects.remove(o)
    elif o.type in ('LIGHT', 'CAMERA'): bpy.data.objects.remove(o)
P = np.array([(obj.matrix_world @ v.co)[:] for v in obj.data.vertices])
# eixo comprido pela PCA; raiz = ponta mais grossa em corte
c = P.mean(0); U, S, Vt = np.linalg.svd(P - c, full_matrices=False); ax = Vt[0]
t = (P - c) @ ax; lo, hi = t.min(), t.max()
def espessura(m): q = P[m]; d = (q - c) - np.outer((q - c) @ ax, ax); return np.linalg.norm(d, axis=1).max()
if raiz_sv:   # o corte da raiz é irregular: a raiz é o lado dos menores valores de posição (sv) na linha
    svk = np.array(SVK); raiz_neg = np.corrcoef(t, svk)[0, 1] > 0
else:
    raiz_neg = espessura(t < lo + 0.12 * (hi - lo)) > espessura(t > hi - 0.12 * (hi - lo))
r = ax if raiz_neg else -ax        # direção raiz→ponta
tt = (P - c) @ r
ponta = P[tt > np.percentile(tt, 80)].mean(0) - c; u = ponta - r * (ponta @ r)
if np.linalg.norm(u) < 0.02 * (hi - lo): u = np.array([0, 0, 1.0]) - r * r[2]
u /= np.linalg.norm(u); z = np.cross(r, u)
Q = np.stack([(P - c) @ r, (P - c) @ u], 1); mn, mx = Q.min(0), Q.max(0); cen = (mn + mx) / 2; ext = max(mx - mn) * 1.12
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera = cam
cam.data.type = 'ORTHO'; cam.data.ortho_scale = ext
M = Matrix([[r[0], u[0], z[0]], [r[1], u[1], z[1]], [r[2], u[2], z[2]]])
cam.matrix_world = Matrix.Translation(Vector(c + r * cen[0] + u * cen[1] + z * 4)) @ M.to_4x4()
sc.render.engine = 'CYCLES'; sc.cycles.samples = 24; sc.cycles.device = 'CPU'; sc.render.resolution_x = 1200; sc.render.resolution_y = 800
w = bpy.data.worlds.get('W') or bpy.data.worlds.new('W'); sc.world = w; w.use_nodes = True
w.node_tree.nodes['Background'].inputs['Color'].default_value = (0.9, 0.9, 0.9, 1); w.node_tree.nodes['Background'].inputs['Strength'].default_value = 0.8
for e, d in [(3.0, 0.5), (1.2, -1.4)]:    # luz presa à câmera: mesma iluminação nas duas imagens
    L = bpy.data.objects.new('l', bpy.data.lights.new('l', 'SUN')); L.data.energy = e; sc.collection.objects.link(L)
    L.matrix_world = cam.matrix_world @ Matrix.Rotation(0.7, 4, 'X') @ Matrix.Rotation(d, 4, 'Y')
sc.render.filepath = out; bpy.ops.render.render(write_still=True); print('DL_OK', out)
