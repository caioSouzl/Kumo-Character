import bpy, bmesh, numpy as np, json, sys
out=sys.argv[sys.argv.index('--')+1]
o=bpy.data.objects['Kumo']; rig=bpy.data.objects['Kumo_Rig']
info={}
for ob in (o,rig):
    info[ob.name]=dict(loc=list(ob.location),rot=list(ob.rotation_euler),rotmode=ob.rotation_mode,scale=list(ob.scale),dloc=list(ob.delta_location),drot=list(ob.delta_rotation_euler),dscale=list(ob.delta_scale),parent=ob.parent.name if ob.parent else None,mat=[list(r) for r in ob.matrix_world])
info['props']={k:(v if isinstance(v,(int,float,str)) else str(v)) for k,v in o.items() if not k.startswith('_')}
info['attrs']=[a.name for a in o.data.attributes]
info['modifiers']=[m.type for m in o.modifiers]
info['rig_pose_position']=rig.data.pose_position
info['anim']=str(rig.animation_data.action.name) if rig.animation_data and rig.animation_data.action else None
info['active_pose_nonrest']=[pb.name for pb in rig.pose.bones if any(abs(v)>1e-6 for v in pb.location) or abs(pb.rotation_quaternion[0]-1)>1e-6 or any(abs(v)>1e-6 for v in pb.rotation_quaternion[1:])][:20]
me=o.data; M=o.matrix_world
P=np.array([tuple(M@v.co) for v in me.vertices]); F=[list(p.vertices) for p in me.polygons]
gn={g.index:g.name for g in o.vertex_groups}
W=[{gn[g.group]:g.weight for g in v.groups if g.weight>0} for v in me.vertices]
dom=np.array([max(w,key=w.get) if w else '' for w in W])
cauda=np.array([int(a.value) for a in me.attributes['cauda'].data]) if 'cauda' in me.attributes else np.zeros(len(P),int)
sv=np.array([a.value for a in me.attributes['sv'].data]) if 'sv' in me.attributes else np.zeros(len(P))
bones={b.name:(list(rig.matrix_world@b.head_local),list(rig.matrix_world@b.tail_local),b.parent.name if b.parent else None) for b in rig.data.bones}
np.savez(out+'.npz',P=P,dom=dom,cauda=cauda,sv=sv,F=np.array([f+[-1]*(4-len(f)) for f in F]))
json.dump(dict(info=info,bones=bones,W=[{k:round(v,3) for k,v in w.items()} for w in W]),open(out+'.json','w'))
print('DUMP',len(P),len(F),'cauda verts',int(cauda.sum()),info['props'])
