"""Animações rápidas do Kumo v9 (Roblox e posts). 24 quadros por segundo, no lugar (o jogo move o personagem).

  blender -b kumo_v9.blend --python src/animacoes_rapidas.py -- <saida.blend> <relatorio.json>

Referências: v6-dev/movimento/src/animacoes.py (poses no espaço do mundo), blender-agent-studio
(humanoid-motion: fases nomeadas, contatos, conferência numérica), blender-skills/animation (ciclos com emenda
invisível, sem chave de escala), skill animacao-blender do projeto (cabeça atrasa, gestos ao lado do corpo,
braço erguido acima de ~120° some atrás da cabeça, piscada 2-1-3).

Ações novas:
- Parado     48 q (2 s), loop: respiração, peso que balança, cauda e piscada.
- Acenar     48 q (2 s), loop: braço direito aberto ao lado da cabeça, antebraço indo e voltando.
- Comemorar  36 q (1,5 s): agacha, pula com os dois braços em V, pousa.
- Apontar    30 q (1,25 s): aponta para a frente e para o lado com o indicador e segura.
- Cair       24 q (1 s), loop: no ar, braços abertos se debatendo, pernas soltas, cauda para cima.
"""
import bpy, sys, json, math
from mathutils import Vector, Matrix, Quaternion

A = sys.argv[sys.argv.index('--') + 1:]; SAIDA, REL = A[0], A[1]
sc = bpy.context.scene; sc.render.fps = 24
rig = bpy.data.objects['Kumo_Rig']; pb = rig.pose.bones; B = rig.data.bones
CAUDA = [f'tail_{i:02d}' for i in range(1, 27)]
PALP = [n.name for n in pb if n.name.startswith('palpebra')]
DEDOS = [n.name for n in pb if n.name.startswith(('dedo', 'polegar'))]
X, Y, Z = Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1))
REP = {}

def R3(n): return B[n].matrix_local.to_3x3()
def M_(giros):
    M = Matrix.Identity(3)
    for e, g in giros: M = Matrix.Rotation(math.radians(g), 3, e) @ M
    return M
def rot_rel(n, giros, pai=()):
    """giros = giro absoluto do osso no espaço do corpo; pai = giro absoluto do pai (para descontar)."""
    return (R3(n).inverted() @ M_(pai).inverted() @ M_(giros) @ R3(n)).to_quaternion()
def loc_mundo(n, v): return R3(n).inverted() @ Vector(v)

# poses de referência tiradas das ações que já existem
def amostra(acao, osso, f):
    rig.animation_data_create(); rig.animation_data.action = bpy.data.actions[acao]; sc.frame_set(f)
    q = pb[osso].rotation_quaternion.copy(); rig.animation_data.action = None; return q
BOCA = max((amostra('Boca_Abrir', 'jaw', f) for f in range(1, 27)), key=lambda q: q.angle)   # boca toda aberta
PISCA = {}
rig.animation_data.action = bpy.data.actions['Piscar']
for f in range(1, 8):
    sc.frame_set(f); PISCA[f] = {n: (pb[n].location.copy(), pb[n].rotation_quaternion.copy()) for n in PALP}
rig.animation_data.action = None

OSSOS = ['root', 'hips', 'spine', 'chest', 'neck', 'MCH_cabeca_mundo', 'controle_olhos', 'jaw',
         'upper_arm.L', 'upper_arm.R', 'forearm.L', 'forearm.R', 'hand.L', 'hand.R', 'pe_ik.L', 'pe_ik.R'] + CAUDA + PALP + DEDOS
def zera():
    for n in OSSOS:
        p = pb[n]; p.rotation_mode = 'QUATERNION'; p.rotation_quaternion = (1, 0, 0, 0); p.location = (0, 0, 0)

def cauda(f, periodo, lado, cima, fase=0.0, ergue=0.0):
    out = {}
    for i, n in enumerate(CAUDA):
        a = 2 * math.pi * (f / periodo) - i * 0.35 + fase; k = 0.4 + 0.6 * i / len(CAUDA)
        out[n] = Quaternion((0, 0, 1), math.radians(lado * k * math.sin(a))) @ Quaternion((1, 0, 0), math.radians(cima * math.sin(2 * a) + ergue * (1 - i / 26)))
    return out

