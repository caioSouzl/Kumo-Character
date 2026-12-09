"""Poses e gestos do Kumo com IK de braço (cotovelo dobrando no eixo certo).

O rig do Kumo tem braço curto: upper_arm vai do ombro até ~70% do braço e o
cotovelo (cabeça do forearm) fica ali. O antebraço dobra em X (-18°..145°); em Z
o limite é ±25°, por isso o gesto antigo (Z -120°) ficava de braço reto.

Aqui a mão vai até um alvo (queixo, frente, alto) com o IK do próprio Blender,
respeitando os limites de cada osso; o resultado vira chave de quaternion
(sem constraint no arquivo: exporta para o jogo como qualquer ação).

    import poses
    poses.build_all(rig)     # cria as ações Gesto_* (24 fps)
    poses.POSES              # nomes das poses paradas (ação Pose_*)
"""
import math

import bpy
from mathutils import Euler, Vector

FPS = 24
ARM = ("upper_arm", "forearm", "hand")


def _rig():
    return next(o for o in bpy.data.objects if o.type == "ARMATURE")


def _upd():
    bpy.context.view_layer.update()


def reset(rig):
    for pb in rig.pose.bones:
        pb.rotation_mode = "QUATERNION"
        pb.rotation_quaternion = (1, 0, 0, 0)
        pb.location = (0, 0, 0)
        pb.scale = (1, 1, 1)
    _upd()


def set_euler(rig, bone, deg):
    rig.pose.bones[bone].rotation_quaternion = Euler([math.radians(d) for d in deg]).to_quaternion()


def chin_point(rig, side):
    """Ponto embaixo do queixo, do lado da mão, no espaço do mundo (pose atual).

    Achado na malha em repouso (vértices da mandíbula mais baixos e à frente) e
    levado pela matriz atual do osso jaw.
    """
    k = bpy.data.objects["Kumo"]
    g = k.vertex_groups.get("jaw")
    sx = 1.0 if side == "L" else -1.0
    best = None
    for v in k.data.vertices:
        w = next((e.weight for e in v.groups if e.group == g.index), 0.0)
        if w < 0.5 or v.co.x * sx < 0.04:
            continue
        score = v.co.z - 0.5 * v.co.y  # baixo e à frente (frente = -Y)
        if best is None or score < best[0]:
            best = (score, v.co.copy())
    rest = k.matrix_world @ best[1]
    jb = rig.data.bones["jaw"]
    pj = rig.pose.bones["jaw"]
    m = rig.matrix_world @ pj.matrix @ jb.matrix_local.inverted() @ rig.matrix_world.inverted()
    return m @ (rest + Vector((0.0, 0.0, -0.035)))


def reach(rig, side, target, pole=None):
    """Põe a ponta da mão no alvo (mundo) com IK de 3 ossos e grava em basis."""
    s = side
    tgt = bpy.data.objects.new("_ik_alvo", None)
    bpy.context.scene.collection.objects.link(tgt)
    tgt.location = target
    extra = [tgt]
    for n in ARM:
        pb = rig.pose.bones[f"{n}.{s}"]
        lim = next((c for c in pb.constraints if c.type == "LIMIT_ROTATION"), None)
        if lim:
            for a in "xyz":
                setattr(pb, f"use_ik_limit_{a}", getattr(lim, f"use_limit_{a}"))
                setattr(pb, f"ik_min_{a}", getattr(lim, f"min_{a}"))
                setattr(pb, f"ik_max_{a}", getattr(lim, f"max_{a}"))
    hand = rig.pose.bones[f"hand.{s}"]
    c = hand.constraints.new("IK")
    c.target = tgt
    c.chain_count = 3
    c.use_tail = True
    c.use_stretch = False
    c.iterations = 800
    if pole is not None:
        pt = bpy.data.objects.new("_ik_polo", None)
        bpy.context.scene.collection.objects.link(pt)
        pt.location = pole
        c.pole_target = pt
        c.pole_angle = math.radians(-90)
        extra.append(pt)
    _upd()
    mats = {n: rig.pose.bones[f"{n}.{s}"].matrix.copy() for n in ARM}
    hand.constraints.remove(c)
    for o in extra:
        bpy.data.objects.remove(o)
    for n in ARM:
        pb = rig.pose.bones[f"{n}.{s}"]
        pb.matrix = mats[n]
        _upd()
    tip = rig.matrix_world @ hand.tail
    return (tip - Vector(target)).length


def _key_bones(rig, act, frame, bones):
    for n in bones:
        rig.pose.bones[n].keyframe_insert("rotation_quaternion", frame=frame)


def new_action(rig, name):
    rig.animation_data_create()
    old = bpy.data.actions.get(name)
    if old:
        bpy.data.actions.remove(old)
    act = bpy.data.actions.new(name)
    act.use_fake_user = True
    rig.animation_data.action = act
    if hasattr(rig.animation_data, "action_slot") and act.slots:
        rig.animation_data.action_slot = act.slots[0]
    return act


def _after_key(rig, act):
    if hasattr(rig.animation_data, "action_slot") and act.slots:
        rig.animation_data.action_slot = act.slots[0]


# ------------------------------------------------------------ poses paradas
# Cada pose: função que arruma o rig (já resetado). Ângulos em graus, eixos do
# rig: upper_arm X+ leva o braço para a frente/cima, Z+ (L) / Z- (R) abre para o
# lado; forearm X+ dobra o cotovelo para a frente.

def _fingers(rig, side, curl, keep=()):
    for n in ("dedo1", "dedo2", "dedo3", "polegar"):
        if n in keep:
            continue
        for j in (1, 2):
            b = f"{n}_{j}.{side}"
            if b in rig.pose.bones:
                set_euler(rig, b, (curl, 0, 0))


