"""Animações do V9-O (mídia social), pela lista do Caio: Andar, Correr, Agachar, Acenar, Dúvida, Pensando, Apontar e Mostrar.

  blender -b V9-O/kumo_v9_O.blend --python src/animacoes_v9o.py -- <saida.blend>

Cria as ações O_Andar, O_Correr, O_Agachar, O_Acenar, O_Duvida, O_Pensando, O_Apontar e O_Mostrar, sem tocar nas
outras. Chave em todo quadro (24 qps), no lugar (o post move a câmera, não o personagem).

Regras usadas (estudos-animacao/03-GESTOS.md, 02-TEMPO.md, skill animacao-blender):
- olhos 2 quadros antes da cabeça; piscada = a ação Piscar (sem mexer nas pálpebras);
- preparação, passar do ponto e assentar; nada linear (entra e sai devagar);
- o pulso lidera e a mão chega 2 quadros depois; os dois lados nunca iguais ao mesmo tempo;
- braço nunca acima de ~120° nem atravessando a cabeça; braço curto: gestos ao lado ou à frente do corpo;
- andar: sempre um pé no chão, 12 quadros por passo; correr: 8 por passo, com quadros no ar;
- pé no chão anda para trás em velocidade constante (esteira), então não escorrega.
Os braços vão por alvo (IK de dois ossos com o cotovelo no plano certo), para o cotovelo dobrar só no eixo dele.
"""
import bpy, sys, math
from mathutils import Vector, Matrix, Quaternion

SAIDA = sys.argv[sys.argv.index('--') + 1:][0]
sc = bpy.context.scene; sc.render.fps = 24
rig = bpy.data.objects['Kumo_Rig']; pb = rig.pose.bones; B = rig.data.bones
CAUDA = [f'tail_{i:02d}' for i in range(1, 27)]
PALP = [n.name for n in pb if n.name.startswith('palpebra')]
DEDOS = [n.name for n in pb if n.name.startswith(('dedo', 'polegar'))]
X, Y, Z = Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1))
OSSOS = ['root', 'hips', 'spine', 'chest', 'neck', 'MCH_cabeca_mundo', 'controle_olhos', 'controle_olhar', 'jaw',
         'shoulder.L', 'shoulder.R', 'upper_arm.L', 'upper_arm.R', 'forearm.L', 'forearm.R', 'hand.L', 'hand.R',
         'pe_ik.L', 'pe_ik.R'] + CAUDA + PALP + DEDOS

# ------------------------------------------------------------------ utilidades de pose (espaço do corpo em repouso)
def R3(n): return B[n].matrix_local.to_3x3()
def M_(giros):
    M = Matrix.Identity(3)
    for e, g in giros: M = Matrix.Rotation(math.radians(g), 3, e) @ M
    return M
def local(n, M, Mpai=None):
    """giro absoluto M (espaço do corpo, sobre o repouso) -> quatérnio local do osso, descontando o giro do pai."""
    Mp = Mpai if Mpai is not None else Matrix.Identity(3)
    return (R3(n).inverted() @ Mp.inverted() @ M @ R3(n)).to_quaternion()
def loc_mundo(n, v): return R3(n).inverted() @ Vector(v)
def ease(u): u = max(0.0, min(1.0, u)); return u * u * (3 - 2 * u)
def lerp(a, b, u): return a + (b - a) * u

def chaves(f, tab):
    """tab: lista de (quadro, valor) em ordem; interpola com entrada e saída suaves; valores podem ser números ou tuplas."""
    if f <= tab[0][0]: return tab[0][1]
    for (fa, va), (fb, vb) in zip(tab, tab[1:]):
        if fa <= f <= fb:
            u = ease((f - fa) / (fb - fa))
            return tuple(lerp(a, b, u) for a, b in zip(va, vb)) if isinstance(va, tuple) else lerp(va, vb, u)
    return tab[-1][1]

# poses tiradas das ações que já existem
def amostra(acao, osso, f):
    rig.animation_data_create(); rig.animation_data.action = bpy.data.actions[acao]
    rig.animation_data.action_slot = bpy.data.actions[acao].slots[0]; sc.frame_set(f)
    q = pb[osso].rotation_quaternion.copy(); rig.animation_data.action = None; return q
BOCA = max((amostra('Boca_Abrir', 'jaw', f) for f in range(1, 27)), key=lambda q: q.angle)
PISCA = {}
rig.animation_data.action = bpy.data.actions['Piscar']; rig.animation_data.action_slot = bpy.data.actions['Piscar'].slots[0]
for f in range(1, 8):
    sc.frame_set(f); PISCA[f] = {n: (pb[n].location.copy(), pb[n].rotation_quaternion.copy()) for n in PALP}
