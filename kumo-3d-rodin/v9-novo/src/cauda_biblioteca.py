"""Biblioteca da cauda do Kumo: ações que só mexem nos 26 ossos tail_XX.

  blender -b kumo_v9_animacoes.blend --python src/cauda_biblioteca.py -- <saida.blend> <relatorio.json>

Por que só a cauda: no Roblox (e em qualquer motor com camadas de animação) uma ação que só tem chaves na
cauda toca POR CIMA de Andar, Pular, Acenar... sem mexer no corpo. Assim a mesma cauda "alegre" serve em
qualquer movimento.

As formas vêm da Cauda_Curva já aprovada (feita com Spline IK e assada): enrolada (q1), meia (q16),
reta (q28) e gancho (q40). Cada ação mistura essas formas osso a osso (slerp, ou além de 1 para exagerar)
e soma ondas: giro em Z local = para os lados, em X local = para cima e para baixo.
Atraso da raiz para a ponta em tudo: a ponta chega depois (follow-through), nunca todos os ossos juntos.

Ações (quadros a 24 fps):
  Cauda_Repouso   48 loop  enrolada, "respira" (abre 6 a 12%) e balança 3°
  Cauda_Extensao  24       enrolada -> reta, a ponta passa um pouco e volta
  Cauda_Balanco   48 loop  meia, onda lateral da raiz à ponta
  Cauda_Contracao 12       reta -> enrolada em 4 quadros, a ponta enrola primeiro, aperta e assenta
  Cauda_Curiosa   48 loop  erguida em ponto de interrogação (gancho), a ponta sobe e desce devagar
  Cauda_Alegre    24 loop  meia e erguida, abana rápido
  Cauda_Medo      36       enrola apertada e encolhe para baixo do corpo, treme
  Cauda_Irritada  24 loop  quase reta e dura, a ponta dá chicotadas secas
"""
import bpy, sys, json, math
from mathutils import Vector, Quaternion

A = sys.argv[sys.argv.index('--') + 1:]; SAIDA, REL = A[0], A[1]
sc = bpy.context.scene; sc.render.fps = 24
rig = bpy.data.objects['Kumo_Rig']; pb = rig.pose.bones; rig.animation_data_create()
CAUDA = [f'tail_{i:02d}' for i in range(1, 27)]; N = len(CAUDA)
X, Z = Vector((1, 0, 0)), Vector((0, 0, 1))
REP = {}

def zerar():
    for b in pb: b.location = (0, 0, 0); b.rotation_quaternion = (1, 0, 0, 0); b.scale = (1, 1, 1)

def forma(acao, f):
    zerar(); rig.animation_data.action = bpy.data.actions[acao]; sc.frame_set(f)
    q = [pb[n].rotation_quaternion.copy() for n in CAUDA]; rig.animation_data.action = None; zerar(); return q
F = {'enrolada': forma('Cauda_Curva', 1), 'meia': forma('Cauda_Curva', 16), 'reta': forma('Cauda_Curva', 28), 'gancho': forma('Cauda_Curva', 40)}

def pot(q, t):
    a = q.angle
    return Quaternion(q.axis, a * t) if a > 1e-9 else Quaternion()
def mix(a, b, t):                                               # t fora de 0..1 exagera
    r = a.inverted() @ b; return a @ pot(r if r.w >= 0 else -r, t)   # caminho curto: sem isso um osso dava quase a volta inteira (corrigido em 31/12)
def caminho(s, i=None):
    """s: 0 enrolada, 1 meia, 2 reta (abaixo de 0 aperta, acima de 2 passa)."""
    E, M, R = F['enrolada'], F['meia'], F['reta']
    return [mix(E[k], M[k], s) if s <= 1 else mix(M[k], R[k], s - 1) for k in range(N)] if i is None else \
           (mix(E[i], M[i], s) if s <= 1 else mix(M[i], R[i], s - 1))
def suave(u): u = max(0.0, min(1.0, u)); return 0.5 - 0.5 * math.cos(math.pi * u)
def girar(Q, eixo, graus_por_osso):
    return [q @ Quaternion(eixo, math.radians(g)) for q, g in zip(Q, graus_por_osso)]
