extends SceneTree
## Grava o que o Godot 4.4 toca em cada quadro: matrizes da pele e valor de cada shape key, com os valores que vêm nas animações.
## godot --headless --path <projeto> --script gravar_godot.gd -- <cena.glb> <saida sem extensão>
func _initialize() -> void:
	var a := OS.get_cmdline_user_args(); var cena: Node = load(a[0]).instantiate(); root.add_child(cena); await process_frame
	var malha: MeshInstance3D = null
	for m in cena.find_children("*", "MeshInstance3D", true, false):
		if m.get_blend_shape_count() > 0: malha = m
	var sk: Skeleton3D = malha.get_node(malha.skeleton); var pele := malha.skin; var ap: AnimationPlayer = cena.find_children("*", "AnimationPlayer", true, false)[0]; ap.callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL
	var ossos := []; var nomes := []; var A := []; var formas := []; var f := FileAccess.open(a[1] + ".f32", FileAccess.WRITE)
	for i in malha.get_blend_shape_count(): formas.append(malha.mesh.get_blend_shape_name(i))
	for i in pele.get_bind_count():
		var n := String(pele.get_bind_name(i)); var o := sk.find_bone(n) if n != "" else pele.get_bind_bone(i); ossos.append(o); nomes.append(sk.get_bone_name(o))
	for n in ap.get_animation_list():
		if n == "RESET": continue
		sk.reset_bone_poses(); ap.play(n)
		for k in int(round(ap.get_animation(n).length * 24.0)) + 1:
			ap.seek(k / 24.0, true); var v := []
			for i in formas.size(): v.append(malha.get_blend_shape_value(i))
			for i in ossos.size():
				var t: Transform3D = sk.get_bone_global_pose(ossos[i]) * pele.get_bind_pose(i); var b := t.basis; var o := t.origin
				for x in [b.x.x, b.y.x, b.z.x, o.x, b.x.y, b.y.y, b.z.y, o.y, b.x.z, b.y.z, b.z.z, o.z]: f.store_float(x)
			A.append([n, k, v])
	f.close(); FileAccess.open(a[1] + ".json", FileAccess.WRITE).store_string(JSON.stringify({"godot": Engine.get_version_info()["string"], "ossos": nomes, "formas": formas, "amostras": A})); print("GRAVA_OK ", A.size(), " ", ossos.size()); quit()
