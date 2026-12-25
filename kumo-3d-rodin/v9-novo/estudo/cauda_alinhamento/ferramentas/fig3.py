exec(open('fig.py').read())
M=load('pub'); N=load('pre'); th,c=fit_axis(M); n=np.array([math.cos(th),math.sin(th),0]); x_ax=lambda y:(c-y*math.sin(th))/math.cos(th)
def info(M):
    P,cauda,sv=M['P'],M['cauda'],M['sv']; T=np.nonzero(cauda==1)[0]; rings={}
    for i in T: rings.setdefault(round(float(sv[i]),4),[]).append(i)
    R=[(k,P[v].mean(0)) for k,v in sorted(rings.items()) if len(v)>=10]
    return R,P[[i for i in T if sv[i]==0]].mean(0)
for nm,MM in (('pub',M),('pre',N)):
    R,b=info(MM); v1=R[1][1]-b; v2=R[2][1]-R[1][1]; v3=R[4][1]-R[3][1]
    ang=lambda a,b_:math.degrees(math.acos(np.dot(a,b_)/np.linalg.norm(a)/np.linalg.norm(b_)))
    print(nm,'curva na juncao: borda->1o anel vs 1o->2o anel: %.0f° (3D);  1o->2o vs 3o->4o: %.0f°'%(ang(v1,v2),ang(v2,v3)),
      '| rumbo borda->1o anel %+.0f° inc %+.0f°'%(math.degrees(math.atan2(v1[0],v1[1])),math.degrees(math.atan2(v1[2],math.hypot(v1[0],v1[1])))))
def wire(ax,M,view,reg,title,ref=None):
    P,F,sv,cauda=M['P'],M['F'],M['sv'],M['cauda']; uv,dep=proj(P,view)
    inreg=((P[:,0]>reg[0])&(P[:,0]<reg[1])&(P[:,1]>reg[2])&(P[:,1]<reg[3])&(P[:,2]>reg[4])&(P[:,2]<reg[5]))
    segs={'corpo':[], 'trans':[], 'tubo':[]}
    for f in F:
        f=[i for i in f if i>=0]
        if not all(inreg[i] for i in f): continue
        for a,b in zip(f,f[1:]+f[:1]):
            if cauda[a] and cauda[b]: k='trans' if (sv[a]<INI and sv[b]<INI) else 'tubo'
            else: k='corpo'
            segs[k].append([uv[a],uv[b]])
    for k,col,lw in (('corpo','#9e9e9e',0.6),('trans','#ff6d00',1.3),('tubo','#1565c0',1.0)):
        ax.add_collection(LineCollection(segs[k],colors=col,linewidths=lw))
    bi=[i for i in np.nonzero(cauda==1)[0] if sv[i]==0 and inreg[i]]; ax.plot(uv[bi,0],uv[bi,1],'o',color='#d50000',ms=5,zorder=6)
    ax.autoscale_view(); ax.set_aspect('equal'); ax.set_title(title,fontsize=13); ax.set_xticks([]); ax.set_yticks([])
    return uv
fig,axs=plt.subplots(2,3,figsize=(21,14)); axs=axs.ravel()
reg=(-0.45,0.45,0.0,0.5,0.28,0.8)
wire(axs[0],M,'top',reg,'SUPERIOR – malha da raiz (atual)')
wire(axs[1],M,'back',reg,'COSTAS – malha da raiz (atual)')
wire(axs[2],M,'side',reg,'LATERAL – malha da raiz (atual)')
wire(axs[3],M,'persp',reg,'PERSPECTIVA – malha da raiz (atual)')
wire(axs[4],N,'top',reg,'SUPERIOR – original (antes do deslocamento de 4 cm)')
for ax,v in ((axs[0],'top'),(axs[4],'top')):
    ln=plane_line(th,c,v,0.5,0.6); ax.plot(ln[:,0],ln[:,1],'--',color='#00c853',lw=2.5)
ln=proj(np.array([[x_ax(0.22),0.22,0.3],[x_ax(0.22),0.22,0.8]]),'back')[0]; axs[1].plot(ln[:,0],ln[:,1],'--',color='#00c853',lw=2.5)
axs[5].axis('off'); axs[5].text(0.0,0.5,"vermelho = borda da cauda no quadril (14 vértices, sv=0)\nlaranja = zona de transição (pele do quadril → tubo, 39 vértices)\nazul = tubo da cauda (anéis regulares)\ncinza = corpo\nverde tracejado = eixo longitudinal do corpo",fontsize=14,va='center')
plt.tight_layout(); plt.savefig('diag_aramado.png',dpi=70)
