import numpy as np, math, json, sys
tag=sys.argv[1]
d=np.load(tag+'.npz',allow_pickle=True); P=d['P']; dom=d['dom']; cauda=d['cauda']; sv=d['sv']; F=d['F']
C=np.load(tag+'_C.npy'); lum=C@np.array([.3,.59,.11])
J=json.load(open(tag+'.json')); B=J['bones']
print('== ',tag,'lum percentis', np.percentile(lum,[5,25,50,75,95]).round(2))
# 1) faixa escura dorsal: vertices de tras do tronco, nao-cauda
res=[]
for z in np.arange(0.50,1.06,0.05):
    sel=(cauda==0)&(P[:,2]>=z)&(P[:,2]<z+0.05)&(np.abs(P[:,0]+0.1)<0.2)&(P[:,1]>0.0)
    Q=P[sel]; l=lum[sel]
    if len(Q)<4: continue
    ymax=Q[:,1].max(); rear=Q[:,1]>ymax-0.06
    Qr,lr=Q[rear],l[rear]
    w=np.clip(np.percentile(lr,60)-lr,0,None)+1e-6   # mais escuro pesa mais
    xs=(Qr[:,0]*w).sum()/w.sum()
    res.append((z+0.025,xs,Qr[:,0].mean(),Qr[:,1].mean(),len(Qr)))
res=np.array(res); print('z  x_faixa_escura  x_cume_mais_atras  y   n'); print(res.round(3))
c=np.polyfit(res[:,0],res[:,1],1); print('faixa escura x(z)=%.4f z %+.4f'%tuple(c))
# 2) cauda: aneis
T=np.nonzero(cauda==1)[0]
rings={}
for i in T: rings.setdefault(round(float(sv[i]),4),[]).append(i)
R=[]
for k in sorted(rings):
    ix=rings[k]
    if len(ix)>=10: R.append((k,P[ix].mean(0),len(ix),np.linalg.norm(P[ix]-P[ix].mean(0),axis=1).mean()))
print('aneis regulares', len(R))
print('arc   centro x y z   n  raio | rumbo vista de cima (0=reto p/ tras, + p/ +x)  | inclinacao')
prev=None
for k,cn,n,r in R[:14]:
    if prev is not None:
        t=cn-prev; psi=math.degrees(math.atan2(t[0],t[1])); inc=math.degrees(math.atan2(t[2],math.hypot(t[0],t[1])))
    else: psi=inc=float('nan')
    print('%.3f  %+.3f %+.3f %.3f  %2d %.3f | %+6.1f | %+6.1f'%(k,cn[0],cn[1],cn[2],n,r,psi,inc)); prev=cn
# ossos
for n in ('hips','tail_01','tail_02','tail_03','tail_04','tail_05'):
    h,t,p=B[n]; v=np.array(t)-np.array(h); print('osso',n,np.round(h,3),'rumbo %+.1f'%math.degrees(math.atan2(v[0],v[1])),'inc %+.1f'%math.degrees(math.atan2(v[2],math.hypot(v[0],v[1]))))
# 3) raiz: aneis irregulares (sv<tubo_ini)
ini=0.1624589248826833
raiz=[i for i in T if sv[i]<ini]; print('verts da zona de transicao (sv<tubo_ini):',len(raiz),'sv==0 (borda do quadril):',int(((sv[T]==0)).sum()))
print('centro da borda sv==0:',P[[i for i in T if sv[i]==0]].mean(0).round(3))
print('centro da zona de transicao:',P[raiz].mean(0).round(3))
# 4) centro da bacia na altura da raiz, sem cauda
for z0,z1 in ((0.38,0.48),(0.48,0.58)):
    sel=(cauda==0)&(P[:,2]>=z0)&(P[:,2]<z1)&(P[:,1]<0.12)&(~np.char.startswith(dom,'upper_arm'))&(~np.char.startswith(dom,'forearm'))&(~np.char.startswith(dom,'hand'))
    Q=P[sel]; print('bacia z %.2f-%.2f: x min %.3f max %.3f meio %.3f  n=%d'%(z0,z1,Q[:,0].min(),Q[:,0].max(),(Q[:,0].min()+Q[:,0].max())/2,len(Q)))