rig.animation_data.action = None

# ------------------------------------------------------------------ braço por alvo
def _dir(n): return (B[n].tail_local - B[n].head_local).normalized()
ARM = {}
for s in 'LR':
    u0, f0 = _dir(f'upper_arm.{s}'), _dir(f'forearm.{s}')
    h0 = R3(f'forearm.{s}') @ X                           # eixo da dobra do cotovelo (X local do antebraço)
    sinal = 1 if h0.cross(f0).dot(Vector((0, -1, 0))) > 0 else -1   # giro + no X dobra o antebraço para a frente
    ARM[s] = dict(S=B[f'upper_arm.{s}'].head_local.copy(), a=B[f'upper_arm.{s}'].length, b=B[f'forearm.{s}'].length,
                  u0=u0, f0=f0, h0=h0, sinal=sinal, ombro=B[f'shoulder.{s}'].head_local.copy())
MAO0 = {s: B[f'hand.{s}'].head_local.copy() for s in 'LR'}
for s in 'LR':   # para onde aponta o cotovelo em repouso (perto do repouso o polo vira este, e a pose bate com o repouso)
    S_, E_, T_ = ARM[s]['S'], B[f'forearm.{s}'].head_local, MAO0[s]; u_ = (T_ - S_).normalized()
    ARM[s]['polo0'] = ((E_ - S_) - u_ * (E_ - S_).dot(u_)).normalized()

def braco_alvo(s, alvo, polo, torcao=0.0, pulso=0.0, desvio=0.0, M_ombro=None):
    """alvo: onde fica o pulso (espaço do corpo); polo: para onde aponta o cotovelo; torcao: gira o antebraço (palma);
    pulso: dobra da mão no eixo do cotovelo; desvio: mão para o lado (dedão/mindinho)."""
    A_ = ARM[s]; Mo = M_ombro if M_ombro is not None else Matrix.Identity(3)
    S = A_['ombro'] + Mo @ (A_['S'] - A_['ombro'])
    T = Vector(alvo); d = T - S; L = d.length; a, b = A_['a'], A_['b']
    L = min(L, (a + b) * 0.995); L = max(L, abs(a - b) * 1.05); u = d.normalized()
    ca = (a * a + L * L - b * b) / (2 * a * L); sa = math.sqrt(max(0.0, 1 - ca * ca))
    w = min(1.0, (T - MAO0[s]).length / 0.15)
    p = (A_['polo0'] * (1 - w) + Vector(polo).normalized() * w).normalized(); n = (p - u * p.dot(u)).normalized()
    E = S + a * (ca * u + sa * n); Tn = S + u * L
    du, df = (E - S).normalized(), (Tn - E).normalized()
    # braço: leva u0 a du; depois gira em volta de du até o eixo do cotovelo (X do antebraço) ficar perpendicular a df,
    # para o antebraço chegar a df girando só no X dele (dobra pura, sem torcer a junta)
    u0 = Mo @ A_['u0']; Mmin = u0.rotation_difference(du).to_matrix() @ Mo
    h1 = Mmin @ A_['h0']; c = h1.dot(du); hp = h1 - du * c
    dfp = df - du * df.dot(du); melhor = None
    if hp.length > 1e-6 and dfp.length > 1e-6:
        cosv = max(-1.0, min(1.0, -c * du.dot(df) / (hp.length * dfp.length)))
        base = math.atan2(du.dot(hp.cross(dfp)), hp.dot(dfp))
        for phi in (base + math.acos(cosv), base - math.acos(cosv)):
            Mu_ = Matrix.Rotation(phi, 3, du) @ Mmin; hx_ = Mu_ @ A_['h0']; f1 = Mu_ @ A_['f0']
            th = math.atan2(f1.cross(df).dot(hx_), f1.dot(df))
            ph = math.atan2(math.sin(phi), math.cos(phi)); dif = ph - A_.get('phi_sol', 0.0)
            dif = abs(math.atan2(math.sin(dif), math.cos(dif)))
            # entre as duas soluções: a mais perto da do quadro anterior (sem estalo), com o cotovelo dobrando para o lado certo
            nota = dif + (10.0 if th * A_['sinal'] < math.radians(-15) else 0.0)
            if melhor is None or nota < melhor[0]: melhor = (nota, Mu_, hx_, th, ph)
        A_['phi_sol'] = melhor[4]
    # braço quase reto (perto do repouso): a conta acima fica instável e torce o braço à toa; ali o giro entra aos poucos
    wb = 1.0
    if melhor is None:
        Mu = Mmin
    else:   # e no máximo 15° de torção por quadro (sem estalo)
        alvo_phi = melhor[4] * wb; ant = A_.get('phi_ant', 0.0)
        ph = ant + max(-math.radians(15), min(math.radians(15), alvo_phi - ant)); A_['phi_ant'] = ph
        Mu = Matrix.Rotation(ph, 3, du) @ Mmin
    Mf = (Mu @ A_['f0']).rotation_difference(df).to_matrix() @ Mu

    Mf = Matrix.Rotation(math.radians(torcao), 3, df) @ Mf
    hx = Mf @ A_['h0']; hz = df.cross(hx).normalized()
    Mh = Matrix.Rotation(math.radians(desvio), 3, hz) @ Matrix.Rotation(math.radians(pulso), 3, hx) @ Mf
    return {f'upper_arm.{s}': local(f'upper_arm.{s}', Mu, Mo), f'forearm.{s}': local(f'forearm.{s}', Mf, Mu),
            f'hand.{s}': local(f'hand.{s}', Mh, Mf)}