def onda(f, periodo, amp, atraso=0.3, fase=0.0, peso=lambda i: 0.4 + 0.6 * i / N):
    return [amp * peso(i) * math.sin(2 * math.pi * f / periodo - i * atraso + fase) for i in range(N)]
def faixa(graus, i0, i1):   # graus divididos entre os ossos i0..i1
    return [graus / (i1 - i0 + 1) if i0 <= i < i1 + 1 else 0.0 for i in range(N)]

def aplicar(Q):
    for n, q in zip(CAUDA, Q): pb[n].rotation_quaternion = q
    bpy.context.view_layer.update()
def pontos():
    M = rig.matrix_world
    return [M @ pb[n].head for n in CAUDA] + [M @ pb[CAUDA[-1]].tail]

# sinais medidos no próprio rig: qual giro em X abaixa a cauda e qual giro em Z leva a ponta para a esquerda (+x)
zerar(); aplicar(F['reta']); P0 = pontos()[-1]
aplicar(girar(F['reta'], X, faixa(30, 0, 5))); BAIXO = 1 if pontos()[-1].z < P0.z else -1
aplicar(girar(F['reta'], Z, faixa(30, 0, 5))); ESQ = 1 if pontos()[-1].x > P0.x else -1
REP['sinais'] = dict(baixo_x=BAIXO, esquerda_z=ESQ)

def nova(nome, fim, loop):
    a = bpy.data.actions.get(nome)
    if a: bpy.data.actions.remove(a)
    a = bpy.data.actions.new(nome); a.use_fake_user = True; rig.animation_data.action = a
    a.use_frame_range = True; a.frame_start = 0; a.frame_end = fim; a['loop'] = loop; return a
def chave(f, Q):
    aplicar(Q)
    for n in CAUDA: pb[n].keyframe_insert('rotation_quaternion', frame=f, group=n)
def fechar(a, loop, fim):
    """Quaternions vizinhos no mesmo hemisfério (sem giro de 360° entre chaves) e loop sem emenda."""
    for cb in [cb for l in a.layers for st in l.strips for cb in st.channelbags]:
        por = {}
        for fc in cb.fcurves: por.setdefault(fc.data_path, [None] * 4)[fc.array_index] = fc
        for fcs in por.values():
            n = len(fcs[0].keyframe_points); ant = None
            for k in range(n):
                q = Quaternion([fc.keyframe_points[k].co[1] for fc in fcs])
                if ant is not None and q.dot(ant) < 0: q.negate()
                for j, fc in enumerate(fcs): fc.keyframe_points[k].co[1] = q[j]
                ant = q
            for fc in fcs:
                fc.update()
                if loop: fc.modifiers.new('CYCLES')
    medir(a, fim)
def medir(a, fim):
    zmin, viagem, ant = 9.0, 0.0, None
    for f in range(0, fim + 1):
        sc.frame_set(f); P = pontos(); zmin = min(zmin, min(p.z for p in P))
        if ant is not None: viagem = max(viagem, (P[-1] - ant).length)
        ant = P[-1]
    sc.frame_set(0); P0 = pontos()[-1]; sc.frame_set(fim); P1 = pontos()[-1]
    REP[a.name] = dict(quadros=fim, cauda_z_min_m=round(zmin, 3), ponta_maior_passo_cm=round(viagem * 100, 1),
                       loop_ponta_mm=round((P1 - P0).length * 1000, 1) if a['loop'] else None)

# ------------------------------------------------------------ Repouso (48, loop)
T = 48; a = nova('Cauda_Repouso', T, True)
for f in range(T + 1):
    Q = [caminho(0.09 + 0.03 * math.sin(2 * math.pi * f / T - i * 0.12), i) for i in range(N)]
    chave(f, girar(Q, Z, [ESQ * g for g in onda(f, T, 3, 0.15)]))
fechar(a, True, T)

# ------------------------------------------------------------ Extensão (24): abre, a ponta passa e volta
T = 24; a = nova('Cauda_Extensao', T, False)
def s_ext(t):   # 0 -> 2.12 em 12 quadros, volta a 2 em 18
    return 2.12 * suave(t / 12) if t <= 12 else 2.12 - 0.12 * suave((t - 12) / 6)
