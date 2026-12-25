exec(open('fig.py').read())
M=load('pub'); N=load('pre')
th,c=fit_axis(M); thn,cn=fit_axis(N)
print('EIXO pernas+pes: giro %.1f° c %.4f | (pre) %.1f° %.4f'%(math.degrees(th),c,math.degrees(thn),cn))
n=np.array([math.cos(th),math.sin(th),0])
x_ax=lambda y:(c-y*math.sin(th))/math.cos(th)
def side(p): return float(p@n-c)   # + = lado +x (esquerda do Kumo), em metros, perpendicular ao plano
def info(M):
    P,cauda,sv=M['P'],M['cauda'],M['sv']; T=np.nonzero(cauda==1)[0]
    rings={}
    for i in T: rings.setdefault(round(float(sv[i]),4),[]).append(i)
    R=[(k,P[v].mean(0)) for k,v in sorted(rings.items()) if len(v)>=10]
    border=P[[i for i in T if sv[i]==0]].mean(0)
    trans=[i for i in T if sv[i]<INI]
    return R,border,trans
R,border,trans=info(M); Rn,borderN,_=info(N)
print('DESLOCAMENTO LATERAL (m, + = esquerda do Kumo, perpendicular ao eixo):')
for nm,p in (('borda do quadril (sv=0) ',border),('1o anel do tubo (pub)    ',R[1][1]),('1o anel do tubo (original)',Rn[1][1]),('anel a 0,25 m (pub)      ',R[4][1]),('anel a 0,25 m (original) ',Rn[4][1])): print(' %s x=%+.3f y=%.3f z=%.3f  -> %+.3f'%(nm,*p,side(p)))
for nm,k in (('quadril osso hips',(-0.07,0.0,0.45)),):
    print(' ',nm,side(np.array(k)))
# centro da bacia
P=M['P']; s=lambda k: np.char.startswith(M['dom'],k)
sel=(M['cauda']==0)&(P[:,2]>0.48)&(P[:,2]<0.62)&(P[:,1]<0.12)&~s('upper_arm')&~s('forearm')&~s('hand')
print(' bacia z .48-.62 meio (x min/max):',P[sel][:,0].min().round(3),P[sel][:,0].max().round(3),'->',side(np.array([(P[sel][:,0].min()+P[sel][:,0].max())/2,0.05,0.55])))

fig,axs=plt.subplots(2,3,figsize=(21,15)); axs=axs.ravel()
views=[('top','SUPERIOR (cabeça para cima; sem a cabeça, z<0,95)'),('front','FRONTAL'),('side','LATERAL (lado esquerdo do Kumo)'),('persp','PERSPECTIVA (por trás, à esquerda)'),('back','COSTAS')]
for ax,(v,t) in zip(axs,views):
    draw_mesh(ax,M,v,mask=(M['P'][:,2]<0.95) if v=='top' else None)
    # eixo longitudinal
    for zv in (0.05,0.5,1.0):
        pass
    if v=='top':
        ln=plane_line(th,c,v,0.5,0.75); ax.plot(ln[:,0],ln[:,1],'--',color='#00c853',lw=2.5,label='eixo longitudinal (pernas+pés)')
        cl=proj(np.array([r[1] for r in R[:22]]),v)[0]; ax.plot(cl[:,0],cl[:,1],'-',color='white',lw=4,zorder=5); ax.plot(cl[:,0],cl[:,1],'-',color='#d50000',lw=2,zorder=6,label='linha central da cauda')
        b=proj(border[None],v)[0][0]; ax.plot(*b,'o',color='#ffea00',mec='k',ms=11,zorder=7,label='borda no quadril (sv=0)')
        r1=proj(R[1][1][None],v)[0][0]; ax.plot(*r1,'s',color='#ff6d00',mec='k',ms=11,zorder=7,label='1º anel do tubo')
        # seta: direcao inicial do tubo vs eixo
        ax.legend(loc='lower right',fontsize=11)
    elif v in ('front','back'):
        for y in (0.22,):
            xa=x_ax(y); ln=proj(np.array([[xa,y,0.0],[xa,y,1.1]]),v)[0]; ax.plot(ln[:,0],ln[:,1],'--',color='#00c853',lw=2.5)
        for p,col,mk in ((border,'#ffea00','o'),(R[1][1],'#ff6d00','s')):
            q=proj(p[None],v)[0][0]; ax.plot(*q,mk,color=col,mec='k',ms=11,zorder=7)
        cl=proj(np.array([r[1] for r in R[:22]]),v)[0]; ax.plot(cl[:,0],cl[:,1],'-',color='#d50000',lw=2,zorder=6)
        ax.set_ylim(0,1.15); ax.set_xlim((-0.7,0.7) if v=='front' else (-0.7,0.7))
    elif v=='side':
        cl=proj(np.array([r[1] for r in R[:22]]),v)[0]; ax.plot(cl[:,0],cl[:,1],'-',color='#d50000',lw=2,zorder=6)
        for p,col,mk in ((border,'#ffea00','o'),(R[1][1],'#ff6d00','s')):
            q=proj(p[None],v)[0][0]; ax.plot(*q,mk,color=col,mec='k',ms=11,zorder=7)
        ax.set_ylim(0,1.2)
    else:
        cl=proj(np.array([r[1] for r in R[:22]]),v)[0]; ax.plot(cl[:,0],cl[:,1],'-',color='#d50000',lw=2,zorder=6)
        ln=proj(np.array([[x_ax(y),y,0.0] for y in (-0.5,0.7)])+np.array([[0,0,0.45],[0,0,0.45]]),v)[0]; ax.plot(ln[:,0],ln[:,1],'--',color='#00c853',lw=2.5)
        for p,col,mk in ((border,'#ffea00','o'),(R[1][1],'#ff6d00','s')):
            q=proj(p[None],v)[0][0]; ax.plot(*q,mk,color=col,mec='k',ms=11,zorder=7)
    ax.set_title(t,fontsize=15); ax.set_aspect('equal'); ax.set_xticks([]); ax.set_yticks([])
axs[5].axis('off')
txt=("Cores: verde tracejado = eixo longitudinal do corpo\n(ajuste de simetria das pernas e pés);\nvermelho = linha central da cauda (centro de cada anel);\namarelo = borda da cauda no quadril; laranja = 1º anel do tubo.")
axs[5].text(0.02,0.6,txt,fontsize=14,va='center')
plt.tight_layout(); plt.savefig('diag_vistas.png',dpi=70)
