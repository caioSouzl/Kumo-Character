"""Esticamento por região dos ombros e braços, em todas as animações (só leitura, fora do Blender).
python3 src/diag_ombros/regioes.py <e1e6.npz de conferir_pescoco_peito.py poses> <saida.json>
Regiões pelo osso dominante entre chest, spine, neck, shoulder, upper_arm, forearm e head (peso >= 0,2, z <= 1,2);
arestas com menos de 5 mm ficam fora (a porcentagem exagera)."""
import numpy as np, json, collections, sys
A=dict(np.load(sys.argv[1]))
co=A['co']; W=A['W']; g=list(A['gnomes']); sel=A['sel']; E=A['edges']
idx=np.where(sel)[0]; pos=-np.ones(len(co),int); pos[idx]=np.arange(len(idx))
Es=E[sel[E[:,0]]&sel[E[:,1]]]; e0=pos[Es[:,0]]; e1=pos[Es[:,1]]; c0=co[idx]
L0=np.linalg.norm(c0[e0]-c0[e1],axis=1)
G=['chest','spine','neck','shoulder.L','shoulder.R','upper_arm.L','upper_arm.R','forearm.L','forearm.R','head']
Wg=np.stack([W[idx,g.index(n)] for n in G],1); dom=np.array(G)[Wg.argmax(1)]
side=np.where(c0[:,0]>-0.07,'E','D')   # Kumo left = +x
def reg(v):
    d=dom[v]
    if Wg[v].max()<0.2 or c0[v,2]>1.2: return None
    if d.startswith('shoulder'): return 'ombro_'+d[-1].replace('L','E').replace('R','D')
    if d.startswith('upper_arm'): return 'braco_'+d[-1].replace('L','E').replace('R','D')
    if d.startswith('forearm'): return 'antebraco_'+d[-1].replace('L','E').replace('R','D')
    if d in('chest','spine') and c0[v,2]>0.85: return 'peito_'+side[v]
    return None
OK=L0>=0.005
R=np.array([reg(v) for v in range(len(idx))],dtype=object)
er=np.array([R[a] if R[a]==R[b] else (R[a] or R[b]) for a,b in zip(e0,e1)],dtype=object); er[~OK]=None
regs=sorted(set(x for x in er if x))
fac=A['fac']; out={}
for an in sorted(set(fac)):
    J=np.where(fac==an)[0]; rr={}
    for r in regs:
        m=er==r; s=[];c=[];mx=[];mn=[]
        for j in J:
            P=A['fp'][j].astype(float); L=np.linalg.norm(P[e0]-P[e1],axis=1)/L0-1
            s.append(int((L[m]>0.3).sum())); c.append(int((L[m]<-0.3).sum())); mx.append(float(L[m].max())); mn.append(float(L[m].min()))
        k=int(np.argmax(s))
        rr[r]={'estica>30_soma':sum(s),'estica>30_pico':max(s),'quadro_pico':int(k),'encolhe<-30_soma':sum(c),'max_%':round(max(mx)*100),'min_%':round(min(mn)*100)}
    out[an]=rr
json.dump(out,open(sys.argv[2],'w'),indent=1)
tot=collections.Counter(); totc=collections.Counter()
for an in out:
    for r,v in out[an].items(): tot[r]+=v['estica>30_soma']; totc[r]+=v['encolhe<-30_soma']
print('regioes vertices', collections.Counter(R))
for r in regs: print(r, tot[r], totc[r])
for r in regs:
    top=sorted(out,key=lambda a:-out[a][r]['estica>30_pico'])[:5]
    print(r, [(a,out[a][r]['estica>30_pico'],out[a][r]['max_%'],out[a][r]['min_%']) for a in top])
