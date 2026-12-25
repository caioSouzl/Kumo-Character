"""Compara o Godot com o Blender. python3 comparar_malha.py <pasta_ref_blender> <pasta_saida_godot>
pasta_ref_blender: ref_on.npz e ref_off.npz (referencia_blender.py); pasta_saida_godot: godot_on/off.json e malhas/ (validar_godot.gd)."""
import sys, os
EXP, OUT = sys.argv[1], sys.argv[2]
import json, numpy as np
from scipy.spatial import cKDTree
M=f'{OUT}/malhas'; R={}
for m in ('on','off'):
    Z=np.load(f'{EXP}/ref_{m}.npz'); B0=Z['repouso'].astype(np.float64)
    conv=lambda P: np.stack([P[...,0],P[...,2],-P[...,1]],-1)   # Blender Z-up -> glTF/Godot Y-up
    g0=np.fromfile(f'{M}/{m}_repouso.f32',np.float32).reshape(-1,3).astype(np.float64)
    # casa os vértices numa pose comum (Parado, quadro 0): o repouso do Blender passa pelas constraints
    # vértices que coincidem numa pose (boca fechada) se separam em outra: casa por várias poses juntas
    gp=[]; bp=[]
    for a in Z['acoes']:
        for j,q in enumerate(Z[a+'__quadros']):
            gp.append(np.fromfile(f'{M}/{m}_{a}_{int(q)}.f32',np.float32).reshape(-1,3)); bp.append(conv(Z[a+'__malha'][j]))
    gp=np.concatenate(gp,1).astype(np.float64); bp=np.concatenate(bp,1).astype(np.float64)
    tr=cKDTree(bp); d,ix=tr.query(gp); d=d/np.sqrt(len(Z['acoes']))
    R[m]={'vertices_godot':len(g0),'vertices_blender':len(B0),'casamento_rms_mm':round(float(d.max()*1000),4),'cobertura':int(len(np.unique(ix)))}
    # bake inclui as shape keys? repouso + frente=1
    g1=np.fromfile(f'{M}/{m}_repouso_frente1.f32',np.float32).reshape(-1,3)
    R[m]['bake_inclui_shape_key_mm']=round(float(np.linalg.norm(g1-g0,axis=1).max()*1000),2)
    pior=(0,None); todos=[]
    for a in Z['acoes']:
        for j,q in enumerate(Z[a+'__quadros']):
            g=np.fromfile(f'{M}/{m}_{a}_{int(q)}.f32',np.float32).reshape(-1,3).astype(np.float64)
            b=conv(Z[a+'__malha'][j].astype(np.float64))[ix]
            e=np.linalg.norm(g-b,axis=1)*1000; todos.append(e.max())
            if e.max()>pior[0]: pior=(float(e.max()),f'{a} q{int(q)}', float(np.percentile(e,99)))
    R[m]['poses']=len(todos); R[m]['erro_max_mm']=round(pior[0],4); R[m]['pior_pose']=pior[1]; R[m]['p99_na_pior_mm']=round(pior[2],4); R[m]['mediana_dos_max_mm']=round(float(np.median(todos)),4)
    print(m, R[m])
json.dump(R,open(f'{OUT}/malha.json','w'),ensure_ascii=False,indent=1)
