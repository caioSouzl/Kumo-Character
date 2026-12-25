extends SceneTree
## As três versões tocando a mesma sequência com as trocas do próprio AnimationPlayer: em cima a cor, embaixo a mesma imagem toda preta (silhueta).
## godot --rendering-driver opengl3 --resolution 1080x1176 --path <projeto> --script video_piloto.gd -- <pasta dos quadros> <mistura em s> <Acao:segundos,...> <ângulo> <texto da câmera> [velocidade]      0 segundos = a ação inteira
const VERS := [["G25", "G25"], ["corrigida", "Corrigida"], ["piloto", "Piloto"]]
const LOOPS := ["O_Acenar", "Parado", "Caminhar", "Correr", "O_Andar", "O_Correr", "KQ_Parado", "KQ_Andar", "KQ_Trotar", "KQ_Sentado", "KQ_No_Ar"]
func _initialize() -> void:
	var a := OS.get_cmdline_user_args(); var aps := []; var g := 0.0 if a.size() < 4 else float(a[3]); var preto := StandardMaterial3D.new(); preto.albedo_color = Color.BLACK; preto.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; preto.cull_mode = BaseMaterial3D.CULL_DISABLED
	var env := Environment.new(); env.background_mode = Environment.BG_COLOR; env.background_color = Color(0.80, 0.83, 0.88); env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR; env.ambient_light_color = Color.WHITE; env.ambient_light_energy = 0.55
	var we := WorldEnvironment.new(); we.environment = env; root.add_child(we); var luz := DirectionalLight3D.new(); luz.rotation_degrees = Vector3(-40, 30, 0); luz.light_energy = 1.1; root.add_child(luz)
	var cam := Camera3D.new(); cam.projection = Camera3D.PROJECTION_ORTHOGONAL; cam.size = 4.9; cam.position = Vector3(0, 0.0, 10); root.add_child(cam); cam.current = true
	var tela := CanvasLayer.new(); root.add_child(tela); var titulo := Label.new(); titulo.position = Vector2(12, 4); titulo.add_theme_font_size_override("font_size", 24); titulo.add_theme_color_override("font_color", Color.BLACK); tela.add_child(titulo)
	for c in 3:
		var l := Label.new(); l.text = VERS[c][1]; l.position = Vector2(360.0 * c + 12, 34); l.add_theme_font_size_override("font_size", 22); l.add_theme_color_override("font_color", Color(0.1, 0.1, 0.35)); tela.add_child(l)
		for v in 2:
			var cena: Node3D = load("res://%s.glb" % VERS[c][0]).instantiate(); cena.position = Vector3((c - 1) * 1.5, 0.06 if v == 0 else -2.40, 0); cena.rotation_degrees.y = g; root.add_child(cena)
			var ap: AnimationPlayer = cena.find_children("*", "AnimationPlayer", true, false)[0]; ap.callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL; aps.append(ap)
			for n in LOOPS: ap.get_animation(n).loop_mode = Animation.LOOP_LINEAR
			for m in cena.find_children("*", "MeshInstance3D", true, false):
				if v: m.material_override = preto
				if m.find_blend_shape_by_name("Corr_cabeca_frente") >= 0: var ctl := Node.new(); ctl.set_script(load("res://corretiva_cabeca.gd")); ctl.set("skeleton", m.get_node(m.skeleton)); ctl.set("malha", m); cena.add_child(ctl)
	await process_frame
	var q := 0; var mist := float(a[1]); var vel := 1.0 if a.size() < 6 else float(a[5]); var vista := "" if a.size() < 5 else String(a[4])
	var tocou := false
	for item in a[2].split(","):
		var p := item.split(":"); var dur: float = float(p[1]) if float(p[1]) > 0 else aps[0].get_animation(p[0]).length
		for ap in aps: ap.play(p[0], mist if tocou else 0.0)
		for k in int(round(dur / vel * 30)):
			for ap in aps: ap.advance(vel / 60.0); ap.advance(vel / 60.0)
			titulo.text = p[0] + "  ·  " + vista + ("  ·  TROCA" if k * vel / 30.0 < mist and tocou else "")
			await RenderingServer.frame_post_draw; await RenderingServer.frame_post_draw
			root.get_texture().get_image().save_jpg("%s/%04d.jpg" % [a[0], q], 0.92); q += 1
		tocou = true
	print("VIDEO_OK ", q); quit()
