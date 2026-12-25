import bpy, sys, math
from mathutils import Vector
sc=bpy.context.scene; R=bpy.data.objects['rig']; P=R.pose.bones
out=sys.argv[sys.argv.index('--')+1]
sc.render.engine='CYCLES'; sc.cycles.samples=10; sc.cycles.use_denoising=False; sc.view_settings.view_transform='Standard'
sc.render.resolution_x=360; sc.render.resolution_y=480
w=bpy.data.worlds.new('w'); w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(1,1,1,1); sc.world=w
for ob in list(bpy.data.objects):
    if ob.type in ('CAMERA','LIGHT'): bpy.data.objects.remove(ob)
sun=bpy.data.objects.new('sol',bpy.data.lights.new('sol','SUN')); sc.collection.objects.link(sun); sun.data.energy=2.5; sun.rotation_euler=(math.radians(50),0,math.radians(-30))
bpy.ops.mesh.primitive_plane_add(size=6); 
cam=bpy.data.objects.new('cam',bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera=cam; cam.data.type='ORTHO'; cam.data.ortho_scale=2.4
def tira(nome, pos):
    p=Vector(pos); t=Vector((-0.07,0,0.92)); cam.location=p; cam.rotation_euler=(t-p).to_track_quat('-Z','Y').to_euler()
    sc.render.filepath=f'{out}_{nome}.png'; bpy.ops.render.render(write_still=True)
for b in ('upper_arm_parent.L','upper_arm_parent.R'): P[b]['IK_FK']=1.0
for b in ('thigh_parent.L','thigh_parent.R'): P[b]['IK_FK']=0.0
bpy.context.view_layer.update()
tira('repouso_frente',(-0.07,-4,0.92)); tira('repouso_lado',(4,0,0.92))
P['upper_arm_fk.L'].rotation_mode='XYZ'; P['upper_arm_fk.L'].rotation_euler=(0,0,math.radians(70))
P['forearm_fk.L'].rotation_euler=(math.radians(70),0,0)
P['upper_arm_fk.R'].rotation_euler=(0,0,math.radians(-50))
P['foot_ik.L'].location=Vector((0,0.0,0.12)); P['foot_ik.R'].location=Vector((0,0,0))
P['torso'].location=Vector((0,0,-0.06))
P['head'].rotation_euler=(0,math.radians(20),0)
bpy.context.view_layer.update()
tira('pose_frente',(-0.07,-4,0.92)); tira('pose_lado',(4,0,0.92))
print('RP lado', [round(x,3) for x in P['foot_ik.L'].matrix.translation])
