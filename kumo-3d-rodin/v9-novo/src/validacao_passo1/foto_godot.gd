extends SceneTree
## Fotos no Godot com câmera ortográfica fixa, para comparar com foto_blender.py (mesma pose, mesma câmera).
## godot --rendering-driver opengl3 --resolution 600x640 --path <projeto> --script foto_godot.gd -- <cena.glb> <pasta> <Acao:quadro:t0,...>
func _initialize() -> void:
	var a := OS.get_cmdline_user_args(); var cena: Node3D = load(a[0]).instantiate(); root.add_child(cena)
	var env := Environment.new(); env.background_mode = Environment.BG_COLOR; env.background_color = Color(0.80, 0.83, 0.88); env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR; env.ambient_light_color = Color.WHITE; env.ambient_light_energy = 0.55
	var we := WorldEnvironment.new(); we.environment = env; root.add_child(we); var luz := DirectionalLight3D.new(); luz.rotation_degrees = Vector3(-40, 30, 0); luz.light_energy = 1.1; root.add_child(luz)
	var cam := Camera3D.new(); cam.projection = Camera3D.PROJECTION_ORTHOGONAL; cam.size = 2.5; root.add_child(cam); cam.current = true; cam.look_at_from_position(Vector3(0, 1.08, 0) + Vector3(0.6, 0.1, 0.8).normalized() * 6, Vector3(0, 1.08, 0), Vector3.UP); await process_frame
	var ap: AnimationPlayer = cena.find_children("*", "AnimationPlayer", true, false)[0]; ap.callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL
	for m in cena.find_children("*", "MeshInstance3D", true, false):
		if m.find_blend_shape_by_name("Corr_cabeca_frente") >= 0: var ctl := Node.new(); ctl.set_script(load("res://corretiva_cabeca.gd")); ctl.set("skeleton", m.get_node(m.skeleton)); ctl.set("malha", m); cena.add_child(ctl)
	for x in a[2].split(","):
		var p := x.split(":"); ap.play(p[0]); ap.seek(float(p[2]) + int(p[1]) / 24.0, true); await process_frame; await RenderingServer.frame_post_draw; await RenderingServer.frame_post_draw; root.get_texture().get_image().save_png("%s/%s_%s_godot.png" % [a[1], p[0], p[1]])
	print("FOTO_OK"); quit()
