import bpy, numpy as np, math
o=bpy.data.objects['Kumo']; rig=bpy.data.objects['Kumo_Rig']; me=o.data
lid={v.index:[o.vertex_groups[g.group].name for g in v.groups][0] for v in me.vertices if any(o.vertex_groups[g.group].name.startswith('palpebra') or (len(v.groups)==1 and o.vertex_groups[g.group].name=='head' and v.index>=5300) for g in v.groups)}
rest=[c.vector.copy() for c in me.corner_normals]
rig.animation_data.action=bpy.data.actions['Piscar']; bpy.context.scene.frame_set(3); bpy.context.view_layer.update()
dg=bpy.context.evaluated_depsgraph_get(); ev=o.evaluated_get(dg).to_mesh()
def M(b): pb=rig.pose.bones[b]; return (rig.matrix_world@pb.matrix@pb.bone.matrix_local.inverted()@rig.matrix_world.inverted()).to_3x3()
angs=[]
for p in ev.polygons:
    if all(v in lid for v in p.vertices):
        for li in p.loop_indices:
            vi=ev.loops[li].vertex_index; n=(M(lid[vi]) @ (o.matrix_world.to_3x3()@rest[li])).normalized()
            angs.append(math.degrees((o.matrix_world.to_3x3()@p.normal).angle(n)))
a=np.array(angs); print('JOGO n',len(a),'med %.1f p90 %.1f max %.1f'%(np.median(a),np.percentile(a,90),a.max()))
