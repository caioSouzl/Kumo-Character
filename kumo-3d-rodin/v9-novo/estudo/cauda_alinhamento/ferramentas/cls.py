import numpy as np, sys
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.collections import PolyCollection
INI=0.1624589248826833
def run(f,out,views=('back','side','persp','top'),reg=(-0.5,0.5,0.0,0.6,0.2,0.9)):
    d=np.load(f,allow_pickle=True); P=d['P'];ca=d['cauda'];sv=d['sv'];F=d['F']
    def cl(i):
        if not ca[i]: return 0
        if sv[i]==0: return 1
        if sv[i]<INI-1e-4: return 2
        return 3
    col={0:(0.75,0.75,0.75),1:(0.85,0.1,0.1),2:(1,0.6,0.1),3:(0.2,0.45,0.85)}
    fig,axs=plt.subplots(1,len(views),figsize=(7*len(views),7))
    for ax,v in zip(axs,views):
        if v=='back': r=np.array([-1,0,0]);u=np.array([0,0,1]);dd=np.array([0,1,0])
        elif v=='side': r=np.array([0,1,0]);u=np.array([0,0,1]);dd=np.array([1,0,0])
        elif v=='top': r=np.array([-1,0,0]);u=np.array([0,-1,0]);dd=np.array([0,0,1])
        else:
            dd=np.array([0.6,0.7,0.4]);dd/=np.linalg.norm(dd); r=np.cross([0,0,1],dd);r/=np.linalg.norm(r); u=np.cross(dd,r)
        uv=np.stack([P@r,P@u],1); dep=P@dd
        inreg=((P[:,0]>reg[0])&(P[:,0]<reg[1])&(P[:,1]>reg[2])&(P[:,1]<reg[3])&(P[:,2]>reg[4])&(P[:,2]<reg[5]))
        polys=[];cs=[];ds=[]
        for fc in F:
            fc=[i for i in fc if i>=0]
            if not all(inreg[i] for i in fc): continue
            n=np.cross(P[fc[1]]-P[fc[0]],P[fc[2]]-P[fc[0]]); n/=np.linalg.norm(n)+1e-12
            sh=0.55+0.45*abs(n@dd)
            k=max(cl(i) for i in fc); c=np.array(col[k])*sh
            polys.append(uv[fc]);cs.append(c);ds.append(dep[fc].mean())
        o=np.argsort(ds)
        ax.add_collection(PolyCollection([polys[i] for i in o],facecolors=[cs[i] for i in o],edgecolors=(0,0,0,0.25),linewidths=0.3))
        ax.autoscale_view();ax.set_aspect('equal');ax.set_xticks([]);ax.set_yticks([]);ax.set_title(v)
    plt.tight_layout();plt.savefig(out,dpi=60)
if __name__=='__main__': run(sys.argv[2],sys.argv[1])
