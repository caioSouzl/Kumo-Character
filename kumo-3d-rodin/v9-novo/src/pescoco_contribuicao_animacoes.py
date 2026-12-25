"""Contribuição do giro do pescoço no esticamento das animações: cada quadro é medido como está e com a rotação
de neck zerada (o resto igual). Região: z 1,00 a 1,16, até 20 cm do eixo do pescoço.
blender -b <arquivo.blend> --python src/pescoco_contribuicao_animacoes.py -- <saida.json>"""
import bpy, sys, json, numpy as np
OUT=sys.argv[sys.argv.index('--')+1]
ob=bpy.data.objects['Kumo']; rig=bpy.data.objects['Kumo_Rig']; me=ob.data; sc=bpy.context.scene
co=np.array([v.co[:] for v in me.vertices]); E=np.array([e.vertices[:] for e in me.edges]); L0=np.linalg.norm(co[E[:,0]]-co[E[:,1]],axis=1)
c=np.array([-0.07,-0.02]); r=np.linalg.norm(co[:,:2]-c,axis=1); z=co[:,2]
reg=(z>1.0)&(z<1.16)&(r<0.20); ee=reg[E[:,0]]&reg[E[:,1]]
def deform():
    dg=bpy.context.evaluated_depsgraph_get(); eo=ob.evaluated_get(dg); m=eo.to_mesh(); a=np.empty(len(m.vertices)*3); m.vertices.foreach_get('co',a); eo.to_mesh_clear(); return a.reshape(-1,3)
def st(P): return np.linalg.norm(P[E[ee,0]]-P[E[ee,1]],axis=1)/L0[ee]-1
pb=rig.pose.bones['neck']; R={}
for an in ('KQ_Trotar','Lingua_Lancar','KQ_Pousar','KQ_Levantar','KQ_Levar_Golpe','O_Mostrar','O_Duvida'):
    act=bpy.data.actions[an]; rig.animation_data.action=act
    try: rig.animation_data.action_slot=act.slots[0]
    except Exception: pass
    f0,f1=(int(x) for x in act.frame_range); mx=[];mx0=[];n=[];n0=[]
    for f in range(f0,f1+1):
        sc.frame_set(f); s=st(deform())
        q=pb.rotation_quaternion.copy(); pb.rotation_quaternion=(1,0,0,0); bpy.context.view_layer.update(); s0=st(deform()); pb.rotation_quaternion=q; bpy.context.view_layer.update()
        mx.append(s.max()); mx0.append(s0.max()); n.append((s>0.3).sum()); n0.append((s0>0.3).sum())
    R[an]={'max_%_com_pescoco':round(float(max(mx))*100,1),'max_%_pescoco_zerado':round(float(max(mx0))*100,1),'arestas>30%_com':int(sum(n)),'arestas>30%_zerado':int(sum(n0))}
json.dump(R,open(OUT,'w'),indent=1)
