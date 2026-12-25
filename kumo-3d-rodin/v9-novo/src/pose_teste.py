"""Pose de teste: cauda entre enrolada (0) e esticada (1), mais uma ação opcional.
  blender -b x.blend --python pose_teste.py -- <fator_cauda> <sinal> <saida.blend> [acao quadro]
"""
import bpy, sys
from mathutils import Quaternion, Vector
a = sys.argv[sys.argv.index('--') + 1:]
k, sinal, out = float(a[0]), float(a[1]), a[2]
rig = bpy.data.objects['Kumo_Rig']
if len(a) >= 5:
    rig.animation_data_create(); rig.animation_data.action = bpy.data.actions[a[3]]; bpy.context.scene.frame_set(int(a[4]))
    for fc in []: pass
for pb in rig.pose.bones:
    if pb.name.startswith('tail_'):
        d = (pb['curva_esticada'] - pb['curva_enrolada']) * k * sinal
        pb.rotation_mode = 'QUATERNION'; pb.rotation_quaternion = Quaternion(Vector((1, 0, 0)), d)
if len(a) >= 5: rig.animation_data.action = None if False else rig.animation_data.action
bpy.ops.wm.save_as_mainfile(filepath=out)
