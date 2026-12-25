extends SceneTree
## Validação ampliada do e1e5 no Godot 4.4: misturas de animação, troca suave (crossfade),
## rotação da cabeça por código e LookAtModifier3D (sozinho e por cima de uma animação).
## godot --rendering-driver opengl3 --path <projeto> --script validar_ampliado.gd -- <cena.glb> <saida.json> <pasta_malhas> <rotulo> [so_misturas]
## Para cada amostra grava: rotação relativa head/neck lida pelo script, valores finais das 6 shape keys,
## valores que a animação misturada traria sozinha, a pose de todos os ossos (repouso⁻¹·pose)
## e, em parte das amostras, a malha deformada pelo próprio Godot.

const CHAVES := ["frente", "tras", "lado_E", "lado_D", "giro_E", "giro_D"]
const PARES := [["KQ_Trotar", "O_Agachar"], ["KQ_Dancar", "O_Duvida"], ["KQ_Levar_Golpe", "O_Pensando"]]

var sk: Skeleton3D
var malha: MeshInstance3D
var ctl: Node
var idx := []
var ultimo := {}
var amostras := []
var pasta := ""
var rotulo := ""

func _vals() -> Array:
	var v := []
	for i in idx: v.append(malha.get_blend_shape_value(i))
	return v

## Chamado no mesmo sinal, logo depois do script de controle: lê a pose final (com modificadores).
func _gravar_sinal() -> void:
	var q: Quaternion = ctl.call("rotacao_relativa")
	var ossos := []
	for i in sk.get_bone_count():
		var t := sk.get_bone_rest(i).affine_inverse() * sk.get_bone_pose(i)
		var r := t.basis.orthonormalized().get_rotation_quaternion(); var s := t.basis.get_scale()
		ossos.append([r.x, r.y, r.z, r.w, t.origin.x, t.origin.y, t.origin.z, s.x, s.y, s.z])
	ultimo = {"q": [q.x, q.y, q.z, q.w], "final": _vals(), "ossos": ossos}

func _salvar_malha(caminho: String) -> void:
	var mix: ArrayMesh = malha.bake_mesh_from_current_blend_shape_mix()
	var tmp := MeshInstance3D.new(); tmp.mesh = mix; tmp.skin = malha.skin
	malha.get_parent().add_child(tmp); tmp.skeleton = tmp.get_path_to(sk)
	var am := tmp.bake_mesh_from_current_skeleton_pose()
	var f := FileAccess.open(caminho, FileAccess.WRITE)
	for s in am.get_surface_count():
		for p in am.surface_get_arrays(s)[Mesh.ARRAY_VERTEX]:
			f.store_float(p.x); f.store_float(p.y); f.store_float(p.z)
	f.close(); tmp.get_parent().remove_child(tmp); tmp.free()

## Espera o sinal da pose nova, guarda a amostra e, se pedido, a malha.
func _amostra(teste: String, tag: String, anim_vals, com_malha: bool) -> void:
	ultimo = {}
	await process_frame
	if ultimo.is_empty():   # pose não mudou: o esqueleto não emite o sinal
		_gravar_sinal()
	var a := ultimo.duplicate()
	a["teste"] = teste; a["tag"] = tag; a["anim"] = anim_vals
	if com_malha:
		await process_frame
		a["malha"] = "%s_%s_%d.f32" % [rotulo, teste, amostras.size()]
		_salvar_malha(pasta + "/" + a["malha"])
	amostras.append(a)

