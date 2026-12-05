"""Gestos curtos do Kumo para vídeos explicativos (pensados para 8 fps).

Cria ações no rig (sem salvar no arquivo original): "Gesto_Oi" e "Gesto_Pensando".
As chaves caem a cada 3 quadros de 24 fps, então a animação cai em 8 fps quando o
render pula de 3 em 3 (frame_step=3). Rotações são em quaternion (modo do osso).
"""
import math
import bpy
from mathutils import Euler

KEY = 3  # 24 fps / 8 fps


def _rig():
    return next(o for o in bpy.data.objects if o.type == "ARMATURE")


def _pose(rig, bone, euler_deg):
    pb = rig.pose.bones[bone]
    pb.rotation_mode = "QUATERNION"
    return pb


def _key(rig, act_name, frames_pose):
    """frames_pose: {frame: {bone: (x,y,z) graus}}"""
    rig.animation_data_create()
    act = bpy.data.actions.get(act_name) or bpy.data.actions.new(act_name)
    act.use_fake_user = True
    rig.animation_data.action = act
    if hasattr(rig.animation_data, "action_slot") and act.slots:
        rig.animation_data.action_slot = act.slots[0]
    for f, bones in frames_pose.items():
        for bone, deg in bones.items():
            pb = _pose(rig, bone, deg)
            q = Euler([math.radians(d) for d in deg], "XYZ").to_quaternion()
            pb.rotation_quaternion = q
            pb.keyframe_insert("rotation_quaternion", frame=f)
    for fc in _fcurves(act):
        for kp in fc.keyframe_points:
            kp.interpolation = "BEZIER"
    return act


def _fcurves(act):
    out = []
    for l in getattr(act, "layers", []):
        for s in l.strips:
            for cb in s.channelbags:
                out += list(cb.fcurves)
    return out or list(getattr(act, "fcurves", []))


def _ua(t):
    # t = (z, fa_z) ou (x, z, fa_z): upper arm com giro para a frente (x) e para dentro (z)
    return (t[0], 0, t[1]) if len(t) == 2 else (t[0], 0, t[1])


def _fa(t):
    return (0, 0, t[-1])


def build(rig=None, arm_dir=1.0, think=(-55, -120)):
    rig = rig or _rig()
    # reset de pose
    for pb in rig.pose.bones:
        pb.rotation_mode = "QUATERNION"
        pb.rotation_quaternion = (1, 0, 0, 0)
        pb.location = (0, 0, 0)
    s = arm_dir
    oi = {
        1:  {"upper_arm.L": (0, 0, 0), "forearm.L": (0, 0, 0)},
        9:  {"upper_arm.L": (0, 0, 80 * s), "forearm.L": (0, 0, 20)},
        12: {"upper_arm.L": (0, 0, 80 * s), "forearm.L": (0, 0, 70)},
        15: {"upper_arm.L": (0, 0, 80 * s), "forearm.L": (0, 0, 20)},
        18: {"upper_arm.L": (0, 0, 80 * s), "forearm.L": (0, 0, 70)},
        21: {"upper_arm.L": (0, 0, 80 * s), "forearm.L": (0, 0, 20)},
        27: {"upper_arm.L": (0, 0, 0), "forearm.L": (0, 0, 0)},
    }
    pensando = {
        1:  {"upper_arm.R": (0, 0, 0), "forearm.R": (0, 0, 0), "head": (0, 0, 0)},
        12: {"upper_arm.R": _ua(think), "forearm.R": _fa(think), "head": (0, 0, 8 * s)},
        30: {"upper_arm.R": _ua(think), "forearm.R": _fa(think), "head": (0, 0, 8 * s)},
        36: {"upper_arm.R": (0, 0, 0), "forearm.R": (0, 0, 0), "head": (0, 0, 0)},
    }
    a = _key(rig, "Gesto_Oi", oi)
    b = _key(rig, "Gesto_Pensando", pensando)
    return a, b
