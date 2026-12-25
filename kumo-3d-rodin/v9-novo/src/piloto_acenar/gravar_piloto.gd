extends SceneTree
## Grava, no Godot, uma ação inteira (48 fps) e as trocas com ela. As trocas: 0,1 s da ação A, a mistura e o resto até 0,5 s depois dela, a 60 fps. Guarda também o valor das 6 corretivas da cabeça.
## godot --headless --path <projeto> --script gravar_piloto.gd -- <cena.glb> <saida sem extensão> <pares.json> <mistura em s> <Acao>       A é cortada em 50% e em 100% da duração
const LOOPS := ["Parado", "Caminhar", "Correr", "O_Andar", "O_Correr", "KQ_Parado", "KQ_Andar", "KQ_Trotar", "KQ_Sentado", "KQ_No_Ar"]
var COR: GDScript = load("res://corretiva_cabeca.gd")
func _initialize() -> void:
	var a := OS.get_cmdline_user_args(); var cena: Node = load(a[0]).instantiate(); root.add_child(cena); await process_frame; var malha: MeshInstance3D = null
	for m in cena.find_children("*", "MeshInstance3D", true, false):
		if m.skin and (malha == null or m.skin.get_bind_count() > malha.skin.get_bind_count()): malha = m
	var sk: Skeleton3D = malha.get_node(malha.skeleton); var pele := malha.skin; var ap: AnimationPlayer = cena.find_children("*", "AnimationPlayer", true, false)[0]; ap.callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL
	for n in LOOPS: ap.get_animation(n).loop_mode = Animation.LOOP_LINEAR
	var nomes := []; var ossos := []; var A := []; var f := FileAccess.open(a[1] + ".f32", FileAccess.WRITE); var mist := float(a[3])
	for i in pele.get_bind_count(): var n := String(pele.get_bind_name(i)); var o := sk.find_bone(n) if n != "" else pele.get_bind_bone(i); ossos.append(o); nomes.append(sk.get_bone_name(o))
	var ctl: Node = null
	if malha.find_blend_shape_by_name("Corr_cabeca_frente") >= 0: ctl = Node.new(); ctl.set_script(COR); ctl.set("skeleton", sk); ctl.set("malha", malha); cena.add_child(ctl)
	var grava := func(nome: String, tempo: float) -> void:
		for i in ossos.size():
			var t: Transform3D = sk.get_bone_global_pose(ossos[i]) * pele.get_bind_pose(i); var b := t.basis; var o := t.origin
			for v in [b.x.x, b.y.x, b.z.x, o.x, b.x.y, b.y.y, b.z.y, o.y, b.x.z, b.y.z, b.z.z, o.z]: f.store_float(v)
		A.append([nome, tempo, COR.valores(ctl.call("rotacao_relativa")) if ctl else [0, 0, 0, 0, 0, 0]])
	ap.play(a[4])
	for k in int(round(ap.get_animation(a[4]).length * 48.0)) + 1: ap.seek(k / 48.0, true); grava.call(a[4], k / 48.0)
	for p in JSON.parse_string(FileAccess.get_file_as_string(a[2])):
		for corte in [0.5, 1.0]:
			ap.stop(); sk.reset_bone_poses(); var L: float = ap.get_animation(p[0]).length; ap.play(p[0], 0.0); ap.seek(maxf(L * corte - 0.1, 0.0), true); ap.advance(0.0)
			for k in 6 + int(round((mist + 0.5) * 60.0)) + 1:
				if k == 6: ap.play(p[1], mist)
				if k: ap.advance(1.0 / 60.0)
				grava.call(p[0] + " > " + p[1] + " @" + str(int(corte * 100)), (k - 6) / 60.0)
	f.close(); FileAccess.open(a[1] + ".json", FileAccess.WRITE).store_string(JSON.stringify({"ossos": nomes, "amostras": A, "mistura": mist})); print("GRAVA_OK ", A.size()); quit()
