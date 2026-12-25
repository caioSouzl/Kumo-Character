"""Controles da cauda (estudo de 12/12, referencias/cauda.md), assados em chaves de ossos para o jogo.

1. Cauda_Onda: osso CTRL_cauda (sem deformar) + driver em cada tail_XX:
   rot Z = base + sin(fase * 3 - k * atraso) * amp   (fase = rot X do CTRL, amp = escala X, atraso = posição Y).
   Girar o CTRL faz a onda correr da raiz para a ponta, sobre a pose reta.
2. Cauda_Curva: curva NURBS + Spline IK no tail_26 (cadeia de 26). Pontos da curva com chaves:
   enrolada -> esticada -> reta -> gancho -> esticada -> enrolada.
Os dois viram chaves de quaternion nos ossos (visual). O arquivo de controles guarda a curva e os drivers;
o arquivo do personagem recebe só as ações assadas.

  blender -b kumo_v9.blend --python src/cauda_controles.py -- <saida_personagem.blend> <saida_controles.blend>
"""
import bpy, sys, math
import numpy as np
from mathutils import Vector, Quaternion, Matrix

a = sys.argv[sys.argv.index('--') + 1:]; OUT, OUT_CTRL = a[0], a[1]
sc = bpy.context.scene; rig = bpy.data.objects['Kumo_Rig']; N = 26
TB = [f'tail_{i + 1:02d}' for i in range(N)]
rig.animation_data_create()
ESTICAR = bpy.data.actions['Cauda_Esticar']


def pose_de(acao, fr):
    """Quaternions locais dos ossos da cauda num quadro de uma ação."""
    rig.animation_data.action = acao; sc.frame_set(fr)
    return [rig.pose.bones[b].rotation_quaternion.copy() for b in TB]


def cabecas(acao, fr):
    """Pontos da corrente (cabeças + ponta) no mundo, num quadro."""
    rig.animation_data.action = acao; sc.frame_set(fr); bpy.context.view_layer.update()
    P = [rig.matrix_world @ rig.pose.bones[b].head for b in TB] + [rig.matrix_world @ rig.pose.bones[TB[-1]].tail]
    return np.array([p[:] for p in P])


def assar(nome, f0, f1):
    """Assa a pose visual da cauda (drivers/constraint) em chaves de quaternion numa ação nova."""
    Q = {}
    for fr in range(f0, f1 + 1):
        sc.frame_set(fr); bpy.context.view_layer.update()
        for b in TB:
            pb = rig.pose.bones[b]
            m = pb.bone.matrix_local; mp = pb.parent.bone.matrix_local if pb.parent else Matrix()
            pm = pb.parent.matrix if pb.parent else Matrix()
            loc = (mp.inverted() @ m).inverted() @ pm.inverted() @ pb.matrix   # matriz local (relativa ao repouso)
            Q[(fr, b)] = loc.to_quaternion()
    ac = bpy.data.actions.new(nome); ac.use_fake_user = True
    return ac, Q


def gravar(ac, Q, f0, f1, ciclo):
    rig.animation_data.action = ac
    for b in TB:
        pb = rig.pose.bones[b]; pb.rotation_mode = 'QUATERNION'; ant = None
        for fr in range(f0, f1 + 1):
            q = Q[(fr, b)].copy()
            if ant is not None and ant.dot(q) < 0: q.negate()   # sem salto de sinal entre quadros
            pb.rotation_quaternion = q; pb.keyframe_insert('rotation_quaternion', frame=fr); ant = q


def limpar_pose():
    rig.animation_data.action = None
    for b in TB:
        pb = rig.pose.bones[b]; pb.rotation_mode = 'QUATERNION'; pb.rotation_quaternion = Quaternion(); pb.rotation_euler = (0, 0, 0)


# ---------------- 1. Onda com um controle
RETA = pose_de(ESTICAR, 36)
limpar_pose()
bpy.context.view_layer.objects.active = rig; rig.select_set(True)
bpy.ops.object.mode_set(mode='EDIT'); eb = rig.data.edit_bones
h0 = eb[TB[0]].head.copy(); c = eb.new('CTRL_cauda'); c.head = h0 + Vector((0, 0.25, 0.15)); c.tail = c.head + Vector((0, 0, 0.12))
c.parent = eb['hips']; c.use_deform = False
bpy.ops.object.mode_set(mode='OBJECT')
ctrl = rig.pose.bones['CTRL_cauda']; ctrl.rotation_mode = 'XYZ'
AMP = 0.07      # radianos por osso (26 ossos somam o balanço da ponta)
PASSO_K = 0.18  # atraso entre ossos: a onda corre da raiz para a ponta
for i, b in enumerate(TB):
    pb = rig.pose.bones[b]; pb.rotation_mode = 'XYZ'; e = RETA[i].to_euler('XYZ'); pb.rotation_euler = e
    # a raiz balança menos (presa ao quadril), a ponta mais
    peso = 0.35 + 0.65 * i / (N - 1)
    fc = pb.driver_add('rotation_euler', 2); d = fc.driver; d.type = 'SCRIPTED'
    for nm, tipo in (('phase', 'ROT_X'), ('amp', 'SCALE_X'), ('length', 'LOC_Y')):
        v = d.variables.new(); v.name = nm; v.type = 'TRANSFORMS'; t = v.targets[0]
        t.id = rig; t.bone_target = 'CTRL_cauda'; t.transform_type = tipo; t.transform_space = 'LOCAL_SPACE'
        if tipo == 'ROT_X': t.rotation_mode = 'AUTO'
    d.expression = f'{e.z:.5f} + sin(phase * 3 - {PASSO_K * i:.3f} * length) * amp * {AMP * peso:.4f}'
