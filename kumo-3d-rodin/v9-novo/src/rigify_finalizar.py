"""Etapa D: arquivo final do rig Rigify. Tira o rig antigo e a malha de referência, deixa só as ações refeitas.

  blender -b <rig4.blend> --python src/rigify_finalizar.py -- <saida.blend>
"""
import bpy, sys
SAIDA = sys.argv[sys.argv.index('--') + 1]
novas = [a for a in bpy.data.actions if a.name.startswith('RG_')]
for a in list(bpy.data.actions):
    if not a.name.startswith('RG_'): bpy.data.actions.remove(a)
for a in novas: a.name = a.name[3:]; a.use_fake_user = True
for n in ('Kumo_ref', 'Kumo_Rig'):
    o = bpy.data.objects.get(n)
    if o: bpy.data.objects.remove(o, do_unlink=True)
for d in list(bpy.data.meshes) + list(bpy.data.armatures):
    if d.users == 0: (bpy.data.meshes if d.__class__.__name__ == 'Mesh' else bpy.data.armatures).remove(d)
R = bpy.data.objects['rig']; R.name = 'Kumo_Rig'; R.data.name = 'Kumo_Rig'
bpy.data.objects['Kumo'].hide_set(False); R.hide_set(False)
R.animation_data.action = None
print('FINAL acoes', len(novas), 'objetos', [o.name for o in bpy.data.objects], 'ossos', len(R.data.bones))
bpy.ops.wm.save_as_mainfile(filepath=SAIDA)
