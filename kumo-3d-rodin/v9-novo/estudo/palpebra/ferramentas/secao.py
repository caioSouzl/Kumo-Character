import numpy as np, json, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
F=json.load(open('/home/user/Kumo-Character/kumo-3d-rodin/v9-novo/estudo/palpebra/ficha_palpebra.json'))['olhos']
M={'v9 aberto':(np.load('kumo_P.npy'),np.load('kumo_T.npy')),'peça fechada':(np.load('peca_A.npy'),np.load('peca_T.npy'))}
def raio(P,T,c,d):  # distância do centro c até a superfície mais externa na direção d (Möller-Trumbore)
    v0,v1,v2=P[T[:,0]],P[T[:,1]],P[T[:,2]]; e1,e2=v1-v0,v2-v0
    h=np.cross(d,e2); a=(e1*h).sum(1); ok=np.abs(a)>1e-12; f=np.where(ok,1/np.where(ok,a,1),0)
    s=c-v0; u=f*(s*h).sum(1); q=np.cross(s,e1); v=f*(q@d); t=f*(e2*q).sum(1)
    m=ok&(u>=0)&(v>=0)&(u+v<=1)&(t>0)&(t<0.6)
    return t[m].max() if m.any() else np.nan
out={}; fig,ax=plt.subplots(2,2,figsize=(11,10))
for j,(lado,e) in enumerate(F.items()):
    c=np.array(e['centro']); f=np.array(e['frente']); f/=np.linalg.norm(f); h=np.array(e['eixo']); h/=np.linalg.norm(h); u=np.cross(f,h); u*=np.sign(u[2])
    r0=e['raio']; out[lado]={}
    for k,(nome,(base,lat)) in enumerate([('vertical',(f,u)),('horizontal',(f,h))]):
        ang=np.radians(np.arange(-80,81,4)); a=ax[j,k]
        for nm,(P,T) in M.items():
            rr=np.array([raio(P,T,c,np.cos(t)*base+np.sin(t)*lat) for t in ang])
            a.plot(rr*np.cos(ang),rr*np.sin(ang),'-o',ms=3,label=nm)
            out[lado].setdefault(nm,{})[nome]=[None if np.isnan(x) else round(float(x)/r0,3) for x in rr]
        tt=np.linspace(-np.pi/2,np.pi/2,50); a.plot(r0*np.cos(tt),r0*np.sin(tt),'k:',label='esfera do olho')
        a.set_aspect('equal'); a.set_title(f'olho {lado}, corte {nome} ({"cima" if nome=="vertical" else "lado"} ↑)'); a.legend(fontsize=8); a.grid(alpha=.3)
out['angulos']=list(range(-80,81,4))
fig.tight_layout(); fig.savefig('cortes.png',dpi=70); json.dump(out,open('cortes.json','w'))
for lado in F:
    for nm in M: print(lado,nm,'vertical',out[lado][nm]['vertical'][10:32:2])
