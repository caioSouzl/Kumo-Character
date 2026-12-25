import numpy as np, json
from scipy.spatial import cKDTree
Pk=np.load('kumo_P.npy'); Ck=np.load('kumo_C.npy'); Pp=np.load('peca_P.npy'); Cp=np.load('peca_C.npy')
cE=np.array([0.058,-0.048,1.455]); cD=np.array([-0.258,-0.068,1.452])
# região: cabeça acima do queixo, fora dos olhos (raio 0.33) e da boca
def regiao(P):
    m=P[:,2]>1.25
    for c in (cE,cD): m&=np.linalg.norm(P-c,axis=1)>0.36
    return P[m]
A=regiao(Pk); tree=cKDTree(A)
B0=Pp.copy(); s=1.0; R=np.eye(3); t=np.zeros(3)
for it in range(60):
    B=(Pp@R.T)*s+t; Bm=B[(B[:,2]>1.25)]
    for c in (cE,cD): Bm=Bm[np.linalg.norm(Bm-c,axis=1)>0.36]
    d,i=tree.query(Bm); k=d<np.percentile(d,80)
    X=Bm[k]; Y=A[i[k]]
    # similaridade incremental (Umeyama)
    mx,my=X.mean(0),Y.mean(0); Xc,Yc=X-mx,Y-my
    U,S,Vt=np.linalg.svd(Yc.T@Xc); D=np.eye(3); D[2,2]=np.sign(np.linalg.det(U@Vt))
    Ri=U@D@Vt; si=(S*np.diag(D)).sum()/(Xc**2).sum()
    ti=my-si*Ri@mx
    R=Ri@R; s=si*s; t=si*Ri@t+ti
print('ICP s',round(s,4),'erro mediano',round(float(np.median(d)),4))
Pa=(Pp@R.T)*s+t; np.save('peca_A.npy',Pa)