def dedos(s, fecha=0.0, indicador=None, polegar=None, abre=0.0):
    out = {}
    for n in DEDOS:
        if not n.endswith('.' + s): continue
        g = fecha
        if n.startswith('dedo1') and indicador is not None: g = indicador
        if n.startswith('polegar') and polegar is not None: g = polegar
        q = Quaternion((1, 0, 0), math.radians(g))
        if abre and n.endswith(('1.' + s,)) and not n.startswith('polegar'):   # leque: dedos se afastam
            k = {'dedo1': -1, 'dedo2': 0, 'dedo3': 1}[n[:5]]; q = Quaternion((0, 0, 1), math.radians(abre * k)) @ q
        out[n] = q
    return out

# cauda: a aprovada, sem mudança nenhuma (pedido do Caio em 17/12: "Não mecha na cauda"). As chaves de cauda
# de cada O_ são lidas quadro a quadro da ação aprovada correspondente (onda base + mola de cauda_secundaria.py).
# Ação mais longa que a fonte: a fonte é um ciclo e continua dando voltas; a fonte não-ciclo (Apontar) é esticada.
CAUDA_FONTE = {'O_Andar': 'Caminhar', 'O_Correr': 'Correr', 'O_Acenar': 'Acenar', 'O_Apontar': 'Apontar',
               'O_Agachar': 'Parado', 'O_Duvida': 'Parado', 'O_Pensando': 'Parado', 'O_Mostrar': 'Parado'}
_CAUDA = {}
def cauda_aprovada(nome, f, T):
    fonte = CAUDA_FONTE[nome]; ac = bpy.data.actions[fonte]
    if fonte not in _CAUDA:
        a0, a1 = (int(round(x)) for x in ac.frame_range)
        ad = rig.animation_data; atual, slot = ad.action, ad.action_slot      # a ação O_ sendo gravada volta depois
        ad.action = ac; ad.action_slot = ac.slots[0]
        tab = {}
        for g in range(a0, a1 + 1):
            sc.frame_set(g); tab[g] = {n: pb[n].rotation_quaternion.copy() for n in CAUDA}
        ad.action = atual
        if atual is not None and slot is not None: ad.action_slot = slot
        _CAUDA[fonte] = (a0, a1, tab)
    a0, a1, tab = _CAUDA[fonte]; L = a1 - a0
    if fonte == 'Apontar': g = a0 + round(f * L / T)
    else: g = a0 + (f % L if L else 0)
    return {n: q.copy() for n, q in tab[min(max(g, a0), a1)].items()}

def cabeca(giros, neck=0.5):
    """vira a cabeça pelo MCH_cabeca_mundo (a cabeça estável segue ele) e o pescoço acompanha um pouco."""
    return {'MCH_cabeca_mundo': local('MCH_cabeca_mundo', M_(giros)),
            'neck': local('neck', M_([(e, g * neck) for e, g in giros]))}

def zera():
    for n in OSSOS:
        p = pb[n]; p.rotation_mode = 'QUATERNION'; p.rotation_quaternion = (1, 0, 0, 0); p.location = (0, 0, 0)

