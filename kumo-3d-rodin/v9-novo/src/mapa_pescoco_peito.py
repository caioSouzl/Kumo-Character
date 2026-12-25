"""Mapas da passagem pescoço → peito: esticamento com o pescoço a 24° (vermelho estica, azul encolhe) ou a parte que
gira com o pescoço (neck + head). blender -b <arquivo.blend> --python src/mapa_pescoco_peito.py -- <prefixo> <esticamento|movel>"""
import bpy, sys, math, numpy as np
from mathutils import Matrix, Vector
a=sys.argv[sys.argv.index('--')+1:]; OUT=a[0]; MODO=a[1]
ob=bpy.data.objects['Kumo']; rig=bpy.data.objects['Kumo_Rig']; me=ob.data; NV=len(me.vertices)
if rig.animation_data: rig.animation_data.action=None
def modo(estab):
    for pb in rig.pose.bones:
        for c in pb.constraints: c.mute = not (estab and pb.name=='head' and c.type=='COPY_ROTATION')
def zerar():
    for pb in rig.pose.bones: pb.rotation_quaternion=(1,0,0,0); pb.location=(0,0,0)
    bpy.context.view_layer.update()
def deform():
    dg=bpy.context.evaluated_depsgraph_get(); eo=ob.evaluated_get(dg); m=eo.to_mesh()
    c=np.empty(len(m.vertices)*3); m.vertices.foreach_get('co',c); eo.to_mesh_clear(); return c.reshape(-1,3)
def girar_mundo(n,eixo,g):
    pb=rig.pose.bones[n]; bpy.context.view_layer.update(); h=pb.head.copy()
    pb.matrix=Matrix.Translation(h)@Matrix.Rotation(math.radians(g),4,Vector(eixo))@Matrix.Translation(-h)@pb.matrix; bpy.context.view_layer.update()
def frente():
    zerar(); t0=np.array(rig.pose.bones['neck'].tail); girar_mundo('neck',(1,0,0),20); s=1 if np.array(rig.pose.bones['neck'].tail)[1]<t0[1] else -1; zerar(); return s
modo(False); zerar(); R0=deform(); E=np.array([e.vertices[:] for e in me.edges])
gi={g.name:g.index for g in ob.vertex_groups}; W={n:np.zeros(NV) for n in gi}; inv={i:n for n,i in gi.items()}
for v in me.vertices:
    for g in v.groups: W[inv[g.group]][v.index]=g.weight
sc=bpy.context.scene; sc.render.engine='CYCLES'; sc.cycles.samples=10; sc.view_settings.view_transform='Standard'; sc.render.resolution_x=sc.render.resolution_y=360
w=bpy.data.worlds.new('w'); w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(1,1,1,1); sc.world=w
for o in list(bpy.data.objects):
    if o.type in('CAMERA','LIGHT'): bpy.data.objects.remove(o)
cam=bpy.data.objects.new('c',bpy.data.cameras.new('c')); sc.collection.objects.link(cam); sc.camera=cam; cam.data.type='ORTHO'; cam.data.ortho_scale=0.62
ca=me.color_attributes.new('mk','FLOAT_COLOR','POINT')
m=bpy.data.materials.new('mk'); m.use_nodes=True; nt=m.node_tree; at=nt.nodes.new('ShaderNodeAttribute'); at.attribute_name='mk'
nt.links.new(at.outputs['Color'],nt.nodes['Principled BSDF'].inputs[0]); me.materials.clear(); me.materials.append(m)
T=Vector((-0.07,0,1.08))
VIS={'tras_D':Vector((-0.6,1,0.35)),'lado_D':Vector((-1,0.05,0.15)),'frente':Vector((0.0,-1,0.1)),'tras':Vector((0,1,0.3))}
def foto(nome,vis):
    d=VIS[vis].normalized(); cam.location=T+d*3; cam.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler()
    sc.render.filepath=f'{OUT}_{nome}_{vis}.png'; bpy.ops.render.render(write_still=True)
def pintar(col): ca.data.foreach_set('color',col.ravel()); me.update()
if MODO=='movel':
    base=W['chest']+W['neck']+W['head']+W['shoulder.L']+W['shoulder.R']; t=np.clip((W['neck']+W['head'])/np.maximum(base,1e-6),0,1); t[base<0.3]=0
    col=np.ones((NV,4)); col[:,0]=0.95-0.75*t; col[:,1]=0.92-0.35*t; col[:,2]=0.85-0.0*t
    col[base<0.3,:3]=0.85; pintar(col); zerar()
    for vis in ('tras_D','lado_D','frente'): foto('movel',vis)
else:
    modo(True); s=frente()
    for nome,eixo,g,vis in (('giro_24',(0,0,1),24,'tras_D'),('frente_24',(1,0,0),24*s,'lado_D'),('lado_D_24',(0,1,0),24,'tras')):
        zerar(); girar_mundo('neck',eixo,g); C=deform()
        L=np.linalg.norm(C[E[:,0]]-C[E[:,1]],axis=1)/np.linalg.norm(R0[E[:,0]]-R0[E[:,1]],axis=1)-1
        v=np.zeros(NV); np.maximum.at(v,E[:,0],L); np.maximum.at(v,E[:,1],L); vn=np.zeros(NV); np.minimum.at(vn,E[:,0],L); np.minimum.at(vn,E[:,1],L)
        t=np.where(v>-vn,np.clip(v/0.6,0,1),-np.clip(-vn/0.6,0,1))
        col=np.ones((NV,4)); col[:,:3]=0.85; p=t>0.05; col[p,0]=0.85+0.15*t[p]; col[p,1]=0.85*(1-t[p]); col[p,2]=0.85*(1-t[p])
        n=t<-0.05; col[n,0]=0.85*(1+t[n]); col[n,1]=0.85*(1+t[n])*0.9; col[n,2]=0.85-0.15*t[n]
        pintar(col); foto(nome,vis)
zerar()
