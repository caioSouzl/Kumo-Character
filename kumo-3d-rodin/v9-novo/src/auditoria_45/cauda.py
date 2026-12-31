"""Giro da cauda que salta mais de 45° de um quadro para o outro, em todas as ações (só leitura).
  blender -b <arquivo.blend> --python src/auditoria_45/cauda.py"""
import bpy, math
from mathutils import Matrix
rig=bpy.data.objects['Kumo_Rig']; P=rig.pose.bones; sc=bpy.context.scene; ad=rig.animation_data
for t in ad.nla_tracks: t.mute=True
C=[f'tail_{i:02d}' for i in range(1,27)]
for a in sorted(bpy.data.actions,key=lambda x:x.name):
    ad.action=None
    for b in P: b.matrix_basis=Matrix()
    ad.action=a; ad.action_slot=a.slots[0]; i,f=map(int,a.frame_range); S={}; ant={}
    for q in range(i,f+1):
        sc.frame_set(q)
        for c in C:
            r=P[c].matrix_basis.to_quaternion(); 
            if c in ant:
                d=math.degrees(ant[c].rotation_difference(r).angle); d=min(d,360-d)
                if d>45: S.setdefault(c,[]).append((q,round(d)))
            ant[c]=r
    if S: print('SALTO',a.name,S)
for n,b in (('Cauda_Contracao','tail_17'),('Cauda_Curva','tail_13')):
    for l in bpy.data.actions[n].layers:
        for s in l.strips:
            for cb in s.channelbags:
                for c in cb.fcurves:
                    if f'"{b}"' in c.data_path: print('CHAVES',n,c.data_path.split('"')[1:],c.array_index,[(round(k.co[0]),round(k.co[1],2)) for k in c.keyframe_points][:14])
