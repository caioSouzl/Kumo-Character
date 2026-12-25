import numpy as np, sys, math, json
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.collections import LineCollection
INI=0.1624589248826833
def load(f): 
    d=np.load(f,allow_pickle=True); return d['P'],d['F'],d['cauda'],d['sv']
def draw(files,out,reg=(-0.45,0.45,0.0,0.55,0.25,0.8),titles=None,views=('top','back','side')):
    fig,axs=plt.subplots(len(files),len(views),figsize=(7*len(views),7*len(files)),squeeze=False)
    for r,f in enumerate(files):
        P,F,ca,sv=load(f)
        for c,v in enumerate(views):
            ax=axs[r,c]
            if v=='top': uv=np.stack([-P[:,0],-P[:,1]],1)
            elif v=='back': uv=np.stack([-P[:,0],P[:,2]],1)
            elif v=='side': uv=np.stack([P[:,1],P[:,2]],1)
            inreg=((P[:,0]>reg[0])&(P[:,0]<reg[1])&(P[:,1]>reg[2])&(P[:,1]<reg[3])&(P[:,2]>reg[4])&(P[:,2]<reg[5]))
            segs={'c':[],'t':[],'u':[]}
            for fc in F:
                fc=[i for i in fc if i>=0]
                if not all(inreg[i] for i in fc): continue
                for a,b in zip(fc,fc[1:]+fc[:1]):
                    k='c'
                    if ca[a] and ca[b]: k='t' if (sv[a]<INI and sv[b]<INI) else 'u'
                    segs[k].append([uv[a],uv[b]])
            for k,col,lw in (('c','#9e9e9e',0.5),('t','#ff6d00',1.2),('u','#1565c0',0.8)):
                ax.add_collection(LineCollection(segs[k],colors=col,linewidths=lw))
            bi=[i for i in np.nonzero(ca==1)[0] if sv[i]==0 and inreg[i]]; ax.plot(uv[bi,0],uv[bi,1],'o',color='#d50000',ms=4,zorder=6)
            bj=[i for i in np.nonzero(ca==1)[0] if abs(sv[i]-0.1324589)<1e-4 and inreg[i]]; ax.plot(uv[bj,0],uv[bj,1],'o',color='#ffd600',mec='k',ms=4,zorder=6)
            ax.autoscale_view(); ax.set_aspect('equal'); ax.set_xticks([]); ax.set_yticks([])
            ax.set_title((titles[r] if titles else f)+' – '+v,fontsize=11)
    plt.tight_layout(); plt.savefig(out,dpi=60)
if __name__=='__main__':
    draw(sys.argv[2:],sys.argv[1])
