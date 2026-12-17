"""Animações humanoides do pacote KinemIQ (CC0, esqueleto Universal da Quaternius) passadas para o Kumo v9.

  blender -b <kumo.blend> --python src/retarget_kinemiq.py -- <pasta_GLB> <saida.blend> <relatorio.json> [Clipe:Nome,...]

Licença dos clipes: CC0 1.0 (domínio público), pode usar e vender sem crédito. Origem: Universal Animation
Library (Quaternius), limpa e exportada pela KinemIQ (kinemiq.itch.io/free-game-animations).

Como funciona (o Kumo tem outra proporção: cabeça grande, pernas e braços curtos):
  - Pose de referência: o 1º quadro de Idle_relaxed (de pé, braços soltos) corresponde ao repouso do Kumo.
  - Tronco (quadril, coluna, peito, pescoço, cabeça): o Kumo copia quanto cada parte GIROU em relação à
    referência, no espaço do mundo.
  - Braços e pernas: o Kumo copia a DIREÇÃO de cada osso, medida no espaço do osso pai e corrigida pela
    diferença de direção na referência (assim os braços do Kumo, que ficam um pouco abertos em repouso,
    continuam abertos quando os do humano estão colados no corpo).
  - Pés: copiam o giro do pé humano no espaço do mundo (ficam retos no chão quando o humano está apoiado), com a
    inclinação limitada a 28 graus do repouso (ver limitar_inclinacao: o pé do Kumo é comprido).
  - Quadril: o deslocamento é escalado pela razão de altura do quadril (Kumo 0,45 m / humano). Nos ciclos
    (andar, correr) tira-se o avanço médio: a animação fica no lugar, como o Roblox espera.
  - Pés: o rig do Kumo usa IK. O tornozelo segue o tornozelo humano em relação ao quadril, escalado como o
    quadril (assim um pé apoiado no humano não escorrega no Kumo); ali vai o pe_ik; o
    polo do joelho é o do repouso girado junto com a coxa; o IK refaz a perna. Os limites de rotação do Kumo (cotovelo, ombro, coluna) continuam
    valendo: um movimento humano que o Kumo não consegue fazer fica no limite.
  - Cabeça estável desligada (a cabeça segue o pescoço do clipe). Dedos e cauda ficam como no repouso;
    a cauda ganha movimento depois com src/cauda_secundaria.py.
"""
import bpy, sys, os, json, math
import numpy as np
from mathutils import Vector, Matrix, Quaternion

A = sys.argv[sys.argv.index('--') + 1:]; PASTA, SAIDA, REL = A[0], A[1], A[2]
# PASTA pode ser uma pasta com um GLB por clipe (KinemIQ) ou um único GLB com vários clipes (Universal Animation
# Library, Quaternius, CC0). Nesse caso os nós do esqueleto têm outros nomes: KQ traduz para os nomes do KinemIQ.
SINGLE = os.path.isfile(PASTA)
KQ = {'pelvis': 'DEF-hips', 'spine_02': 'DEF-spine.002', 'spine_03': 'DEF-spine.003', 'neck_01': 'DEF-neck',
      'Head': 'DEF-head', 'root': 'root'}
for _s, _k in (('l', 'L'), ('r', 'R')):
    KQ.update({f'clavicle_{_s}': f'DEF-shoulder.{_k}', f'upperarm_{_s}': f'DEF-upper_arm.{_k}',
               f'lowerarm_{_s}': f'DEF-forearm.{_k}', f'hand_{_s}': f'DEF-hand.{_k}', f'middle_01_{_s}': f'DEF-f_middle.01.{_k}',
               f'thigh_{_s}': f'DEF-thigh.{_k}', f'calf_{_s}': f'DEF-shin.{_k}', f'foot_{_s}': f'DEF-foot.{_k}',
               f'ball_{_s}': f'DEF-toe.{_k}'})
