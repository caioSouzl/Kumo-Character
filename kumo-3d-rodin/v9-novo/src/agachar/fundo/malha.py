"""Miolo da parte de baixo do corpo (pernas, pés, bacia, barriga e base da cauda) em tetraedros. 
  PYTETWILD=<pasta do pacote pytetwild 0.x> ENTERRADO_SO=<enterrado.so> python3 src/agachar/fundo/malha.py <c_versao.npz> <saida.npz> [aresta mm]"""
import sys, os, time, tempfile, importlib.util; sys.path.insert(0,'src/auditoria_corpo'); from corpo import *
s=importlib.util.spec_from_file_location('PyfTetWildWrapper',os.environ['PYTETWILD']+'/PyfTetWildWrapper.abi3.so'); W=importlib.util.module_from_spec(s); s.loader.exec_module(W)
c=Corpo(sys.argv[1]); h=float(sys.argv[3])/1000 if len(sys.argv)>3 else .02; X=c.co; ct=X[c.T].mean(1); p=np.isin(c.pf[c.dono],[PARTES.index(x) for x in ('tronco','coxa.E','coxa.D','canela.E','canela.D','pe.E','pe.D','cauda')])
m=p&(ct[:,2]<.76)&(ct[:,1]<.47); T=c.T[m]
_,k=connected_components(coo_matrix((np.ones(3*len(T)),(np.r_[T[:,0],T[:,1],T[:,2]],np.r_[T[:,1],T[:,2],T[:,0]])),(c.nv,c.nv)),False); g=np.bincount(k[T[:,0]]).argmax(); T=T[k[T[:,0]]==g]
ar=collections.Counter((t[i],t[(i+1)%3]) for t in T.tolist() for i in range(3)); b=[(u,v) for (u,v) in ar if (v,u) not in ar]; pai={}
def f(x):
    pai.setdefault(x,x)
    while pai[x]!=x: x=pai[x]
    return x
for u,v in b: pai[f(u)]=f(v)
G=collections.defaultdict(list); [G[f(u)].append((u,v)) for u,v in b]; P=list(X); extra=[]
for q in G.values():
    P.append(X[[u for u,_ in q]].mean(0)); i=len(P)-1; extra+=[(v,u,i) for u,v in q]; print('tampa', len(q), 'em', np.round(1000*P[-1]))
P=np.array(P); T2=np.r_[T,np.array(extra)]; us,inv=np.unique(T2,return_inverse=True); V=P[us]; Fc=inv.reshape(T2.shape).astype(np.uint32); print('superfície', V.shape, Fc.shape)
t0=time.time(); OUT=os.path.abspath(sys.argv[2]); os.chdir(tempfile.mkdtemp())   # o gerador deixa um .stl na pasta em que roda
r=W.tetrahedralize_mesh(V,Fc,True,False,0.0,h,1e-3*.6,10.0,False,4,80,6,True,False,False,np.empty((0,3)),np.empty((0,4),np.int32),np.empty(0))
print('ok', time.time()-t0); v,t=np.asarray(r[0]),np.asarray(r[1]); print(v.shape,t.shape); np.savez(OUT,v=v,t=t,us=us); print('MALHA_OK')
