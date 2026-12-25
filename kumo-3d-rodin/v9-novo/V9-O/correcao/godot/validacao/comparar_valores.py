"""Compara o Godot com o Blender. python3 comparar_valores.py <pasta_ref_blender> <pasta_saida_godot>
pasta_ref_blender: ref_on.npz e ref_off.npz (referencia_blender.py); pasta_saida_godot: godot_on/off.json e malhas/ (validar_godot.gd)."""
import sys, os
EXP, OUT = sys.argv[1], sys.argv[2]
import json, numpy as np
R={}
for m in ('on','off'):
    G=json.load(open(f'{OUT}/godot_{m}.json')); Z=np.load(f'{EXP}/ref_{m}.npz')
    ea=es=0; pa=None; ps=None; maxv=0; n=0; semtrilha=[]
    for a,D in G['animacoes'].items():
        if 'assado' not in D: print('sem dados', m, a); continue
        V=Z[a+'__val']; A=np.array(D['assado']); S=np.array(D['script']); n+=len(V); maxv=max(maxv,V.max())
        da=np.abs(A-V).max(); ds=np.abs(S-V).max()
        if da>ea: ea,pa=da,a
        if ds>es: es,ps=ds,a
        if not D.get('tem_trilha_frente'): semtrilha.append((a, round(float(V.max()),4)))
    sig=max(s['erro'] for s in G['sinal'])
    R[m]=dict(blend=G['blend_shapes'], idx=G['indices'], pai=G['head_pai_neck'], formula=(G['formula_casos'],G['formula_erro_max']),
              repouso=G['valores_repouso'], quadros=n, acoes=len(G['animacoes']), valor_max_blender=round(float(maxv),4),
              erro_assado=(round(float(ea),5),pa), erro_script=(round(float(es),5),ps), sinal=(len(G['sinal']),sig), sem_trilha=semtrilha)
    print(m, json.dumps(R[m], ensure_ascii=False))
# sanidade: ref 'on' x tabela do repositório
J=json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'referencia_corretiva_cabeca.json')))
Z=np.load(f'{EXP}/ref_on.npz')
print('ref on x tabela:', max(float(np.abs(np.array(v)-Z[a+'__val']).max()) for a,v in J['animacoes'].items()))
json.dump(R,open(f'{OUT}/valores.json','w'),ensure_ascii=False,indent=1)
