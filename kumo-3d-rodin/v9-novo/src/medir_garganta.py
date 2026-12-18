"""Mede a garganta (as poses do pescoço e da cabeça sozinha a 16, 32 e 42°): quanto as arestas encolhem e esticam
e quanto os 14 pontos da garganta seguem a cabeça (1 = presos à cabeça, 0 = não seguem).
blender -b <arquivo.blend> --python src/medir_garganta.py -- <saida.json> <simulacao_A_vertices.json>"""
import bpy, sys, json, math, numpy as np
from mathutils import Matrix
a=sys.argv[sys.argv.index('--')+1:]; out=a[0]  # a[1]: simulacao_A_vertices.json (a região da garganta)
ob=bpy.data.objects['Kumo']; rig=bpy.data.objects['Kumo_Rig']; me=ob.data
if rig.animation_data: rig.animation_data.action=None
def zerar():
    for pb in rig.pose.bones: pb.rotation_quaternion=(1,0,0,0); pb.location=(0,0,0)
    bpy.context.view_layer.update()
def deform():
    dg=bpy.context.evaluated_depsgraph_get(); eo=ob.evaluated_get(dg); m=eo.to_mesh()
    c=np.empty(len(m.vertices)*3); m.vertices.foreach_get('co',c); eo.to_mesh_clear(); return c.reshape(-1,3)
def ponta(n): bpy.context.view_layer.update(); return np.array(rig.matrix_world@rig.pose.bones[n].tail)
def sinal(n):
    zerar(); p0=ponta(n); rig.pose.bones[n].rotation_quaternion=Matrix.Rotation(math.radians(30),4,'X').to_quaternion(); s=1 if (ponta(n)-p0)[1]<0 else -1; zerar(); return s
zerar(); REST=deform()
G=json.load(open(a[1]))['indices']  # região da garganta (a maior máscara)
P=[958,959,960,962,963,1039,2615,2616,2617,2618,2619,2620,2621,2622]
E=np.array([e.vertices[:] for e in me.edges]); Gs=set(G); EG=np.array([e for e in E if e[0] in Gs and e[1] in Gs])
L0=np.linalg.norm(REST[EG[:,0]]-REST[EG[:,1]],axis=1)
R={}
for nome,osso,s in (('pescoco_frente','neck',1),('pescoco_tras','neck',-1),('cabeca_frente','head',1),('cabeca_tras','head',-1)):
    sg=sinal(osso)*s; R[nome]={}
    for g in (16,32,42):
        zerar(); rig.pose.bones[osso].rotation_quaternion=Matrix.Rotation(math.radians(sg*g),4,'X').to_quaternion(); bpy.context.view_layer.update()
        co=deform(); L=np.linalg.norm(co[EG[:,0]]-co[EG[:,1]],axis=1)/L0-1
        # quanto a garganta segue a cabeça: deslocamento dos 14 pontos dividido pelo deslocamento que teriam presos à cabeça
        H=np.array(rig.pose.bones['head'].matrix@rig.data.bones['head'].matrix_local.inverted())
        presa=(H[:3,:3]@REST[P].T).T+H[:3,3]
        segue=float(np.mean(np.linalg.norm(co[P]-REST[P],axis=1)/np.maximum(np.linalg.norm(presa-REST[P],axis=1),1e-6)))
        R[nome][g]={'encolhe_max_%':round(float(-L.min()*100),1),'estica_max_%':round(float(L.max()*100),1),'garganta_segue_cabeca':round(segue,2)}
zerar(); json.dump(R,open(out,'w'),indent=1); print('MED_OK')