func _initialize() -> void:
	var arg := OS.get_cmdline_user_args()
	pasta = arg[2]; rotulo = arg[3]
	var so_misturas := arg.size() > 4 and arg[4] == "so_misturas"
	var cena: Node = load(arg[0]).instantiate()
	root.add_child(cena)
	await process_frame
	for m in cena.find_children("*", "MeshInstance3D", true, false):
		if m.find_blend_shape_by_name("Corr_cabeca_frente") >= 0: malha = m
	sk = malha.get_node(malha.skeleton)
	for k in CHAVES: idx.append(malha.find_blend_shape_by_name("Corr_cabeca_" + k))
	var ap: AnimationPlayer = cena.find_children("*", "AnimationPlayer", true, false)[0]
	ap.callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL
	ctl = Node.new(); ctl.set_script(load("res://corretiva_cabeca.gd")); ctl.set("skeleton", sk); ctl.set("malha", malha)
	cena.add_child(ctl)
	sk.skeleton_updated.connect(_gravar_sinal)   # conectado depois do script: roda logo após ele
	var dt := 1.0 / 24.0

	# A. Mistura de duas animações (AnimationTree, Blend2) em 3 proporções
	ap.active = false
	var tree := AnimationTree.new()
	tree.add_animation_library("", ap.get_animation_library(""))
	cena.add_child(tree); tree.root_node = tree.get_path_to(cena)
	tree.callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL
	for par in PARES:
		for mix in [0.25, 0.5, 0.75]:
			var bt := AnimationNodeBlendTree.new()
			var na := AnimationNodeAnimation.new(); na.animation = par[0]
			var nb := AnimationNodeAnimation.new(); nb.animation = par[1]
			var b2 := AnimationNodeBlend2.new()
			bt.add_node("a", na); bt.add_node("b", nb); bt.add_node("mix", b2)
			bt.connect_node("mix", 0, "a"); bt.connect_node("mix", 1, "b"); bt.connect_node("output", 0, "mix")
			tree.tree_root = bt; tree.active = true
			tree.set("parameters/mix/blend_amount", mix)
			for k in 24:
				tree.advance(dt if k > 0 else 0.0)
				await _amostra("mistura", "%s+%s@%.2f t%d" % [par[0], par[1], mix, k], _vals(), k % 6 == 3)
	tree.active = false

	# B. Troca suave de animação no AnimationPlayer (crossfade de 0,5 s)
	ap.active = true
	for par in PARES:
		ap.play(par[0]); ap.seek(0.0, true); ap.advance(0.25)
		ap.play(par[1], 0.5)
		for k in 16:
			ap.advance(dt)
			await _amostra("crossfade", "%s>%s t%d" % [par[0], par[1], k], _vals(), k % 5 == 2)
	ap.stop(); ap.active = false
	if so_misturas:
		_fim(arg[1]); return

	# C. Cabeça girada por código, a partir do repouso (1 grau por passo, 3 eixos, e um cone com giro)
	sk.reset_bone_poses()
	var h := sk.find_bone("head")
	var rest_h := sk.get_bone_rest(h).basis.get_rotation_quaternion()
	var eixos := {"X": Vector3(1, 0, 0), "Y": Vector3(0, 1, 0), "Z": Vector3(0, 0, 1)}
	for e in eixos:
		for g in range(-60, 61):
			sk.set_bone_pose_rotation(h, rest_h * Quaternion(eixos[e], deg_to_rad(g)))
			await _amostra("codigo_" + e, str(g), null, g % 20 == 10)
	for k in 37:
		var ang := deg_to_rad(k * 10.0)
		var giro := Quaternion(Vector3.UP, deg_to_rad(20.0 * sin(ang)))
		var incl := Quaternion(Vector3(cos(ang), 0, sin(ang)), deg_to_rad(45.0))
		sk.set_bone_pose_rotation(h, rest_h * incl * giro)
		await _amostra("codigo_cone", str(k * 10), null, k % 6 == 3)
	sk.reset_bone_poses()

	# D. LookAtModifier3D na cabeça seguindo um alvo (sozinho e por cima de KQ_Trotar)
	var alvo := Marker3D.new(); cena.add_child(alvo)
	var la := LookAtModifier3D.new()
	sk.add_child(la)   # primeiro no esqueleto: bone_name só acha o osso depois disso
	la.bone_name = "head"; la.forward_axis = SkeletonModifier3D.BONE_AXIS_PLUS_Z
	la.primary_rotation_axis = Vector3.AXIS_Y; la.use_secondary_rotation = true
	la.target_node = la.get_path_to(alvo)
	print("LOOKAT osso=", la.bone, " alvo=", la.target_node)
	var cab := (sk.global_transform * sk.get_bone_global_pose(h)).origin + Vector3(0, 0.35, 0)
	for fase in ["lookat", "lookat_sobre_anim"]:
		if fase == "lookat_sobre_anim":
			ap.active = true; ap.play("KQ_Trotar"); ap.seek(0.0, true)
		for k in 48:
			var ang := TAU * k / 48.0
			alvo.global_position = cab + Vector3(0.7 * sin(ang), 0.45 * sin(2.0 * ang), 1.2 + 0.3 * cos(ang))
			if fase == "lookat_sobre_anim": ap.advance(dt)
			else: sk.set_bone_pose_rotation(0, sk.get_bone_pose_rotation(0))   # marca a pose para o esqueleto se atualizar
			await _amostra(fase, str(k), _vals() if fase == "lookat_sobre_anim" else null, k % 8 == 4)
	_fim(arg[1])

func _fim(saida: String) -> void:
	FileAccess.open(saida, FileAccess.WRITE).store_string(JSON.stringify({"rotulo": rotulo, "amostras": amostras}))
	print("AMPLIADO_OK ", rotulo, " ", amostras.size())
	quit()
