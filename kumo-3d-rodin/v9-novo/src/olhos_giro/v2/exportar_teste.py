import bpy,sys
out=sys.argv[-1]; r=bpy.data.objects['Kumo_Rig']; r.animation_data.action=None
for o in bpy.context.scene.objects: o.select_set(o.name in ('Kumo','Kumo_Rig','Kumo_Iris','Kumo_Brilho','Kumo_Cornea'))
for a in list(bpy.data.actions):
    if a.name not in ('O_Pensando','Piscar'): bpy.data.actions.remove(a)
a=bpy.data.actions.new('Olhar'); r.animation_data.action=a; b=r.pose.bones['controle_olhar']
for i,(x,y) in enumerate(((0,0),(2.5,0),(-2.5,0),(0,2.5),(0,-2.5),(1.8,1.8),(-1.8,-1.8))): b.location=(x,y,0); b.keyframe_insert('location',frame=i*12)
r.animation_data.action=None; b.location=(0,0,0)
bpy.ops.export_scene.gltf(filepath=out,use_selection=True,export_format='GLB',export_animations=True,export_animation_mode='ACTIONS',export_force_sampling=True,export_def_bones=False,export_skins=True,export_morph=True,export_image_format='AUTO')
