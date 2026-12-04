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