def braco(s, ombro, cotovelo, mao=(), sinal=None):
    """ombro: giros absolutos do braço; cotovelo: giros absolutos do antebraço; mão idem."""
    return {f'upper_arm.{s}': rot_rel(f'upper_arm.{s}', ombro), f'forearm.{s}': rot_rel(f'forearm.{s}', cotovelo, ombro),
            f'hand.{s}': rot_rel(f'hand.{s}', mao or cotovelo, cotovelo)}

def dedos(s, fecha=0.0, indicador=None, polegar=None):
    """fecha: dobra dos dedos (graus, eixo X local); indicador/polegar: dobra própria."""
    out = {}
    for n in DEDOS:
        if not n.endswith('.' + s): continue
        g = fecha
        if n.startswith('dedo1') and indicador is not None: g = indicador
        if n.startswith('polegar') and polegar is not None: g = polegar
        out[n] = Quaternion((1, 0, 0), math.radians(g))
    return out

def chave(f, rot=None, loc=None, estavel=0.6, apertar=0.0, boca=0.0, piscar=0):
    zera()
    for n, q in (rot or {}).items(): pb[n].rotation_quaternion = q
    for n, v in (loc or {}).items(): pb[n].location = loc_mundo(n, v)
    pb['controle_olhos'].location = (apertar, apertar, 0)
    pb['jaw'].rotation_quaternion = Quaternion().slerp(BOCA, boca)
    if piscar:
        for n, (l_, q_) in PISCA[piscar].items(): pb[n].location = l_; pb[n].rotation_quaternion = q_
    rig['cabeca_estavel'] = estavel
    for n in OSSOS:
        pb[n].keyframe_insert('location', frame=f, group=n); pb[n].keyframe_insert('rotation_quaternion', frame=f, group=n)
    rig.keyframe_insert('["cabeca_estavel"]', frame=f)

def nova_acao(nome, ini, fim):
    a = bpy.data.actions.get(nome)
    if a: bpy.data.actions.remove(a)
    a = bpy.data.actions.new(nome); a.use_fake_user = True
    rig.animation_data_create(); rig.animation_data.action = a
    a.use_frame_range = True; a.frame_start = ini; a.frame_end = fim
    return a

def piscada(f, f0):   # 2 quadros fechando, 1 fechado, 3 abrindo (Piscar tem 7 quadros: 1 aberto .. 4 fechado .. 7 aberto)
    k = f - f0 + 1
    return k if 1 <= k <= 7 else 0

def ciclo(a_):
    for cb in [cb for l in a_.layers for st in l.strips for cb in st.channelbags]:
        for fc in cb.fcurves:
            if not any(m.type == 'CYCLES' for m in fc.modifiers): fc.modifiers.new('CYCLES')

def suave(u): return 0.5 - 0.5 * math.cos(math.pi * max(0, min(1, u)))

# ------------------------------------------------------------ Parado (loop 48)
T = 48; nova_acao('Parado', 0, T)
for f in range(0, T + 1, 2):
    u = f / T; r = math.sin(2 * math.pi * u)                 # respiração: 1 ciclo
    p = math.sin(2 * math.pi * u)                            # peso: vai e volta
    rot = {'spine': rot_rel('spine', [(X, -1.5 * r)]), 'chest': rot_rel('chest', [(X, -2.0 * r), (Y, 1.0 * p)]),
           'neck': rot_rel('neck', [(X, 1.5 * math.sin(2 * math.pi * (u - 0.08)))])}
    rot.update(braco('L', [(Y, -6 - 2 * r), (X, -3)], [(Y, -6 - 2 * r), (X, -10 - 3 * r)]))
    rot.update(braco('R', [(Y, 6 + 2 * r), (X, -3)], [(Y, 6 + 2 * r), (X, -10 - 3 * r)]))
    rot.update(dedos('L', 12)); rot.update(dedos('R', 12)); rot.update(cauda(f, T, 6, 1.5))
    chave(f, rot, {'hips': (0.008 * p, 0, -0.012 + 0.006 * r)}, estavel=0.5, piscar=piscada(f, 30))
ciclo(bpy.data.actions['Parado']); REP['Parado'] = dict(quadros=T, loop=True)

