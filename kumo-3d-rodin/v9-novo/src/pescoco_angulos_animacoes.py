"""Ângulo do pescoço (rotação local de neck) em cada animação: máximo, p95 e faixa por eixo.
blender -b <arquivo.blend> --python src/pescoco_angulos_animacoes.py   (grava angs.json na pasta atual)"""
import bpy, json, math, numpy as np
rig=bpy.data.objects['Kumo_Rig']; sc=bpy.context.scene
pb=rig.pose.bones['neck']; R={}
for act in bpy.data.actions:
    rig.animation_data.action=act
    try: rig.animation_data.action_slot=act.slots[0]
    except Exception: pass
    f0,f1=[int(x) for x in act.frame_range]; ang=[];fx=[];sx=[];tw=[]
    for f in range(f0,f1+1):
        sc.frame_set(f)
        m=(rig.data.bones['neck'].matrix_local.inverted()@ rig.data.bones['chest'].matrix_local @ (pb.parent.matrix.inverted()@pb.matrix) ) # neck pose rel. chest pose, in neck rest frame
        mb=pb.matrix_basis
        q=mb.to_quaternion(); a=math.degrees(2*math.acos(min(1,abs(q.w))))
        e=mb.to_euler('XYZ'); ang.append(a); fx.append(math.degrees(e.x)); sx.append(math.degrees(e.z)); tw.append(math.degrees(e.y))
    R[act.name]={'max':round(max(ang),1),'p95':round(float(np.percentile(ang,95)),1),'x':[round(min(fx),1),round(max(fx),1)],'z':[round(min(sx),1),round(max(sx),1)],'y':[round(min(tw),1),round(max(tw),1)]}
json.dump(R,open('angs.json','w'),indent=0)
