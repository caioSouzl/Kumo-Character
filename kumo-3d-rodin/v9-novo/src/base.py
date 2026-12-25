# Cria base limpa do v9: importa a7ccd1c3, solda costuras de UV, escala para 1.96 m, pés no z=0
import bpy,bmesh,sys
out=sys.argv[sys.argv.index('--')+1]
[bpy.data.objects.remove(o) for o in list(bpy.data.objects)]
bpy.ops.import_scene.gltf(filepath="/home/user/Kumo-Character/referencia de modelo/externas/rodin-a7ccd1c3/base_basic_pbr.glb")
o=[x for x in bpy.data.objects if x.type=='MESH'][0]; o.name='Kumo'; o.data.name='Kumo'
bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-5)
zs=[v.co.z for v in bm.verts]; zmin,zmax=min(zs),max(zs); s=1.96/(zmax-zmin)
for v in bm.verts: v.co.z-=zmin; v.co*=s
xs=[v.co.x for v in bm.verts]; cx=(min(xs)+max(xs))/2
for v in bm.verts: v.co.x-=cx
bm.to_mesh(o.data); bm.free()
for p in o.data.polygons: p.use_smooth=True
print('scale',s,'verts',len(o.data.vertices),'tris',sum(len(p.vertices)-2 for p in o.data.polygons))
for i in o.data.materials: pass
bpy.ops.file.pack_all()
bpy.ops.wm.save_as_mainfile(filepath=out)