# ------------------------------------------------------------ Acenar (loop 48): braço direito do Kumo (lado -x)
T = 48; nova_acao('Acenar', 0, T)
for f in range(0, T + 1, 2):
    u = f / T; w = math.sin(2 * math.pi * 2 * u)            # 2 balanços por ciclo
    rot = {'spine': rot_rel('spine', [(Y, -3)]), 'chest': rot_rel('chest', [(Y, -4), (Z, -6)]),
           'neck': rot_rel('neck', [(Y, 4 + 2 * w), (X, 3)])}
    ombro = [(Y, 80), (X, 15)]                               # aberto ao lado, um pouco à frente (não passa atrás da cabeça)
    cot = [(Y, 130 + 22 * w), (X, 15)]              # antebraço para cima, indo e voltando
    rot.update(braco('R', ombro, cot, cot[:1] + [(Y, 10 * w)] + cot[1:])); rot.update(dedos('R', 0, polegar=-10))
    rot.update(braco('L', [(Y, -8), (X, -4)], [(Y, -8), (X, -15)])); rot.update(dedos('L', 15))
    rot.update(cauda(f, T, 10, 2))
    chave(f, rot, {'hips': (-0.01, 0, -0.01)}, estavel=0.5, apertar=0.15, boca=0.25, piscar=piscada(f, 34))
ciclo(bpy.data.actions['Acenar']); REP['Acenar'] = dict(quadros=T, loop=True)

# ------------------------------------------------------------ Comemorar (36): agacha, pula com braços em V, pousa
T = 36; nova_acao('Comemorar', 0, T)
FASES = [  # quadro, altura da raiz, quadril, inclinação, braços (abertura lateral), cotovelo, olhos, boca, cauda ergue
    (0, 0.00, 0.000, 0, 8, 12, 0.0, 0.0, 0),
    (5, 0.00, -0.085, 14, -10, 25, 0.3, 0.1, 0),      # preparo: agacha, braços para baixo e para trás
    (8, 0.00, -0.095, 16, -15, 30, 0.35, 0.1, 0),
    (11, 0.08, 0.020, -6, 85, 35, 0.2, 0.8, 8),       # impulso: braços abertos, antebraços para cima (fora da cabeça)
    (15, 0.22, 0.000, -4, 100, 45, 0.25, 1.0, 14),    # topo
    (19, 0.20, 0.000, -2, 100, 45, 0.25, 1.0, 14),
    (23, 0.04, 0.010, 0, 90, 40, 0.2, 0.8, 10),
    (25, 0.00, -0.075, 12, 70, 35, 0.45, 0.5, 4),     # pouso: amortece
    (29, 0.00, -0.040, 6, 45, 25, 0.3, 0.3, 2),
    (36, 0.00, 0.000, 0, 8, 12, 0.0, 0.0, 0)]
for f, raiz, quad, inc, ab, cot, olh, bo, er in FASES:
    rot = {'spine': rot_rel('spine', [(X, inc * 0.6)]), 'chest': rot_rel('chest', [(X, inc * 0.4)]),
           'neck': rot_rel('neck', [(X, -inc * 0.5)])}
    fr = [(X, 10)] if ab < 0 else [(X, -10)]
    rot.update(braco('L', [(Y, -ab)] + fr, [(Y, -ab - cot)] + fr)); rot.update(braco('R', [(Y, ab)] + fr, [(Y, ab + cot)] + fr))
    rot.update(dedos('L', 70 if ab > 60 else 15, polegar=40 if ab > 60 else 0)); rot.update(dedos('R', 70 if ab > 60 else 15, polegar=40 if ab > 60 else 0))
    rot.update(cauda(f, 36, 6, 0, ergue=er))
    pe = (0, 0, max(0.0, raiz - 0.06) * 0.6)
    chave(f, rot, {'root': (0, 0, raiz), 'hips': (0, 0, quad), 'pe_ik.L': pe, 'pe_ik.R': pe}, estavel=0.4, apertar=olh, boca=bo)
REP['Comemorar'] = dict(quadros=T, altura_m=0.22)

