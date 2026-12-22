"""Teste de estilo 'camaleão' no Kumo V9-O. Trabalha numa CÓPIA; não altera malha, pesos nem rig.
blender -b <v9o.blend> --python estilo.py -- <saida.blend> <animacoes_v9o.py>"""
import bpy,sys,math
A=sys.argv[sys.argv.index('--')+1:]
src=open(A[1]).read().split('# ================================================================== O_Andar')[0]
exec(compile(src,'base','exec'))            # utilidades aprovadas: braço por alvo, piscada, chave()
_t=open(A[1]).read();exec(_t[_t.index('def passo('):_t.index('def locomocao(')])
def rumo(s,P,k,bojo=0.06):
    fora=Vector((1.0 if s=='L' else -1.0,-0.4,0.0)).normalized()
    if k<0: return MAO0[s]+Vector((0.035 if s=='L' else -0.035,0.04,0.02))*(-k/0.15)
    return MAO0[s]+(Vector(P)-MAO0[s])*k+fora*bojo*math.sin(math.pi*min(1.0,k))
ALVO=['MCH_alvo_olho.L','MCH_alvo_olho.R']
OSSOS+=ALVO
def sm(f,a,b): return ease((f-a)/(b-a))
# ---- cauda: enrolada = repouso; 'tubo' = direção de cada osso ao longo de uma curva
T0={n:_dir(n) for n in CAUDA}; LEN=[B[n].length for n in CAUDA]
def cauda_dirs(dirs):
    out={};Mp=Matrix.Identity(3)
    for n,d in zip(CAUDA,dirs):
        M=(Mp@T0[n]).rotation_difference(Vector(d).normalized()).to_matrix()@Mp
        out[n]=local(n,M,Mp);Mp=M
    return out
def cauda_ang(arf,giro): # arf(i): inclinação p/ cima em graus; giro(i): lado
    ds=[]
    for i in range(26):
        p,y=math.radians(arf(i)),math.radians(giro(i))
        ds.append((math.sin(y)*math.cos(p),math.cos(y)*math.cos(p),math.sin(p)))
    return cauda_dirs(ds)
def mist(a,b,k,atraso=0.0):
    return {n:a[n].slerp(b[n],ease(k*(1+atraso)-atraso*i/25)) for i,n in enumerate(CAUDA)}
REP={n:Quaternion() for n in CAUDA}
def soma_lado(q,amp,fase,onda=0.35):
    r={}
    for i,n in enumerate(CAUDA):
        g=amp*math.sin(fase-onda*i)*(1 if i<14 else .4)
        r[n]=local(n,M_([(Z,g)]))@q[n]
    return r
def olhos(l,r): # cada olho: (lado, altura) em metros no alvo; +lado = esquerda do Kumo
    return {'MCH_alvo_olho.L':(l[0],0,l[1]),'MCH_alvo_olho.R':(r[0],0,r[1])}
def seg(f,tab):  # salta em 3 quadros e segura
    v=tab[0][1]
    for g,w in tab[1:]:
        if f>=g+3: v=w
        elif f>g: u=ease((f-g)/3); v=tuple(a+(b-a)*u for a,b in zip(v,w))
    return v
def bracos_soltos(): return {}

# 1 ---------------- andar balançando: avança, volta, avança, crava o pé
PASSO=.20; D=22; NP=4; T=D*NP
nova_acao('T_Andar_Camaleao',0,T)
def pe(s,f):
    y=0;z=0;g=0
    for k in range(NP):
        if ('L','R')[k%2]!=s: continue
        L_=PASSO*(1 if k in(0,NP-1) else 2); t=f-k*D
        if t>=15: y-=L_
        elif t>0:
            hov=ease(t/5)*(1-ease((t-12)/3)); z=.075*hov
            # o pé hesita no ar: vai 55%, volta a 35%, e então crava
            av=chaves(t,[(0,0),(6,.55),(10,.35),(15,1)]); y-=L_*av; g=14*hov
    return y,z,g
