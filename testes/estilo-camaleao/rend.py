import bpy,sys,os
a=sys.argv[sys.argv.index('--')+1:];S=a[0];sys.path.insert(0,S)
from cena import *
nome,az,quadros=a[1],float(a[2]),[int(x) for x in a[3].split(',')] if ',' in a[3] else None
w,h=int(a[4]),int(a[5]);kw=eval(a[6]) if len(a)>6 else {}
cena(w=w,h=h,az=az,**kw)
r=rig();ac=bpy.data.actions[nome];r.animation_data.action=ac;r.animation_data.action_slot=ac.slots[0]
if quadros is None: i,j=map(int,a[3].split('-'));quadros=range(i,j+1)
sc=bpy.context.scene
sc.eevee.taa_render_samples=4
import os
if os.environ.get('WB'):
    sc.render.engine='BLENDER_WORKBENCH';d=sc.display.shading;d.light='FLAT';d.color_type='TEXTURE';d.show_shadows=False;d.show_cavity=True;d.background_type='WORLD';sc.world.color=(.60,.72,.80);d.shadow_intensity=.35;bpy.data.objects['chao'].color=(1,1,1,1)
for f in quadros:
    sc.frame_set(f);sc.render.filepath=f"{S}/{os.environ["OUT"]}/{nome}_{f:03d}.png";bpy.ops.render.render(write_still=True)
