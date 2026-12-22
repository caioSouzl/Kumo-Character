import bpy,numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
o=bpy.data.objects["Kumo"];r=o.find_armature();sc=bpy.context.scene
gi={g.index:g.name for g in o.vertex_groups}
dom=[gi[max(v.groups,key=lambda g:g.weight).group] for v in o.data.vertices]
def idx(f): return [i for i,d in enumerate(dom) if f(d)]
H=idx(lambda d:d in("head","jaw"));T=idx(lambda d:d.startswith("tail"));P=idx(lambda d:d.startswith("tail") and int(d[5:])>=22)
F={s:idx(lambda d,s=s:d=="foot."+s) for s in "LR"}; M=idx(lambda d:d.startswith(("hand","dedo","polegar")));Tr=idx(lambda d:d in("hips","spine","chest"))
def faces(I): 
    I=set(I);return [tuple(p.vertices) for p in o.data.polygons if all(v in I for v in p.vertices)]
fH,fT=faces(H),faces(Tr);e0=np.array([tuple(e.vertices) for e in o.data.edges]);
def co():
    dg=bpy.context.evaluated_depsgraph_get();ev=o.evaluated_get(dg);m=ev.to_mesh();c=np.empty(len(m.vertices)*3);m.vertices.foreach_get("co",c);ev.to_mesh_clear();return c.reshape(-1,3)
def dentro(c,fs,I):  # profundidade máx. (mm) dos pontos atrás da face mais próxima
    b=BVHTree.FromPolygons([Vector(x) for x in c],fs);pior=0;perto=9
    for i in I:
        l,n,k,d=b.find_nearest(Vector(c[i]));perto=min(perto,d)
        if d<.12 and (Vector(c[i])-l).dot(n)<-.6*d: pior=max(pior,d)
    return round(pior*1000),round(perto*1000)
import os
for a in sorted(x.name for x in bpy.data.actions if x.name.startswith(os.environ.get("AC","T_"))):
    ac=bpy.data.actions[a];r.animation_data.action=ac;r.animation_data.action_slot=ac.slots[0]
    zmin=(9,0);zt=(9,0);cab=(0,0);pto=(9999,0);mt=(0,0);ar=0;gap=0;f0,f1=map(int,ac.frame_range);slid={"L":0,"R":0};ant={}
    for f in range(f0,f1+1):
        sc.frame_set(f);c=co();z=c[:,2]
        zmin=min(zmin,(round(1000*z[[i for i in range(len(z)) if i not in ()]].min()),f));zt=min(zt,(round(1000*z[T].min()),f))
        no=0
        for s in "LR":
            q=c[F[s]];chao=q[:,2].min()<.006;no+=chao;k=r.matrix_world@r.pose.bones["pe_ik."+s].head;fo=r.pose.bones["foot."+s].head
            gap=max(gap,(k-fo).length)
            if chao and s in ant and "Corrida" not in a: slid[s]=max(slid[s],abs(k.y-ant[s]))
            ant[s]=k.y if chao else None
            if ant[s] is None: del ant[s]
        ar+=no==0
        if f%2==0:
            p,d=dentro(c,fH,T);cab=max(cab,(p,f));_,d=dentro(c,fH,P);pto=min(pto,(d,f));p,_=dentro(c,fT,M);mt=max(mt,(p,f))
    print("M",a,"chao_mm",zmin,"cauda_chao",zt,"quadros_no_ar",ar,"pe_solta_mm",round(gap*1000),"escorrega",{k:round(v*1000) for k,v in slid.items()},"cauda_na_cabeca",cab,"ponta-cabeca",pto,"mao_no_tronco",mt)
