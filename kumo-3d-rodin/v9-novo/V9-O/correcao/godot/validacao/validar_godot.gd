extends SceneTree
## Validação do e1e5 exportado com shape keys. Godot 4.4, com tela ou Xvfb (a malha deformada precisa do renderizador):
## godot --rendering-driver opengl3 --path <projeto> --script validar_godot.gd -- <cena.glb> <saida.json> <quadros.json> <modo> <pasta_malhas>
## quadros.json: por ação, t0 (início no glb), n (quadros) e os quadros para salvar a malha.
## O projeto precisa ter corretiva_cabeca.gd e referencia_corretiva_cabeca.json.

const CHAVES := ["frente", "tras", "lado_E", "lado_D", "giro_E", "giro_D"]

func _achar(n: Node, tipo: String) -> Array:
	var r := []
	if n.is_class(tipo): r.append(n)
	for c in n.get_children(): r.append_array(_achar(c, tipo))
	return r

func _valores_malha(m: MeshInstance3D, idx: Array) -> Array:
	var v := []
	for i in idx: v.append(m.get_blend_shape_value(i))
	return v

## Malha como o Godot desenha: primeiro as shape keys (valores atuais), depois a pele.
## bake_mesh_from_current_skeleton_pose sozinho ignora as shape keys; por isso a mistura vira
## uma malha temporária, com a mesma pele e o mesmo esqueleto, e só então é deformada.
func _salvar_malha(m: MeshInstance3D, caminho: String) -> int:
	var mix: ArrayMesh = m.bake_mesh_from_current_blend_shape_mix()
	var tmp := MeshInstance3D.new()
	tmp.mesh = mix; tmp.skin = m.skin
	m.get_parent().add_child(tmp)
	tmp.skeleton = tmp.get_path_to(m.get_node(m.skeleton))
	var am := tmp.bake_mesh_from_current_skeleton_pose()
	var f := FileAccess.open(caminho, FileAccess.WRITE)
	var n := 0
	for s in am.get_surface_count():
		var vs: PackedVector3Array = am.surface_get_arrays(s)[Mesh.ARRAY_VERTEX]
		for p in vs:
			f.store_float(p.x); f.store_float(p.y); f.store_float(p.z)
		n += vs.size()
	f.close()
	tmp.get_parent().remove_child(tmp); tmp.free()
	return n

