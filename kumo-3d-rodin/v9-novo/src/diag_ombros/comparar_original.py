"""Esticamento por região e nos focos A e B, V9-O original x e1e6.
python3 src/diag_ombros/comparar_original.py <e1e6.npz> <original.npz> <focos_cronicos.json> <saida.json>"""
import numpy as np, json, collections
import os
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'regioes.py')).read().split("fac=A['fac']; out={}")[0])
B=dict(np.load(sys.argv[2])); assert np.array_equal(B['co'],A['co'])
f=json.load(open(sys.argv[3]))
fc=f['cronico_e1e6']; focos={'foco_D':set(pos[np.array(fc[2]['vertices'])]),'foco_E':set(pos[np.array(fc[0]['vertices']+fc[1]['vertices'])])}
masks={r:(er==r) for r in regs}
for k,vs in focos.items(): masks[k]=np.array([(a in vs or b in vs) and x is not None for a,b,x in zip(e0,e1,er)])
def stats(F):
    o={k:[0,0,0.0,0] for k in masks}
    for j in range(len(F)):
        L=np.linalg.norm(F[j][e0]-F[j][e1],axis=1)/L0-1
        for k,m in masks.items():
            x=L[m]; o[k][0]+=int((x>0.3).sum()); o[k][1]+=int((x>1).sum()); o[k][2]=max(o[k][2],float(x.max())); o[k][3]+=int((x<-0.5).sum())
    return o
fa=A['fac']; R={}
for nome,D in (('original',B),('e1e6',A)):
    F=D['fp'].astype(float); R[nome]=stats(F)
    # por animação, so focos
    R[nome+'_anim']={}
    for an in sorted(set(fa)):
        J=np.where(fa==an)[0]; R[nome+'_anim'][str(an)]={k:v for k,v in stats(F[J]).items() if k.startswith('foco')}
json.dump(R,open(sys.argv[4],'w'),indent=1)
print('regiao: >30% / >100% / max / encolhe<-50%')
for k in masks: print(k, R['original'][k][:2], round(R['original'][k][2]*100), R['original'][k][3], '->', R['e1e6'][k][:2], round(R['e1e6'][k][2]*100), R['e1e6'][k][3])
