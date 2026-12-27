class_name EggWater
extends Control
## The lower screen while an egg hatches: it floats on the lake in its nest, close to the thumb. Every crack sends rings
## over the water, and light falls out in hard beams.

const _RINGS: int = 8 # as in the shader
const _RING_AGE: float = 1.4
const _FLOOR: float = 0.82 # where the nest floats, as a share of the height
const _DRAUGHT: float = 7.0 # rows of the nest below the water
const _BEAMS: PackedFloat32Array = [-1.35, -0.98, -0.62, -0.2, 0.16, 0.5, 0.92, 1.28, 1.75, -1.8]
const _LAKE: Shader = preload("res://src/menu/camp/shaders/lake.gdshader")
const _MIRROR: Shader = preload("res://src/menu/camp/shaders/mirror.gdshader")
const _GLOW: CanvasItemMaterial = preload("res://src/menu/camp/night/glow.tres")

var _lake: ColorRect = _painted(_LAKE)
var _beams: Control = Control.new()
var _nest: EggNest = EggNest.new(true)
var _mirror: ColorRect = _painted(_MIRROR)
var _sparks: CPUParticles2D = CPUParticles2D.new()
var _rings: Array[Vector4] = []
var _next_ring: int = 0
var _power: float = 0.0
var _ramp: PackedColorArray = Ramp.of(PokeType.Kind.NORMAL)
var _visit: NestVisit
var _above: Camp


func _init(visit: NestVisit, above: Camp) -> void:
	_visit = visit
	_above = above
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	_rings.resize(_RINGS)
	_rings.fill(Vector4(0, 0, 9, 0))
	_beams.material = _GLOW
	_beams.draw.connect(_draw_beams)
	_sparks.material = _GLOW
	_sparks.amount = 26
	_sparks.lifetime = 1.5
	_sparks.emitting = false
	_sparks.emission_shape = CPUParticles2D.EMISSION_SHAPE_RECTANGLE
	_sparks.emission_rect_extents = Vector2(44, 40)
	_sparks.direction = Vector2(0, -1)
	_sparks.spread = 40.0
	_sparks.gravity = Vector2(0, -30)
	_sparks.initial_velocity_min = 20.0
	_sparks.initial_velocity_max = 70.0
	for part: CanvasItem in [_lake, _beams, _nest, _mirror, _sparks]:
		add_child(part)
	visit.went_on.connect(_on_went_on)


func _ready() -> void:
	resized.connect(_fit)
	_fit()


## The egg of the mark that has just been opened.
func hold() -> void:
	_ramp = Ramp.of(Hatching.kind(_visit))
	_nest.egg.hold(_visit.result.number, _ramp)


## The middle of the egg on a screen of this size.
static func egg_in(room: Vector2) -> Vector2:
	return Vector2(floorf(room.x * 0.5), roundf(room.y * _FLOOR)) + EggNest.MIDDLE


func middle() -> Vector2:
	return egg_in(size)


func ring(at: Vector2, strength: float) -> void:
	_rings[_next_ring] = Vector4(at.x, at.y, 0.0, strength)
	_next_ring = (_next_ring + 1) % _RINGS


## Splinters of light fly out of the shell.
func spray() -> void:
	_sparks.color = _ramp[Ramp.LIGHT]
	_sparks.emitting = true


func _on_went_on(part: NestVisit.Part) -> void:
	if part >= NestVisit.Part.CRACK_1 and part <= NestVisit.Part.CRACK_3:
		var step_here: int = part - NestVisit.Part.CRACK_1
		_nest.egg.rock(90.0 + 45.0 * step_here)
		ring(_nest.position, 0.8 + 0.2 * step_here)
		spray()
	elif part == NestVisit.Part.SHAPE:
		ring(_nest.position, 1.0)


func _fit() -> void:
	if size.x < 1.0 or size.y < 1.0:
		return
	_nest.position = middle() - EggNest.MIDDLE
	var line: float = _nest.position.y
	_sparks.position = middle()
	_lake.size = size
	_tell(_lake, &"size", size)
	_mirror.position = Vector2(0, line - _DRAUGHT)
	_mirror.size = Vector2(size.x, size.y - line + _DRAUGHT)
	_tell(_mirror, &"size", _mirror.size)
	_beams.size = size


func _process(delta: float) -> void:
	_power = Hatching.glow(_visit)
	var egg: GiantEgg = _nest.egg
	egg.tell(&"glow", _power)
	egg.tell(&"crack", Hatching.crack(_visit))
	egg.tell(&"open", 1.0 if _visit.part == NestVisit.Part.SHAPE else 0.0)
	egg.tell(&"fire", Vector4(-0.3, -0.8, 0.0, 0.35))
	egg.tell(&"dark", 1.1 - _power)
	_nest.light_up(_ramp[Ramp.LIGHT], _power * 2.2)
	for i: int in _RINGS:
		_rings[i].z += delta
		if _rings[i].z > _RING_AGE:
			_rings[i].w = 0.0
	_tell(_lake, &"rings", _rings)
	if _above.is_inside_tree():
		_tell(_lake, &"above", _above.get_viewport().get_texture())
		_tell(_lake, &"above_size", _above.size)
	_tell(_lake, &"tint", _ramp[Ramp.LIGHT])
	_tell(_lake, &"shine", Vector4(_nest.position.x, _nest.position.y - 8.0, 150.0, _power * 0.9))
	_beams.queue_redraw()


## Wedges of light out of the cracks, more with every part.
func _draw_beams() -> void:
	if _visit.part < NestVisit.Part.CRACK_1 or _visit.part > NestVisit.Part.CRACK_3:
		return
	var count: int = 3 + 3 * (_visit.part - NestVisit.Part.CRACK_1)
	for i: int in mini(count, _BEAMS.size()):
		var angle: float = _BEAMS[i] + sin(_visit.age * 1.3 + i * 2.0) * 0.05 - PI * 0.5
		var half: float = (0.035 + 0.02 * (i % 3)) * (0.6 + _power * 0.6)
		var tint: Color = _ramp[Ramp.MID].darkened(0.42 if i % 2 == 0 else 0.62) * _power
		var from: Vector2 = middle()
		_beams.draw_colored_polygon([from, from + Vector2.from_angle(angle - half) * 420.0, from + Vector2.from_angle(angle + half) * 420.0], tint)


static func _painted(shader: Shader) -> ColorRect:
	var rect: ColorRect = ColorRect.new()
	rect.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var paint: ShaderMaterial = ShaderMaterial.new()
	paint.shader = shader
	rect.material = paint
	return rect


static func _tell(on: CanvasItem, what: StringName, value: Variant) -> void:
	(on.material as ShaderMaterial).set_shader_parameter(what, value)
