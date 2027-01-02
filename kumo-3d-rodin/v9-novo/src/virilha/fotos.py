"""Fotos da pose em corpo inteiro e da virilha de perto (só leitura: o .blend aberto não é salvo).
  blender -b <copia.blend> --python src/virilha/fotos.py -- <caminho.npz (agachar/fundo/caminho.py)> <pasta> <passo+passo> <vista+vista>
  vistas: frente, tresq, perfil; v1, v2, v3 são de perto, com o braço direito escondido para a dobra aparecer."""
import bpy,sys,os,numpy as np,math; from mathutils import Vector,Matrix
CAM,P,KS,VS=sys.argv[sys.argv.index('--')+1:]; os.makedirs(P,exist_ok=True); V=np.load(CAM)['V']; ob=bpy.data.objects['Kumo']; sc=bpy.context.scene; rad=math.radians
esc={g.index for g in ob.vertex_groups if g.name.endswith('.R') and g.name.split('.')[0].split('_')[0] in('forearm','hand','metacarpo1','metacarpo2','metacarpo3','metacarpo','dedo1','dedo2','dedo3','polegar','upper','upperarm')}
me=ob.data.copy(); o=bpy.data.objects.new('_s',me); o.shape_key_clear(); sc.collection.objects.link(o); o.matrix_world=ob.matrix_world; ob.hide_render=True
for g in ob.vertex_groups: 
    if g.name not in o.vertex_groups: o.vertex_groups.new(name=g.name)
vg=o.vertex_groups.new(name='_e'); vg.add([v.index for v in ob.data.vertices if sum(x.weight for x in v.groups if x.group in esc)>.5],1,'REPLACE'); mk=o.modifiers.new('m','MASK'); mk.vertex_group='_e'; mk.invert_vertex_group=True
for x in list(bpy.data.objects):
    if x.type in('CAMERA','LIGHT'): bpy.data.objects.remove(x)
r=sc.render; r.engine='CYCLES'; sc.cycles.samples=8; sc.cycles.use_denoising=True; sc.cycles.max_bounces=2; r.use_persistent_data=True; r.film_transparent=True; r.image_settings.color_mode='RGBA'; sc.view_settings.view_transform='Standard'
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; bg=w.node_tree.nodes.get('Background') or w.node_tree.nodes.new('ShaderNodeBackground'); bg.inputs[0].default_value=(.8,.85,.92,1); bg.inputs[1].default_value=1
cam=bpy.data.objects.new('c',bpy.data.cameras.new('c')); sc.collection.objects.link(cam); sc.camera=cam; cam.data.type='ORTHO'; cam.data.sensor_fit='VERTICAL'; lz=bpy.data.objects.new('s',bpy.data.lights.new('s','SUN')); lz.data.energy=2.2; lz.data.angle=rad(25); sc.collection.objects.link(lz)
VI={'frente':((0,-1,0),2.3,(-.07,.06,1.02),(400,480)),'tresq':((-.62,-.78,.1),2.3,(-.07,.06,1.02),(400,480)),'perfil':((-1,0,0),2.3,(-.07,.06,1.02),(400,480)),'v1':((-.45,-.75,.75),.55,(-.27,-.02,.30),(460,460)),'v2':((-.8,-.55,.45),.55,(-.27,-.02,.30),(460,460)),'v3':((-.1,-.9,.8),.55,(-.27,-.02,.30),(460,460))}
for k in KS.split('+'):
    me.vertices.foreach_set('co',V[int(k)].astype('f4').ravel()); me.update()
    for v in VS.split('+'):
        d,e,al,px=VI[v]; d=Vector(d).normalized(); mk.show_render=v[0]=='v'; o.update_tag(); cam.data.ortho_scale=e; r.resolution_x,r.resolution_y=px; r.resolution_percentage=100; g=d.to_track_quat('Z','Y').to_matrix(); cam.location=Vector(al)+d*6; cam.rotation_euler=g.to_euler(); lz.rotation_euler=(g@Matrix.Rotation(rad(-38),3,'X')@Matrix.Rotation(rad(-28),3,'Y')).to_euler(); r.filepath=f'{P}/{int(k):02d}_{v}.png'; bpy.ops.render.render(write_still=True)
print('FOTO_OK')
