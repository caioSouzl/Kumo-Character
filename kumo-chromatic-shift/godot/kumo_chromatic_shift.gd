class_name KumoChromaticShift
extends Node
## Chromatic Shift no Kumo do jogo (Godot 4.4).
##
## Ponha este nó como filho da instância de kumo_v8_jogo_cs.glb (ou aponte
## `kumo` para ela). No _ready ele troca os materiais da pele, das pálpebras
## e dos olhos pelo shader kumo_chromatic_shift.gdshader, copiando textura e
## cor de cada material importado. A boca, a língua e o contorno ficam como
## estão.
##
##     $Kumo/ChromaticShift.play()            # onda completa (~1,9 s)
##     $Kumo/ChromaticShift.palette = "vulcanico"
##     $Kumo/ChromaticShift.reset()           # volta ao verde

const SHADER := preload("res://kumo-chromatic-shift/godot/kumo_chromatic_shift.gdshader")

## (escuro, médio, destaque das manchas, barriga) em RGB linear, iguais ao Blender
const PALETTES := {
	"cibernetico": [Color(0.00, 0.10, 0.32), Color(0.00, 0.62, 0.95), Color(0.35, 0.95, 1.00), Color(0.78, 0.95, 1.00)],
	"vulcanico": [Color(0.42, 0.03, 0.02), Color(0.95, 0.22, 0.04), Color(1.00, 0.72, 0.10), Color(1.00, 0.84, 0.52)],
	"fantasma": [Color(0.16, 0.03, 0.32), Color(0.55, 0.12, 0.85), Color(1.00, 0.28, 0.78), Color(0.93, 0.80, 1.00)],
	"cristal": [Color(0.22, 0.42, 0.66), Color(0.58, 0.84, 1.00), Color(0.95, 0.98, 1.00), Color(1.00, 1.00, 1.00)],
}
const ENERGY := Color(0.15, 1.0, 1.0)
const TRANSITION := Color(0.62, 0.30, 1.0)
const FPS := 24.0  # os tempos de play() seguem o --cs-anim do render_kumo

@export var kumo: Node3D  ## raiz do glb; vazio = o nó pai
@export_enum("cibernetico", "vulcanico", "fantasma", "cristal") var palette := "cibernetico":
	set(v):
		palette = v
		_apply_palette()
@export_range(0.0, 1.0) var progress := 0.0:
	set(v):
		progress = v
		_set_all("progress", v)
@export_range(0.0, 1.0) var activation := 0.0:
	set(v):
		activation = v
		_set_all("activation", v)
@export_range(0.0, 1.0) var afterglow := 0.0:
	set(v):
		afterglow = v
		_set_all("afterglow", v)
@export var duration := 0.75  ## segundos para a onda ir da testa à ponta da cauda

var _mats: Array[ShaderMaterial] = []
var _tween: Tween


func _ready() -> void:
	if kumo == null:
		kumo = get_parent() as Node3D
	var cache := {}
	for mi in _meshes(kumo):
		var n := String(mi.name)
		var alvo := n == "Kumo" or n.begins_with("KumoJogo_Palpebra") \
			or n.begins_with("KumoOlho_Anel") or n.begins_with("KumoOlho_Aro") or n.begins_with("KumoOlho_Iris")
		if not alvo:
			continue
		for i in mi.mesh.get_surface_count():
			var src := mi.get_active_material(i) as StandardMaterial3D
			if src == null:
				continue
			var nome := src.resource_name.to_lower()
			if nome.contains("boca") or nome.contains("contorno") or nome.contains("outline"):
				continue  # faces escondidas pelo hide_inner e o contorno
			if not cache.has(src):
				cache[src] = _make(src, n)
			mi.set_surface_override_material(i, cache[src])
	_apply_palette()


## Onda completa: olhos acendem, a cor percorre o corpo, sobram faíscas.
func play(wave_seconds := -1.0) -> Tween:
	var d := duration if wave_seconds < 0.0 else wave_seconds
	var f := 1.0 / FPS
	if _tween:
		_tween.kill()
	progress = 0.0
	activation = 0.0
	afterglow = 0.0
	_tween = create_tween().set_parallel(true).set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN_OUT)
	_tween.tween_property(self, "activation", 1.0, 9 * f)
	_tween.tween_property(self, "progress", 1.0, d).set_delay(12 * f)
	_tween.tween_property(self, "activation", 0.3, 8 * f).set_delay(12 * f)
	_tween.tween_property(self, "activation", 0.0, 8 * f).set_delay(20 * f)
	_tween.tween_property(self, "afterglow", 1.0, 4 * f).set_delay(12 * f + d)
	_tween.tween_property(self, "afterglow", 0.0, 12 * f).set_delay(16 * f + d)
	return _tween


## Volta ao verde na hora.
func reset() -> void:
	if _tween:
		_tween.kill()
	progress = 0.0
	activation = 0.0
	afterglow = 0.0


func _make(src: StandardMaterial3D, mesh_name: String) -> ShaderMaterial:
	var m := ShaderMaterial.new()
	m.shader = SHADER
	m.resource_name = src.resource_name + "_CS"
	# os materiais do Kumo são de emissão: a cor mora em emission/emission_texture
	if src.emission_enabled:
		m.set_shader_parameter("emission_color", src.emission)
		m.set_shader_parameter("emission_energy", src.emission_energy_multiplier)
		if src.emission_texture:
			m.set_shader_parameter("emission_tex", src.emission_texture)
	else:
		m.set_shader_parameter("emission_color", src.albedo_color)
		if src.albedo_texture:
			m.set_shader_parameter("emission_tex", src.albedo_texture)
	# olhos: recorte pela transparência da textura base (alphaMode MASK)
	if src.transparency == BaseMaterial3D.TRANSPARENCY_ALPHA_SCISSOR and src.albedo_texture:
		m.set_shader_parameter("alpha_tex", src.albedo_texture)
		m.set_shader_parameter("alpha_scissor", src.alpha_scissor_threshold)
	if mesh_name.begins_with("KumoOlho_"):
		m.set_shader_parameter("eye_mode", 1.0)
	if mesh_name.begins_with("KumoOlho_Iris"):
		m.set_shader_parameter("eye_glow", 3.0)
	_mats.append(m)
	return m


func _apply_palette() -> void:
	var cols: Array = PALETTES.get(palette, PALETTES["cibernetico"])
	# uniforms source_color recebem sRGB; a paleta foi escrita em linear
	for m in _mats:
		m.set_shader_parameter("pal_dark", cols[0].linear_to_srgb())
		m.set_shader_parameter("pal_mid", cols[1].linear_to_srgb())
		m.set_shader_parameter("pal_accent", cols[2].linear_to_srgb())
		m.set_shader_parameter("pal_belly", cols[3].linear_to_srgb())
		m.set_shader_parameter("energy_color", ENERGY.linear_to_srgb())
		m.set_shader_parameter("transition_color", TRANSITION.linear_to_srgb())


func _set_all(param: StringName, v: float) -> void:
	for m in _mats:
		m.set_shader_parameter(param, v)


func _meshes(root: Node) -> Array[MeshInstance3D]:
	var out: Array[MeshInstance3D] = []
	if root == null:
		return out
	for c in root.find_children("*", "MeshInstance3D", true, false):
		out.append(c as MeshInstance3D)
	return out