def chave(f, rot=None, loc=None, estavel=0.8, apertar=0.0, boca=0.0, piscar=0, olhar=(0.0, 0.0)):
    zera()
    for n, q in (rot or {}).items(): pb[n].rotation_quaternion = q
    for n, v in (loc or {}).items(): pb[n].location = loc_mundo(n, v)
    apertar = max(0.0, apertar); pb['controle_olhos'].location = (apertar, apertar, 0)
    pb['controle_olhar'].location = (olhar[0], olhar[1], 0)
    pb['jaw'].rotation_quaternion = Quaternion().slerp(BOCA, max(0.0, min(1.0, boca)))
    if piscar:
        for n, (l_, q_) in PISCA[piscar].items(): pb[n].location = l_; pb[n].rotation_quaternion = q_
    rig['cabeca_estavel'] = estavel
    for n in OSSOS:
        pb[n].keyframe_insert('location', frame=f, group=n); pb[n].keyframe_insert('rotation_quaternion', frame=f, group=n)
    rig.keyframe_insert('["cabeca_estavel"]', frame=f)

def nova_acao(nome, ini, fim, loop=False):
    for s_ in 'LR': ARM[s_]['phi_ant'] = 0.0; ARM[s_]['phi_sol'] = 0.0
    a = bpy.data.actions.get(nome)
    if a: bpy.data.actions.remove(a)
    a = bpy.data.actions.new(nome); a.use_fake_user = True; a['loop'] = loop; a['versao'] = 'V9-O'
    rig.animation_data_create(); rig.animation_data.action = a
    a.use_frame_range = True; a.frame_start = ini; a.frame_end = fim
    return a

def ciclo(a_):
    for cb in [cb for l in a_.layers for st in l.strips for cb in st.channelbags]:
        for fc in cb.fcurves:
            if not any(m.type == 'CYCLES' for m in fc.modifiers): fc.modifiers.new('CYCLES')

def piscada(f, f0):   # quadros da ação Piscar (1 aberto, 2-3 fechando, 4 fechado, 5-7 abrindo)
    k = f - f0 + 1
    return k if 1 <= k <= 7 else 0

def atraso(fun, f, q=2):
    """o mesmo valor q quadros antes (o que vem atrás chega depois)."""
    return fun(f - q)

PE0 = {s: B[f'pe_ik.{s}'].head_local.copy() for s in 'LR'}
QUAD0 = B['hips'].head_local.copy()

# ================================================================== O_Andar (loop 24: 12 quadros por passo)
def passo(f, T, apoio, passo_m, altura, fase):
    """posição do pé (y, z) e giro: no chão vai para trás em velocidade constante; no ar volta num arco."""
    t = ((f + fase) % T) / T; ap = apoio / T
    if t < ap:   # no chão: de -L/2 (frente) a +L/2 (trás)
        u = t / ap; return (-passo_m / 2 + passo_m * u, 0.0, 0.0, True)
    u = (t - ap) / (1 - ap); e = ease(u)
    y = passo_m / 2 - passo_m * e; z = altura * math.sin(math.pi * u) ** 1.2
    # antes de pousar a ponta sobe (o calcanhar chega primeiro); com o sinal trocado a ponta descia 9 mm no chão
    giro = 18 * math.sin(math.pi * min(1, u * 1.6)) * (1 - u) + 8 * math.sin(math.pi * max(0, u - 0.6) / 0.4)
    return (y, z, giro, False)

