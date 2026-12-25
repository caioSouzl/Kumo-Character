extends SceneTree
## Imagens das amostras da validação ampliada: aplica a pose final gravada (todos os ossos) e
## renderiza com a corretiva ligada (script) e desligada. Mesmas vistas do render_godot.gd.
## godot --rendering-driver opengl3 --path <projeto> --script render_amostras_godot.gd -- <cena.glb> <amostras.json> <indices.json> <pasta>

const VISTAS := {"lado": Vector3(1, 0, 0), "tres_quartos": Vector3(0.7, 0.15, 0.7)}

func _initialize() -> void:
	var a := OS.get_cmdline_user_args()
	var A: Array = JSON.parse_string(FileAccess.get_file_as_string(a[1]))["amostras"]
	var esc: Array = JSON.parse_string(FileAccess.get_file_as_string(a[2])); var pasta: String = a[3]
	var cena: Node = load(a[0]).instantiate()
	root.add_child(cena)
	var luz := DirectionalLight3D.new(); luz.rotation_degrees = Vector3(-40, 30, 0); root.add_child(luz)
	var amb := WorldEnvironment.new(); var env := Environment.new()
	env.background_mode = Environment.BG_COLOR; env.background_color = Color(0.82, 0.84, 0.88)
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR; env.ambient_light_color = Color(1, 1, 1); env.ambient_light_energy = 0.6
	amb.environment = env; root.add_child(amb)
	var cam := Camera3D.new(); cam.fov = 30; root.add_child(cam); cam.current = true
	await process_frame
	var malha: MeshInstance3D = null
	for m in cena.find_children("*", "MeshInstance3D", true, false):
		if m.find_blend_shape_by_name("Corr_cabeca_frente") >= 0: malha = m
	var sk: Skeleton3D = malha.get_node(malha.skeleton)
	var ap: AnimationPlayer = cena.find_children("*", "AnimationPlayer", true, false)[0]
	ap.active = false
	var ctl := Node.new(); ctl.set_script(load("res://corretiva_cabeca.gd")); ctl.set("skeleton", sk); ctl.set("malha", malha)
	cena.add_child(ctl)
	var idx := []
	for k in ["frente", "tras", "lado_E", "lado_D", "giro_E", "giro_D"]: idx.append(malha.find_blend_shape_by_name("Corr_cabeca_" + k))
	var cams := {}
	for i in esc:
		var s: Dictionary = A[int(i)]
		for b in sk.get_bone_count():
			var o: Array = s["ossos"][b]
			var t := Transform3D(Basis(Quaternion(o[0], o[1], o[2], o[3])).scaled(Vector3(o[7], o[8], o[9])), Vector3(o[4], o[5], o[6]))
			sk.set_bone_pose(b, sk.get_bone_rest(b) * t)
		await process_frame
		await process_frame
		var lig := []
		for b in idx: lig.append(malha.get_blend_shape_value(b))
		var alvo: Vector3 = (sk.global_transform * sk.get_bone_global_pose(sk.find_bone("neck"))).origin + Vector3(0, 0.02, 0)
		for v in VISTAS:
			cam.look_at_from_position(alvo + VISTAS[v].normalized() * 1.7, alvo, Vector3.UP)
			for b in 6: malha.set_blend_shape_value(idx[b], lig[b])
			await RenderingServer.frame_post_draw
			await RenderingServer.frame_post_draw
			root.get_texture().get_image().save_png("%s/a%d_%s_lig.png" % [pasta, int(i), v])
			for b in idx: malha.set_blend_shape_value(b, 0.0)
			await RenderingServer.frame_post_draw
			await RenderingServer.frame_post_draw
			root.get_texture().get_image().save_png("%s/a%d_%s_des.png" % [pasta, int(i), v])
			var tr := cam.global_transform
			cams["a%d_%s" % [int(i), v]] = {"amostra": int(i), "origem": [tr.origin.x, tr.origin.y, tr.origin.z], "alvo": [alvo.x, alvo.y, alvo.z], "fov": cam.fov}
		cams["a%d" % int(i)] = {"valores": lig, "tag": s["teste"] + " " + s["tag"]}
	FileAccess.open(pasta + "/cameras.json", FileAccess.WRITE).store_string(JSON.stringify(cams))
	print("RENDER_OK")
	quit()
