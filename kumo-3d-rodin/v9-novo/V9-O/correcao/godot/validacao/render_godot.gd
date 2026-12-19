extends SceneTree
## Imagens do e1e5 no Godot 4.4: a mesma pose com a corretiva ligada (script) e desligada (valores 0).
## godot --rendering-driver opengl3 --path <projeto> --script render_godot.gd -- <cena.glb> <pasta> <anim:quadro:t,...>
## Janela do projeto: 1000×800. Grava <anim>_<quadro>_<vista>_lig.png / _des.png e cameras.json (para o Blender repetir as câmeras).

const VISTAS := {"lado": Vector3(1, 0, 0), "tres_quartos": Vector3(0.7, 0.15, 0.7), "costas": Vector3(0.45, 0.25, -0.86)}

func _initialize() -> void:
	var a := OS.get_cmdline_user_args()
	var pasta: String = a[1]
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
	ap.callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL
	var ctl := Node.new(); ctl.set_script(load("res://corretiva_cabeca.gd")); ctl.set("skeleton", sk); ctl.set("malha", malha)
	cena.add_child(ctl)
	var idx := []
	for k in ["frente", "tras", "lado_E", "lado_D", "giro_E", "giro_D"]: idx.append(malha.find_blend_shape_by_name("Corr_cabeca_" + k))
	var cams := {}
	for item in a[2].split(","):
		var p := item.split(":")
		ap.play(p[0]); ap.seek(float(p[2]), true)
		await process_frame
		await process_frame
		var alvo: Vector3 = (sk.global_transform * sk.get_bone_global_pose(sk.find_bone("neck"))).origin + Vector3(0, 0.02, 0)
		var lig := []
		for b in idx: lig.append(malha.get_blend_shape_value(b))
		for v in VISTAS:
			cam.look_at_from_position(alvo + VISTAS[v].normalized() * 1.7, alvo, Vector3.UP)
			for b in 6: malha.set_blend_shape_value(idx[b], lig[b])
			await RenderingServer.frame_post_draw
			await RenderingServer.frame_post_draw
			root.get_texture().get_image().save_png("%s/%s_%s_%s_lig.png" % [pasta, p[0], p[1], v])
			for b in idx: malha.set_blend_shape_value(b, 0.0)
			await RenderingServer.frame_post_draw
			await RenderingServer.frame_post_draw
			root.get_texture().get_image().save_png("%s/%s_%s_%s_des.png" % [pasta, p[0], p[1], v])
			var t := cam.global_transform
			cams["%s_%s_%s" % [p[0], p[1], v]] = {"origem": [t.origin.x, t.origin.y, t.origin.z], "alvo": [alvo.x, alvo.y, alvo.z], "fov": cam.fov}
		cams["%s_%s" % [p[0], p[1]]] = {"valores": lig}
	FileAccess.open(pasta + "/cameras.json", FileAccess.WRITE).store_string(JSON.stringify(cams))
	print("RENDER_OK")
	quit()