# animação do CTRL: um ciclo completo em 48 quadros (fase*3 vai de 0 a 2π), escala 1, atraso 1
bpy.context.preferences.edit.keyframe_new_interpolation_type = 'LINEAR'
ac_c = bpy.data.actions.new('CTRL_cauda_onda'); rig.animation_data.action = ac_c
ctrl.location = (0, 1, 0); ctrl.scale = (1, 1, 1)
for fr, ang in ((1, 0.0), (49, 2 * math.pi / 3)):
    ctrl.rotation_euler = (ang, 0, 0); ctrl.keyframe_insert('rotation_euler', index=0, frame=fr)
ctrl.keyframe_insert('location', frame=1); ctrl.keyframe_insert('scale', frame=1)
bpy.context.view_layer.update()
ONDA, QO = assar('Cauda_Onda', 1, 48)
# confere: a ponta se move de verdade
sc.frame_set(1); p1 = rig.matrix_world @ rig.pose.bones[TB[-1]].tail; sc.frame_set(13); p13 = rig.matrix_world @ rig.pose.bones[TB[-1]].tail
BALANCO = (p13 - p1).length

# remove drivers (o jogo só recebe ossos)
for b in TB:
    pb = rig.pose.bones[b]
    try: pb.driver_remove('rotation_euler')
    except TypeError: pass
gravar(ONDA, QO, 1, 48, True)

# ---------------- 2. Curva com Spline IK
limpar_pose()
rig.animation_data.action = None; sc.frame_set(1); bpy.context.view_layer.update()
P_enr = np.array([(rig.matrix_world @ rig.pose.bones[b].head)[:] for b in TB] + [(rig.matrix_world @ rig.pose.bones[TB[-1]].tail)[:]])
P_est = cabecas(ESTICAR, 24); P_ret = cabecas(ESTICAR, 36)
limpar_pose()


def gancho(P):
    """Pose reta com o último terço curvado para cima (forma de ponto de interrogação)."""
    P = P.copy(); seg = np.linalg.norm(np.diff(P, axis=0), axis=1); sl = np.concatenate([[0], np.cumsum(seg)]); L = sl[-1]
    i0 = int(np.searchsorted(sl, 0.6 * L)); o = P[i0]; d = P[-1] - P[i0]; d /= np.linalg.norm(d)
    up = np.array([0, 0, 1.0]); up -= d * (up @ d); up /= np.linalg.norm(up)
    R = (L - sl[i0]) / (1.2 * math.pi)   # o resto vira um arco de ~216°
    for j in range(i0, len(P)):
        t = (sl[j] - sl[i0]) / R
        P[j] = o + d * R * math.sin(t) + up * R * (1 - math.cos(t))
    return P


P_gan = gancho(P_ret)
FORMAS = [(1, P_enr), (16, P_est), (28, P_ret), (40, P_gan), (52, P_est), (64, P_enr)]


def amostra(P, n=16):
    seg = np.linalg.norm(np.diff(P, axis=0), axis=1); sl = np.concatenate([[0], np.cumsum(seg)])
    u = np.linspace(0, sl[-1], n); Q = np.array([[np.interp(x, sl, P[:, k]) for k in range(3)] for x in u])
    Q[-1] = Q[-1] + (Q[-1] - Q[-2]) * 0.6   # sobra no fim: a corrente nunca falta curva
    return Q


cu = bpy.data.curves.new('Cauda_Curva', 'CURVE'); cu.dimensions = '3D'
sp = cu.splines.new('NURBS'); NP = 30; sp.points.add(NP - 1); sp.order_u = 3; sp.use_endpoint_u = True
cob = bpy.data.objects.new('Cauda_Curva', cu); sc.collection.objects.link(cob)
for fr, P in FORMAS:
    Q = amostra(P, NP)
    for j, pt in enumerate(sp.points):
        pt.co = (*Q[j], 1.0); pt.keyframe_insert('co', frame=fr)
ik = rig.pose.bones[TB[-1]].constraints.new('SPLINE_IK'); ik.target = cob; ik.chain_count = N
ik.y_scale_mode = 'BONE_ORIGINAL'; ik.xz_scale_mode = 'NONE'; ik.use_curve_radius = False; ik.use_even_divisions = False
bpy.context.view_layer.update()
CURVA, QC = assar('Cauda_Curva', 1, 64)
# erro: distância das cabeças à forma desejada nos quadros-chave
ERR = {}
for fr, P in FORMAS:
    sc.frame_set(fr); bpy.context.view_layer.update()
    H = np.array([(rig.matrix_world @ rig.pose.bones[b].head)[:] for b in TB])
    ERR[fr] = round(float(np.max(np.linalg.norm(H - P[:N], axis=1))), 3)
bpy.ops.wm.save_as_mainfile(filepath=OUT_CTRL)   # arquivo de controles: curva + constraint (sem drivers)

# personagem: tira a constraint, a curva e o CTRL; fica só ossos + ações assadas
rig.pose.bones[TB[-1]].constraints.remove(ik); bpy.data.objects.remove(cob)
gravar(CURVA, QC, 1, 64, False)
bpy.context.view_layer.objects.active = rig; bpy.ops.object.mode_set(mode='EDIT'); rig.data.edit_bones.remove(rig.data.edit_bones['CTRL_cauda']); bpy.ops.object.mode_set(mode='OBJECT')
bpy.data.actions.remove(ac_c)
for x in [x for x in bpy.data.actions if x.name.startswith('Cauda_CurvaAction')]: bpy.data.actions.remove(x)
limpar_pose()
bpy.ops.wm.save_as_mainfile(filepath=OUT)
print('RESULTADO', {'balanco_ponta_m_q1_q13': round(BALANCO, 3), 'erro_curva_m': ERR, 'acoes': [x.name for x in bpy.data.actions]})