def quad(f):
    k=min(int(f//D),NP-1);t=f-k*D
    base=-PASSO*k; meio=PASSO
    if k==NP-1: meio=PASSO*0.5*2-PASSO*0.0
    av=chaves(t,[(0,0),(6,.42),(10,.12),(15,.86),(18,1.03),(22,1)])
    return base-meio*av*(1 if k<NP-1 else .0+1)
for f in range(T+1):
    k=min(int(f//D),NP-1);t=f-k*D; lado=1 if k%2==0 else -1   # lado=1: pé esquerdo no ar -> peso à direita
    bal=chaves(t,[(0,0),(6,1),(10,-.7),(15,.8),(22,0)]); balh=chaves(t-2,[(0,0),(6,1),(10,-.7),(15,.8),(22,0)])
    peso=-lado*.035*chaves(t,[(0,0),(4,1),(13,1),(22,0)])
    yq=quad(f)+ (PASSO/2 if False else 0)
    loc={'hips':(peso,yq*.0+0,0)}
    yL,zL,gL=pe('L',f);yR,zR,gR=pe('R',f)
    loc['hips']=(peso,(yL+yR)/2*.55+yq*.45,-.055-.008*abs(bal))
    loc['pe_ik.L']=(0,yL,zL);loc['pe_ik.R']=(0,yR,zR)
    yaw=-lado*7*chaves(t,[(0,-1),(15,1),(22,1)])
    rot={'hips':local('hips',M_([(X,4+3*bal),(Z,yaw),(Y,-lado*3)])),
         'spine':local('spine',M_([(X,3+3*bal),(Z,-yaw*.8)])),'chest':local('chest',M_([(X,3+2*bal),(Z,-yaw*.6)])),
         'pe_ik.L':local('pe_ik.L',M_([(X,-gL)])),'pe_ik.R':local('pe_ik.R',M_([(X,-gR)]))}
    rot.update(cabeca([(X,2+4*balh),(Y,lado*3*balh)],.3))
    for s,sg in(('L',1),('R',-1)):      # mãos em pinça à frente, como quem pega galho; a do lado oposto ao pé avança
        frente=1 if (s=='R')==(lado==1) else 0
        kk=(chaves(t-1,[(0,0),(6,.6),(10,.4),(15,1),(22,1)]) if frente else 1-chaves(t-1,[(0,0),(15,1),(22,1)]))
        P=Vector((sg*.27-.07,-.26-.12*kk,.72+.06*kk))
        rot.update(braco_alvo(s,P,(sg*.9,.5,-.4),torcao=-sg*30,pulso=10)); rot.update(dedos(s,30-18*kk,polegar=20))
    rot.update(soma_lado(REP,5,2*math.pi*f/(2*D)))
    oL=seg(f,[(0,(.05,0)),(5,(.35,.15)),(28,(-.1,-.2)),(47,(.3,.25)),(70,(0,0))]); oR=seg(f,[(0,(0,0)),(14,(-.35,-.15)),(37,(-.2,.3)),(58,(.1,-.1)),(70,(0,0))])
    loc.update(olhos(oL,oR)); chave(f,rot,loc,estavel=.85)

# 2 ---------------- congela, olhos independentes, convergem, estala
T=72;nova_acao('T_Congela_e_Estala',0,T)
for f in range(T+1):
    resp=math.sin(2*math.pi*f/36)
    k=chaves(f,[(0,0),(41,0),(43,-.15),(46,1.12),(50,1),(66,1),(72,0)]); kc=chaves(f,[(0,0),(39,0),(41,-.12),(44,1.15),(48,1),(66,1),(72,0)])
    oL=seg(f,[(0,(0,0)),(4,(.5,.3)),(15,(.4,-.3)),(27,(.05,.35)),(36,(-.25,-.05)),(64,(0,0))])
    oR=seg(f,[(0,(0,0)),(9,(-.5,-.2)),(20,(-.3,.4)),(31,(-.5,.05)),(37,(.25,-.05)),(64,(0,0))])
    rot={'spine':local('spine',M_([(X,1*resp+9*k)])),'chest':local('chest',M_([(X,1*resp+7*k)])),
         'hips':local('hips',M_([(X,4*k)]))}
    rot.update(cabeca([(Y,10*kc),(X,-3*kc)],.35))
    for s,sg in(('L',1),('R',-1)):
        rot.update(braco_alvo(s,rumo(s,(sg*.30-.07,-.22,.70),max(0,k)),(sg*.9,.5,-.3),torcao=-sg*20*max(0,k)));rot.update(dedos(s,12+15*max(0,k)))
    ponta=cauda_ang(lambda i:0,lambda i:0)
    c=dict(REP); aperta=chaves(f,[(0,0),(8,1),(18,0),(26,1),(36,0),(44,1.6),(66,1.4),(72,0)])
    for i,n in enumerate(CAUDA):         # só a ponta mexe enquanto o corpo está parado
        if i>=9: c[n]=local(n,M_([(X,3.2*aperta)]))
    rot.update(c)
    loc={'hips':(0,-.03*k,-.045*max(0,k))}; loc.update(olhos(oL,oR))
    chave(f,rot,loc,estavel=.85,apertar=.1*max(0,k))

# 3 ---------------- corrida de lagarto bípede: tronco baixo, cauda no ar como contrapeso
T=12;nova_acao('T_Corrida_Lagarto',0,T,loop=True)
for f in range(T+1):
    u=f/T;w=math.sin(2*math.pi*u);loc={};rot={}
    for s,sg in(('L',1),('R',-1)):
        y,z,g,_=passo(f,T,5,.30,.10,0 if s=='L' else T//2)
        loc[f'pe_ik.{s}']=(sg*.02+sg*.05*min(1,z/.1),y+.02,z); rot[f'pe_ik.{s}']=local(f'pe_ik.{s}',M_([(Z,sg*10),(X,-g)]))
    q=-.055+.03*math.cos(4*math.pi*u+2.2)
    loc['hips']=(0,.0,q); yaw=15*w; inc=20
    rot['hips']=local('hips',M_([(X,inc*.6),(Z,yaw)]))
    rot['spine']=local('spine',M_([(X,inc*.5),(Z,-yaw*.9)]));rot['chest']=local('chest',M_([(X,inc*.4),(Z,-yaw*.7)]))
    rot.update(cabeca([(X,-2+2*math.cos(4*math.pi*(u-.1))),(Z,-2*w)],.3))
    for s,sg in(('L',1),('R',-1)):       # braços curtos soltos para trás, tremendo com o passo
        P=(sg*.36-.07,.10+.03*math.sin(4*math.pi*u+sg),.70)
        rot.update(braco_alvo(s,P,(sg*.8,.6,.2),torcao=0));rot.update(dedos(s,8,abre=6))
    est=cauda_ang(lambda i:22-1.0*i+(0 if i<16 else (i-15)*9),lambda i:-yaw*1.0+20*math.sin(2*math.pi*u-.28*i+math.pi)*min(1,i/8))
    # a cauda é filha do quadril: desfaz a inclinação dele no 1º osso
    est['tail_01']=local('tail_01',M_([(X,-inc*.6)]))@est['tail_01']
    rot.update(est)
    loc.update(olhos((0,0),(0,0)));chave(f,rot,loc,estavel=.9,apertar=.05,boca=.15)
ciclo(bpy.data.actions['T_Corrida_Lagarto'])

# 4 ---------------- susto/defesa: encolhe, arma a pose, balança, desarma
T=60;nova_acao('T_Defesa',0,T)
for f in range(T+1):
    K_=[(0,0),(4,0),(7,-.25),(11,1.12),(15,1),(44,1),(56,0),(60,0)]
    k=chaves(f,K_);kc=chaves(f-1,K_);kk=max(0,k)
    lado=math.sin(2*math.pi*(f-15)/14)*sm(f,15,20)*(1-sm(f,40,45))
    rot={'hips':local('hips',M_([(X,6*k),(Y,5*lado)])),'spine':local('spine',M_([(X,-9*k),(Y,4*lado)])),'chest':local('chest',M_([(X,-11*k),(Y,3*lado)]))}
    rot.update(cabeca([(X,6*kc),(Y,-5*lado)],.3))
    for s,sg in(('L',1),('R',-1)):
        rot.update(braco_alvo(s,rumo(s,(sg*.45-.07,-.20,.80+.03*sg*lado),kk),(sg*.6,.6,-.4),torcao=-sg*30*kk,pulso=-15*kk));rot.update(dedos(s,8+18*kk,abre=14*kk))
    c={n:local(n,M_([(X,(6 if i>=6 else 5 if i<4 else 0)*kk)])) for i,n in enumerate(CAUDA)}
    rot.update(soma_lado(c,5*kk,2*math.pi*(f-18)/14))
    loc={'hips':(.03*lado,.02*k,-.10*kk+.012*min(0,k)),'pe_ik.L':(.06*kk,0,0),'pe_ik.R':(-.05*kk,0,0)};loc.update(olhos((0,0),(0,0)))
    chave(f,rot,loc,estavel=.85,boca=.95*kk*(1-.25*sm(f,18,24)*(1-sm(f,24,28))))

# 5 ---------------- a cauda é a terceira mão: pensa coçando a cabeça com ela (o braço não alcança)
def bez(p,t):
    q=[Vector(x) for x in p]
    while len(q)>1:q=[a.lerp(b,t) for a,b in zip(q,q[1:])]
    return q[0]
def cauda_curva(P):
    am=[bez(P,i/200) for i in range(201)];ac=[0]
    for a,b in zip(am,am[1:]):ac.append(ac[-1]+(b-a).length)
    ds=[];s=0
    def em(x):
        if x>=ac[-1]: return am[-1]+(am[-1]-am[-2]).normalized()*(x-ac[-1])
        i=next(j for j in range(1,201) if ac[j]>=x);return am[i-1].lerp(am[i],(x-ac[i-1])/(ac[i]-ac[i-1]))
    for L_ in LEN: ds.append(em(s+L_)-em(s));s+=L_
    return cauda_dirs(ds),ac[-1]
BASE=B['tail_01'].head_local
import os;DX=float(os.environ.get("DX",".033"));AB=float(os.environ.get("AB",".30"))
CAUDA_MAO=lambda toque,ab=0:cauda_curva([BASE,(.0,.28,.40),(.46+ab*.5,.28,.62),(.66+DX+ab,.10,1.03),(.45+DX-.035*toque+ab,.04,1.35-ab*.6)])
print('CURVA',CAUDA_MAO(0)[1],sum(LEN))
T=72;nova_acao('T_Pensa_com_a_Cauda',0,T)
for f in range(T+1):
    k=sm(f,8,24)*(1-sm(f,56,70)); kh=chaves(f,[(0,0),(8,0),(12,-.15),(24,1.08),(29,1),(56,1),(68,0),(72,0)])
    toque=0.0 if f<28 or f>54 else .5-.5*math.cos(2*math.pi*(f-28)/9)
    rot={'spine':local('spine',M_([(Y,-3*kh)])),'chest':local('chest',M_([(Y,-4*kh),(Z,4*kh)]))}
    rot.update(cabeca([(Y,9*kh),(X,-6*kh)],.35))
    for s,sg in(('L',1),('R',-1)):
        rot.update(braco_alvo(s,rumo(s,(sg*.26-.07,-.20,.66),max(0,kh)*(1 if s=='R' else .8)),(sg*.9,.5,-.3),torcao=-sg*15*max(0,kh)));rot.update(dedos(s,15))
    rot.update(mist(REP,CAUDA_MAO(toque,AB*(1-ease(k)))[0],k,.35))
    loc={'hips':(-.012*kh,0,-.015*max(0,kh))}
    o=seg(f,[(0,(0,0)),(10,(.3,.3)),(34,(-.25,.35)),(56,(0,0))]);loc.update(olhos(o,seg(f,[(0,(0,0)),(12,(.3,.3)),(40,(-.35,.1)),(56,(0,0))])))
    chave(f,rot,loc,estavel=.85)
rig.animation_data.action=bpy.data.actions['T_Defesa']
bpy.ops.wm.save_as_mainfile(filepath=A[0])
print('OK',[a.name for a in bpy.data.actions if a.name.startswith('T_')])
