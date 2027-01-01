"""Exporta o v9 para a Central (GLB com as ações). blender -b kumo_v9.blend --python central/exportar_central.py -- <saida.glb>"""
import bpy, sys
out = sys.argv[sys.argv.index('--') + 1]
for o in bpy.context.scene.objects: o.select_set(o.name in ('Kumo', 'Kumo_Rig', 'Kumo_Iris', 'Kumo_Brilho', 'Kumo_Lingua'))
rig = bpy.data.objects['Kumo_Rig']
if rig.animation_data: rig.animation_data.action = None
for b in rig.pose.bones: b.rotation_quaternion = (1, 0, 0, 0); b.location = (0, 0, 0); b.scale = (1, 1, 1)
bpy.ops.export_scene.gltf(filepath=out, use_selection=True, export_format='GLB', export_animations=True,
    export_animation_mode='ACTIONS', export_force_sampling=True, export_def_bones=False, export_skins=True,
    export_morph=True, export_image_format='JPEG', export_jpeg_quality=88)
print('ACOES', [a.name for a in bpy.data.actions])
