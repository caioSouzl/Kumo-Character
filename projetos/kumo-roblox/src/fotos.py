"""Fotos do resultado, a partir dos FBX reabertos (corpo + cauda no encaixe), em poses de jogo.
   blender -b --python fotos.py -- <pasta dos FBX> <pasta das fotos> <lista: corpo,poses,oficial=<arquivo.blend>>"""
import bpy, sys, math, os
from mathutils import Vector, Matrix, Quaternion
D, OUT, QUE = sys.argv[-3:]; os.makedirs(OUT, exist_ok=True)
if QUE.startswith('oficial='):   # só lê, para comparar
    bpy.ops.wm.open_mainfile(filepath=QUE[8:]); sc = bpy.context.scene; rig = bpy.data.objects['Kumo_Rig']; rig.data.pose_position = 'REST'
    for o in list(bpy.data.objects):
        if o.type in ('CAMERA', 'LIGHT'): bpy.data.objects.remove(o)
    ESC, MEIO = 1, Vector((-.1, 0, .98))
else:
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.fbx(filepath=f'{D}/Kumo_Roblox.fbx'); sc = bpy.context.scene; rig = next(o for o in bpy.data.objects if o.type == 'ARMATURE'); corpo = next(o for o in bpy.data.objects if o.type == 'MESH'); bpy.ops.import_scene.fbx(filepath=f'{D}/Kumo_Cauda.fbx'); ca = bpy.data.objects['Kumo_Cauda']; rig.animation_data.action = None; lugar = ca.matrix_world.copy(); ca.parent = rig; ca.parent_type = 'BONE'; ca.parent_bone = 'LowerTorso'; bpy.context.view_layer.update(); ca.matrix_world = lugar; ESC, MEIO = 2.75, Vector((0, 0, 1.4))
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.75, .85, 1, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .55
s = bpy.data.objects.new('s', bpy.data.lights.new('s', 'SUN')); s.data.energy = 3.2; s.data.angle = .15; s.rotation_euler = (math.radians(48), 0, math.radians(-30)); sc.collection.objects.link(s)
sc.render.engine = 'CYCLES'; sc.cycles.samples = 24; sc.cycles.use_denoising = True; sc.view_settings.view_transform = 'Standard'; sc.render.film_transparent = True; sc.render.resolution_x = sc.render.resolution_y = 640; c = bpy.data.objects.new('c', bpy.data.cameras.new('c')); sc.collection.objects.link(c); sc.camera = c; c.data.type = 'ORTHO'
def foto(n, d, esc=5.9, alvo=None): d = Vector(d).normalized(); c.location = (alvo or MEIO) + d * 20; c.rotation_euler = d.to_track_quat('Z', 'Y').to_euler(); c.data.ortho_scale = esc * ESC / 2.75; c.data.clip_end = 100; sc.render.filepath = f'{OUT}/{n}.png'; bpy.ops.render.render(write_still=True)
V = {'1_frente': (0, -1, .05), '2_tres_quartos': (.7, -.75, .15), '3_lado': (1, 0, .05), '4_costas': (-.45, 1, .15)}
if QUE.startswith('oficial='):
    g = math.radians(11)
    for n, d in V.items(): foto('of_' + n, Matrix.Rotation(-g, 3, 'Z') @ Vector(d))
elif QUE == 'corpo':
    for n, d in V.items(): foto('rb_' + n, d)
else:
    def rot(**k):
        for b in rig.pose.bones: b.rotation_mode = 'QUATERNION'; b.matrix_basis = Matrix.Identity(4)
        for n, (x, y, z) in k.items(): rig.pose.bones[n].rotation_quaternion = (Matrix.Rotation(math.radians(z), 3, 'Z') @ Matrix.Rotation(math.radians(x), 3, 'X') @ Matrix.Rotation(math.radians(y), 3, 'Y')).to_quaternion()
    P = {'correr': dict(LeftUpperArm=(-55, 0, -35), RightUpperArm=(50, 0, 35), LeftLowerArm=(-60, 0, 0), RightLowerArm=(-50, 0, 0), LeftUpperLeg=(40, 0, 0), LeftLowerLeg=(50, 0, 0), RightUpperLeg=(-55, 0, 0), RightLowerLeg=(30, 0, 0), UpperTorso=(8, 0, 0)),
         'pular': dict(LeftUpperArm=(0, 0, 75), RightUpperArm=(0, 0, -75), LeftUpperLeg=(-25, 0, 5), RightUpperLeg=(15, 0, -5), RightLowerLeg=(35, 0, 0)),
         'sentar': dict(LeftUpperLeg=(-88, 0, 0), RightUpperLeg=(-88, 0, 0), LeftLowerLeg=(75, 0, 0), RightLowerLeg=(75, 0, 0), LeftUpperArm=(-25, 0, -30), RightUpperArm=(-25, 0, 30)),
         'acenar': dict(RightUpperArm=(0, 0, -70), RightLowerArm=(0, 0, -45), LeftUpperArm=(0, 0, -30), Head=(0, 15, 6))}
    for n, k in P.items(): rot(**k); foto('po_' + n + '_a', (0, -1, .05), 6.6); foto('po_' + n + '_b', (.8, -.6, .12), 6.6)