INV = ({v: k for k, v in KQ.items()} | {k: k for k in KQ}) if SINGLE else {}   # GLB da Quaternius: nomes simples (pelvis, thigh_l) ou DEF- da KinemIQ
REF_CLIPE = 'Idle_Loop' if SINGLE else 'Idle_relaxed'
PADRAO = ('Idle_relaxed:KQ_Parado,Idle_talking:KQ_Conversar,Action_dance:KQ_Dancar,Action_interact:KQ_Mexer,'
          'Hit_to_the_head:KQ_Levar_Golpe,Walk_forwards:KQ_Andar,Run_jog_forwards:KQ_Trotar,'
          'Jump_in_the_air:KQ_No_Ar,Jump_landing:KQ_Pousar,Action_sit_down:KQ_Sentar,Idle_sitting:KQ_Sentado,'
          'Action_stand_up_from_sitting:KQ_Levantar')
CLIPES = [c.split(':') for c in (A[3] if len(A) > 3 else PADRAO).split(',')]
LOOP = ('Idle', 'Walk', 'Run', 'dance', 'Jog', 'Loop')
sc = bpy.context.scene; sc.render.fps = 24
rig = bpy.data.objects['Kumo_Rig']; pb = rig.pose.bones; B = rig.data.bones; rig.animation_data_create()
REP = {}

TRONCO = {'hips': 'pelvis', 'spine': 'spine_02', 'chest': 'spine_03', 'neck': 'neck_01', 'head': 'Head'}
MEMBROS = {}
for s, k in (('l', 'L'), ('r', 'R')):
    MEMBROS.update({f'shoulder.{k}': (f'clavicle_{s}', f'upperarm_{s}'), f'upper_arm.{k}': (f'upperarm_{s}', f'lowerarm_{s}'),
                    f'forearm.{k}': (f'lowerarm_{s}', f'hand_{s}'), f'hand.{k}': (f'hand_{s}', f'middle_01_{s}'),
                    f'thigh.{k}': (f'thigh_{s}', f'calf_{s}'), f'shin.{k}': (f'calf_{s}', f'foot_{s}'), f'foot.{k}': (f'foot_{s}', f'ball_{s}')})
PAI_SRC = {'clavicle': 'spine_03', 'upperarm': 'clavicle', 'lowerarm': 'upperarm', 'hand': 'lowerarm',
           'thigh': 'pelvis', 'calf': 'thigh', 'foot': 'calf'}
def pai_src(n):
    base, _, s = n.rpartition('_'); p = PAI_SRC[base]; return p if p in ('spine_03', 'pelvis') else f'{p}_{s}'
ORDEM = ['hips', 'spine', 'chest', 'neck', 'head', 'shoulder.L', 'upper_arm.L', 'forearm.L', 'hand.L',
         'shoulder.R', 'upper_arm.R', 'forearm.R', 'hand.R', 'thigh.L', 'shin.L', 'foot.L', 'thigh.R', 'shin.R', 'foot.R']
NOS = set(TRONCO.values()) | {x for v in MEMBROS.values() for x in v} | {pai_src(v[0]) for v in MEMBROS.values()} | {'root'}

def R3(n): return B[n].matrix_local.to_3x3()
def H(n): return B[n].head_local.copy()

# ------------------------------------------------------------ leitura de um clipe
_GLB = {}
def importar(nome):
    if SINGLE:   # um GLB com todos os clipes: importa uma vez e troca a ação do esqueleto
        if not _GLB:
            antes = set(bpy.data.objects)
            bpy.ops.import_scene.gltf(filepath=PASTA)
            novos = [o for o in bpy.data.objects if o not in antes]
            _GLB.update(novos=novos, arm=[o for o in novos if o.type == 'ARMATURE'][0])
        arm = _GLB['arm']; ac = bpy.data.actions[nome]
        arm.animation_data_create(); arm.animation_data.action = ac
        por = {INV[b.name]: (arm, b.name) for b in arm.pose.bones if b.name in INV}
        return [], [], por, int(round(ac.frame_range[0])), int(round(ac.frame_range[1]))
    antes = set(bpy.data.objects); antes_a = set(bpy.data.actions)
    bpy.ops.import_scene.gltf(filepath=os.path.join(PASTA, nome + '.glb'))
    novos = [o for o in bpy.data.objects if o not in antes]
    por = {}
    for o in novos:
        base = o.name.split('.')[0]
        if base in NOS and o.type == 'EMPTY': por[base] = o
    f0, f1 = 1e9, -1e9
    for o in novos:
        if o.animation_data and o.animation_data.action:
            r = o.animation_data.action.frame_range; f0 = min(f0, r[0]); f1 = max(f1, r[1])
    return novos, [a for a in bpy.data.actions if a not in antes_a], por, int(round(f0)), int(round(f1))
