"""Abre de verdade a boca do Kumo (corrige a "boca colada").

Causa (medida no kumo_v8_movimento.blend): na linha do lábio existe uma faixa de
~50 faces quase sem largura (área em repouso ~0,00001 m²) cujos vértices dividem
o peso entre `head` e `jaw` (~0,5/0,5). Fechada, é só a costura entre os lábios;
aberta, ela estica de 10 a 23 vezes e vira uma parede de pele verde ligando o
lábio de cima ao de baixo.

Correção: apagar essa faixa na malha da pele e na do contorno. Os dois lábios
viram bordas livres, uma presa à cabeça e outra à mandíbula, e o interior da
boca aparece pela abertura. As duas fileiras de vértices da costura são soldadas
(coincidem em repouso), para a boca fechada não mostrar um vão serrilhado.

Não salva nada: roda sobre a cena aberta (uma cópia em memória).
"""
import bmesh
import bpy


def _jaw_weights(obj):
    g = obj.vertex_groups.get("jaw")
    w = [0.0] * len(obj.data.vertices)
    if g is None:
        return w
    for v in obj.data.vertices:
        for e in v.groups:
            if e.group == g.index:
                w[v.index] = e.weight
    return w


def _snap_lip_vertices(obj, bm, touched):
    """Vértices da costura ficaram com ~0,5 de peso: viravam uma ponta verde.
    Cada um passa a seguir só o lábio a que as faces restantes o ligam."""
    jg, hg = obj.vertex_groups.get("jaw"), obj.vertex_groups.get("head")
    dl = bm.verts.layers.deform.active
    if jg is None or hg is None or dl is None:
        return
    bm.verts.ensure_lookup_table()
    jw = lambda v: v[dl].get(jg.index, 0.0)
    for i in touched:
        v = bm.verts[i]
        if not 0.25 < jw(v) < 0.75:
            continue
        near = [u for f in v.link_faces for u in f.verts if u is not v and not 0.25 < jw(u) < 0.75]
        if not near:
            continue
        lower = sum(jw(u) for u in near) / len(near) > 0.5
        v[dl][jg.index] = 1.0 if lower else 0.0
        v[dl][hg.index] = 0.0 if lower else 1.0


def open_mouth(objects=("Kumo", "Kumo_Contorno"), *, min_spread=0.35, max_rest_area=0.001):
    """Apaga a costura dos lábios. Devolve {objeto: faces apagadas}.

    Apagar a costura faz alguns vértices trocarem de lábio, o que cria novas
    faces finas esticadas; por isso repete até não sobrar nenhuma.
    """
    done = {}
    for name in objects:
        obj = bpy.data.objects.get(name)
        if obj is None or obj.type != "MESH":
            continue
        jg = obj.vertex_groups.get("jaw")
        bm = bmesh.new()
        bm.from_mesh(obj.data)
        dl = bm.verts.layers.deform.active
        if jg is None or dl is None:
            bm.free()
            done[name] = 0
            continue
        sc = obj.matrix_world.to_scale()
        k = sc.x * sc.y
        jw = lambda v: v[dl].get(jg.index, 0.0)
        total = 0
        cmap = {}  # vértice -> centroides (em repouso) das faces da costura que o usavam
        for _ in range(6):
            bm.faces.ensure_lookup_table()
            bad = []
            for f in bm.faces:
                ws = [jw(v) for v in f.verts]
                if max(ws) - min(ws) >= min_spread and f.calc_area() * k < max_rest_area:
                    bad.append(f)
            if not bad:
                break
            touched = {v.index for f in bad for v in f.verts}
            for f in bad:
                c = f.calc_center_median().copy()
                for v in f.verts:
                    cmap.setdefault(v.index, []).append(c)
            total += len(bad)
            bmesh.ops.delete(bm, geom=bad, context="FACES_ONLY")
            _snap_lip_vertices(obj, bm, touched)
        # Solda as duas fileiras da costura: cada vértice vai para a média dos centroides
        # das faces apagadas que o usavam. Em repouso elas já estavam a milímetros uma da
        # outra; assim coincidem e a boca fechada não mostra o vão vermelho em zigue-zague.
        for i, cs in cmap.items():
            v = bm.verts[i]
            if v.is_valid:
                v.co = sum(cs, type(cs[0])((0, 0, 0))) / len(cs)
        bm.to_mesh(obj.data)
        bm.free()
        obj.data.update()
        done[name] = total
    return done



