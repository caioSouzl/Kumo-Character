# render de perto da cabeça: <saida> <glb_ou_vazio> ; vistas frente, 3/4, lado; clay e textura
import bpy, sys, math
from mathutils import Vector
a=sys.argv[sys.argv.index('--')+1:]; out=a[0]; glb=a[1] if len(a)>1 else ''
sc=bpy.context.scene
import os
if os.environ.get('ACAO'):
    r_=bpy.data.objects['Kumo_Rig']; r_.animation_data.action=bpy.data.actions[os.environ['ACAO']]; sc.frame_set(int(os.environ['QUADRO']))
if os.environ.get('JOGO'):
    # prévia como no jogo: malha assada no quadro, normais de repouso giradas pelo osso de cada vértice
    o=bpy.data.objects['Kumo']; rig=bpy.data.objects['Kumo_Rig']; me=o.data
    rest=[c.vector.copy() for c in me.corner_normals]
    dg=bpy.context.evaluated_depsgraph_get(); nm=bpy.data.meshes.new_from_object(o.evaluated_get(dg), depsgraph=dg)
    ev_cn=[c.vector.copy() for c in nm.corner_normals]
    def M(v):
        acc=None
        for g in me.vertices[v].groups:
            n_=o.vertex_groups[g.group].name
            if n_ in rig.pose.bones and g.weight>0:
                pb=rig.pose.bones[n_]; m=(rig.matrix_world@pb.matrix@pb.bone.matrix_local.inverted()@rig.matrix_world.inverted()).to_3x3()*g.weight
                acc=m if acc is None else acc+m
        return acc
    lid=set(v.index for v in me.vertices if any(o.vertex_groups[g.group].name.startswith('palpebra') for g in v.groups))
    faces_lid=[p for p in me.polygons if all((v in lid) or v>=min(lid) for v in p.vertices) and min(p.vertices)>=min(lid)]
    novos=list(ev_cn)
    for p in faces_lid:
        for li in p.loop_indices:
            vi=me.loops[li].vertex_index; novos[li]=(M(vi)@(o.matrix_world.to_3x3()@rest[li])).normalized()
    nm.normals_split_custom_set(novos)
    ob=bpy.data.objects.new('KumoJogo',nm); sc.collection.objects.link(ob)
    for s_ in o.material_slots: ob.data.materials.append(s_.material)
    o.hide_render=True; o.hide_viewport=True
    for x in list(sc.objects):
        if x.type=='MESH' and x not in (ob,): x.hide_render=True
if glb:
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
    bpy.ops.import_scene.gltf(filepath=glb)
ms=[o for o in sc.objects if o.type=='MESH' and not o.hide_render]
pts=[o.matrix_world@v.co for o in ms for v in o.data.vertices]
if not glb: pts=[p for p in pts if abs(p.x+0.1)<0.6]
if not glb:
    pts=[p for p in pts if p.z>1.15]
mn=Vector([min(p[i] for p in pts) for i in range(3)]); mx=Vector([max(p[i] for p in pts) for i in range(3)]); c=(mn+mx)/2; R=(mx-mn).length/2
print('CAB',[round(x,3) for x in mn],[round(x,3) for x in mx])
sc.render.engine='CYCLES'; sc.cycles.samples=24; sc.cycles.device='CPU'
sc.render.resolution_x=sc.render.resolution_y=700
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(0.7,0.7,0.7,1)
for rot in [(0.8,0,0.6),(1.0,0,-1.5)]:
    L=bpy.data.objects.new('l',bpy.data.lights.new('l','SUN')); L.data.energy=3; L.rotation_euler=rot; sc.collection.objects.link(L)
cam=bpy.data.objects.new('c',bpy.data.cameras.new('c')); sc.collection.objects.link(cam); sc.camera=cam; cam.data.lens=85
clay=bpy.data.materials.new('clay'); clay.diffuse_color=(0.8,0.8,0.8,1)
orig={o:[s.material for s in o.material_slots] for o in ms}
for modo in ('t','k'):
    for o in ms:
        for i,s in enumerate(o.material_slots): s.material = clay if modo=='k' else orig[o][i]
    for nome,ang in (('f',0),('q',-35),('l',-90)):
        d=Vector((math.sin(math.radians(ang)),-math.cos(math.radians(ang)),0.08)).normalized()
        cam.location=c+d*R*4.2; cam.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler()
        sc.render.filepath=f'{out}_{modo}{nome}.png'; bpy.ops.render.render(write_still=True)
