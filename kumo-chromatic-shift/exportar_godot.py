"""Exporta o Kumo do jogo com os dados do Chromatic Shift para o Godot.

    blender -b kumo_v8_jogo.blend --python kumo-chromatic-shift/exportar_godot.py -- \
        --out kumo-chromatic-shift/godot/kumo_v8_jogo_cs.glb

Abre o modelo do jogo (não salva por cima dele), grava a onda na pose de
repouso e exporta um GLB à parte. O kumo_v8_jogo.glb padrão continua igual.

Onde ficam os dados (o Godot lê UV2 e COLOR no shader):
    UV2   = (cs_dist, cs_facet_t)          distância da onda e chegada por faceta
    COLOR = (cs_noise, cs_facet_rand, 0, 1)
Peças sem UV própria (pálpebras) ganham uma "UVMap" vazia antes, para a
camada CS cair sempre no segundo canal.
"""

import os
import sys

import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import chromatic_shift as cs  # noqa: E402

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []


def arg(name, default=None):
    return argv[argv.index(name) + 1] if name in argv else default


out = os.path.abspath(arg("--out", os.path.join(HERE, "godot", "kumo_v8_jogo_cs.glb")))
os.makedirs(os.path.dirname(out), exist_ok=True)

rig = bpy.data.objects["Kumo_Rig"]
skin = bpy.data.objects["Kumo"]
followers = [o for o in bpy.data.objects if o.type == "MESH" and o.name.startswith("KumoJogo_Palpebra")]
followers += sorted((o for o in bpy.data.objects if o.type == "MESH" and o.name.startswith(
    ("KumoOlho_Anel", "KumoOlho_Aro", "KumoOlho_Iris"))), key=lambda o: not o.name.startswith("KumoOlho_Anel"))

rig.data.pose_position = "REST"
bpy.context.view_layer.update()
info = cs.bake_attributes(skin, region="body")
info["followers"] = cs.bake_followers(skin, followers)
rig.data.pose_position = "POSE"
bpy.context.view_layer.update()


def pack(ob, per_vertex=False):
    """per_vertex: peças lisas (pálpebras, olhos) usam o valor de faceta da
    primeira face de cada vértice. Sem isso cada triângulo vira solto no GLB
    (a pálpebra passava de 10 mil para 37 mil vértices)."""
    me = ob.data
    nv, nf = len(me.vertices), len(me.polygons)
    dist, noise = [0.0] * nv, [0.5] * nv
    ft, fr = [0.0] * nf, [0.0] * nf
    me.attributes["cs_dist"].data.foreach_get("value", dist)
    me.attributes["cs_noise"].data.foreach_get("value", noise)
    me.attributes["cs_facet_t"].data.foreach_get("value", ft)
    me.attributes["cs_facet_rand"].data.foreach_get("value", fr)
    if not me.uv_layers:  # UV nova vem desdobrada por face: zera, senão separa tudo
        me.uv_layers.new(name="UVMap").data.foreach_set("uv", [0.0] * (2 * len(me.loops)))
    uv = me.uv_layers.get("CS") or me.uv_layers.new(name="CS")
    for name in ("CS",):
        if name in me.color_attributes:
            me.color_attributes.remove(me.color_attributes[name])
    col = me.color_attributes.new("CS", "FLOAT_COLOR", "CORNER")
    me.color_attributes.active_color = col
    owner = [-1] * nv
    for p in me.polygons:
        for v in p.vertices:
            if owner[v] < 0:
                owner[v] = p.index
    uvs, cols = [], []
    for p in me.polygons:
        for li in p.loop_indices:
            v = me.loops[li].vertex_index
            f = owner[v] if per_vertex else p.index
            uvs += (min(dist[v], 4.0), ft[f])
            cols += (noise[v], fr[f], 0.0, 1.0)
    uv.data.foreach_set("uv", uvs)
    col.data.foreach_set("color", cols)
    # o primeiro canal continua o da textura
    me.uv_layers.active_index = 0
    for i, layer in enumerate(me.uv_layers):
        layer.active_render = i == 0


pack(skin)
for ob in followers:
    pack(ob, per_vertex=True)

# texturas dos olhos: o .blend guarda "jogo/olho_*.png" relativo à pasta de onde o
# exportar.py rodou; aqui resolve pela pasta do próprio .blend
blend_dir = os.path.dirname(bpy.data.filepath)
for im in bpy.data.images:
    if im.source == "FILE" and not os.path.exists(bpy.path.abspath(im.filepath)):
        cand = os.path.join(blend_dir, os.path.basename(im.filepath))
        if os.path.exists(cand):
            im.filepath = cand
            im.reload()

# mesma seleção do exportar.py do modelo
names = [o.name for o in bpy.data.objects if o.type == "MESH" and (
    o.name in ("Kumo", "Kumo_Boca", "Kumo_Lingua", "Kumo_Contorno") or o.name.startswith(("KumoOlho_", "KumoJogo_")))]
for o in bpy.context.selected_objects:
    o.select_set(False)
for n in names + [rig.name]:
    bpy.data.objects[n].select_set(True)
bpy.context.view_layer.objects.active = rig

bpy.ops.export_scene.gltf(
    filepath=out, export_format="GLB", use_selection=True, export_apply=False,
    export_skins=True, export_animations=True, export_animation_mode="ACTIONS",
    export_all_influences=False, export_morph=True, export_morph_animation=True,
    export_texcoords=True, export_vertex_color="ACTIVE", export_all_vertex_colors=False,
    export_active_vertex_color_when_no_material=True)
print("[cs-godot]", out, info)