def ler(por, f):
    sc.frame_set(f); bpy.context.view_layer.update()
    out = {}
    for n, o in por.items():
        M = o.matrix_world if not isinstance(o, tuple) else o[0].matrix_world @ o[0].pose.bones[o[1]].matrix
        out[n] = (M.translation.copy(), M.to_3x3().normalized())
    return out
def apagar(novos, acoes):
    for o in novos: bpy.data.objects.remove(o, do_unlink=True)
    for a in acoes: bpy.data.actions.remove(a)

# referência: 1º quadro de Idle_relaxed = repouso do Kumo
novos, acoes, por, f0, _ = importar(REF_CLIPE); REF = ler(por, f0); apagar(novos, acoes)
CENTRO_X = (H('foot.L').x + H('foot.R').x) / 2
ESC = (H('hips').z) / REF['pelvis'][0].z                     # altura do quadril Kumo / humano
REP['escala_quadril'] = round(ESC, 3)
def dir_src(Q, a, b): return (Q[b][0] - Q[a][0]).normalized()
# correção de cada membro, no espaço do pai: direção humana na referência -> direção do Kumo em repouso
COR = {}
for kb, (a, b) in MEMBROS.items():
    p = pai_src(a); kp = B[kb].parent.name
    v_s = REF[p][1].inverted() @ dir_src(REF, a, b)
    v_k = R3(kp).inverted() @ (B[kb].tail_local - B[kb].head_local).normalized()
    COR[kb] = v_s.rotation_difference(v_k)

LIM_PE = math.radians(float(__import__("os").environ.get("LIM_PE","12")))      # quanto o pé pode inclinar (ponta para baixo ou para cima) em relação ao repouso
def limitar_inclinacao(D):
    """O pé do Kumo é uns 2,4 vezes mais comprido que o humano na mesma escala: quando o humano apoia só a ponta
    (pé quase vertical, 85 graus) a ponta do Kumo passa 5 a 10 cm do chão e a perna entorta. Limita só o giro em
    torno do eixo lateral (x); os outros giros do pé continuam copiados do clipe."""
    q = D.to_quaternion(); tw = Quaternion((q.w, q.x, 0.0, 0.0))
    if tw.magnitude < 1e-9: return D
    tw.normalize(); ang = 2 * math.atan2(tw.x, tw.w)
    if ang > math.pi: ang -= 2 * math.pi
    if ang < -math.pi: ang += 2 * math.pi
    novo = max(-LIM_PE, min(LIM_PE, ang))
    if abs(novo - ang) < 1e-9: return D
    sw = q @ tw.inverted(); return (sw @ Quaternion((1, 0, 0), novo)).to_matrix()

def pose_kumo(Q):
    """Matrizes 3x3 posadas (espaço do rig) e posições das cabeças, osso a osso, do tronco para as pontas."""
    M, P, base = {}, {}, {}
    M['root'] = R3('root'); P['root'] = H('root')
    for kb in ORDEM:
        kp = B[kb].parent.name
        Mp = M[kp] if kp in M else M[B[kp].parent.name] @ (R3(B[kp].parent.name).inverted() @ R3(kp))
        Mid = Mp @ (R3(kp).inverted() @ R3(kb))
        if kb in TRONCO or kb.startswith('foot.'):
            s = TRONCO.get(kb) or MEMBROS[kb][0]; D = Q[s][1] @ REF[s][1].inverted()
            if kb.startswith('foot.'): D = limitar_inclinacao(D)
            alvo = D @ R3(kb)
        else:
            a, b = MEMBROS[kb]; p = pai_src(a)
            v = Q[p][1].inverted() @ dir_src(Q, a, b)                 # direção humana no espaço do pai humano
            d = Mp @ (COR[kb] @ v)                                      # ... levada para o espaço do pai do Kumo
            d0 = Mid.col[1].normalized()
            alvo = d0.rotation_difference(d.normalized()).to_matrix() @ Mid
        M[kb] = alvo; base[kb] = (Mid.inverted() @ alvo).to_quaternion()
        hp = P.get(kp, H(kp)); P[kb] = hp + Mp @ (R3(kp).inverted() @ (H(kb) - H(kp)))
    return M, P, base

