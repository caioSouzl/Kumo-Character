"""Língua do Kumo mais grossa, com ponta em bulbo e uma leve curva.

Como era (kumo_v8_movimento.blend): 12 ossos soltos de 3 cm (lingua_00..10 +
lingua_ponta) guiados por drivers a partir de `lingua_controle` (LOC_Y = E):
  - posição: osso i anda E * i/10 em linha reta;
  - largura: max(0.6, 1/(1+0.3E)), ou seja, a língua AFINA até 60% ao esticar.
Esticada (~2,5 m), virava um palito reto e fino.

Agora:
  - largura dos ossos do meio: 1 + 0.5*min(E,1) (engrossa até 1,5x ao esticar);
  - ponta: 1 + 0.9*min(E,1) na largura (bulbo, como a do camaleão);
  - curva: os ossos do meio ganham E * k*sin(pi*i/10) no eixo do osso que aponta
    para cima no mundo: um arco suave que some na base e na ponta.
Em repouso (E = 0) nada muda, então a língua continua cabendo na boca.
As expressões usam só operações simples, que o Blender roda sem Python.
"""
import math

import bpy

SHAFT = [f"lingua_{i:02d}" for i in range(1, 11)]


def _controle_var(rig, drv):
    v = drv.variables.new()
    v.name, v.type = "E", "TRANSFORMS"
    t = v.targets[0]
    t.id = rig
    t.bone_target = "lingua_controle"
    t.transform_type = "LOC_Y"
    t.transform_space = "LOCAL_SPACE"
    return v


def _set(rig, bone, prop, idx, expr):
    path = f'pose.bones["{bone}"].{prop}'
    fc = rig.animation_data.drivers.find(path, index=idx)
    if fc is None:
        fc = rig.driver_add(path, idx)
        fc.driver.type = "SCRIPTED"
        for v in list(fc.driver.variables):
            fc.driver.variables.remove(v)
        _controle_var(rig, fc.driver)
    fc.driver.expression = expr
    return fc


def _up_axis(rig, bone):
    """Eixo local (0=X, 2=Z) e sinal que mais apontam para cima no mundo."""
    b = rig.data.bones[bone]
    mw = rig.matrix_world.to_3x3()
    best = max(((ax, s) for ax in (0, 2) for s in (1, -1)),
               key=lambda a: (mw @ (b.x_axis if a[0] == 0 else b.z_axis)).z * a[1])
    return best


def apply(rig=None, *, thick=0.5, tip=0.9, arc=0.08):
    rig = rig or next(o for o in bpy.context.scene.objects if o.type == "ARMATURE")
    if "lingua_controle" not in rig.pose.bones:
        return {}
    for b in SHAFT:
        if b not in rig.pose.bones:
            continue
        for idx in (0, 2):
            _set(rig, b, "scale", idx, f"1.0 + {thick:.3f} * min(max(E, 0.0), 1.0)")
    if "lingua_ponta" in rig.pose.bones:
        for idx in (0, 2):
            _set(rig, "lingua_ponta", "scale", idx, f"1.0 + {tip:.3f} * min(max(E, 0.0), 1.0)")
    ax, sign = _up_axis(rig, "lingua_05")
    for i, b in enumerate(SHAFT, start=1):
        if b not in rig.pose.bones:
            continue
        k = sign * arc * math.sin(math.pi * i / 10)
        _set(rig, b, "location", ax, f"E * {k:.4f}")
    return {"shaft": len(SHAFT), "tip": True, "curve_axis": "XZ"[ax // 2], "sign": sign}