def pose_pensando(rig):
    set_euler(rig, "head", (-6, 0, 6))
    set_euler(rig, "chest", (6, 0, -4))
    _upd()
    set_euler(rig, "upper_arm.R", (70, 0, 0))
    set_euler(rig, "forearm.R", (100, 0, 0))
    _upd()
    err = reach(rig, "R", chin_point(rig, "R"))
    _fingers(rig, "R", 50)
    return err


def _seed(rig, side, bend=35):
    # dobra inicial do cotovelo para a frente: o IK parte dela e não inverte o braço
    set_euler(rig, f"forearm.{side}", (bend, 0, 0))
    _upd()


def _alvo(x, y, z):
    """Alvo em coordenadas do Kumo em repouso (frente = -Y, esquerda do Kumo = +X)."""
    return Vector((x, y, z))


def pose_oi(rig, wave=0.0):
    set_euler(rig, "head", (0, 0, -6))
    set_euler(rig, "chest", (0, 0, -4))
    _seed(rig, "L", 60)
    err = reach(rig, "L", _alvo(0.44 + 0.05 * wave, -0.24, 1.04))
    set_euler(rig, "hand.L", (0, 0, 25 * wave))
    _upd()
    return err


def pose_apontar(rig):
    set_euler(rig, "chest", (0, 0, 8))
    set_euler(rig, "head", (0, 0, 8))
    _seed(rig, "R", 10)
    err = reach(rig, "R", _alvo(-0.56, -0.34, 0.92))  # para o lado da câmera: de frente o braço some em escorço
    _fingers(rig, "R", 75, keep=("dedo1",))
    _upd()
    return err


def pose_comemorar(rig):
    set_euler(rig, "head", (10, 0, 0))
    set_euler(rig, "jaw", (8, 0, 0))
    e = 0.0
    for s, sx in (("L", 1), ("R", -1)):
        _seed(rig, s, 30)
        e = max(e, reach(rig, s, _alvo(0.46 * sx, -0.22, 1.08)))
        _fingers(rig, s, 70)
    _upd()
    return e


def pose_ombros(rig):
    set_euler(rig, "shoulder.L", (0, 0, 12))
    set_euler(rig, "shoulder.R", (0, 0, -12))
    set_euler(rig, "head", (0, 12, 0))
    _upd()
    e = 0.0
    for s, sx in (("L", 1), ("R", -1)):
        _seed(rig, s, 60)
        e = max(e, reach(rig, s, _alvo(0.52 * sx, -0.26, 0.64)))
    _upd()
    return e


def pose_maos_na_boca(rig):
    set_euler(rig, "head", (-8, 0, 0))
    set_euler(rig, "upper_arm.L", (70, 0, 0))
    set_euler(rig, "upper_arm.R", (70, 0, 0))
    set_euler(rig, "forearm.L", (100, 0, 0))
    set_euler(rig, "forearm.R", (100, 0, 0))
    _upd()
    eL = reach(rig, "L", chin_point(rig, "L") + Vector((0, -0.03, 0.03)))
    eR = reach(rig, "R", chin_point(rig, "R") + Vector((0, -0.03, 0.03)))
    return max(eL, eR)


POSES = {
    "Pensando": pose_pensando,
    "Oi": pose_oi,
    "Apontar": pose_apontar,
    "Comemorar": pose_comemorar,
    "Ombros": pose_ombros,
    "Surpresa": pose_maos_na_boca,
}

BONES_KEY = [f"{n}.{s}" for s in "LR" for n in ("shoulder",) + ARM] + \
    [f"{d}_{j}.{s}" for s in "LR" for d in ("dedo1", "dedo2", "dedo3", "polegar") for j in (1, 2)] + \
    ["head", "chest", "jaw"]


def _keys(rig, act, frame):
    names = [b for b in BONES_KEY if b in rig.pose.bones]
    _key_bones(rig, act, frame, names)


def build_pose_actions(rig=None):
    """Uma ação de 1 quadro por pose (Pose_<nome>), para stills."""
    rig = rig or _rig()
    out = {}
    for name, fn in POSES.items():
        reset(rig)
        act = new_action(rig, f"Pose_{name}")
        err = fn(rig)
        _keys(rig, act, 1)
        out[act.name] = round(err, 3)
    reset(rig)
    return out


def build_gestures(rig=None):
    """Gestos animados (24 fps): Gesto_Oi (2 s) e Gesto_Pensando (2,5 s)."""
    rig = rig or _rig()
    res = {}
    # Oi: sobe o braço, acena 3 vezes, desce
    reset(rig)
    act = new_action(rig, "Gesto_Oi")
    _keys(rig, act, 1)
    for f, w in ((10, 0.0), (15, 1.0), (20, -1.0), (25, 1.0), (30, -1.0), (35, 0.6), (39, 0.0)):
        reset(rig)
        pose_oi(rig, wave=w)
        _keys(rig, act, f)
    reset(rig)
    _keys(rig, act, 48)
    res[act.name] = 48
    # Pensando: mão vai ao queixo, cabeça inclina, segura, volta
    reset(rig)
    act = new_action(rig, "Gesto_Pensando")
    _keys(rig, act, 1)
    reset(rig)
    err = pose_pensando(rig)
    _keys(rig, act, 14)
    set_euler(rig, "head", (-8, 0, 10))
    _keys(rig, act, 36)  # leve inclinação a mais enquanto pensa (a mão fica onde está)
    reset(rig)
    _keys(rig, act, 60)
    res[act.name] = 60
    res["erro_queixo_m"] = round(err, 4)
    reset(rig)
    return res