def zerar():
    for b in pb: b.location = (0, 0, 0); b.rotation_quaternion = (1, 0, 0, 0); b.scale = (1, 1, 1)

def chaves(f, Q, dloc, tors):
    M, P, base = pose_kumo(Q)
    zerar()
    for kb, q in base.items(): pb[kb].rotation_quaternion = q
    pb['hips'].location = R3('hips').inverted() @ dloc
    for k in 'LR':
        # tornozelo: a posição do tornozelo humano em relação ao quadril, escalada (o pé apoiado do humano
        # fica parado no Kumo também); o giro do pé vem do FK
        tor = tors[k]; joe = P[f'shin.{k}'] + dloc
        pb[f'pe_ik.{k}'].location = R3(f'pe_ik.{k}').inverted() @ (tor - H(f'pe_ik.{k}'))
        pb[f'pe_ik.{k}'].rotation_quaternion = (R3(f'pe_ik.{k}').inverted() @ M[f'foot.{k}']).to_quaternion()
        # polo: o deslocamento de repouso (joelho -> controle do joelho) girado junto com a coxa do FK
        polo = joe + M[f'thigh.{k}'] @ (R3(f'thigh.{k}').inverted() @ (H(f'joelho.{k}') - H(f'shin.{k}')))
        pb[f'joelho.{k}'].location = R3(f'joelho.{k}').inverted() @ (polo - H(f'joelho.{k}'))
    rig['cabeca_estavel'] = 0.0
    for kb in base: pb[kb].keyframe_insert('rotation_quaternion', frame=f, group=kb)
    pb['hips'].keyframe_insert('location', frame=f, group='hips')
    for k in 'LR':
        for n in (f'pe_ik.{k}', f'joelho.{k}'):
            pb[n].keyframe_insert('location', frame=f, group=n)
        pb[f'pe_ik.{k}'].keyframe_insert('rotation_quaternion', frame=f, group=f'pe_ik.{k}')
    rig.keyframe_insert('["cabeca_estavel"]', frame=f)

def fechar(a, loop):
    for cb in [cb for l in a.layers for st in l.strips for cb in st.channelbags]:
        por = {}
        for fc in cb.fcurves:
            if fc.data_path.endswith('rotation_quaternion'): por.setdefault(fc.data_path, [None] * 4)[fc.array_index] = fc
        for fcs in por.values():
            ant = None
            for k in range(len(fcs[0].keyframe_points)):
                q = Quaternion([fc.keyframe_points[k].co[1] for fc in fcs])
                if ant is not None and q.dot(ant) < 0: q.negate()
                for j, fc in enumerate(fcs): fc.keyframe_points[k].co[1] = q[j]
                ant = q
        for fc in cb.fcurves:
            fc.update()
            if loop: fc.modifiers.new('CYCLES')

