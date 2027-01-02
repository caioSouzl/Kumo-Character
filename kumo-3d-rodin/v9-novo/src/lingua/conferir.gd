# A língua no Godot, quadro a quadro: godot --headless --path <projeto> --script conferir.gd -- res://t.glb <saida.json>   (compara com conferir_blender.py)
extends SceneTree
func achar(n, tipo): return n if n.is_class(tipo) else n.find_children("*", tipo, true, false)[0]
func _initialize():
	var arg = OS.get_cmdline_user_args(); var c = load(arg[0]).instantiate(); root.add_child(c); await process_frame
	var sk: Skeleton3D = achar(c, "Skeleton3D"); var ap: AnimationPlayer = achar(c, "AnimationPlayer"); var lin: MeshInstance3D = c.find_child("Kumo_Lingua", true, false); var R = {}; ap.callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL
	var ar = lin.mesh.surface_get_arrays(0); var V = ar[Mesh.ARRAY_VERTEX]; var B = ar[Mesh.ARRAY_BONES]; var P = ar[Mesh.ARRAY_WEIGHTS]; var k = B.size() / V.size()
	for a in ["Lingua_Lancar", "Boca_Abrir"]:
		R[a] = []; ap.play(a); var n = int(round(ap.get_animation(a).length * 24)) + 1
		for q in range(1, n):   # no arquivo exportado, o quadro 1 fica em 1/24 s
			ap.seek(q / 24.0, true); ap.advance(0.0); var o = {}; var M = []
			for i in sk.get_bone_count():
				var nome = sk.get_bone_name(i)
				if nome.begins_with("lingua_") and not nome in ["lingua_controle", "lingua_mira"]: var p = sk.get_bone_global_pose(i).origin; o[nome] = [p.x, p.y, p.z]
			for i in lin.skin.get_bind_count(): var b = lin.skin.get_bind_bone(i); if b < 0: b = sk.find_bone(lin.skin.get_bind_name(i)); M.append(sk.get_bone_global_pose(b) * lin.skin.get_bind_pose(i))
			var lo = Vector3.INF; var hi = -Vector3.INF
			for v in V.size():
				var s = Vector3.ZERO
				for j in k: if P[v * k + j] > 0: s += (M[B[v * k + j]] * V[v]) * P[v * k + j]
				lo = lo.min(s); hi = hi.max(s)
			R[a].append({"ossos": o, "caixa": [[lo.x, lo.y, lo.z], [hi.x, hi.y, hi.z]]})
	FileAccess.open(arg[1], FileAccess.WRITE).store_string(JSON.stringify(R)); print("GODOT_OK"); quit()
