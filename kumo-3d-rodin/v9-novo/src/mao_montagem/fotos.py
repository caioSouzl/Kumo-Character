"""Fotos da montagem. Só leitura: nada é gravado no .blend.
  blender -b <montagem.blend> --python src/mao_montagem/fotos.py -- <pasta> <item> [item ...]
  item = corpo:<hoje|cinco>:<frente|costas|tresq> , punho:<hoje|cinco>:<frente|costas|fora> ou aberta:<esquerda|direita>:<dorso|palma|lado>"""
import bpy, bmesh, sys, os, math, numpy as np; from mathutils import Vector, Matrix
P, *IT = sys.argv[sys.argv.index('--') + 1:]; os.makedirs(P, exist_ok=True); sys.path[:0] = ['src/agachar/animar', 'src/mao_montagem']; from luz import fabrica
from mao5 import Kumo
sc = bpy.context.scene; ob = bpy.data.objects['Kumo']; rig = bpy.data.objects['Kumo_Rig']; rig.animation_data.action = None; rad = math.radians
for t in list(rig.animation_data.nla_tracks): t.mute = True
for b in rig.pose.bones: b.matrix_basis = Matrix()
sc.frame_set(0); me = ob.data; W = np.zeros((len(me.vertices), len(ob.vertex_groups)))
for v in me.vertices:
    for g in v.groups: W[v.index, g.group] = g.weight
co = np.empty(len(W) * 3); me.shape_keys.key_blocks[0].data.foreach_get('co', co); K = Kumo(co.reshape(-1, 3), [list(p.vertices) for p in me.polygons], W, [g.name for g in ob.vertex_groups], {b.name: np.array(b.matrix_local) for b in rig.data.bones}); mE, mD = K.mao('L'), K.mao('R'); toco = K.mao('R', .065)   # o braço direito entra 3,5 cm dentro da cópia, para a emenda aparecer menos
M5 = {n: bpy.data.objects['Mao5_' + n] for n in ('esquerda', 'direita', 'esquerda_aberta', 'direita_aberta')}
jogo = fabrica(ob, rig); jogo()
corpo = next((o for o in bpy.data.objects if o.type == 'MESH' and o not in M5.values() and not o.hide_render and len(o.data.vertices) == len(W)), ob); inteiro = corpo.data
def tira(o, grupos):
    m = inteiro.copy(); bm = bmesh.new(); bm.from_mesh(m); bm.verts.ensure_lookup_table(); s = set(sum((g.R for g in grupos), [])); bmesh.ops.delete(bm, geom=[f for f in bm.faces if all(v.index in s for v in f.verts)], context='FACES'); bm.to_mesh(m); bm.free(); return m
sem = tira(corpo, [mE, toco])
for o in list(bpy.data.objects):
    if o.type in ('CAMERA', 'LIGHT'): bpy.data.objects.remove(o)
r = sc.render; r.engine = 'CYCLES'; sc.cycles.samples = 16; sc.cycles.use_denoising = True; sc.cycles.max_bounces = 2; r.resolution_percentage = 100; r.film_transparent = True; r.image_settings.color_mode = 'RGBA'; sc.view_settings.view_transform = 'Standard'
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; bg = w.node_tree.nodes.get('Background') or w.node_tree.nodes.new('ShaderNodeBackground'); bg.inputs[0].default_value = (.80, .85, .92, 1); bg.inputs[1].default_value = 1
cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); sc.collection.objects.link(cam); sc.camera = cam; cam.data.type = 'ORTHO'; cam.data.sensor_fit = 'VERTICAL'; lz = bpy.data.objects.new('s', bpy.data.lights.new('s', 'SUN')); lz.data.energy = 2.2; lz.data.angle = rad(25); sc.collection.objects.link(lz)
S = Matrix.Scale(-1, 3, (1, 0, 0))
for it in IT:
    a, b, v = it.split(':'); 
    for o in M5.values(): o.hide_render = o.hide_viewport = True
    corpo.hide_render = a == 'aberta'
    if a != 'aberta':
        corpo.data = sem if b == 'cinco' else inteiro
        if b == 'cinco': M5['esquerda'].hide_render = M5['esquerda'].hide_viewport = M5['direita'].hide_render = M5['direita'].hide_viewport = False
        d = Vector({'frente': (0, -1, 0), 'costas': (0, 1, 0), 'tresq': (-.62, -.78, .1), 'fora': (-1, -.15, .1)}[v]).normalized(); g = d.to_track_quat('Z', 'Y').to_matrix(); al = Vector((-.07, .06, 1.03)) if a == 'corpo' else Vector(mD.k.co[mD.R].mean(0)); esc, tam = (2.2, (560, 720)) if a == 'corpo' else (.42, (480, 480))
    else:
        o = M5[b + '_aberta']; o.hide_render = o.hide_viewport = False; c = np.array([x.co[:] for x in o.data.vertices]); M = Matrix(mE.M.tolist())   # quadro da mão: x = polegar para o último dedo, y = para cima, z = palma
        if b == 'direita':
            from mao5 import alinha
            A, _, _ = alinha(mE, mD); M = Matrix((np.array(mE.M) @ A.T).tolist())
        x, y, z = (Vector(l) for l in M); y = -y; d = {'dorso': -z, 'palma': z, 'lado': -x}[v]; ey = y; ex = ey.cross(d).normalized(); g = Matrix((ex, ey, d)).transposed(); al = Vector(((c.min(0) + c.max(0)) / 2).tolist()); esc, tam = .42, (480, 480)
    cam.data.ortho_scale = esc; r.resolution_x, r.resolution_y = tam; cam.location = al + d * 6; cam.rotation_euler = g.to_euler(); lz.rotation_euler = (g @ Matrix.Rotation(rad(-38), 3, 'X') @ Matrix.Rotation(rad(-28), 3, 'Y')).to_euler(); r.filepath = f'{P}/{a}_{b}_{v}.png'; bpy.ops.render.render(write_still=True)
print('FOTOS_OK', len(IT))