for f in range(T + 1):
    chave(f, [caminho(s_ext(f - 3.0 * i / N), i) for i in range(N)])     # a ponta chega 3 quadros depois da raiz
fechar(a, False, T)

# ------------------------------------------------------------ Balanço (48, loop)
T = 48; a = nova('Cauda_Balanco', T, True)
for f in range(T + 1):
    Q = girar(caminho(1.0), Z, [ESQ * g for g in onda(f, T, 14, 0.3)])
    chave(f, girar(Q, X, [BAIXO * g for g in onda(f, T / 2, 2, 0.3, peso=lambda i: 1)]))
fechar(a, True, T)

# ------------------------------------------------------------ Contração (12): a ponta enrola primeiro, aperta, assenta
T = 12; a = nova('Cauda_Contracao', T, False)
def s_con(t):   # 2 -> -0.15 em 4 quadros, assenta em 0 no quadro 9
    return 2 - 2.15 * suave(t / 4) if t <= 4 else -0.15 + 0.15 * suave((t - 4) / 5)
for f in range(T + 1):
    chave(f, [caminho(s_con(f - 2.0 * (N - 1 - i) / N), i) for i in range(N)])
fechar(a, False, T)

# ------------------------------------------------------------ Curiosa (48, loop): ponto de interrogação
T = 48; a = nova('Cauda_Curiosa', T, True)
for f in range(T + 1):
    Q = girar(F['gancho'], X, [-BAIXO * g for g in faixa(28, 0, 5)])                       # erguida: interrogação no ar
    Q = girar(Q, X, [-BAIXO * g for g in onda(f, T, 6, 0.2, peso=lambda i: max(0, (i - 16) / 9))])
    chave(f, girar(Q, Z, [ESQ * g for g in onda(f, T, 4, 0.1, fase=1.0)]))
fechar(a, True, T)

# ------------------------------------------------------------ Alegre (24, loop): erguida, abana rápido
T = 24; a = nova('Cauda_Alegre', T, True)
for f in range(T + 1):
    Q = girar(caminho(1.15), X, [-BAIXO * g for g in faixa(32, 0, 4)])
    Q = girar(Q, Z, [ESQ * g for g in onda(f, T / 2, 18, 0.25)])
    chave(f, girar(Q, X, [-BAIXO * g for g in onda(f, T / 2, 3, 0.25, fase=math.pi / 2, peso=lambda i: 1)]))
fechar(a, True, T)

# ------------------------------------------------------------ Medo (36): aperta e encolhe para baixo, treme
T = 36; a = nova('Cauda_Medo', T, False)
for f in range(T + 1):
    u = suave(f / 6)
    Q = [caminho(-0.3 * suave((f - 2.0 * (N - 1 - i) / N) / 6), i) for i in range(N)]
    Q = girar(Q, X, [BAIXO * g * u for g in faixa(55, 0, 5)])
    treme = [ESQ * g * u for g in onda(f, 4, 2.0, 0.0, peso=lambda i: 1)] if f >= 6 else [0.0] * N
    chave(f, girar(Q, Z, treme))
fechar(a, False, T)

# ------------------------------------------------------------ Irritada (24, loop): dura, a ponta chicoteia
T = 24; a = nova('Cauda_Irritada', T, True)
def chicote(t):   # estalo em 2 quadros, volta em 6, duas vezes por ciclo (lados opostos)
    t = t % T; h = T / 2; sinal = 1 if t < h else -1; t = t % h
    v = suave(t / 2) if t < 2 else 1 - suave((t - 2) / 6)
    return sinal * v
for f in range(T + 1):
    Q = girar(caminho(1.7), X, [-BAIXO * g for g in faixa(16, 0, 4)])
    Q = girar(Q, Z, [ESQ * 30 * chicote(f - 0.25 * (i - 17)) / 9 if i >= 17 else 0.0 for i in range(N)])
    chave(f, girar(Q, X, [-BAIXO * 1.5 * math.sin(2 * math.pi * f / T) for _ in range(N)]))
fechar(a, True, T)

rig.animation_data.action = None; zerar()
bpy.ops.wm.save_as_mainfile(filepath=SAIDA)
json.dump(REP, open(REL, 'w'), indent=1, ensure_ascii=False)
print('CAUDA', json.dumps(REP, ensure_ascii=False))
