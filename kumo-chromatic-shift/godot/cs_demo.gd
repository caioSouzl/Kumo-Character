extends Node3D
## Cena de teste do Chromatic Shift (abra cs_demo.tscn e rode com F6).
## Espaço/clique: troca de cor. 1-4: paleta. R: volta ao verde.
## A animação "Pular" fica em loop; a cada troca a paleta seguinte entra.

const KUMO := preload("res://kumo-chromatic-shift/godot/kumo_v8_jogo_cs.glb")
const ORDEM := ["cibernetico", "vulcanico", "fantasma", "cristal"]

var cs: KumoChromaticShift
var _i := 0


func _ready() -> void:
	var kumo: Node3D = KUMO.instantiate()
	add_child(kumo)
	cs = KumoChromaticShift.new()
	cs.name = "ChromaticShift"
	kumo.add_child(cs)

	var ap := kumo.find_child("AnimationPlayer", true, false) as AnimationPlayer
	if ap and ap.has_animation("Pular"):
		ap.get_animation("Pular").loop_mode = Animation.LOOP_LINEAR
		ap.play("Pular")

	# enquadra pelo tamanho do modelo
	var box := AABB()
	var first := true
	for mi in kumo.find_children("*", "MeshInstance3D", true, false):
		var b: AABB = (mi as MeshInstance3D).global_transform * (mi as MeshInstance3D).get_aabb()
		box = b if first else box.merge(b)
		first = false
	var h := maxf(box.size.y, 0.1)
	var cam := Camera3D.new()
	cam.fov = 35.0
	add_child(cam)
	cam.look_at_from_position(box.get_center() + Vector3(0.0, h * 0.15, h * 2.6), box.get_center())

	# fundo escuro e glow, para o brilho da onda aparecer
	var env := Environment.new()
	env.background_mode = Environment.BG_COLOR
	env.background_color = Color(0.05, 0.05, 0.1)
	env.glow_enabled = true
	env.glow_intensity = 0.8
	env.glow_hdr_threshold = 1.0
	var we := WorldEnvironment.new()
	we.environment = env
	add_child(we)

	await get_tree().create_timer(0.8).timeout
	cs.play()


func _unhandled_input(e: InputEvent) -> void:
	if e is InputEventKey and e.pressed and not e.echo:
		match e.keycode:
			KEY_SPACE:
				_proxima()
			KEY_R:
				cs.reset()
			KEY_1, KEY_2, KEY_3, KEY_4:
				_i = e.keycode - KEY_1
				cs.palette = ORDEM[_i]
				cs.play()
	elif e is InputEventMouseButton and e.pressed:
		_proxima()


func _proxima() -> void:
	# a cor atual vira a "base" só no próximo ciclo: volta ao verde e troca
	_i = (_i + 1) % ORDEM.size()
	cs.reset()
	cs.palette = ORDEM[_i]
	cs.play()