# ------------------------------------------------------------ Apontar (30): aponta para a frente com o indicador direito
T = 30; nova_acao('Apontar', 0, T)
for f, k, olh in ((0, 0.0, 0), (6, 0.35, 0.1), (10, 1.08, 0.2), (13, 1.0, 0.2), (30, 1.0, 0.2)):   # 6: preparo, 10: passa um pouco, 13: assenta
    ombro = [(X, -78 * k), (Z, -24 * k), (Y, 10 * k)]
    rot = {'chest': rot_rel('chest', [(Z, -18 * k)]), 'spine': rot_rel('spine', [(X, 3 * k)]), 'neck': rot_rel('neck', [(Z, -5 * k), (X, 4 * k)])}
    rot.update(braco('R', ombro, ombro + [(X, -6 * k)]))
    rot.update(dedos('R', 85 * min(1, k), indicador=0, polegar=35 * min(1, k)))
    rot.update(braco('L', [(Y, -10 * k), (X, 5 * k)], [(Y, -10 * k), (X, -20 * k)])); rot.update(dedos('L', 20))
    rot.update(cauda(f, 30, 4, 0))
    chave(f, rot, {'hips': (0.01 * k, 0, -0.01 * k)}, estavel=0.6, apertar=olh, boca=0.15 * k)
REP['Apontar'] = dict(quadros=T)

# ------------------------------------------------------------ Cair (loop 24)
T = 24; nova_acao('Cair', 0, T)
for f in range(0, T + 1, 2):
    u = f / T; w = math.sin(2 * math.pi * u); w2 = math.sin(2 * math.pi * u + 1.6)
    rot = {'spine': rot_rel('spine', [(X, -6)]), 'chest': rot_rel('chest', [(X, -4)]), 'neck': rot_rel('neck', [(X, 6)])}
    rot.update(braco('L', [(Y, -95 - 15 * w), (X, -10)], [(Y, -125 - 20 * w2), (X, -10)]))
    rot.update(braco('R', [(Y, 95 + 15 * w2), (X, -10)], [(Y, 125 + 20 * w), (X, -10)]))
    rot.update(dedos('L', 0)); rot.update(dedos('R', 0)); rot.update(cauda(f, T, 8, 3, ergue=14))
    chave(f, rot, {'hips': (0, 0, 0.0), 'pe_ik.L': (0, 0.03, 0.08 + 0.02 * w), 'pe_ik.R': (0, -0.02, 0.06 - 0.02 * w)},
          estavel=0.4, apertar=0.0, boca=0.55 + 0.1 * w)
ciclo(bpy.data.actions['Cair']); REP['Cair'] = dict(quadros=T, loop=True)

# ------------------------------------------------------------ conferências
NOVAS = ['Parado', 'Acenar', 'Comemorar', 'Apontar', 'Cair']
def pe_mundo(s): return (rig.matrix_world @ pb[f'foot.{s}'].matrix).translation.copy()
def mao(s): return (rig.matrix_world @ pb[f'hand.{s}'].matrix).translation.copy()
for nome in NOVAS:
    a = bpy.data.actions[nome]; rig.animation_data.action = a; f0, f1 = int(a.frame_start), int(a.frame_end)
    sc.frame_set(f0); p0 = {s: pe_mundo(s) for s in 'LR'}; desl = 0.0; zmin = 9; maos = []
    for f in range(f0, f1 + 1):
        sc.frame_set(f)
        if nome in ('Parado', 'Acenar', 'Apontar'): desl = max(desl, *[(pe_mundo(s) - p0[s]).length for s in 'LR'])
        for n in CAUDA: zmin = min(zmin, (rig.matrix_world @ pb[n].tail).z)
        maos.append([round(v, 3) for v in mao('R')])
    REP[nome].update(pe_deslize_mm=round(desl * 1000, 1), cauda_z_min_m=round(zmin, 3), mao_R_ini_meio=[maos[0], maos[len(maos) // 2]])
    if nome in ('Parado', 'Acenar', 'Cair'):
        sc.frame_set(f0); q0 = [pb[n].rotation_quaternion.copy() for n in OSSOS]; sc.frame_set(f1)
        REP[nome]['loop_fecha'] = all(abs(q0[i].dot(pb[n].rotation_quaternion)) > 0.99999 for i, n in enumerate(OSSOS))
rig.animation_data.action = None; zera(); rig['cabeca_estavel'] = 0.0; sc.frame_set(0)
bpy.ops.wm.save_as_mainfile(filepath=SAIDA)
json.dump(REP, open(REL, 'w'), indent=1, ensure_ascii=False); print('ANIM', json.dumps(REP, ensure_ascii=False))
