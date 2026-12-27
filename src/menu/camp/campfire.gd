class_name Campfire
extends Node2D
## A fire between two logs. Its foot is its place.

const _FLAME: Shader = preload("res://src/menu/camp/shaders/flame.gdshader")
const _GLOW: CanvasItemMaterial = preload("res://src/menu/camp/night/glow.tres")
const _SIZE: Vector2 = Vector2(34, 46)
const _STRENGTH: float = 1.75

var _paint: ShaderMaterial = ShaderMaterial.new()
var _light: Lamp = Lamp.new()


func _init() -> void:
	var logs: LitSprite = LitSprite.new()
	logs.texture = preload("res://assets/menu/camp/fire.png")
	logs.directions = preload("res://assets/menu/camp/fire_n.png")
	logs.position = Vector2(0, -13)
	add_child(logs)
	var flame: ColorRect = ColorRect.new()
	_paint.shader = _FLAME
	_paint.set_shader_parameter(&"size", _SIZE)
	flame.material = _paint
	flame.size = _SIZE
	flame.position = Vector2(_SIZE.x * -0.5, -10.0 - _SIZE.y)
	flame.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(flame)
	var sparks: CPUParticles2D = CPUParticles2D.new()
	sparks.material = _GLOW
	sparks.position = Vector2(0, -34)
	sparks.amount = 9
	sparks.lifetime = 2.4
	sparks.emission_shape = CPUParticles2D.EMISSION_SHAPE_RECTANGLE
	sparks.emission_rect_extents = Vector2(7, 3)
	sparks.direction = Vector2(0, -1)
	sparks.spread = 16.0
	sparks.gravity = Vector2(3, -9)
	sparks.initial_velocity_min = 12.0
	sparks.initial_velocity_max = 26.0
	sparks.color = Color(1, 0.72, 0.3)
	add_child(sparks)
	_light.position = Vector2(0, -26)
	_light.color = Color(1, 0.56, 0.24)
	_light.reach = 175.0
	_light.flicker = 1.0
	_light.halo_reach = 92.0
	_light.halo_strength = 0.5
	add_child(_light)
	burn(1.0)


## 1: it blazes, 0: only embers are left.
func burn(share: float) -> void:
	_paint.set_shader_parameter(&"height", lerpf(0.45, 1.0, share))
	_light.strength = _STRENGTH * lerpf(0.5, 1.0, share)


## How bright it is at this moment, about 1 when it blazes.
func brightness() -> float:
	return _light.energy / _STRENGTH
