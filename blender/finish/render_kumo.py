"""Renderiza um personagem (o Kumo) antes/depois da finalização.

blender kumo_v8_movimento.blend -b --python render_kumo.py -- \\
    --out <pasta> [--textures <pasta com os png>] [--action Caminhar] [--frame 6]
    [--anim]   (renderiza a ação inteira em vez de um quadro)
    [--fix-mouth]  apaga a costura dos lábios (boca colada), ver fix_mouth.py
    [--cs cibernetico] Chromatic Shift no corpo; --cs-at 0.5,0,0 (parado) ou --cs-anim 10,40 (onda)
    [--save cena.blend] [--no-render]  guarda a cena montada (arquivo de vídeo)
"""
import os, sys, math
import bpy
import json
from mathutils import Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import iwaac_finish as fin

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
def arg(name, default=None):
    return argv[argv.index(name) + 1] if name in argv else default

out = arg("--out", "/tmp/kumo_finish")
os.makedirs(out, exist_ok=True)
sc = bpy.context.scene

# texturas com caminho quebrado: primeiro pelo caminho exato dentro do repositório
# (--repo <raiz do checkout>), porque há várias cópias com o mesmo nome em pastas antigas
repo = arg("--repo")
if repo:
    for im in bpy.data.images:
        fp = im.filepath
        if fp and "Kumo-Character/" in fp and not os.path.exists(bpy.path.abspath(fp)):
            cand = os.path.join(repo, fp.split("Kumo-Character/", 1)[1])
            if os.path.exists(cand):
                im.filepath = cand
                im.reload()
tex_dir = arg("--textures")
if tex_dir:
    found = {}
    for root, _, files in os.walk(tex_dir):
        for f in files:
            found.setdefault(f, os.path.join(root, f))
    for im in bpy.data.images:
        base = os.path.basename(im.filepath)
        if im.filepath and not os.path.exists(bpy.path.abspath(im.filepath)) and base in found:
            im.filepath = found[base]
            im.reload()

if "--fix-mouth" in argv:
    import fix_mouth
    print("[iwaac] boca:", fix_mouth.open_mouth())
if "--seam-lip" in argv:  # use com o modelo ORIGINAL (costura ainda presente)
    import fix_mouth
    print("[iwaac] costura dos lábios:", fix_mouth.seam_lip())
if "--fix-tongue" in argv:
    import fix_tongue
    print("[iwaac] língua:", fix_tongue.apply())

for _n in (arg("--hide", "") or "").split(","):  # diagnóstico: esconde peças pelo nome
    if _n and _n in bpy.data.objects:
        bpy.data.objects[_n].hide_render = True

_faltam = [im.filepath for im in bpy.data.images
           if im.filepath and im.source == "FILE" and not os.path.exists(bpy.path.abspath(im.filepath))]
if _faltam:  # sem isto o Blender renderiza tudo em rosa e ninguém percebe
    sys.exit("[iwaac] ERRO: texturas ausentes (passe --repo ou --textures): " + ", ".join(_faltam))

if "--gestos" in argv:  # cria as ações de gesto no rig (ver gestos.py)
    import gestos
    _a, _b = gestos.build(arm_dir=float(arg("--arm", 1.0)), think=tuple(json.loads(arg("--think", "[-55,-120]"))))
    print("[iwaac] gestos criados:", _a.name, _b.name)

# ação
rig = next((o for o in sc.objects if o.type == "ARMATURE"), None)
action = arg("--action")
if rig and action and action in bpy.data.actions:
    rig.animation_data_create()
    act = bpy.data.actions[action]
    rig.animation_data.action = act
    if hasattr(rig.animation_data, "action_slot") and act.slots:
        rig.animation_data.action_slot = act.slots[0]
    sc.frame_start, sc.frame_end = int(act.frame_range[0]), int(act.frame_range[1])
