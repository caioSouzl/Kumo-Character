import bpy,numpy as np
r=bpy.data.objects['Kumo_Rig']
def g(s):
    p=r.pose.bones['olho.'+s]; return round(float(np.degrees((p.matrix@p.bone.matrix_local.inverted()).to_quaternion().angle)),1)
for n,(x,y) in {'direita':(1,0),'esquerda':(-1,0),'cima':(0,1),'baixo':(0,-1),'dir cima':(.707,.707),'dir baixo':(.707,-.707),'esq cima':(-.707,.707),'esq baixo':(-.707,-.707)}.items():
    o=[]
    for q in (.5,1,2,3,5): r.pose.bones['controle_olhar'].location=(x*q,y*q,0); bpy.context.view_layer.update(); o.append((q,g('L'),g('R')))
    print('FREIO',n,o)
r.pose.bones['controle_olhar'].location=(0,0,0); r.pose.bones['controle_olho.L'].location=(-2,0,0); r.pose.bones['controle_olho.R'].location=(2,1,0); bpy.context.view_layer.update(); print('FREIO separados',g('L'),g('R'))
r.pose.bones['controle_olho.L'].location=(3,0,0); r.pose.bones['controle_olho.L']['sem_limite']=1.; r.update_tag(); bpy.context.view_layer.update(); print('FREIO sem limite',g('L'))
