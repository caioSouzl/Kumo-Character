"""Queixo com a textura de pele (e não o trecho liso da textura).

O queixo aponta, na UV, para um trecho quase liso da kumo_quad_diffuse. A Central tem
exatamente o mesmo mapeamento, por isso a textura da Central não muda nada ali. Este
módulo remapeia só as UVs das faces do queixo para um trecho da mesma textura que tem o
desenho de pele (verde e amarelo), sem fundo preto. Roda na cópia de render; o arquivo
do modelo não muda.

Trecho escolhido (kumo_quad_diffuse.png, 2048 px): u 0.6523..0.7211, v 0.1 .. 0.2 aprox.,
guardado em chin_patch.json ao lado deste arquivo.
"""
import json
import os

import bpy

HERE = os.path.dirname(os.path.abspath(__file__))


def _patch():
    with open(os.path.join(HERE, "chin_patch.json")) as f:
        return json.load(f)


def apply(obj=None, *, patch=None):
    """Remapeia as UVs das faces do queixo para o trecho de pele. Devolve as faces tocadas."""
    obj = obj or bpy.data.objects.get("Kumo")
    if obj is None or obj.type != "MESH" or "jaw" not in obj.vertex_groups:
        return 0
    me = obj.data
    uv = me.uv_layers.active.data
    g = obj.vertex_groups["jaw"].index
    faces = []
    for p in me.polygons:
        ws = [next((e.weight for e in me.vertices[i].groups if e.group == g), 0.0) for i in p.vertices]
        if sum(ws) / len(ws) > 0.6 and p.center.y < -0.45 and p.center.z < 1.15:
            faces.append(p)
    if not faces:
        return 0
    loops = [l for p in faces for l in p.loop_indices]
    us = [uv[l].uv.x for l in loops]
    vs = [uv[l].uv.y for l in loops]
    umin, umax, vmin, vmax = min(us), max(us), min(vs), max(vs)
    pt = patch or _patch()
    du = max(umax - umin, 1e-9)
    dv = max(vmax - vmin, 1e-9)
    for l in loops:
        u, v = uv[l].uv
        uv[l].uv = (pt["u0"] + (u - umin) / du * (pt["u1"] - pt["u0"]),
                    pt["v0"] + (v - vmin) / dv * (pt["v1"] - pt["v0"]))
    return len(faces)