sc.frame_set(int(arg("--frame", sc.frame_start)))
if arg("--bones"):  # pose estática: {"osso": {"rot": [x,y,z] graus, "loc": [x,y,z]}}
    from mathutils import Euler
    if rig and rig.animation_data:
        rig.animation_data.action = None  # a pose atual fica; a ação não sobrescreve
    for _k, _v in json.loads(arg("--rigprops", "{}")).items():  # ex.: {"cabeca_estavel": 0}
        rig[_k] = _v
    for _bn, _t in json.loads(arg("--bones")).items():
        _pb = rig.pose.bones[_bn]
        if "rot" in _t:
            _pb.rotation_mode = "QUATERNION"
            _pb.rotation_quaternion = Euler([math.radians(d) for d in _t["rot"]], "XYZ").to_quaternion()
        if "loc" in _t:
            _pb.location = _t["loc"]
    bpy.context.view_layer.update()

# enquadramento pelo tamanho do personagem
meshes = [o for o in sc.objects if o.type == "MESH" and not o.hide_render]
pts = [o.matrix_world @ Vector(c) for o in meshes for c in o.bound_box]
lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
center, height = (lo + hi) / 2, hi.z - lo.z

cam = bpy.data.objects.new("cam_finish", bpy.data.cameras.new("cam_finish"))
sc.collection.objects.link(cam); sc.camera = cam
cam.data.lens = 50
dist = height * 2.6
ang = math.radians(float(arg("--angle", -28)))   # 3/4 de frente (-Y é a frente)
cam.location = center + Vector((math.sin(-ang) * dist * -1, -math.cos(ang) * dist, height * 0.12))
cam.rotation_euler = (center + Vector((0, 0, -height * 0.04)) - cam.location).to_track_quat("-Z", "Y").to_euler()
if arg("--closeup"):  # close no rosto: fator de distância (0.5 = bem perto), mira na mandíbula
    _rig = next(o for o in sc.objects if o.type == "ARMATURE")
    _c = _rig.matrix_world @ _rig.pose.bones["jaw"].head
    _d = height * float(arg("--closeup"))
    cam.location = _c + Vector((math.sin(-ang) * _d * -1, -math.cos(ang) * _d, _d * 0.15))
    cam.rotation_euler = (_c - cam.location).to_track_quat("-Z", "Y").to_euler()

# chão e fundo
bpy.ops.mesh.primitive_plane_add(size=height * 20, location=(center.x, center.y, lo.z))
floor = bpy.context.object
fm = bpy.data.materials.new("chao"); fm.use_nodes = True
fb = fm.node_tree.nodes["Principled BSDF"]
fb.inputs["Base Color"].default_value = (0.09, 0.07, 0.12, 1); fb.inputs["Roughness"].default_value = 0.9
floor.data.materials.append(fm)
TRANSPARENT = "--transparent" in argv
if TRANSPARENT:  # fundo transparente: o chão continua iluminando o Kumo, mas não aparece
    floor.visible_camera = False
w = sc.world or bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
w.node_tree.nodes["Background"].inputs[0].default_value = (0.035, 0.025, 0.06, 1)
w.node_tree.nodes["Background"].inputs[1].default_value = float(arg("--ambient", 0.6 if arg("--look", "atual") == "anterior" else 1.0))

fin.setup_render(sc)
fin.light_rig(sc, target=tuple(center), size=height / 1.6)
_fill = float(arg("--underfill", 0 if arg("--look", "atual") == "anterior" else 600))  # luz suave por baixo/frente: o queixo não fica no escuro
if _fill > 0:
    _ld = bpy.data.lights.new("IWAAC_Under", "AREA"); _ld.energy = _fill * (height / 1.6) ** 2
    _ld.color = (0.75, 0.8, 1.0); _ld.size = height
    _uo = bpy.data.objects.new("IWAAC_Under", _ld); sc.collection.objects.link(_uo)
    _uo.location = center + Vector((0, -height * 2.2, -height * 0.35))
    _uo.rotation_euler = (center - _uo.location).to_track_quat("-Z", "Y").to_euler()
if arg("--res"):  # ex.: 1080x1350 (post do Instagram)
    sc.render.resolution_x, sc.render.resolution_y = (int(v) for v in arg("--res").split("x"))
if TRANSPARENT:
    sc.render.film_transparent = True
    sc.render.image_settings.color_mode = "RGBA"
