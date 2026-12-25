extends SceneTree
## Prévia de poses de O_Acenar no Godot: troca, só na memória, os giros do braço direito e fotografa. Nenhum arquivo muda. godot --rendering-driver opengl3 --resolution 480x480 --path <projeto> --script previa.gd -- <cena.glb> <pasta> <lista.json> <poses.json>
## lista: [{nome, acao, t (s), ang (0 = frente, 45 = lado esquerdo dele), alvo [x,y,z do Blender], tam (m)}]
func _initialize() -> void:
	var a := OS.get_cmdline_user_args(); var cena: Node3D = load(a[0]).instantiate(); root.add_child(cena)
	var env := Environment.new(); env.background_mode = Environment.BG_COLOR; env.background_color = Color(0.80, 0.83, 0.88); env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR; env.ambient_light_color = Color.WHITE; env.ambient_light_energy = 0.55
	var we := WorldEnvironment.new(); we.environment = env; root.add_child(we); var luz := DirectionalLight3D.new(); luz.rotation_degrees = Vector3(-40, 30, 0); luz.light_energy = 1.1; root.add_child(luz)
	var cam := Camera3D.new(); cam.projection = Camera3D.PROJECTION_ORTHOGONAL; root.add_child(cam); cam.current = true; await process_frame
	var ap: AnimationPlayer = cena.find_children("*", "AnimationPlayer", true, false)[0]; ap.callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL
	for m in cena.find_children("*", "MeshInstance3D", true, false):
		if m.find_blend_shape_by_name("Corr_cabeca_frente") >= 0: var ctl := Node.new(); ctl.set_script(load("res://corretiva_cabeca.gd")); ctl.set("skeleton", m.get_node(m.skeleton)); ctl.set("malha", m); cena.add_child(ctl)
	var poses: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(a[3])); var an := ap.get_animation("O_Acenar"); var sk: Skeleton3D = cena.find_children("*", "Skeleton3D", true, false)[0]; var base := {}
	for i in an.get_track_count():
		var o := String(an.track_get_path(i).get_concatenated_subnames())
		if an.track_get_type(i) == Animation.TYPE_ROTATION_3D and o in ["upper_arm.R", "forearm.R", "hand.R"]: base[o] = i
	print("TRILHAS ", base, " chaves ", an.track_get_key_count(base["forearm.R"]))
	for x in JSON.parse_string(FileAccess.get_file_as_string(a[2])):
		if x.has("pose"):
			for o in base:
				var r := sk.get_bone_rest(sk.find_bone(o)).basis.get_rotation_quaternion(); var maior := 0.0
				for k in an.track_get_key_count(base[o]): var q: Array = poses[x.pose][o][k]; var n := r * Quaternion(q[1], q[2], q[3], q[0]); maior = maxf(maior, rad_to_deg(n.angle_to(an.track_get_key_value(base[o], k)))); an.track_set_key_value(base[o], k, n)
				if x.has("diz"): print(x.pose, " ", o, " muda ate ", snappedf(maior, 0.01))
			ap.stop()
		if x.has("de"):   # troca: toca "de" até o fim, entra em "acao" com mistura de 0,25 s e anda t segundos
			ap.stop(); for m in cena.find_children("*", "Skeleton3D", true, false): m.reset_bone_poses()
			ap.play(x.de, 0.0); ap.seek(ap.get_animation(x.de).length, true); ap.advance(0.0); ap.play(x.acao, 0.25); ap.advance(0.0)
			for i in int(round(float(x.t) * 60.0)): ap.advance(1.0 / 60.0)
		else: ap.play(x.acao, 0.0); ap.seek(float(x.t), true)
		var al := Vector3(x.alvo[0], x.alvo[2], -x.alvo[1]); var g := deg_to_rad(float(x.ang)); cam.size = float(x.tam)
		cam.look_at_from_position(al + Vector3(sin(g), 0.06, cos(g)).normalized() * 6, al, Vector3.UP); await process_frame; await RenderingServer.frame_post_draw; await RenderingServer.frame_post_draw; root.get_texture().get_image().save_jpg("%s/%s.jpg" % [a[1], x.nome], 0.93)
	print("FOTO_OK"); quit()
