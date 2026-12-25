extends SceneTree
## Grava o que o Godot 4.4 toca: matrizes da pele (pose × bind) de cada osso, direto do Skeleton3D. Não precisa de tela.
## godot --headless --path <projeto> --script gravar_godot.gd -- <cena.glb> <saida sem extensão> acoes
## godot --headless --path <projeto> --script gravar_godot.gd -- <cena.glb> <saida sem extensão> trocas <pares.json> <segundos>
## acoes: cada animação a 48 amostras por segundo (quadro e meio quadro).  trocas: play(b, blend) a partir de a, a 60 fps.
## Saída: .f32 (amostra × osso × 12, linhas da matriz 3×4) e .json (ossos e amostras).

var sk: Skeleton3D; var pele: Skin; var ossos := []; var f: FileAccess; var A := []; var ap: AnimationPlayer; var ctl: Node; var COR: GDScript = load("res://corretiva_cabeca.gd")

func _grava(rot: Array) -> void:
	for i in ossos.size():
		var t: Transform3D = sk.get_bone_global_pose(ossos[i]) * pele.get_bind_pose(i); var b := t.basis; var o := t.origin
		for v in [b.x.x, b.y.x, b.z.x, o.x, b.x.y, b.y.y, b.z.y, o.y, b.x.z, b.y.z, b.z.z, o.z]: f.store_float(v)
	A.append(rot + [COR.valores(ctl.call("rotacao_relativa"))])   # valores das 6 shape keys da cabeça que o script do jogo aplicaria

func _initialize() -> void:
	var a := OS.get_cmdline_user_args(); var cena: Node = load(a[0]).instantiate(); root.add_child(cena); await process_frame
	var malha: MeshInstance3D = null
	for m in cena.find_children("*", "MeshInstance3D", true, false):
		if m.find_blend_shape_by_name("Corr_cabeca_frente") >= 0: malha = m
	sk = malha.get_node(malha.skeleton); pele = malha.skin; ap = cena.find_children("*", "AnimationPlayer", true, false)[0]; ap.callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL
	ctl = Node.new(); ctl.set_script(COR); ctl.set("skeleton", sk); ctl.set("malha", malha); cena.add_child(ctl); var nomes := []
	for i in pele.get_bind_count():
		var n := String(pele.get_bind_name(i)); var o := sk.find_bone(n) if n != "" else pele.get_bind_bone(i); ossos.append(o); nomes.append(sk.get_bone_name(o))
	f = FileAccess.open(a[1] + ".f32", FileAccess.WRITE); sk.reset_bone_poses(); _grava(["repouso", 0.0]); var L := {}
	if a[2] == "acoes":
		for n in ap.get_animation_list():
			var an := ap.get_animation(n); L[n] = {"duracao": an.length, "loop": an.loop_mode}; ap.play(n)
			for k in int(round(an.length * 48.0)) + 1: ap.seek(k / 48.0, true); _grava([n, k / 48.0])
	else:
		var seg := float(a[4])
		for p in JSON.parse_string(FileAccess.get_file_as_string(a[3])):
			ap.stop(); sk.reset_bone_poses(); ap.play(p[0], 0.0); ap.seek(float(p[2]) * ap.get_animation(p[0]).length, true); ap.advance(0.0)
			ap.play(p[1], seg)
			for k in int(round(seg * 60.0)) + 1: ap.advance(1.0 / 60.0 if k else 0.0); _grava([p[0] + " > " + p[1], k / 60.0])
	f.close(); FileAccess.open(a[1] + ".json", FileAccess.WRITE).store_string(JSON.stringify({"godot": Engine.get_version_info()["string"], "ossos": nomes, "amostras": A, "animacoes": L})); print("GRAVA_OK ", A.size(), " ", ossos.size()); quit()