sc.render.resolution_percentage = int(arg("--percent", 50))
sc.eevee.taa_render_samples = int(arg("--samples", 16))
sc.render.image_settings.file_format = "PNG"
if TRANSPARENT:
    sc.render.image_settings.color_mode = "RGBA"

def still(name):
    sc.render.filepath = os.path.join(out, name)
    bpy.ops.render.render(write_still=True)

if "--anim" not in argv and "--no-before" not in argv:
    sc.compositing_node_group = None
    still("kumo_antes.png")
import json
sc.view_settings.exposure = float(arg("--exposure", 0))
# Sombra fraca por padrão + luz de preenchimento por baixo (--underfill 600): com o tom do cone
# (0.36,0.22,0.72) o queixo, que olha para baixo e fica sem luz, vira uma mancha marrom-oliva
# que parece uma boca aberta.
SOFT = {"cel": 0.6, "shadow_tint": [0.95, 0.92, 1.0], "shadow_mix": 0.95}
# Aparência anterior (render de referência do Caio, 04/12): sombra roxa em degraus, sem luz
# de preenchimento e com fundo mais escuro. Só muda a aparência: boca, língua, anel e
# texturas continuam os mesmos.
LOOK_ANTERIOR = {"cel": 0.3, "shadow_tint": [0.36, 0.22, 0.72], "shadow_mix": 0.85, "steps": [0.22, 0.55]}
if arg("--look", "atual") == "anterior":
    SOFT = LOOK_ANTERIOR
CS_MATS = []
if arg("--cs"):  # Chromatic Shift (kumo-chromatic-shift/): --cs <paleta> [--cs-region body|head]
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "kumo-chromatic-shift"))
    import chromatic_shift as cs
    _k = bpy.data.objects["Kumo"]
    _fr = sc.frame_current
    if rig:  # mede em repouso (a distância pela pele e a testa não podem depender da pose)
        rig.data.pose_position = "REST"; bpy.context.view_layer.update()
    _info = cs.bake_attributes(_k, region=arg("--cs-region", "body"))
    _fol = sorted([o for o in sc.objects if o.type == "MESH" and o.name.startswith(
        ("KumoJogo_Palpebra", "KumoOlho_Anel", "KumoOlho_Aro", "KumoOlho_Iris"))],
        key=lambda o: 0 if o.name.startswith("KumoOlho_Anel") else 1)
    _info["followers"] = cs.bake_followers(_k, _fol)
    CS_MATS = cs.install(_k, followers=_fol, palette=arg("--cs"))
    for _o in _fol:  # íris e aro também mudam (decisão do Caio)
        if _o.name.startswith("KumoOlho_"):
            for _sl in _o.material_slots:
                if _sl.material and _sl.material.node_tree.nodes.get("CS"):
                    _sl.material.node_tree.nodes["CS"].inputs["Eye Mode"].default_value = 1.0
    if rig:
        rig.data.pose_position = "POSE"
    sc.frame_set(_fr)
    print("[cs]", json.dumps(_info))
print("[iwaac]", fin.apply(sc, render=False, shading=("--no-shading" not in argv), comp=("--no-comp" not in argv),
                                  outlines=("--no-outline" not in argv),
                                  ring_kw=json.loads(arg("--ring", "{}")),
                                  **({"displace_px": 0, "vignette": 0, "chroma": 0} if TRANSPARENT else {}),
                                  shading_kw={**SOFT, **json.loads(arg("--shading", "{}"))}))
for _m in CS_MATS:
    cs.add_glow_output(_m, strength=4.0)
if CS_MATS and arg("--cs-at"):  # onda parada: "progresso,ativação,faíscas"
    _k = bpy.data.objects["Kumo"]
    _k["cs_progress"], _k["cs_activation"], _k["cs_afterglow"] = (float(v) for v in arg("--cs-at").split(","))
if CS_MATS and arg("--cs-anim"):  # "início,duração" em quadros: ativação, onda e faíscas
    _k = bpy.data.objects["Kumo"]
    _a, _d = (int(v) for v in arg("--cs-anim").split(","))
    _keys = {_a: (0, 0, 0), _a + 9: (0, 1, 0), _a + 12: (0.0, 1, 0), _a + 20: (None, 0.3, None),
             _a + 28: (None, 0, None), _a + 12 + _d: (1.0, None, 0), _a + 16 + _d: (None, None, 1),
             _a + 28 + _d: (None, None, 0)}
    for _f, _vals in _keys.items():
        for _pr, _v in zip(("cs_progress", "cs_activation", "cs_afterglow"), _vals):
            if _v is not None:
                _k[_pr] = _v; _k.keyframe_insert(f'["{_pr}"]', frame=_f)
