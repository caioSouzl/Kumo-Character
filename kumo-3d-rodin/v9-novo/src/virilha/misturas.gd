extends SceneTree
## Misturas de animação no Godot 4.4 com a forma Corr_virilha.R (só leitura).
## godot --headless --path <projeto> --script misturas.gd -- <cena.glb> <saida sem extensão> <x,y,z do eixo do driver, nas direções do osso da coxa> [ação do agachar] [quadro em que está embaixo]
## A: cada par das 43 ações, com a coxa no quadro mais dobrado de cada uma: maior giro da coxa e maior valor da forma. B: entrar e sair do agachar provisório; grava a pele, para misturas.py medir.
var malha: MeshInstance3D; var sk: Skeleton3D; var ap: AnimationPlayer; var coxa: int; var forma: int; var eixo: Vector3; var ossos := []; var f: FileAccess; var A := []
var AG := "TESTE_Agachar"; var FUNDO := 20   # ação do agachar e o quadro em que ele está embaixo
func giro() -> float:
	var q := (sk.get_bone_rest(coxa).basis.get_rotation_quaternion().inverse() * sk.get_bone_pose_rotation(coxa)).normalized(); return rad_to_deg(2.0 * atan2(Vector3(q.x, q.y, q.z).dot(eixo) * (1.0 if q.w >= 0 else -1.0), abs(q.w)))
func trocar(a: String, ta: float, b: String, tb: float, dur: float) -> void:
	ap.stop(); sk.reset_bone_poses(); ap.play(a); ap.seek(ta, true); ap.advance(0.0); ap.play(b, dur); ap.seek(tb, false)
func gravar(nome: String, k: int) -> void:
	var v := []
	for i in malha.get_blend_shape_count(): v.append(malha.get_blend_shape_value(i))
	for i in ossos.size():
		var t: Transform3D = sk.get_bone_global_pose(ossos[i]) * malha.skin.get_bind_pose(i); var b := t.basis; var o := t.origin
		for x in [b.x.x, b.y.x, b.z.x, o.x, b.x.y, b.y.y, b.z.y, o.y, b.x.z, b.y.z, b.z.z, o.z]: f.store_float(x)
	A.append([nome, k, v, giro()])
func _initialize() -> void:
	var a := OS.get_cmdline_user_args(); var e := a[2].split_floats(","); eixo = Vector3(e[0], e[1], e[2]).normalized()
	if a.size() > 4: AG = a[3]; FUNDO = int(a[4])
	var cena: Node = load(a[0]).instantiate(); root.add_child(cena); await process_frame
	for m in cena.find_children("*", "MeshInstance3D", true, false):
		if m.get_blend_shape_count() > 0: malha = m
	sk = malha.get_node(malha.skeleton); ap = cena.find_children("*", "AnimationPlayer", true, false)[0]; ap.callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL; coxa = sk.find_bone("thigh.R"); if coxa < 0: coxa = sk.find_bone("thigh_R")
	forma = malha.find_blend_shape_by_name("Corr_virilha.R"); if forma < 0: forma = malha.find_blend_shape_by_name("Corr_virilha_R")
	var nomes := []; var pico := {}; var so := {}
	for i in malha.skin.get_bind_count(): var n := String(malha.skin.get_bind_name(i)); var o := sk.find_bone(n) if n != "" else malha.skin.get_bind_bone(i); ossos.append(o); nomes.append(sk.get_bone_name(o))
	var L := []
	for n in ap.get_animation_list():
		if n == "RESET" or n == AG: continue
		L.append(n); var g := -999.0; sk.reset_bone_poses(); ap.play(n)
		for k in int(round(ap.get_animation(n).length * 24.0)) + 1:
			ap.seek(k / 24.0, true); if giro() > g: g = giro(); pico[n] = k / 24.0
		so[n] = g
	var maior := [-999.0, ""]; var passa := 0; var valor := 0.0; var pares := 0; var quadros := 0; var alem := [0.0, ""]
	for x in L:
		for y in L:
			if x == y: continue
			for tb in [0.0, pico[y]]:
				trocar(x, pico[x], y, tb, 0.2); pares += 1
				for k in 13:
					ap.advance(0.0 if k == 0 else 1.0 / 60.0); var g := giro(); quadros += 1; valor = max(valor, absf(malha.get_blend_shape_value(forma))); if g > maior[0]: maior = [g, x + " → " + y]
					if g > 83.0: passa += 1
	f = FileAccess.open(a[1] + ".f32", FileAccess.WRITE); ap.stop(); sk.reset_bone_poses(); ap.play(AG)
	for k in int(round(ap.get_animation(AG).length * 24.0)) + 1: ap.seek(k / 24.0, true); gravar(AG, k)
	for y in L:
		for dur in [0.1, 0.2, 0.4]:
			for ida in [true, false]:
				if ida: trocar(y, pico[y], AG, FUNDO / 24.0, dur)
				else: trocar(AG, FUNDO / 24.0, y, 0.0, dur)
				var n := int(round(dur * 60))
				for k in n + 1:
					ap.advance(0.0 if k == 0 else 1.0 / 60.0); gravar(("%s → agachado" % y if ida else "agachado → %s" % y) + " %.1fs" % dur, k)
	f.close(); FileAccess.open(a[1] + ".json", FileAccess.WRITE).store_string(JSON.stringify({"agachar": AG, "godot": Engine.get_version_info()["string"], "ossos": nomes, "formas": range(malha.get_blend_shape_count()).map(func(i): return malha.mesh.get_blend_shape_name(i)), "sozinhas": so, "misturas": {"trocas": pares, "quadros": quadros, "maior giro": maior, "quadros acima de 83": passa, "maior valor da forma": valor}, "amostras": A})); print("MISTURAS_OK ", A.size(), " ", maior, " ", passa, " ", valor); quit()
