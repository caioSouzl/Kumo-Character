extends Node
## Shape keys corretivas da cabeça do Kumo (V9-O, cópia candidata 75%).
## Reproduz no Godot os drivers do Blender: o valor de cada Corr_cabeca_* vem da rotação
## do osso "head" em relação ao osso "neck", lida DEPOIS da animação, do IK e do estabilizador.
## Godot 4.3 ou mais novo (sinal skeleton_updated). Em versões antigas, chame _atualizar()
## em _process com process_priority maior que o do AnimationPlayer / AnimationTree.

@export var skeleton: Skeleton3D
@export var malha: MeshInstance3D

const PLENO := deg_to_rad(40.0)   # 40° = valor 1 (correção completa)
const LIMITE := 1.25              # acima de 50° o valor para de crescer
const CHAVES := ["frente", "tras", "lado_E", "lado_D", "giro_E", "giro_D"]

var _neck := -1
var _head := -1
var _rest_inv := Quaternion.IDENTITY
var _bs := {}

func _ready() -> void:
	_neck = skeleton.find_bone("neck")
	_head = skeleton.find_bone("head")
	assert(_neck >= 0 and _head >= 0, "ossos neck/head não encontrados")
	assert(skeleton.get_bone_parent(_head) == _neck, "head precisa ser filho de neck")
	_rest_inv = skeleton.get_bone_rest(_head).basis.orthonormalized().get_rotation_quaternion().inverse()
	for n in CHAVES:
		_bs[n] = malha.find_blend_shape_by_name("Corr_cabeca_" + n)
		assert(_bs[n] >= 0, "blend shape Corr_cabeca_%s não encontrada (exportar com shape keys)" % n)
	skeleton.skeleton_updated.connect(_atualizar)

## Rotação de head em relação a neck, no repouso de head (igual ao LOCAL_SPACE do driver no Blender 5.2).
func rotacao_relativa() -> Quaternion:
	var gn := skeleton.get_bone_global_pose(_neck)
	var gh := skeleton.get_bone_global_pose(_head)
	var local := (gn.affine_inverse() * gh).basis.orthonormalized().get_rotation_quaternion()
	return (_rest_inv * local).normalized()

## Decomposição swing/twist em Y, igual a SWING_TWIST_Y do Blender:
## twist = 2·atan2(y, w); swing = q · twist⁻¹; X = 2·asin(swing.x); Z = 2·asin(swing.z).
static func canais(q: Quaternion) -> Vector3:
	if q.w < 0.0:
		q = -q
	var twist := 2.0 * atan2(q.y, q.w)
	var c := cos(twist * 0.5)
	var s := sin(twist * 0.5)
	var sx := q.x * c + q.z * s
	var sz := q.z * c - q.x * s
	return Vector3(2.0 * asin(clampf(sx, -1.0, 1.0)), twist, 2.0 * asin(clampf(sz, -1.0, 1.0)))

static func valores(q: Quaternion) -> Array:
	var r := canais(q)
	var f := func(a: float) -> float: return clampf(a / PLENO, 0.0, LIMITE)
	# mesma ordem de CHAVES; sinais iguais aos drivers do arquivo candidato
	return [f.call(r.x), f.call(-r.x), f.call(-r.z), f.call(r.z), f.call(r.y), f.call(-r.y)]

func _atualizar() -> void:
	var v := valores(rotacao_relativa())
	for i in CHAVES.size():
		malha.set_blend_shape_value(_bs[CHAVES[i]], v[i])
