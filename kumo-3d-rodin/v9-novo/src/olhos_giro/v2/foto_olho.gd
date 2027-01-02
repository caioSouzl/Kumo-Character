extends SceneTree
## Fotos no Godot a partir de uma lista. godot --rendering-driver opengl3 --resolution 480x480 --path <projeto> --script foto_lista.gd -- <cena.glb> <pasta> <lista.json>
## lista: [{nome, acao, t (s), ang (0 = frente, 45 = lado esquerdo dele), alvo [x,y,z do Blender], tam (m)}]
func _initialize() -> void:
	var a := OS.get_cmdline_user_args(); var cena: Node3D = load(a[0]).instantiate(); root.add_child(cena)
	for m in cena.find_children("*", "MeshInstance3D", true, false):
		print("MALHA ", m.name)
		if "Brilho" in m.name:   # o reflexo é desenhado depois da íris
			for i in m.mesh.get_surface_count(): var x: BaseMaterial3D = m.mesh.surface_get_material(i).duplicate(); x.render_priority = 1; m.set_surface_override_material(i, x)
		if "Cornea" in m.name:   # película que só soma o reflexo da luz
			var x := StandardMaterial3D.new(); x.albedo_color = Color.BLACK; x.blend_mode = BaseMaterial3D.BLEND_MODE_ADD; x.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA; x.roughness = 0.12; x.metallic_specular = 0.8; x.render_priority = 1
			for i in m.mesh.get_surface_count(): m.set_surface_override_material(i, x)
	var env := Environment.new(); env.background_mode = Environment.BG_COLOR; env.background_color = Color(0.80, 0.83, 0.88); env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR; env.ambient_light_color = Color.WHITE; env.ambient_light_energy = 0.55
	var we := WorldEnvironment.new(); we.environment = env; root.add_child(we); var luz := DirectionalLight3D.new(); luz.rotation_degrees = Vector3(-40, 30, 0); luz.light_energy = 1.1; root.add_child(luz)
	var cam := Camera3D.new(); cam.projection = Camera3D.PROJECTION_ORTHOGONAL; root.add_child(cam); cam.current = true; await process_frame
	var ap: AnimationPlayer = cena.find_children("*", "AnimationPlayer", true, false)[0]; ap.callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL
	for m in cena.find_children("*", "MeshInstance3D", true, false):
		if m.find_blend_shape_by_name("Corr_cabeca_frente") >= 0: var ctl := Node.new(); ctl.set_script(load("res://corretiva_cabeca.gd")); ctl.set("skeleton", m.get_node(m.skeleton)); ctl.set("malha", m); cena.add_child(ctl)
	for x in JSON.parse_string(FileAccess.get_file_as_string(a[2])):
		if x.has("de"):   # troca: toca "de" até o fim, entra em "acao" com mistura de 0,25 s e anda t segundos
			ap.stop(); for m in cena.find_children("*", "Skeleton3D", true, false): m.reset_bone_poses()
			ap.play(x.de, 0.0); ap.seek(ap.get_animation(x.de).length, true); ap.advance(0.0); ap.play(x.acao, 0.25); ap.advance(0.0)
			for i in int(round(float(x.t) * 60.0)): ap.advance(1.0 / 60.0)
		else: ap.play(x.acao, 0.0); ap.seek(float(x.t), true)
		var al := Vector3(x.alvo[0], x.alvo[2], -x.alvo[1]); var g := deg_to_rad(float(x.ang)); cam.size = float(x.tam)
		cam.look_at_from_position(al + Vector3(sin(g), 0.06, cos(g)).normalized() * 6, al, Vector3.UP); await process_frame; await RenderingServer.frame_post_draw; await RenderingServer.frame_post_draw; root.get_texture().get_image().save_jpg("%s/%s.jpg" % [a[1], x.nome], 0.93)
	print("FOTO_OK"); quit()
