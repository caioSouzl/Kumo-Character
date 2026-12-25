import numpy as np
from scipy.spatial import cKDTree
Pk=np.load('kumo_P.npy'); Pp=np.load('peca_P.npy')
cE=np.array([0.058,-0.048,1.455]); cD=np.array([-0.258,-0.068,1.452]); cB=np.array([-0.09,-0.3,1.3])
def regiao(P):
    m=P[:,2]>1.2
    for c,r in ((cE,0.36),(cD,0.36),(cB,0.3)): m&=np.linalg.norm(P-c,axis=1)>r
    return m
A=Pk[regiao(Pk)]; tree=cKDTree(A); s=1.0; R=np.eye(3); t=np.zeros(3)
for it in range(80):
    B=(Pp@R.T)*s+t; Bm=B[regiao(B)]
    d,i=tree.query(Bm); k=d<np.percentile(d,80); X=Bm[k]; Y=A[i[k]]
    mx,my=X.mean(0),Y.mean(0); Xc,Yc=X-mx,Y-my
    U,S,Vt=np.linalg.svd(Yc.T@Xc); D=np.eye(3); D[2,2]=np.sign(np.linalg.det(U@Vt))
    Ri=U@D@Vt; si=(S*np.diag(D)).sum()/(Xc**2).sum(); ti=my-si*Ri@mx
    R=Ri@R; s=si*s; t=si*Ri@t+ti
print('ICP s',round(s,4),'erro mediano',round(float(np.median(d)),4))
np.save('peca_A.npy',(Pp@R.T)*s+t)
