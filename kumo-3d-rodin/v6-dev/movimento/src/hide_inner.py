"""Esconde o que só aparece por dentro da boca aberta (sem mudar o Kumo de boca fechada).

Com a boca aberta, a câmera enxerga o oco da cabeça: a parte de trás das pálpebras
(verde) e do anel dos olhos. Este módulo:
  1. lança raios de vários pontos de vista de frente, com a boca aberta, e anota as faces
     das peças dos olhos que aparecem;
  2. para cada uma, com a boca FECHADA (em repouso e em todas as piscadas), lança raios em
     ~400 direções a partir dela: se NENHUM escapa da cabeça, ninguém a vê de fora
     (o raio sai a 4 mm da face: uma pele colada por cima, como o anel do olho sobre a
     cabeça, não conta como tampa, porque na tela as duas brigam e a de baixo aparece);
  3. só essas (vistas aberta, enterradas fechada) passam para o material do interior da
     boca e passam a parecer o céu da boca. De boca fechada nada muda.

  import hide_inner; hide_inner.apply()
"""
import math

import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

# só as pálpebras: o anel e o aro ficam colados na pele (a medição confunde as camadas)
ALVOS = ("KumoJogo_Palpebra",)


def _fib(n):
    g = math.pi * (3 - math.sqrt(5))
    out = []
    for i in range(n):
        z = 1 - 2 * (i + 0.5) / n
        r = math.sqrt(1 - z * z)
        out.append(Vector((math.cos(g * i) * r, math.sin(g * i) * r, z)))
    return out


def _world_bvh(objs, dg):
    verts, polys = [], []
    for o in objs:
        ev = o.evaluated_get(dg)
        me = ev.to_mesh()
        base = len(verts)
        verts += [ev.matrix_world @ v.co for v in me.vertices]
        polys += [[base + i for i in p.vertices] for p in me.polygons]
        ev.to_mesh_clear()
    return BVHTree.FromPolygons(verts, polys)


def _centers(o, dg):
    ev = o.evaluated_get(dg)
    me = ev.to_mesh()
    c = [ev.matrix_world @ p.center for p in me.polygons]
    ev.to_mesh_clear()
    return c


def _rest(rig):
    if rig.animation_data:
        rig.animation_data.action = None
    for b in rig.pose.bones:
        b.location = (0, 0, 0)
        b.rotation_quaternion = (1, 0, 0, 0)
        b.rotation_euler = (0, 0, 0)
        b.scale = (1, 1, 1)


def apply(rig=None, *, interior="Kumo_Boca_Interior", alvos=ALVOS,
          open_frames=(("Boca_Abrir", 7), ("Boca_Abrir", 13), ("Boca_Abrir", 19)),
          n_dirs=400, N=140, fov=0.8, dist=1.1, gap=0.004):
    sc = bpy.context.scene
    rig = rig or next(o for o in bpy.data.objects if o.type == "ARMATURE")
    meshes = [o for o in sc.objects if o.type == "MESH" and not o.hide_render and o.visible_get()]
    cand = [o for o in meshes if o.name.startswith(alvos)]
    off = []
    for o in meshes:
        for m in o.modifiers:
            if m.type != "ARMATURE" and m.show_viewport:
                m.show_viewport = False
                off.append(m)
    keep = rig.animation_data.action if rig.animation_data else None
    centro = rig.matrix_world @ rig.data.bones["jaw"].head_local

    # 1) boca aberta: o que aparece pela abertura (pontos de vista de frente e dos lados)
    vistas = []
    for el in (-30, -10, 10, 30):
        for az in (-75, -50, -25, 0, 25, 50, 75):
            a, e = math.radians(az), math.radians(el)
            p = centro + Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e))) * dist
            vistas.append((p, (centro - p).normalized()))
    vistos = {o.name: set() for o in cand}
    for act, fr in open_frames:
        if act not in bpy.data.actions:
            continue
        a = bpy.data.actions[act]
        rig.animation_data_create()
        rig.animation_data.action = a
        if a.slots:
            rig.animation_data.action_slot = a.slots[0]
        sc.frame_set(fr)
        dg = bpy.context.evaluated_depsgraph_get()
        for cam, fwd in vistas:
            right = fwd.cross(Vector((0, 0, 1))).normalized()
            up = right.cross(fwd)
            for i in range(N):
                for j in range(N):
                    d = (fwd + right * ((i / (N - 1) - 0.5) * fov) + up * ((j / (N - 1) - 0.5) * fov)).normalized()
                    ok, loc, nor, idx, ob, mx = sc.ray_cast(dg, cam, d)
                    if ok and ob.name in vistos:
                        vistos[ob.name].add(idx)

    # 2) boca fechada, várias piscadas: alguma direção escapa?
    _rest(rig)
    ctl = rig.pose.bones.get("controle_olhos")
    dirs = _fib(n_dirs)
    enterrada = {n: set(s) for n, s in vistos.items()}
    for p in (0.0, 0.25, 0.5, 0.75, 1.0):
        if ctl:
            ctl.location = (p, p, 0)
        bpy.context.view_layer.update()
        dg = bpy.context.evaluated_depsgraph_get()
        bvh = _world_bvh(meshes, dg)
        for o in cand:
            cs = _centers(o, dg)
            for i in list(enterrada[o.name]):
                for d in dirs:
                    if bvh.ray_cast(cs[i] + d * gap, d)[0] is None:   # escapou: dá para ver de fora
                        enterrada[o.name].discard(i)
                        break
    if ctl:
        ctl.location = (0, 0, 0)
    if rig.animation_data:
        rig.animation_data.action = keep
    for m in off:
        m.show_viewport = True

    # cópia própria do interior: o material original é compartilhado (bolsa da boca e
    # tampas das órbitas) e mudar a lista de usuários dele mexia na finalização
    base = bpy.data.materials[interior]
    mat = bpy.data.materials.get(interior + "_Oculto") or base.copy()
    mat.name = interior + "_Oculto"
    feito = {}
    for o in cand:
        so = enterrada[o.name]
        feito[o.name] = (len(vistos[o.name]), len(so))
        if not so:
            continue
        me = o.data
        if mat.name not in [x.name for x in me.materials if x]:
            me.materials.append(mat)
        slot = [x.name if x else None for x in me.materials].index(mat.name)
        for i in so:
            me.polygons[i].material_index = slot
        # contorno por Solidify com deslocamento de material: a casca da face trocada usaria
        # slot + k (fora da lista = o último, o interior vermelho vazando pela pele).
        # Garante que slot + k seja o mesmo material de contorno das outras faces.
        for md in o.modifiers:
            k = getattr(md, "material_offset", 0) if md.type == "SOLIDIFY" else 0
            if k > 0 and k < len(me.materials):
                while len(me.materials) <= slot + k:
                    me.materials.append(me.materials[k])
    return feito   # {objeto: (faces vistas pela boca, faces trocadas)}