def seam_lip(obj_name="Kumo", rig=None, skin="Kumo_Quad_Toon", *, min_spread=0.35, max_rest_area=0.001):
    """Alternativa ao corte: mantém a costura dos lábios, num material próprio.

    Fechada, a costura é pele (sem fresta, como no modelo original). O material dela some
    (fica transparente) conforme a mandíbula gira, então aberta não vira parede de pele.
    Chame fade_seam() depois da finalização, que reescreve a saída dos materiais.
    """
    obj = bpy.data.objects[obj_name]
    jg = obj.vertex_groups["jaw"].index
    me = obj.data
    jw = [0.0] * len(me.vertices)
    for v in me.vertices:
        for e in v.groups:
            if e.group == jg:
                jw[v.index] = e.weight
    src = bpy.data.materials[skin]
    lip = src.copy()
    lip.name = "Kumo_Labio"
    me.materials.append(lip)
    slot = len(me.materials) - 1
    sc = obj.matrix_world.to_scale()
    n = 0
    for p in me.polygons:
        ws = [jw[i] for i in p.vertices]
        if max(ws) - min(ws) >= min_spread and p.area * sc.x * sc.y < max_rest_area:
            p.material_index = slot
            n += 1
    return n


def fade_seam(rig=None, k=60.0):
    """Costura transparente com a boca aberta (driver no giro da mandíbula)."""
    mat = bpy.data.materials.get("Kumo_Labio")
    if mat is None:
        return False
    rig = rig or next(o for o in bpy.data.objects if o.type == "ARMATURE")
    nt = mat.node_tree
    out = next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL" and n.is_active_output)
    src = out.inputs["Surface"].links[0].from_socket
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    mix = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(src, mix.inputs[1])
    nt.links.new(tr.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs["Surface"])
    fc = mix.inputs["Fac"].driver_add("default_value")
    d = fc.driver
    d.type = "SCRIPTED"
    v = d.variables.new()
    v.name, v.type = "w", "TRANSFORMS"
    t = v.targets[0]
    t.id, t.bone_target, t.transform_type, t.transform_space = rig, "jaw", "ROT_W", "LOCAL_SPACE"
    t.rotation_mode = "QUATERNION"
    d.expression = f"min(1.0, max(0.0, (1.0 - w) * {k}))"
    if hasattr(mat, "surface_render_method"):
        mat.surface_render_method = "DITHERED"
    return True


