extends SkeletonModifier3D
## Olhar do Kumo com velocidade humana, para o jogo. Ponha este nó como filho do Skeleton3D.
##   $olhar.olhar_para(ponto_no_mundo)   olha para um lugar ou personagem
##   $olhar.mover(x, y)                  como o controle_olhar do Blender (x = direita do Kumo, y = cima)
##   $olhar.soltar()                     devolve os olhos à animação
## O salto dura 21 ms + 2,2 ms por grau. Mesmas contas de olhar.py e do rig (limite e freio por olho).

@export var calma := 1.0          ## 1 = humano; 2 = duas vezes mais lento
@export var vida := true          ## olhadinhas enquanto nada muda
@export var piscada: Animation    ## a ação Piscar; salto grande pisca junto

const T11 := 0.194380309137718
const PISCA_DESDE := 25.0
## graus por olho: direita, direita e cima, cima, esquerda e cima, esquerda, esquerda e baixo, baixo, direita e baixo
const LIMITES := {
	"L": [12.1, 14.2, 25.9, 44.0, 44.0, 44.0, 26.8, 15.2],
	"R": [44.0, 44.0, 27.7, 17.3, 15.2, 19.3, 31.1, 44.0]
}

var ativo := false
var atual := Vector2.ZERO
var _de := Vector2.ZERO
var _para := Vector2.ZERO
var _alvo := Vector2.ZERO
var _t := 0.0
var _dur := 0.0001
var _vida := 2.0
var _pisca := -1.0
var _lim := {}

func _ready() -> void:
	for s in ["L", "R"]:
		var l: Array = LIMITES[s].map(func(v): return tan(deg_to_rad(v)) / T11)
		_lim[s] = {"l": l, "n": [_canto(l[0], l[2], l[1]), _canto(l[4], l[2], l[3]), _canto(l[4], l[6], l[5]), _canto(l[0], l[6], l[7])]}

func _canto(x: float, y: float, d: float) -> float:
	var m := minf(d / sqrt(2.0), 0.97 * minf(x, y)); var melhor := 0.6; var erro := 1e9
	for i in 4000:
		var n := 0.6 + i * (12.0 - 0.6) / 3999.0; var e := absf(pow(m / x, n) + pow(m / y, n) - 1.0)
		if e < erro: erro = e; melhor = n
	return melhor

func mover(x: float, y: float) -> void:
	ativo = true; _alvo = Vector2(x, y); _vida = randf_range(0.9, 1.8); _saltar(_alvo, true)

func olhar_para(ponto: Vector3) -> void:
	var sk := get_skeleton(); var h := sk.find_bone("head")
	var olhos := (sk.get_bone_global_pose(sk.find_bone("olho.L")).origin + sk.get_bone_global_pose(sk.find_bone("olho.R")).origin) * 0.5
	var p := sk.global_transform.affine_inverse() * ponto - olhos
	var d := (sk.get_bone_global_pose(h).basis * sk.get_bone_global_rest(h).basis.inverse()).inverse() * p   # visto da cabeça
	var f := maxf(d.z, 0.2 * d.length())                                                                    # alvo atrás: fica no canto
	mover(clampf(-d.x / f / T11, -5.0, 5.0), clampf(d.y / f / T11, -5.0, 5.0))

func soltar() -> void:
	ativo = false; atual = Vector2.ZERO; _para = Vector2.ZERO; _de = Vector2.ZERO; _pisca = -1.0

static func angulo(a: Vector2, b: Vector2) -> float:
	return rad_to_deg(Vector3(T11 * a.x, 1.0, T11 * a.y).angle_to(Vector3(T11 * b.x, 1.0, T11 * b.y)))

func _saltar(v: Vector2, pode_piscar: bool) -> void:
	var g := angulo(atual, v); _de = atual; _para = v; _t = 0.0; _dur = maxf((0.021 + 0.0022 * g) * calma, 0.0001)
	if pode_piscar and piscada != null and g >= PISCA_DESDE and _pisca < 0.0: _pisca = 0.0

func avancar(dt: float) -> void:
	_t += dt; var t := clampf(_t / _dur, 0.0, 1.0); atual = _de.lerp(_para, t * t * t * (10.0 - 15.0 * t + 6.0 * t * t))
	if _pisca >= 0.0:
		_pisca += dt
		if _pisca > piscada.length: _pisca = -1.0
	if ativo and vida and t >= 1.0:
		_vida -= dt
		if _vida <= 0.0:
			if _para == _alvo: _saltar(_alvo + Vector2(randf_range(-0.35, 0.35), randf_range(-0.2, 0.2)), false); _vida = randf_range(0.25, 0.5)
			else: _saltar(_alvo, false); _vida = randf_range(1.0, 2.2)

func _process(delta: float) -> void:
	if ativo: avancar(delta)

## giro do olho (no eixo do próprio osso) para um valor do controle
func giro(s: String, v: Vector2) -> Quaternion:
	var l: Array = _lim[s].l; var q: int = (0 if v.y > 0 else 3) if v.x > 0 else (1 if v.y > 0 else 2)
	var lx: float = l[0] if v.x > 0 else l[4]; var ly: float = l[2] if v.y > 0 else l[6]; var n: float = _lim[s].n[q]
	var r := pow(pow(absf(v.x) / lx, n) + pow(absf(v.y) / ly, n), 1.0 / n)
	var freio := 1.0 if r < 0.8 else (1.0 - 0.2 * exp(4.0 - 5.0 * r)) / r
	return Quaternion(Vector3.UP, Vector3(T11 * freio * v.x, 1.0, T11 * freio * v.y).normalized())

func _process_modification() -> void:
	var sk := get_skeleton()
	if not ativo or sk == null: return
	for s in ["L", "R"]:
		var q := giro(s, atual)
		for par in [["olho." + s, q], ["brilho." + s, Quaternion.IDENTITY.slerp(q, 0.3)]]:
			var i := sk.find_bone(par[0])
			if i >= 0: sk.set_bone_pose_rotation(i, sk.get_bone_rest(i).basis.get_rotation_quaternion() * par[1])
	if _pisca >= 0.0:
		for k in piscada.get_track_count():
			var osso := str(piscada.track_get_path(k).get_concatenated_subnames())
			if not osso.begins_with("palpebra"): continue
			var i := sk.find_bone(osso)
			if piscada.track_get_type(k) == Animation.TYPE_ROTATION_3D: sk.set_bone_pose_rotation(i, piscada.rotation_track_interpolate(k, _pisca))
			elif piscada.track_get_type(k) == Animation.TYPE_POSITION_3D: sk.set_bone_pose_position(i, piscada.position_track_interpolate(k, _pisca))
			elif piscada.track_get_type(k) == Animation.TYPE_SCALE_3D: sk.set_bone_pose_scale(i, piscada.scale_track_interpolate(k, _pisca))
