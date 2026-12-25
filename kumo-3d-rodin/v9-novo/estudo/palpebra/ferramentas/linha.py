import numpy as np, json
F=json.load(open('/home/user/Kumo-Character/kumo-3d-rodin/v9-novo/estudo/palpebra/ficha_palpebra.json'))['olhos']
Pa=np.load('peca_A.npy'); C=np.load('peca_C.npy'); Pk=np.load('kumo_P.npy'); Ck=np.load('kumo_C.npy')
esc=C.mean(1)<0.15
print('escuros',esc.sum())
res={}
for lado,e in F.items():
    c=np.array(e['centro']); f=np.array(e['frente']); f/=np.linalg.norm(f); h=np.array(e['eixo']); h/=np.linalg.norm(h); u=np.cross(f,h); u*=np.sign(u[2])
    def ang(P):
        d=P-c; return np.degrees(np.arctan2(d@h,d@f)), np.degrees(np.arctan2(d@u,d@f)), np.linalg.norm(d,axis=1)
    m=esc&(np.linalg.norm(Pa-c,axis=1)<0.45)
    fi,th,r=ang(Pa[m])
    # cúpula do v9 nesse olho: extremos
    dk=np.linalg.norm(Pk-c,axis=1); dome=(dk<e['raio']*1.08)&(dk>e['raio']*0.9)
    o=np.argsort(fi); fi,th,r=fi[o],th[o],r[o]
    bins=np.linspace(fi.min(),fi.max(),8); tab=[]
    for a,b in zip(bins[:-1],bins[1:]):
        s=(fi>=a)&(fi<=b)
        if s.any(): tab.append([round((a+b)/2,1),round(float(np.median(th[s])),1),round(float(th[s].max()-th[s].min()),1),round(float(np.median(r[s]))/e['raio'],3)])
    res[lado]=tab; print(lado,'n',m.sum(),'phi,theta_med,largura_theta,raio_rel'); [print('  ',t) for t in tab]
json.dump(res,open('linha.json','w'))