if "--seam-lip" in argv:
    import fix_mouth
    print("[iwaac] costura some ao abrir:", fix_mouth.fade_seam())
if "--chin-lit" in argv:
    import fix_mouth
    print("[iwaac] queixo sem sombra:", fix_mouth.chin_lit())

if arg("--probe"):  # diagnóstico: "x,y;x,y" em pixels da imagem final -> objeto, face e se é o verso
    _dg = bpy.context.evaluated_depsgraph_get()
    _W = sc.render.resolution_x * sc.render.resolution_percentage / 100
    _H = sc.render.resolution_y * sc.render.resolution_percentage / 100
    _fr = [cam.matrix_world @ v for v in cam.data.view_frame(scene=sc)]  # tr, br, bl, tl
    for _pt in arg("--probe").split(";"):
        _x, _y = (float(t) for t in _pt.split(","))
        _u, _v = _x / _W, _y / _H
        _top = _fr[3].lerp(_fr[0], _u); _bot = _fr[2].lerp(_fr[1], _u)
        _p = _top.lerp(_bot, _v); _o = cam.matrix_world.translation; _d = (_p - _o).normalized()
        _hits = []
        for _k in range(4):
            _ok, _loc, _nor, _idx, _ob, _mx = sc.ray_cast(_dg, _o, _d)
            if not _ok: break
            _hits.append((_ob.name, _idx, "VERSO" if _nor.dot(_d) > 0 else "frente"))
            _o = _loc + _d * 1e-4
        print("[probe]", _pt, _hits)
if "--faceid" in argv:  # diagnóstico: cada face do Kumo com uma cor única (r = i % 256, g = i // 256)
    _o = bpy.data.objects["Kumo"]; _me = _o.data
    if "fid" in _me.attributes: _me.attributes.remove(_me.attributes["fid"])
    _at = _me.attributes.new("fid", "FLOAT_COLOR", "FACE")
    for _p in _me.polygons: _at.data[_p.index].color = ((_p.index % 256) / 255, (_p.index // 256) / 255, 0.5, 1)
    _m = bpy.data.materials.new("faceid"); _m.use_nodes = True; _nt = _m.node_tree; _nt.nodes.clear()
    _a = _nt.nodes.new("ShaderNodeAttribute"); _a.attribute_name = "fid"
    _e = _nt.nodes.new("ShaderNodeEmission"); _out = _nt.nodes.new("ShaderNodeOutputMaterial")
    _nt.links.new(_a.outputs["Color"], _e.inputs["Color"]); _nt.links.new(_e.outputs[0], _out.inputs["Surface"])
    for _s in _o.material_slots: _s.material = _m
    for _md in _o.modifiers:
        if _md.type != "ARMATURE": _md.show_render = False
    sc.view_settings.view_transform = "Raw"; sc.view_settings.exposure = 0
    sc.render.filter_size = 0; sc.eevee.taa_render_samples = 1; sc.compositing_node_group = None
    sc.render.image_settings.color_depth = "16" if sc.render.image_settings.file_format == "PNG" else sc.render.image_settings.color_depth
if arg("--save"):  # guarda a cena pronta (arquivo de vídeo): finalização, câmera, luzes e efeito
    bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(arg("--save")), copy=True, compress=True)
    print("[iwaac] cena salva em", arg("--save"))
if "--no-render" in argv:
    sys.exit(0)
if "--anim" in argv:
    sc.render.use_overwrite = False
    sc.frame_step = int(arg("--step", 1))  # 3 = 8 fps a partir de 24 fps
    sc.render.filepath = os.path.join(out, "frames", "k_")
    bpy.ops.render.render(animation=True)
else:
    still(arg("--name", "kumo_depois.png"))
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, "kumo_finish.blend"), copy=True)
