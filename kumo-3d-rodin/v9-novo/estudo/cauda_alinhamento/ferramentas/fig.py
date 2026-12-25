import numpy as np, math, json, sys
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.collections import PolyCollection, LineCollection
from scipy.spatial import cKDTree
INI=0.1624589248826833
def load(tag):
    d=np.load(tag+'.npz',allow_pickle=True); C=np.load(tag+'_C.npy'); B=json.load(open(tag+'.json'))['bones']
    return dict(P=d['P'],dom=d['dom'],cauda=d['cauda'],sv=d['sv'],F=d['F'],C=C,B=B)
def fit_axis(M):
    s=lambda k: np.char.startswith(M['dom'],k)
    sel=s('thigh')|s('shin')|s('foot'); Q=M['P'][sel]; tr=cKDTree(Q); best=None
    def err(th,c):
        n=np.array([math.cos(th),math.sin(th),0]); dd=Q@n-c; R=Q-2*dd[:,None]*n[None]; return tr.query(R)[0].mean()
    for th in np.radians(np.arange(-25,10.1,1)):
        for c in np.arange(-0.3,0.0,0.01):
            e=err(th,c)
            if best is None or e<best[0]: best=(e,th,c)
    e,th,c=best
    for th2 in np.radians(np.arange(math.degrees(th)-1,math.degrees(th)+1.01,0.1)):
        for c2 in np.arange(c-0.01,c+0.0101,0.001):
            e2=err(th2,c2)
            if e2<best[0]: best=(e2,th2,c2)
    return best[1],best[2]
def basis(view):
    up=np.array([0,0,1.0])
    d={'top':np.array([0,0,1.0]),'front':np.array([0,-1.0,0]),'back':np.array([0,1.0,0]),'side':np.array([1.0,0,0]),'persp':np.array([0.55,0.75,0.5])}[view]
    d=d/np.linalg.norm(d)
    if view=='top': right=np.array([-1.0,0,0]); v=np.array([0,-1.0,0])   # cabeca em cima, esquerda do Kumo (+x) a esquerda da imagem
    else:
        right=np.cross(up,d); right/=np.linalg.norm(right); v=np.cross(d,right)
    return right,v,d
EYE=np.array([0.9,1.25,0.95]); TGT=np.array([-0.05,0.15,0.55])
def proj(P,view):
    if view=='persp':
        f=(TGT-EYE); f/=np.linalg.norm(f); r=np.cross(f,[0,0,1.0]); r/=np.linalg.norm(r); u=np.cross(r,f)
        Q=P-EYE; z=Q@f; return np.stack([Q@r/z,Q@u/z],1)*1.4, -z
    r,v,d=basis(view); return np.stack([P@r,P@v],1),P@d
def draw_mesh(ax,M,view,alpha=1.0,mask=None):
    P,F,C=M['P'],M['F'],M['C']; uv,dep=proj(P,view); polys=[];cols=[];ds=[]
    for f in F:
        f=[i for i in f if i>=0]
        if mask is not None and not all(mask[i] for i in f): continue
        polys.append(uv[f]); cols.append(np.clip(C[f].mean(0)*0.85,0,1)); ds.append(dep[f].mean())
    o=np.argsort(ds)
    ax.add_collection(PolyCollection([polys[i] for i in o],facecolors=[cols[i] for i in o],edgecolors='none',alpha=alpha))
    ax.set_aspect('equal'); ax.autoscale_view()
def plane_line(th,c,view,zv,ext=0.7):
    # traco do plano de simetria x cos+y sin=c em z=zv
    n=np.array([math.cos(th),math.sin(th),0]); a=np.array([-math.sin(th),math.cos(th),0]); p0=n*c
    pts=np.array([p0+a*t+np.array([0,0,zv]) for t in (-ext,ext)]); return proj(pts,view)[0]
