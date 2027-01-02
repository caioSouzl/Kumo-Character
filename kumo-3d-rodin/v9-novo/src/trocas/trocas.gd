extends SceneTree
## Entrar e sair de uma ação no Godot 4.4, com mistura (só leitura). Grava a pele de cada passo, para src/trocas/trocas.py medir os braços.
## godot --headless --path <projeto> --script trocas.gd -- <cena.glb> <saida sem extensão> <ações, separadas por vírgula>
## Para cada ação A e cada outra ação de corpo B: sai de A em 1/4, 1/2, 3/4 e no fim para o começo de B, e o contrário. Misturas de 0,1, 0,2 e 0,4 s; um passo a cada 1/30 s.
var malha: MeshInstance3D; var sk: Skeleton3D; var ap: AnimationPlayer; var ossos := []; var f: FileAccess; var A := []
func gravar(de: String, para: String, parte: float, dur: float, k: int) -> void:
	var v := []
	for i in malha.get_blend_shape_count(): v.append(malha.get_blend_shape_value(i))
	for i in ossos.size():
		var t: Transform3D = sk.get_bone_global_pose(ossos[i]) * malha.skin.get_bind_pose(i); var b := t.basis; var o := t.origin
		for x in [b.x.x, b.y.x, b.z.x, o.x, b.x.y, b.y.y, b.z.y, o.y, b.x.z, b.y.z, b.z.z, o.z]: f.store_float(x)
	A.append([de, para, parte, dur, k, v])
func _initialize() -> void:
	var a := OS.get_cmdline_user_args(); var cena: Node = load(a[0]).instantiate(); root.add_child(cena); await process_frame
	for m in cena.find_children("*", "MeshInstance3D", true, false):
		if malha == null or m.get_blend_shape_count() > malha.get_blend_shape_count(): malha = m
	sk = malha.get_node(malha.skeleton); ap = cena.find_children("*", "AnimationPlayer", true, false)[0]; ap.callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL
	var nomes := []; var L := []
	for i in malha.skin.get_bind_count(): var n := String(malha.skin.get_bind_name(i)); var o := sk.find_bone(n) if n != "" else malha.skin.get_bind_bone(i); ossos.append(o); nomes.append(sk.get_bone_name(o))
	for n in ap.get_animation_list():
		if n == "RESET" or n.begins_with("Cauda_") or n.begins_with("Boca_") or n.begins_with("Lingua_") or n.begins_with("Piscar") or n.begins_with("Pose_"): continue
		L.append(n)
	f = FileAccess.open(a[1] + ".f32", FileAccess.WRITE)
	var feitas := {}
	for x in a[2].split(","):
		for y in L:
			if x == y: continue
			for par in [[x, y], [y, x]]:
				if feitas.has(par): continue
				feitas[par] = true
				for parte in [.25, .5, .75, 1.0]:
					for dur in [.1, .2, .4]:
						ap.stop(); sk.reset_bone_poses(); for i in malha.get_blend_shape_count(): malha.set_blend_shape_value(i, 0.0)
						ap.play(par[0]); ap.seek(ap.get_animation(par[0]).length * parte * .9999, true); ap.advance(0.0); ap.play(par[1], dur); ap.seek(0.0, false)
						for k in int(round(dur * 30)) + 1: ap.advance(0.0 if k == 0 else 1.0 / 30.0); gravar(par[0], par[1], parte, dur, k)
	f.close(); FileAccess.open(a[1] + ".json", FileAccess.WRITE).store_string(JSON.stringify({"godot": Engine.get_version_info()["string"], "ossos": nomes, "formas": range(malha.get_blend_shape_count()).map(func(i): return malha.mesh.get_blend_shape_name(i)), "amostras": A})); print("TROCAS_OK ", A.size(), " ", L.size()); quit()
