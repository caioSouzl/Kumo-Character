# close da boca: <saida> ; centro e distância fixos
import bpy, sys, math
from mathutils import Vector
a=sys.argv[sys.argv.index('--')+1:]; out=a[0]
sc=bpy.context.scene
import os
if os.environ.get('ACAO'):
    r_=bpy.data.objects['Kumo_Rig']; r_.animation_data.action=bpy.data.actions[os.environ['ACAO']]; sc.frame_set(int(os.environ['QUADRO']))
c=Vector([float(x) for x in os.environ.get('CENTRO','-0.09 -0.3 1.3').split()]); R=float(os.environ.get('RAIO','0.35'))
sc.render.engine='CYCLES'; sc.cycles.samples=24; sc.cycles.device='CPU'
sc.render.resolution_x=sc.render.resolution_y=600
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(0.7,0.7,0.7,1)
for rot in [(0.8,0,0.6),(1.0,0,-1.5)]:
    L=bpy.data.objects.new('l',bpy.data.lights.new('l','SUN')); L.data.energy=3; L.rotation_euler=rot; sc.collection.objects.link(L)
cam=bpy.data.objects.new('c',bpy.data.cameras.new('c')); sc.collection.objects.link(cam); sc.camera=cam; cam.data.lens=85
ms=[o for o in sc.objects if o.type=='MESH']
clay=bpy.data.materials.new('clay'); clay.diffuse_color=(0.8,0.8,0.8,1)
orig={o:[s.material for s in o.material_slots] for o in ms}
for modo in os.environ.get('MODOS','tk'):
    for o in ms:
        for i,s in enumerate(o.material_slots): s.material = clay if modo=='k' else orig[o][i]
    for nome,ang,el in (('f',0,0.0),('q',-35,0.0),('l',-90,0.0),('b',0,-0.5)):
        d=Vector((math.sin(math.radians(ang)),-math.cos(math.radians(ang)),el)).normalized()
        cam.location=c+d*R*4.2; cam.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler()
        sc.render.filepath=f'{out}_{modo}{nome}.png'; bpy.ops.render.render(write_still=True)