func _initialize() -> void:
	var a := OS.get_cmdline_user_args()
	var glb: String = a[0]; var saida: String = a[1]; var modo: String = a[3]; var pasta: String = a[4]
	var quadros: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(a[2]))[modo]
	var ref: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://referencia_corretiva_cabeca.json"))
	var R := {"modo": modo, "glb": glb}

	var cena: Node = load(glb).instantiate()
	root.add_child(cena)
	await process_frame   # a cena só entra na árvore (e resolve pele e esqueleto) depois do primeiro quadro
	var malha: MeshInstance3D = null
	for m in _achar(cena, "MeshInstance3D"):
		if m.mesh and m.find_blend_shape_by_name("Corr_cabeca_frente") >= 0: malha = m
	var sk: Skeleton3D = malha.get_node(malha.skeleton)
	var ap: AnimationPlayer = _achar(cena, "AnimationPlayer")[0]
	ap.callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL

	# 1. As 6 shape keys chegaram?
	var nomes := []
	for i in malha.mesh.get_blend_shape_count(): nomes.append(String(malha.mesh.get_blend_shape_name(i)))
	R["blend_shapes"] = nomes
	var idx := []
	for k in CHAVES: idx.append(malha.find_blend_shape_by_name("Corr_cabeca_" + k))
	R["indices"] = idx
	R["head_pai_neck"] = sk.get_bone_parent(sk.find_bone("head")) == sk.find_bone("neck")
	var rq := sk.get_bone_rest(sk.find_bone("head")).basis.orthonormalized().get_rotation_quaternion()
	R["repouso_head_xyzw"] = [rq.x, rq.y, rq.z, rq.w]
	R["valores_repouso"] = _valores_malha(malha, idx)

	# 2. O script de controle (o mesmo arquivo do repositório)
	var S: GDScript = load("res://corretiva_cabeca.gd")
	var ctl := Node.new(); ctl.set_script(S); ctl.set("skeleton", sk); ctl.set("malha", malha)
	cena.add_child(ctl)  # _ready: confere ossos e blend shapes e liga skeleton_updated

	# 3. Fórmula contra a tabela do Blender
	var ef := 0.0
	for c in ref["formula"]:
		var q: Array = c["q_rel_xyzw"]
		var v: Array = S.valores(Quaternion(q[0], q[1], q[2], q[3]))
		for i in 6: ef = maxf(ef, absf(v[i] - c["valores"][i]))
	R["formula_casos"] = ref["formula"].size(); R["formula_erro_max"] = ef

	# 4. Cada animação, quadro a quadro: valor assado na animação e valor calculado pelo script
	var anims := {}
	for nome in ap.get_animation_list():
		var an: Animation = ap.get_animation(nome)
		var trilha := -1
		for t in an.get_track_count():
			if an.track_get_type(t) == Animation.TYPE_BLEND_SHAPE and String(an.track_get_path(t)).ends_with("Corr_cabeca_frente"): trilha = t
		var D := {"trilhas_blend": 0}
		for t in an.get_track_count():
			if an.track_get_type(t) == Animation.TYPE_BLEND_SHAPE and String(an.track_get_path(t)).contains("Corr_cabeca_"): D["trilhas_blend"] += 1
		D["tem_trilha_frente"] = trilha >= 0
		# um tempo por quadro do Blender (24 fps); o importador do Godot enxuga as chaves, então não dá para usá-las
		var info: Dictionary = quadros.get(nome, {})
		if info.is_empty():
			anims[nome] = D; continue
		var tempos := []
		for k in int(info["n"]): tempos.append(float(info["t0"]) + k / 24.0)
		var assado := []; var script := []
		ap.play(nome)
		for t in tempos:
			ap.seek(t, true)
			assado.append(_valores_malha(malha, idx))
			script.append(S.valores(ctl.call("rotacao_relativa")))
		D["assado"] = assado; D["script"] = script
		# malha inteira nos quadros escolhidos (pele + shape keys, como o Godot desenha)
		var qs: Array = info["quadros"]
		var nv := 0
		for j in qs:
			ap.seek(tempos[int(j)], true)
			await process_frame   # a pele usada no bake só é atualizada no quadro seguinte
			nv = _salvar_malha(malha, "%s/%s_%s_%d.f32" % [pasta, modo, nome, int(j)])
		D["vertices"] = nv
		anims[nome] = D
	R["animacoes"] = anims

	# 5. O sinal skeleton_updated funciona sozinho? Animação sem trilhas de blend shape:
	#    o único que pode mexer nos valores é o script.
	var sinal := []
	for nome in ["KQ_Trotar", "O_Agachar", "KQ_Dancar"]:
		if not ap.has_animation(nome): continue
		var an: Animation = ap.get_animation(nome).duplicate()
		for t in range(an.get_track_count() - 1, -1, -1):
			if an.track_get_type(t) == Animation.TYPE_BLEND_SHAPE: an.remove_track(t)
		var lib := AnimationLibrary.new(); lib.add_animation("sem_blend", an)
		if ap.has_animation_library("teste"): ap.remove_animation_library("teste")
		ap.add_animation_library("teste", lib)
		ap.play("teste/sem_blend")
		var passo := an.length / 12.0
		for i in 12:
			ap.seek(i * passo, true)
			for b in idx: malha.set_blend_shape_value(b, -1.0)   # marca: só o script pode desfazer
			await process_frame
			await process_frame
			var esperado: Array = S.valores(ctl.call("rotacao_relativa"))
			var lido := _valores_malha(malha, idx)
			var e := 0.0
			for k in 6: e = maxf(e, absf(lido[k] - esperado[k]))
			sinal.append({"anim": nome, "t": i * passo, "lido": lido, "esperado": esperado, "erro": e})
	R["sinal"] = sinal

	# 6. Repouso de verdade (RESET): malha para alinhar os vértices
	ap.stop(); sk.reset_bone_poses()
	await process_frame
	for b in idx: malha.set_blend_shape_value(b, 0.0)
	R["vertices_repouso"] = _salvar_malha(malha, "%s/%s_repouso.f32" % [pasta, modo])
	# bake inclui as shape keys? repouso com frente=1
	malha.set_blend_shape_value(idx[0], 1.0)
	_salvar_malha(malha, "%s/%s_repouso_frente1.f32" % [pasta, modo])
	malha.set_blend_shape_value(idx[0], 0.0)

	FileAccess.open(saida, FileAccess.WRITE).store_string(JSON.stringify(R))
	print("VALIDACAO_OK ", modo)
	quit()
