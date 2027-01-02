"""Fotos do Kumo de hoje ou da cópia com a mão integrada. Só leitura: nada é gravado no .blend.
  blender -b <arquivo.blend> --python src/mao_integrada/fotos.py -- <pasta> <item> [item ...]
  item = <pose>:<corpo|maoR|maoL>:<vista>[:barro|:cores]   pose = parado, punho, aberta, dedo4, dedos@<0 a 47> (um dedo fecha de cada vez), ou <acao>@<quadro>"""
import bpy, sys, os, math, numpy as np; from mathutils import Vector, Matrix, Quaternion
P, *IT = sys.argv[sys.argv.index('--') + 1:]; os.makedirs(P, exist_ok=True); sys.path[:0] = ['src/agachar/animar']; from luz import fabrica
sc = bpy.context.scene; ob = bpy.data.objects['Kumo']; rig = bpy.data.objects['Kumo_Rig']; ad = rig.animation_data; rad = math.radians
for t in list(ad.nla_tracks): t.mute = True
for o in list(bpy.data.objects):
    if o.type in ('CAMERA', 'LIGHT'): bpy.data.objects.remove(o)
PB = rig.pose.bones; dedos = [b for b in PB if b.name.startswith(('dedo', 'polegar'))]
def pose(p):
    ad.action = None
    for b in PB: b.matrix_basis = Matrix()
    if p.startswith('dedos@'):
        sc.frame_set(0); k = int(p[6:])
        for b in dedos: i = ['polegar', 'dedo1', 'dedo2', 'dedo4', 'dedo3'].index(b.name.split('_')[0]); x = min(max((k - 4 * i) / 8, 0), 1) * min(max((44 - k) / 8, 0), 1); x = x * x * (3 - 2 * x); b.rotation_quaternion = Quaternion((1, 0, 0), rad(x * (36 if i == 0 else 62)))
        bpy.context.view_layer.update(); return
    if '@' in p:
        a, q = p.split('@'); ac = bpy.data.actions[a]; ad.action = ac; ad.action_slot = ac.slots[0]; sc.frame_set(int(q)); return
    sc.frame_set(0); g = {'punho': 70, 'aberta': -28}.get(p, 0)
    for b in dedos: b.rotation_quaternion = Quaternion((1, 0, 0), rad(g * (.6 if b.name.startswith('polegar') else 1))) if p != 'dedo4' or b.name.startswith('dedo4') else Quaternion()
    if p == 'dedo4':
        for b in dedos:
            if b.name.startswith('dedo4'): b.rotation_quaternion = Quaternion((1, 0, 0), rad(-45))
    bpy.context.view_layer.update()
pose('parado'); jogo = fabrica(ob, rig); jogo(); J = bpy.data.objects['_jogo']
r = sc.render; r.engine = 'CYCLES'; sc.cycles.samples = int(os.environ.get('AMOSTRAS', 16)); sc.cycles.use_denoising = True; sc.cycles.max_bounces = 2; r.resolution_percentage = int(os.environ.get('ESCALA', 100)); r.film_transparent = True; r.use_persistent_data = True; r.image_settings.color_mode = 'RGBA'; sc.view_settings.view_transform = 'Standard'
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; bg = w.node_tree.nodes.get('Background') or w.node_tree.nodes.new('ShaderNodeBackground'); bg.inputs[0].default_value = (.80, .85, .92, 1); bg.inputs[1].default_value = 1
cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); sc.collection.objects.link(cam); sc.camera = cam; cam.data.type = 'ORTHO'; cam.data.sensor_fit = 'VERTICAL'; lz = bpy.data.objects.new('s', bpy.data.lights.new('s', 'SUN')); lz.data.energy = 2.2; lz.data.angle = rad(25); sc.collection.objects.link(lz)
barro = bpy.data.materials.new('barro'); barro.use_nodes = True; n = barro.node_tree.nodes; bs = next(x for x in n if x.type == 'BSDF_PRINCIPLED'); bs.inputs['Base Color'].default_value = (.62, .64, .67, 1); bs.inputs['Roughness'].default_value = .75
V = {'frente': (0, -1, 0), 'costas': (0, 1, 0), 'tresq': (-.62, -.78, .1), 'tresqE': (.62, -.78, .1), 'baixo': (0, -.55, -.83)}
for it in IT:
    p, q, v, *x = it.split(':'); pose(p); jogo(); l = 'L' if q == 'maoL' else 'R'; s = -1 if l == 'R' else 1; d = Vector({**V, 'fora': (s, -.15, .1), 'dentro': (-s, -.35, -.1), 'costasfora': (s * .7, .7, .1)}[v]).normalized(); g = d.to_track_quat('Z', 'Y').to_matrix()
    if q == 'corpo': al = Vector((-.07, .06, 1.03)); esc, tam = 2.2, (560, 720)
    else: al = rig.matrix_world @ (PB['hand.' + l].head * .45 + PB['hand.' + l].tail * .55); esc, tam = .46, (480, 480)
    J.data.materials[0] = barro if 'barro' in x else ob.data.materials[0]
    if q != 'corpo': # some com o que nao e deste braco, para a mao aparecer inteira
        gi = {k.index for k in ob.vertex_groups if k.name.endswith('.' + l) and k.name.startswith(('hand', 'dedo', 'polegar', 'metacarpo', 'forearm', 'upper_arm'))}; import bmesh; m = J.data.copy(); W = [sum(k.weight for k in z.groups if k.group in gi) for z in ob.data.vertices]; bm = bmesh.new(); bm.from_mesh(m); bm.verts.ensure_lookup_table(); bmesh.ops.delete(bm, geom=[f for f in bm.faces if any(W[k.index] < .5 for k in f.verts)], context='FACES'); bm.to_mesh(m); bm.free(); inteira = J.data; J.data = m
    cam.data.ortho_scale = esc; r.resolution_x, r.resolution_y = tam; cam.location = al + d * 6; cam.rotation_euler = g.to_euler(); lz.rotation_euler = (g @ Matrix.Rotation(rad(-38), 3, 'X') @ Matrix.Rotation(rad(-28), 3, 'Y')).to_euler(); r.filepath = f'{P}/' + it.replace(':', '_').replace('@', '-') + '.png'; bpy.ops.render.render(write_still=True)
    if q != 'corpo': J.data = inteira
print('FOTOS_OK', len(IT))