for clipe, nome in CLIPES:
    novos, acoes, por, f0, f1 = importar(clipe)
    falta = sorted(NOS - set(por))
    if falta: REP[nome] = dict(erro='faltam nós: ' + ', '.join(falta)); apagar(novos, acoes); continue
    QS = [ler(por, f) for f in range(f0, f1 + 1)]
    apagar(novos, acoes)  # no modo de um GLB, não apaga o esqueleto (novos vazio)
    a = bpy.data.actions.get(nome)
    if a: bpy.data.actions.remove(a)
    a = bpy.data.actions.new(nome); a.use_fake_user = True; rig.animation_data.action = a
    T = len(QS) - 1; a.use_frame_range = True; a.frame_start = 0; a.frame_end = T
    loop = any(x in clipe for x in LOOP); a['loop'] = loop; a['origem'] = f'KinemIQ CC0: {clipe}.glb'
    # quadril: sobe, desce e balança com o humano (escalado pela altura do quadril). Nos ciclos tira-se o
    # avanço médio (andar e correr ficam no lugar, como o Roblox espera); nos outros, a posição do 1º quadro.
    pel = [Q['pelvis'][0] for Q in QS]
    for f, Q in enumerate(QS):
        ref = pel[0] + (pel[-1] - pel[0]) * (f / T) if loop else pel[0]
        d = pel[f] - ref; d.z = pel[f].z - REF['pelvis'][0].z
        ref.z = 0; tors = {}
        for s_, k in (('l', 'L'), ('r', 'R')):
            ra = REF[f'foot_{s_}'][0] - REF['pelvis'][0]; ra.z = REF[f'foot_{s_}'][0].z
            tors[k] = H(f'foot.{k}') + (Q[f'foot_{s_}'][0] - ref - ra) * ESC
            # o humano anda com os pés quase em linha; o Kumo, de quadril largo e pernas curtas, cruzaria as
            # pernas: cada pé fica a pelo menos 70% da meia-largura de repouso do seu lado
            lado = H(f'foot.{k}').x - CENTRO_X; minimo = 0.7 * abs(lado)
            if (tors[k].x - CENTRO_X) * math.copysign(1, lado) < minimo: tors[k].x = CENTRO_X + math.copysign(minimo, lado)
        chaves(f, Q, d * ESC, tors)
    fechar(a, loop)
    # conferências no rig avaliado (com IK e limites): pé no chão, deslize, quanto os limites cortaram
    zerar(); pes = {k: [] for k in 'LR'}; corte = 0.0
    for f in range(T + 1):
        sc.frame_set(f); bpy.context.view_layer.update()
        for k in 'LR': pes[k].append((rig.matrix_world @ pb[f'foot.{k}'].head).copy())
        for kb in ('upper_arm.L', 'upper_arm.R', 'forearm.L', 'forearm.R', 'spine', 'chest', 'neck'):
            q_pedido = pb[kb].rotation_quaternion; q_real = (pb[kb].parent.matrix.to_3x3() @ (R3(pb[kb].parent.name).inverted() @ R3(kb))).inverted() @ pb[kb].matrix.to_3x3()
            corte = max(corte, math.degrees(q_pedido.rotation_difference(q_real.to_quaternion()).angle))
    zmin = min(p.z for k in 'LR' for p in pes[k])
    # o clipe fica no lugar (o avanço médio foi tirado): no jogo o personagem anda, então o pé apoiado deve
    # recuar exatamente esse avanço por quadro. Deslize de verdade = o que sobra depois de somar o avanço de volta.
    av = (pel[-1] - pel[0]) * ESC / T if loop else Vector((0, 0, 0)); av.z = 0
    desl = 0.0
    for k in 'LR':
        for p0, p1 in zip(pes[k], pes[k][1:]):
            if max(p0.z, p1.z) < zmin + 0.01: desl = max(desl, ((p1 - p0 + av) * Vector((1, 1, 0))).length)
    # deslize de verdade: no apoio (tornozelo a menos de 4 cm do ponto mais baixo) o pé deve recuar numa velocidade
    # constante (a "esteira" de um clipe no lugar). Mede-se o desvio em relação à velocidade média do apoio.
    ap = [(p1 - p0) * Vector((1, 1, 0)) for k in 'LR' for p0, p1 in zip(pes[k], pes[k][1:]) if max(p0.z, p1.z) < zmin + 0.04]
    esteira = sum(ap, Vector((0, 0, 0))) / len(ap) if ap else Vector((0, 0, 0))
    desvio = max(((v - esteira).length for v in ap), default=0.0)
    REP[nome] = dict(origem=clipe, quadros=T, loop=loop, tornozelo_z_min_m=round(zmin, 3),
                     pe_apoiado_desliza_mm_por_quadro=round(desl * 1000, 1), esteira_mm_por_quadro=round(esteira.length * 1000, 1), desvio_da_esteira_mm=round(desvio * 1000, 1), limite_cortou_ate_graus=round(corte, 1),
                     loop_quadril_mm=round(((QS[-1]['pelvis'][0] - QS[0]['pelvis'][0]) * Vector((0, 0, 1))).length * ESC * 1000, 1) if loop else None)
    print('CLIPE', nome, REP[nome])

rig.animation_data.action = None; zerar(); rig['cabeca_estavel'] = 0.5
for o in _GLB.get('novos', []):   # o GLB de vários clipes traz o manequim de apoio: sai da cena
    bpy.data.objects.remove(o, do_unlink=True)
bpy.ops.wm.save_as_mainfile(filepath=SAIDA)
json.dump(REP, open(REL, 'w'), indent=1, ensure_ascii=False)
print('RETARGET_OK')
