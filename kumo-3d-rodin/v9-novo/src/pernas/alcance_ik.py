"""Alcance do IK (canela até o alvo do pé) e inclinação do pé por ação, só leitura.  blender -b <arq> --python src/pernas/alcance_ik.py -- [semfk]"""
import bpy,sys,numpy as np
rig=bpy.data.objects['Kumo_Rig'];sc=bpy.context.scene;rig.animation_data_create();P=rig.pose.bones
sf='semfk' in sys.argv
for ac in sorted(bpy.data.actions,key=lambda a:a.name):
    rig.animation_data.action=None
    for pb in P: pb.rotation_quaternion=(1,0,0,0);pb.location=(0,0,0);pb.scale=(1,1,1)
    if sf:
        for f in [f for l in ac.layers for s in l.strips for cb in s.channelbags for f in cb.fcurves]:
            if any(f'"{b}.{s}"' in f.data_path for b in('thigh','shin') for s in 'LR'): f.mute=True
    rig.animation_data.action=ac;rig.animation_data.action_slot=ac.slots[0];a,b=map(int,ac.frame_range);r={'L':[], 'R':[]};inc={'L':[],'R':[]}
    for q in range(a,b+1):
        sc.frame_set(q)
        for s in 'LR':
            r[s].append(1000*(P['shin.'+s].tail-P['pe_ik.'+s].head).length)
            D=(P['foot.'+s].matrix@rig.data.bones['foot.'+s].matrix_local.inverted()).to_3x3();inc[s].append(np.degrees(np.arccos(max(-1,min(1,D[2][2])))))
    print('IKR',f'{ac.name:18s}',' '.join(f'{s}: erro máx {max(r[s]):4.0f}mm quadros>10mm {sum(x>10 for x in r[s])}/{len(r[s])} inclinação do pé máx {max(inc[s]):3.0f}° |' for s in 'LR'))