def locomocao(nome, T, apoio, passo_m, altura, desce, sobe, incl, bracos, cot, cauda_l, estavel, voo=False):
    nova_acao(nome, 0, T, loop=True)
    for f in range(0, T + 1):
        P = {s: passo(f, T, apoio, passo_m, altura, 0 if s == 'L' else T // 2) for s in 'LR'}
        u = f / T; w = math.sin(2 * math.pi * u)                    # + quando o pé esquerdo vai à frente
        # quadril: desce logo depois do contato, sobe na passagem (2 vezes por ciclo)
        fase_q = 2 * math.pi * (2 * u) - 2 * math.pi * (3 / (T / 2)) * 0.5
        dz = -desce * max(0, math.cos(fase_q)) + sobe * max(0, -math.cos(fase_q))
        if voo: dz = -desce * max(0, math.cos(fase_q)) ** 1.5 + sobe * max(0, -math.cos(fase_q))
        else: dz -= 0.014                                             # joelho macio: a perna quase reta não alcança o pé na frente e atrás
        dx = 0.012 * math.sin(2 * math.pi * u + 0.6)                  # peso para o pé de apoio
        loc = {'hips': (dx, 0, dz)}
        for s in 'LR':
            y, z, g, _ = P[s]; loc[f'pe_ik.{s}'] = (0, y, z)
        giro_q = 6 * w; rol = 3 * math.sin(2 * math.pi * u + 0.6)
        rot = {'hips': local('hips', M_([(Z, giro_q), (Y, -rol)])),
               'spine': local('spine', M_([(X, incl * 0.5), (Z, -giro_q * 0.6)])),
               'chest': local('chest', M_([(X, incl * 0.5), (Z, -giro_q * 0.9), (Y, rol * 0.5)]))}
        for s in 'LR':
            rot[f'pe_ik.{s}'] = local(f'pe_ik.{s}', M_([(X, -P[s][2])]))
        rot.update(cabeca([(X, -incl * 0.6 + 1.5 * math.sin(4 * math.pi * (u - 0.08))), (Z, -giro_q * 0.3)], neck=0.4))
        # braços: oposto à perna, o antebraço chega 2 quadros depois
        for s, sg in (('L', -1), ('R', 1)):
            ww = math.sin(2 * math.pi * (f / T)) * (1 if s == 'R' else -1)    # braço direito vai à frente com a perna esquerda
            ww2 = math.sin(2 * math.pi * ((f - 2) / T)) * (1 if s == 'R' else -1)
            M0 = M_([(X, -bracos * ww), (Y, sg * 6)])
            Mf = M_([(X, -bracos * ww2 - cot - 6 * max(0, ww2)), (Y, sg * 6)])
            rot[f'upper_arm.{s}'] = local(f'upper_arm.{s}', M0)
            rot[f'forearm.{s}'] = local(f'forearm.{s}', Mf, M0)
            rot[f'hand.{s}'] = local(f'hand.{s}', M_([(X, -bracos * math.sin(2 * math.pi * ((f - 4) / T)) * (1 if s == 'R' else -1) - cot)]) , Mf)
            rot.update(dedos(s, 18))
        rot.update(cauda_aprovada(nome, f, T))
        chave(f, rot, loc, estavel=estavel, piscar=piscada(f, 14) if not voo else 0, olhar=(0.0, 0.05))
    ciclo(bpy.data.actions[nome])

locomocao('O_Andar', 24, 15, 0.17, 0.05, 0.03, 0.0, 4, 16, 14, 10, 0.75)
locomocao('O_Correr', 16, 6, 0.30, 0.09, 0.05, 0.0, 12, 34, 70, 16, 0.85, voo=True)

# Medidas do corpo (repouso, metros): ombro direito (-0.30, 0.05, 0.97); cabeça de z 1.1 a 1.96, de x -0.555 a 0.42,
# focinho até y -0.52. Braço inteiro 0.41. Mão acima de z 1.2 só fica fora da cabeça com x < -0.57 (ou > 0.44).
def rumo(s, P, k, bojo=0.06):
    """alvo do pulso: do repouso até P conforme k (k > 1 passa do ponto). k < 0 é a preparação: a mão vai um pouco
    para fora, para trás e para cima, nunca para dentro do quadril. No caminho a mão faz um arco para fora (bojo),
    para não raspar no quadril nem na barriga."""
    fora = Vector((1.0 if s == 'L' else -1.0, -0.4, 0.0)).normalized()
    if k < 0: return MAO0[s] + Vector((0.035 if s == 'L' else -0.035, 0.04, 0.02)) * (-k / 0.15)
    return MAO0[s] + (Vector(P) - MAO0[s]) * k + fora * bojo * math.sin(math.pi * min(1.0, k))

# ================================================================== O_Agachar (48): prepara, desce, passa, assenta, segura, sobe
T = 48; nova_acao('O_Agachar', 0, T)
# profundidade medida no Idle_crouching do KinemIQ passado para o Kumo: quadril a 0,225 m do chão (desce 0,225)
# quanto o quadril desce no fundo. Era 0,215; com a cauda aprovada (que não se mexe para o agachar) a base da
# cauda entrava 27 mm no chão. Com 0,185 ela fica rente ao chão, e o resto do corpo também (medido).
FUNDO = 0.185
DESCE = [(f_, v_ * FUNDO / 0.215) for f_, v_ in
         [(0, 0.0), (4, 0.010), (14, -0.228), (19, -0.213), (31, -0.215), (40, 0.010), (44, -0.004), (48, 0.0)]]
INCL = [(0, 0.0), (4, -4.0), (13, 40.0), (18, 34.0), (31, 35.0), (40, -4.0), (44, 1.0), (48, 0.0)]
for f in range(0, T + 1):
    dz = chaves(f, DESCE); inc = chaves(f, INCL); k = max(0.0, -dz / FUNDO)
    resp = 0.004 * math.sin(2 * math.pi * f / 16) * (1 if 17 <= f <= 31 else 0)
    cab_inc = chaves(f - 2, INCL)                                   # cabeça chega 2 quadros depois do tronco
    rot = {'spine': local('spine', M_([(X, inc * 0.45)])), 'chest': local('chest', M_([(X, inc * 0.45), (Y, 2 * k)]))}
    k2 = max(0.0, -chaves(f - 2, DESCE) / FUNDO)
    rot.update(cabeca([(X, -cab_inc * 0.8 + 8 * k2), (Y, 4 * k2)], neck=0.3))
    for s, sg, q in (('L', 1, 2), ('R', -1, 3)):                    # braços à frente para equilibrar, um atrás do outro
        lag = max(0.0, -chaves(f - q, DESCE) / FUNDO)
        alvo = rumo(s, (sg * 0.34 - 0.07, -0.40, 0.70), lag)
        rot.update(braco_alvo(s, alvo, (sg * 0.7, 0.5, -0.5), torcao=-sg * 25 * lag, pulso=12 * lag))
        rot.update(dedos(s, 15 + 25 * lag))
    rot.update(cauda_aprovada('O_Agachar', f, T))
    olh = -0.5 * chaves(f, INCL) / 34                              # olhos com o tronco: 2 quadros antes da cabeça
    chave(f, rot, {'hips': (0, 0.04 * k, dz + resp)}, estavel=0.8, apertar=0.08 * k, olhar=(0.0, olh),
          piscar=piscada(f, 38))

# ================================================================== O_Acenar (loop 48): braço direito para fora, mão atrasada
T = 48; nova_acao('O_Acenar', 0, T, loop=True)
COT = Vector((-0.50, -0.06, 1.00))                                  # cotovelo para fora, na altura do ombro
for f in list(range(-T, 0)) + list(range(0, T + 1)):                # um ciclo de aquecimento: a torção já chega pronta ao quadro 0
    u = f / T
    a = 18 * math.sin(2 * math.pi * 3 * u)                          # 3 acenos por ciclo
    a_atras = 18 * math.sin(2 * math.pi * 3 * (f - 2) / T)
    ang = math.radians(38 + a)                                      # antebraço inclinado para fora, indo e voltando
    alvo = COT + 0.185 * Vector((-math.sin(ang), -0.12, math.cos(ang))).normalized()
    rot = braco_alvo('R', alvo, (-0.2, 0.3, -1.0), torcao=-55, desvio=(a - a_atras) * 1.2)
    rot.update(dedos('R', 4, polegar=-8, abre=8))
    sway = math.sin(2 * math.pi * u)
    rot.update({'spine': local('spine', M_([(Y, 3)])), 'chest': local('chest', M_([(Y, 5 + 1.5 * sway), (Z, -6)]))})
    rot.update(braco_alvo('L', rumo('L', (0.40, -0.08, 0.64), 1), (0.6, 0.8, -0.3), torcao=10))
    rot.update(dedos('L', 22))
    rot.update(cabeca([(Y, -8 + 2 * math.sin(2 * math.pi * (u - 2 / T))), (Z, -7), (X, -4)]))
    rot.update(cauda_aprovada('O_Acenar', f, T))
    if f < 0: continue
    chave(f, rot, {'hips': (0.012, 0, -0.008)}, estavel=0.85, apertar=0.18, boca=0.3, piscar=piscada(f, 30),
          olhar=(-0.15, 0.1 + 0.05 * math.sin(2 * math.pi * u)))
ciclo(bpy.data.actions['O_Acenar'])

# ================================================================== O_Duvida (48): dá de ombros, palmas para cima, cabeça inclinada
T = 48; nova_acao('O_Duvida', 0, T)
K = [(0, 0.0), (5, -0.12), (13, 1.08), (17, 1.0), (34, 0.97), (44, 0.0), (48, 0.0)]   # prepara (desce), sobe, passa, assenta, solta
for f in range(0, T + 1):
    kR = chaves(f, K); kL = chaves(f - 2, K); kc = chaves(f - 2, K)    # esquerdo e cabeça 2 quadros depois
    resp = 0.012 * math.sin(2 * math.pi * (f - 17) / 17) if 17 <= f <= 34 else 0.0
    rot = {'spine': local('spine', M_([(Y, -4 * kR)])), 'chest': local('chest', M_([(Y, -6 * kR), (Z, 5 * kR), (X, -3 * kR)]))}
    for s, sg, k_, sobe, P in (('R', -1, kR, 28, (-0.56, -0.15, 0.88)), ('L', 1, kL, 21, (0.40, -0.15, 0.82))):
        Mo = M_([(Y, -sg * sobe * k_)])
        rot[f'shoulder.{s}'] = local(f'shoulder.{s}', Mo)
        alvo = rumo(s, P, k_) + Vector((0, 0, 0.3 * resp))
        rot.update(braco_alvo(s, alvo, (sg * 0.6, 0.6, -0.5), torcao=-60 * k_, pulso=-20 * k_, M_ombro=Mo))
        rot.update(dedos(s, 8, polegar=-15 * k_, abre=10 * k_))
    rot.update(cabeca([(Y, 17 * kc), (Z, 7 * kc), (X, -6 * kc)]))
    rot.update(cauda_aprovada('O_Duvida', f, T))
    olh = 0.45 * kR                                                  # olhos com o corpo: 2 quadros antes da cabeça
    chave(f, rot, {'hips': (-0.012 * kR, 0, -0.006 * kR)}, estavel=0.85, apertar=0.15 * kR, boca=0.12 * kR,
          piscar=piscada(f, 20), olhar=(0.25 * olh, olh))

# ================================================================== O_Pensando (60): olha para cima, mão na lateral do focinho, segura
T = 60; nova_acao('O_Pensando', 0, T)
K = [(0, 0.0), (6, -0.08), (16, 1.03), (20, 1.0), (60, 1.0)]
for f in range(0, T + 1):
    k = chaves(f, K); kc = chaves(f - 2, K); kL = chaves(f - 3, K)
    toque = max(0, math.sin(2 * math.pi * (f - 28) / 6)) * 22 if 28 <= f <= 46 else 0.0   # o indicador bate 3 vezes
    lado = chaves(f, [(0, 0.0), (33, 0.0), (36, 0.5), (42, 0.5), (45, 0.0), (60, 0.0)])  # olhar desvia de lado e volta
    rot = {'spine': local('spine', M_([(Y, 3 * k), (X, 3 * k)])), 'chest': local('chest', M_([(Y, 4 * k), (Z, -6 * k)]))}
    rot.update(braco_alvo('R', rumo('R', (-0.36, -0.28, 1.08), k), (-0.5, 0.2, -0.9), torcao=-45 * k, pulso=30 * k))
    rot.update(dedos('R', 60 * k, indicador=8 * k + toque, polegar=20 * k))
    # braço esquerdo solto, um pouco à frente (braço curto não cruza a barriga sem passar do limite do ombro)
    rot.update(braco_alvo('L', rumo('L', (0.30, -0.16, 0.68), kL), (0.7, 0.5, -0.5), torcao=15 * kL, pulso=-8 * kL))
    rot.update(dedos('L', 30 * kL))
    rot.update(cabeca([(Y, -8 * kc), (X, 6 * kc + 2 * math.sin(2 * math.pi * f / 30) * (1 if f > 20 else 0)), (Z, 8 * kc)]))
    rot.update(cauda_aprovada('O_Pensando', f, T))
    chave(f, rot, {'hips': (0.008 * k, 0, -0.004 * k)}, estavel=0.85, apertar=0.22 * k, boca=0.0,
          piscar=piscada(f, 24), olhar=(-0.35 * k + lado, 0.7 * k))

# ================================================================== O_Apontar (36): olha, prepara, aponta, passa, assenta
T = 36; nova_acao('O_Apontar', 0, T)
K = [(0, 0.0), (6, -0.18), (12, 1.10), (16, 1.0), (36, 1.0)]
for f in range(0, T + 1):
    k = chaves(f, K); kc = chaves(f - 2, K); kL = chaves(f - 3, K)
    rot = braco_alvo('R', rumo('R', (-0.64, -0.30, 1.04), k), (-0.6, 0.5, -0.6), torcao=-15 * max(0, k), pulso=-5 * max(0, k))
    rot.update(dedos('R', 85 * min(1, abs(k)), indicador=0, polegar=35 * min(1, abs(k))))
    rot.update({'spine': local('spine', M_([(X, 3 * k)])), 'chest': local('chest', M_([(Z, -12 * k), (X, 3 * k)]))})
    rot.update(braco_alvo('L', rumo('L', (0.37, -0.03, 0.64), kL), (0.6, 0.8, -0.3), torcao=10 * kL))
    rot.update(dedos('L', 25))
    rot.update(cabeca([(Z, -16 * kc), (X, 3 * kc), (Y, -4 * kc)]))
    rot.update(cauda_aprovada('O_Apontar', f, T))
    chave(f, rot, {'hips': (0.012 * k, 0, -0.008 * k)}, estavel=0.85, apertar=0.12 * k, boca=0.15 * k,
          piscar=piscada(f, 22), olhar=(-0.55 * k, 0.05))

# ================================================================== O_Mostrar (44): mão aberta apresentando ao lado
T = 44; nova_acao('O_Mostrar', 0, T)
K = [(0, 0.0), (5, -0.12), (12, 1.08), (16, 1.0), (44, 1.0)]
OLHA = [(0, 0.0), (6, 1.0), (24, 1.0), (30, 0.0), (44, 0.0)]          # olha para a mão e volta para a câmera
for f in range(0, T + 1):
    k = chaves(f, K); kL = chaves(f - 3, K)
    olhar_mao = chaves(f, OLHA); cab_mao = chaves(f - 2, OLHA)
    rot = braco_alvo('L', rumo('L', (0.39, -0.22, 0.91), k), (0.9, 0.4, -0.4), torcao=-50 * max(0, k), pulso=-20 * max(0, k),
                     desvio=-10 * max(0, k))
    rot.update(dedos('L', 4, polegar=-20 * max(0, k), abre=12 * max(0, k)))
    rot.update({'spine': local('spine', M_([(Y, -3 * k)])), 'chest': local('chest', M_([(Z, 10 * k), (Y, -4 * k)]))})
    rot.update(braco_alvo('R', rumo('R', (-0.52, 0.06, 0.65), kL), (-0.6, 0.8, -0.3), torcao=-10 * kL))
    rot.update(dedos('R', 22))
    rot.update(cabeca([(Z, 18 * cab_mao + 4 * k), (Y, 6 * k), (X, -3 * k)]))
    rot.update(cauda_aprovada('O_Mostrar', f, T))
    chave(f, rot, {'hips': (-0.012 * k, 0, -0.006 * k)}, estavel=0.85, apertar=0.15 * k, boca=0.35 * k,
          piscar=piscada(f, 30), olhar=(0.6 * olhar_mao, 0.0))

rig.animation_data.action = None; zera(); rig['cabeca_estavel'] = 0.8; sc.frame_set(0)
# ================================================================== limites das juntas do braço
# O esqueleto do V9-O foi refeito (cotovelo e punho no meio do braço, src/esqueleto_v9o.py): os mesmos gestos
# dão outros ângulos locais e os limites antigos cortavam até 68 graus. Cada faixa é alargada só o que os gestos
# O_ usam, mais 5 graus (regra da skill animacao-blender: alargar para caber, nunca estreitar).
LIMB = {p.name: [c for c in p.constraints if c.type == 'LIMIT_ROTATION'][0] for p in pb
        if p.name.startswith(('upper_arm', 'forearm', 'hand.')) and any(c.type == 'LIMIT_ROTATION' for c in p.constraints)}
for c in LIMB.values(): c.mute = True
uso = {n: {k: [0.0, 0.0] for k in 'xyz'} for n in LIMB}
for a_ in [x for x in bpy.data.actions if x.name.startswith('O_')]:
    rig.animation_data.action = a_; rig.animation_data.action_slot = a_.slots[0]
    for f in range(int(a_.frame_range[0]), int(a_.frame_range[1]) + 1):
        sc.frame_set(f)
        for n, c in LIMB.items():
            e = pb[n].matrix_basis.to_euler(c.euler_order if c.euler_order != 'AUTO' else 'XYZ')
            for k, v in zip('xyz', e): uso[n][k][0] = min(uso[n][k][0], v); uso[n][k][1] = max(uso[n][k][1], v)
rig.animation_data.action = None
LIMITES = {}
for n, c in LIMB.items():
    c.mute = False; LIMITES[n] = {}
    for k in 'xyz':
        lo, hi = getattr(c, 'min_' + k), getattr(c, 'max_' + k)
        lo2, hi2 = min(lo, uso[n][k][0] - math.radians(5)), max(hi, uso[n][k][1] + math.radians(5))
        setattr(c, 'min_' + k, lo2); setattr(c, 'max_' + k, hi2)
        if (lo2, hi2) != (lo, hi): LIMITES[n][k] = [round(math.degrees(lo)), round(math.degrees(hi)), round(math.degrees(lo2)), round(math.degrees(hi2))]
print('LIMITES_ALARGADOS', LIMITES)
bpy.ops.wm.save_as_mainfile(filepath=SAIDA)
print('V9O_OK')
