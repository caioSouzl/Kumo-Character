extends SceneTree
## Teste do olhar.gd. godot --rendering-driver opengl3 --resolution 480x480 --path <projeto> --script testar.gd -- <cena.glb> <blender.json> <pasta das fotos>
func _initialize() -> void:
	var a := OS.get_cmdline_user_args(); var cena: Node3D = load(a[0]).instantiate(); root.add_child(cena)
	var env := Environment.new(); env.background_mode = Environment.BG_COLOR; env.background_color = Color(0.80, 0.83, 0.88); env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR; env.ambient_light_color = Color.WHITE; env.ambient_light_energy = 0.55
	var we := WorldEnvironment.new(); we.environment = env; root.add_child(we); var luz := DirectionalLight3D.new(); luz.rotation_degrees = Vector3(-40, 30, 0); luz.light_energy = 1.1; root.add_child(luz)
	for m in cena.find_children("*Brilho*", "MeshInstance3D", true, false):
		for i in m.mesh.get_surface_count(): var x: BaseMaterial3D = m.mesh.surface_get_material(i).duplicate(); x.render_priority = 1; m.set_surface_override_material(i, x)
	var cam := Camera3D.new(); cam.projection = Camera3D.PROJECTION_ORTHOGONAL; cam.size = 0.86; root.add_child(cam); cam.current = true; cam.look_at_from_position(Vector3(-0.1, 1.47, 0.1) + Vector3(0, 0.06, 1).normalized() * 6, Vector3(-0.1, 1.47, 0.1))
	var sk: Skeleton3D = cena.find_children("*", "Skeleton3D", true, false)[0]; var ap: AnimationPlayer = cena.find_children("*", "AnimationPlayer", true, false)[0]
	var o: SkeletonModifier3D = load("res://olhar.gd").new(); o.piscada = ap.get_animation("Piscar"); o.vida = false; sk.add_child(o); await process_frame
	var pior := 0.0; var n := 0
	for r in JSON.parse_string(FileAccess.get_file_as_string(a[1])):
		for s in ["L", "R"]:
			var q: Quaternion = o.giro(s, Vector2(r.x, r.y))
			for par in [["olho." + s, q], ["brilho." + s, Quaternion.IDENTITY.slerp(q, 0.3)]]:
				var b: Array = r[par[0]]; pior = maxf(pior, rad_to_deg(par[1].angle_to(Quaternion(b[1], b[2], b[3], b[0])))); n += 1
	print("TESTE giro contra o Blender: ", n, " comparações, maior diferença (graus) ", snappedf(pior, 0.001))
	for s in ["L", "R"]: var g := sk.get_bone_global_rest(sk.find_bone("olho." + s)).basis.orthonormalized(); print("TESTE eixo do olho ", s, " frente ", g.y.snapped(Vector3.ONE * 0.01), " cima ", g.z.snapped(Vector3.ONE * 0.01))
	for amp in [0.5, 1.0, 2.0, 4.0]:
		o.soltar(); o.mover(amp, 0.0); o.set_process(false); var t := 0.0; var ant := 0.0; var pico := 0.0; var total: float = o.angulo(Vector2.ZERO, Vector2(amp, 0.0)); var chegou := -1.0
		while t < 0.3:
			o.avancar(0.001); t += 0.001; var g: float = o.angulo(Vector2.ZERO, o.atual); pico = maxf(pico, (g - ant) / 0.001); ant = g
			if chegou < 0 and o.atual.x >= amp * 0.9999: chegou = t
		print("TESTE salto de %.1f graus: %d ms, pico %d graus/s, pisca %s" % [total, round(chegou * 1000), round(pico), "sim" if total >= 25 else "não"])
	var olhos := (sk.get_bone_global_pose(sk.find_bone("olho.L")).origin + sk.get_bone_global_pose(sk.find_bone("olho.R")).origin) * 0.5
	for alvo in [["direita dele", Vector3(-0.4, 0, 1.5)], ["esquerda dele", Vector3(0.4, 0, 1.5)], ["cima", Vector3(0, 0.4, 1.5)], ["atrás", Vector3(-1, 0, -1)]]:
		o.soltar(); o.olhar_para(sk.global_transform * (olhos + alvo[1])); o.avancar(1.0); print("TESTE alvo ", alvo[0], " -> controle ", o.atual.snapped(Vector2.ONE * 0.01))
	var aplicado := [0.0]; o.modification_processed.connect(func(): aplicado[0] = rad_to_deg(sk.get_bone_pose_rotation(sk.find_bone("olho.L")).angle_to(sk.get_bone_rest(sk.find_bone("olho.L")).basis.get_rotation_quaternion())))
	o.set_process(false)
	for q in [["parado", Vector2.ZERO, -1.0], ["direita", Vector2(1.6, 0), -1.0], ["esquerda", Vector2(-1.6, 0.3), -1.0], ["piscando", Vector2(-1.6, 0.3), 0.11]]:
		o.soltar(); o.mover(q[1].x, q[1].y); o.avancar(1.0); o._pisca = q[2]
		for i in 3: await process_frame
		await RenderingServer.frame_post_draw; root.get_texture().get_image().save_png("%s/%s.png" % [a[2], q[0]]); print("TESTE foto ", q[0], " giro aplicado no osso L (graus) ", snappedf(aplicado[0], 0.1))
	o.soltar(); o.vida = true; o.mover(0, 0); var saltos := 0; var ult := Vector2.ZERO
	for i in 1200:
		o.avancar(1.0 / 60.0)
		if o._para != ult: saltos += 1; ult = o._para
	print("TESTE vida: ", saltos, " olhadinhas em 20 s"); quit()
