import bpy, bmesh, sys, collections
from mathutils import Vector
from mathutils.bvhtree import BVHTree
sc=bpy.context.scene; rig=bpy.data.objects['Kumo_Rig']; rig.animation_data.action=bpy.data.actions['Boca_Abrir']; sc.frame_set(12)
ob=bpy.data.objects['Kumo']; dg=bpy.context.evaluated_depsgraph_get(); oe=ob.evaluated_get(dg); me=oe.to_mesh()
mw=ob.matrix_world
bm=bmesh.new(); bm.from_mesh(me); bm.transform(mw); bm.faces.ensure_lookup_table()
bvh=BVHTree.FromBMesh(bm)
orig=ob.data; uv=orig.uv_layers.active.data
hits=collections.Counter(); pos={}
for i in range(-30,31):
  for j in range(-12,13):
    o=Vector((-0.09+i*0.01, -1.5, 1.27+j*0.006))
    loc,n,fi,d=bvh.ray_cast(o,Vector((0,1,0)))
    if fi is None: continue
    f=orig.polygons[fi]; u=uv[f.loop_indices[0]].uv
    if u.x<0.16 and u.y<0.02: continue  # bolsa
    hits[fi]+=1; pos[fi]=(round(loc.x,3),round(loc.y,3),round(loc.z,3), tuple(f.vertices))
print('N',len(hits))
g={x.index:x.name for x in ob.vertex_groups}
for fi,c in hits.most_common(12): print(fi,c,pos[fi][:3],[(v,tuple(round(x,3) for x in ob.matrix_world@orig.vertices[v].co),{g[e.group]:round(e.weight,2) for e in orig.vertices[v].groups if e.weight>.01}) for v in pos[fi][3]])
