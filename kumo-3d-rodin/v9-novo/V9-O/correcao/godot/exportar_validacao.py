"""Cópia de validação de central/exportar_central.py, com shape keys (export_morph=True).
O exportador central não muda. Rode numa cópia do e1e5:
blender -b <copia_e1e5.blend> --python V9-O/correcao/godot/exportar_validacao.py -- <saida.glb>"""
import bpy, sys
out = sys.argv[sys.argv.index('--') + 1]
for o in bpy.context.scene.objects: o.select_set(o.name in ('Kumo', 'Kumo_Rig'))
rig = bpy.data.objects['Kumo_Rig']
if rig.animation_data: rig.animation_data.action = None
for b in rig.pose.bones: b.rotation_quaternion = (1, 0, 0, 0); b.location = (0, 0, 0); b.scale = (1, 1, 1)
bpy.ops.export_scene.gltf(filepath=out, use_selection=True, export_format='GLB', export_animations=True,
    export_animation_mode='ACTIONS', export_force_sampling=True, export_def_bones=False, export_skins=True,
    export_morph=True, export_morph_normal=True, export_morph_animation=True,
    export_image_format='JPEG', export_jpeg_quality=88)
print('ACOES', [a.name for a in bpy.data.actions])