def chin_lit(obj_name="Kumo", skin_materials=("Kumo_Quad_Toon", "Kumo_Labio"), gain=1.5):
    """Queixo sem a sombra em degraus (fica como no modelo original, verde liso).

    Grava o peso do osso `jaw` como atributo e, no material já finalizado, faz o fator
    claro/sombra = max(degrau, atributo). Chame depois da finalização.
    """
    obj = bpy.data.objects[obj_name]
    me = obj.data
    jg = obj.vertex_groups["jaw"].index
    vals = [0.0] * len(me.vertices)
    for v in me.vertices:
        for e in v.groups:
            if e.group == jg:
                vals[v.index] = min(1.0, e.weight * gain)
    if "iw_lit" in me.attributes:
        me.attributes.remove(me.attributes["iw_lit"])
    me.attributes.new("iw_lit", "FLOAT", "POINT").data.foreach_set("value", vals)
    done = 0
    for name in skin_materials:
        mat = bpy.data.materials.get(name)
        if not mat:
            continue
        nt = mat.node_tree
        b = next((n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"), None)
        em = next((n for n in nt.nodes if n.type == "EMISSION" and n.inputs["Color"].is_linked
                   and n.outputs[0].is_linked), None)
        if b is None or em is None or not b.inputs["Base Color"].is_linked:
            continue
        # cor final = mistura(cor finalizada, cor da textura, atributo): queixo = textura lisa
        at = nt.nodes.new("ShaderNodeAttribute")
        at.attribute_name = "iw_lit"
        mx = nt.nodes.new("ShaderNodeMix")
        mx.data_type = "RGBA"
        nt.links.new(at.outputs["Fac"], mx.inputs["Factor"])
        nt.links.new(em.inputs["Color"].links[0].from_socket, mx.inputs["A"])
        nt.links.new(b.inputs["Base Color"].links[0].from_socket, mx.inputs["B"])
        nt.links.new(mx.outputs["Result"], em.inputs["Color"])
        done += 1
    return done


def seal_seam(obj_name="Kumo", rig=None, *, bone="labio_costura", min_spread=0.35, max_rest_area=0.001,
              open_deg=1.5, lip_reach=0.02):
    """Versão da costura para o jogo e a Central (a boca aprovada, sem driver de material).

    A costura dos lábios vira uma faixa solta presa a um osso próprio, `labio_costura`
    (filho de `head`, no meio da boca). Com a mandíbula fechada o osso fica em escala 1 e
    a faixa é exatamente a do modelo original: pele, sem fresta escura. Uma restrição
    Transform encolhe o osso a zero quando a mandíbula abre mais que `open_deg` graus,
    e a faixa some dentro da boca (não vira parede de pele).

    No glTF/FBX a restrição sai gravada em cada quadro das animações (o exportador as
    amostra). Fora delas, o motor faz o mesmo: escala do osso = 1 se a mandíbula está
    fechada (giro X entre -open_deg e 0), senão 0.
    """
    import math
    from mathutils import Vector
    obj = bpy.data.objects[obj_name]
    rig = rig or next(o for o in bpy.data.objects if o.type == "ARMATURE")
    jg = obj.vertex_groups["jaw"].index
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    dl = bm.verts.layers.deform.active
    sc = obj.matrix_world.to_scale()
    k = sc.x * sc.y
    jw = lambda v: v[dl].get(jg, 0.0)
    bad = [f for f in bm.faces
           if max(jw(v) for v in f.verts) - min(jw(v) for v in f.verts) >= min_spread
           and f.calc_area() * k < max_rest_area]
    if not bad:
        bm.free()
        return 0
    out = bmesh.ops.split(bm, geom=bad, use_only_faces=False)
    strip = {v for g in out["geom"] if isinstance(g, bmesh.types.BMFace) for v in g.verts}
    centro = obj.matrix_world @ (sum((v.co for v in strip), Vector()) / len(strip))
    # bordas dos lábios: vértices com peso dividido (~0,5) esticavam faces de um lábio até o
    # outro (triângulo verde na boca aberta). Cada um passa a seguir o lábio dos vizinhos.
    perto = lambda v: min((u.co - v.co).length for u in strip) < lip_reach
    borda = [v for v in bm.verts if v not in strip and 0.25 < jw(v) < 0.75 and perto(v)]
    bm.verts.index_update()
    _snap_lip_vertices(obj, bm, {v.index for v in borda})
    print("[seal_seam] bordas dos lábios ajustadas:", len(borda))
    vg = obj.vertex_groups.get(bone) or obj.vertex_groups.new(name=bone)
    for v in strip:
        v[dl].clear()
        v[dl][vg.index] = 1.0
    bm.to_mesh(obj.data)
    bm.free()
    obj.data.update()

    # osso: filho da cabeça, no centro da faixa, apontando para trás (para dentro da boca)
    prev = bpy.context.view_layer.objects.active
    mode = rig.mode
    bpy.context.view_layer.objects.active = rig
    bpy.ops.object.mode_set(mode="EDIT")
    eb = rig.data.edit_bones
    b = eb.get(bone) or eb.new(bone)
    loc = rig.matrix_world.inverted() @ centro
    b.head = loc
    b.tail = loc + Vector((0, 0.01, 0))
    b.roll = 0
    b.parent = eb["head"]
    b.use_deform = True
    bpy.ops.object.mode_set(mode="POSE")
    pb = rig.pose.bones[bone]
    for c in list(pb.constraints):
        pb.constraints.remove(c)
    c = pb.constraints.new("TRANSFORM")
    c.name = "Some_ao_abrir"
    c.target, c.subtarget = rig, "jaw"
    c.owner_space = c.target_space = "LOCAL"
    c.map_from, c.map_to = "ROTATION", "SCALE"
    c.from_rotation_mode = "XYZ"
    c.from_min_x_rot, c.from_max_x_rot = -math.radians(open_deg), 0.0
    for ax in "xyz":
        setattr(c, f"to_min_{ax}_scale", 0.0)
        setattr(c, f"to_max_{ax}_scale", 1.0)
    c.map_to_x_from = c.map_to_y_from = c.map_to_z_from = "X"
    c.use_motion_extrapolate = False
    bpy.ops.object.mode_set(mode=mode if mode != "EDIT" else "OBJECT")
    bpy.context.view_layer.objects.active = prev
    return len(bad)
