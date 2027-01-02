extends SceneTree
## Antes (oficial) e depois (cópia) lado a lado no Godot, com as trocas do próprio AnimationPlayer: corpo inteiro em cima, axilas de perto embaixo.
## xvfb-run godot --rendering-driver opengl3 --resolution 1080x1360 --path <projeto> --script video_comparar.gd -- <pasta dos quadros> <roteiro.json> <do quadro> <até o quadro>
## roteiro: [{acao, seg, vista ("de frente" ou "de costas"), n}]      30 quadros por segundo; mistura de 0,25 s entre as ações, como no jogo
## O projeto precisa de e1e7.glb, nova.glb e corretiva_cabeca.gd, importados como em V9-O/correcao/godot/validacao/resultado/importacao_godot.txt
const VERS := [["e1e7", "ANTES", "oficial de hoje", Color(0.36, 0.40, 0.48)], ["nova", "DEPOIS", "com a pele da G25", Color(0.10, 0.45, 0.25)]]
const LOOPS := ["Parado", "Caminhar", "Correr", "O_Andar", "O_Correr", "KQ_Parado", "KQ_Andar", "KQ_Trotar", "KQ_Sentado", "KQ_No_Ar"]
const GIRO := {"de frente": 15.0, "de costas": 160.0}; const CENTRO := {"de frente": -0.14, "de costas": 0.08}   # graus que ele gira e onde fica o meio do corpo na tela (m)
const TOPO := 60; const CORPO := 800; const PERTO := 500; const PEITO := Vector3(-0.11, 0.95, 0.0); const MIST := 0.25
func texto(t: String, p: Vector2, tam: int, cor: Color, pai: Node) -> Label:
	var l := Label.new(); l.text = t; l.position = p; l.add_theme_font_size_override("font_size", tam); l.add_theme_color_override("font_color", cor); pai.add_child(l); return l
func faixa(p: Vector2, t: Vector2, cor: Color, pai: Node) -> void:
	var r := ColorRect.new(); r.position = p; r.size = t; r.color = cor; pai.add_child(r)
func janela(p: Vector2, t: Vector2i, altura: float, pai: Node) -> Camera3D:
	var c := SubViewportContainer.new(); c.position = p; c.size = t; pai.add_child(c); var v := SubViewport.new(); v.size = t; v.msaa_3d = Viewport.MSAA_4X; v.render_target_update_mode = SubViewport.UPDATE_ALWAYS; c.add_child(v)
	var cam := Camera3D.new(); cam.projection = Camera3D.PROJECTION_ORTHOGONAL; cam.size = altura; v.add_child(cam); cam.current = true; return cam
func _initialize() -> void:
	var a := OS.get_cmdline_user_args(); var rot: Array = JSON.parse_string(FileAccess.get_file_as_string(a[1])); var de := int(a[2]); var ate := int(a[3])
	var env := Environment.new(); env.background_mode = Environment.BG_COLOR; env.background_color = Color(0.80, 0.83, 0.88); env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR; env.ambient_light_color = Color.WHITE; env.ambient_light_energy = 0.55
	var we := WorldEnvironment.new(); we.environment = env; root.add_child(we); var luz := DirectionalLight3D.new(); luz.rotation_degrees = Vector3(-40, 30, 0); luz.light_energy = 1.1; root.add_child(luz)
	var tela := CanvasLayer.new(); root.add_child(tela); var cenas := []; var aps := []; var sks := []; var longe := []; var pertos := []
	for c in 2:
		var cena: Node3D = load("res://%s.glb" % VERS[c][0]).instantiate(); cena.position.x = 50.0 * c; root.add_child(cena); cenas.append(cena)
		var ap: AnimationPlayer = cena.find_children("*", "AnimationPlayer", true, false)[0]; ap.callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL; aps.append(ap); sks.append(cena.find_children("*", "Skeleton3D", true, false)[0])
		for n in LOOPS: ap.get_animation(n).loop_mode = Animation.LOOP_LINEAR
		for m in cena.find_children("*", "MeshInstance3D", true, false):
			if m.find_blend_shape_by_name("Corr_cabeca_frente") >= 0: var ctl := Node.new(); ctl.set_script(load("res://corretiva_cabeca.gd")); ctl.set("skeleton", m.get_node(m.skeleton)); ctl.set("malha", m); cena.add_child(ctl)
		longe.append(janela(Vector2(540 * c, TOPO), Vector2i(540, CORPO), 2.5, tela)); pertos.append(janela(Vector2(540 * c, TOPO + CORPO), Vector2i(540, PERTO), 0.85, tela))
		faixa(Vector2(540 * c + 12, TOPO + 12), Vector2(330, 44), VERS[c][3], tela); texto(VERS[c][1], Vector2(540 * c + 22, TOPO + 14), 28, Color.WHITE, tela); texto(VERS[c][2], Vector2(540 * c + 150, TOPO + 20), 20, Color.WHITE, tela)
		texto("de perto", Vector2(540 * c + 14, TOPO + CORPO + 6), 20, Color(0.15, 0.18, 0.25), tela)
	faixa(Vector2(539, TOPO), Vector2(3, CORPO + PERTO), Color.WHITE, tela); faixa(Vector2(0, TOPO + CORPO - 1), Vector2(1080, 3), Color.WHITE, tela); faixa(Vector2(0, 0), Vector2(1080, TOPO), Color(0.12, 0.15, 0.21), tela)
	var titulo := texto("", Vector2(16, 6), 34, Color.WHITE, tela); var lado := texto("", Vector2(640, 14), 24, Color(0.80, 0.85, 0.93), tela); lado.size = Vector2(424, 30); lado.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	await process_frame; var q := 0; var feitos := 0; var antes := ""
	for item in rot:
		var g := deg_to_rad(GIRO[item.vista])
		for c in 2: cenas[c].rotation.y = g; longe[c].position = Vector3(50.0 * c + CENTRO[item.vista], 1.15, 10); aps[c].play(item.acao, 0.0 if antes != item.vista else MIST)
		antes = item.vista
		for k in int(round(float(item.seg) * 30)):
			for ap in aps: ap.advance(1.0 / 60.0); ap.advance(1.0 / 60.0)
			if q >= de and q < ate:
				for c in 2: var sk: Skeleton3D = sks[c]; var o := sk.find_bone("chest"); pertos[c].position = sk.global_transform * (sk.get_bone_global_pose(o) * sk.get_bone_global_rest(o).affine_inverse() * PEITO) + Vector3(0, 0, 10)
				titulo.text = item.acao; lado.text = "%s  ·  %d de 29" % [item.vista, int(item.n)]
				await RenderingServer.frame_post_draw; root.get_texture().get_image().save_jpg("%s/%05d.jpg" % [a[0], q], 0.95); feitos += 1
			q += 1
	print("VIDEO_OK ", feitos, " de ", q); quit()
