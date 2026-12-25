"""Focos crônicos (aresta esticando mais de 100% em mais da metade dos quadros) e ocasionais, e1e6 x V9-O original.
python3 src/diag_ombros/cronicos.py <e1e6.npz> <original.npz> <saida.json>"""
import numpy as np, json, collections
import os
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'regioes.py')).read().split("fac=A['fac']; out={}")[0])
B=dict(np.load(sys.argv[2])); gB=list(B['gnomes'])
m=np.array([x is not None for x in er])
def st(F):
    fr=np.zeros(len(e0)); mx=np.zeros(len(e0))
    for j in range(len(F)):
        L=np.linalg.norm(F[j][e0].astype(float)-F[j][e1],axis=1)/L0-1; fr+=L>1; mx=np.maximum(mx,L)
    return fr/len(F), mx
fa,ma=st(A['fp']); fb,mb=st(B['fp'])
def grp(sel):
    V=sorted(set(e0[sel])|set(e1[sel])); P=c0[V]; lab=-np.ones(len(V),int); c=0
    for i in range(len(V)):
        if lab[i]>=0: continue
        q=[i]; lab[i]=c
        while q:
            a=q.pop(); n=np.where((np.linalg.norm(P-P[a],axis=1)<0.035)&(lab<0))[0]; lab[n]=c; q+=list(n)
        c+=1
    return [[V[i] for i in range(len(V)) if lab[i]==k] for k in range(c)]
def w(Wm,gl,v):
    x=Wm[idx[v]];i=np.argsort(-x)[:3];return ' '.join(f'{gl[a]}:{x[a]:.2f}' for a in i if x[a]>0.02)
out={}
for nome,sel in (('cronico_e1e6',m&(fa>0.5)),('cronico_original',m&(fb>0.5)),('ocasional_e1e6',m&(fa<=0.5)&(ma>3))):
    G=grp(sel); out[nome]=[]
    print('==',nome,sel.sum(),'arestas')
    for vs in G:
        es=[k for k in np.where(sel)[0] if e0[k] in vs or e1[k] in vs]
        item={'vertices':[int(idx[v]) for v in vs],'centro':c0[vs].mean(0).round(3).tolist(),'arestas':len(es),
              'quadros_%_e1e6':round(float(fa[es].mean())*100),'quadros_%_orig':round(float(fb[es].mean())*100),
              'max_e1e6_%':round(float(ma[es].max())*100),'max_orig_%':round(float(mb[es].max())*100),
              'pesos':{int(idx[v]):{'orig':w(B['W'],gB,v),'e1e6':w(A['W'],g,v)} for v in vs}}
        out[nome].append(item)
        print(len(vs),item['centro'],item['arestas'],'quadros%',item['quadros_%_orig'],'->',item['quadros_%_e1e6'],'max',item['max_orig_%'],'->',item['max_e1e6_%'])
json.dump(out,open(sys.argv[3],'w'),indent=1)
