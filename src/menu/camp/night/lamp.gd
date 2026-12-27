class_name Lamp
extends PointLight2D
## A light in the night world. It reaches as far as `reach` says and lets the air around it shine; a fire flickers.

const _PICTURE_SIZE: float = 128.0

static var _circle: GradientTexture2D

## Pixels from the middle to the dark.
@export var reach: float = 80.0:
	set(value):
		reach = value
		texture_scale = reach * 2.0 / _PICTURE_SIZE
@export var strength: float = 1.0
## 0: steady like a lantern, 1: restless like a fire.
@export_range(0.0, 1.0) var flicker: float = 0.0
## Size and strength of the shine in the air. 0: none.
@export var halo_reach: float = 0.0
@export var halo_strength: float = 0.6
## How bright it is while nobody visits the place.
@export_range(0.0, 1.0) var resting: float = 1.0

## 0: resting, 1: as bright as it gets.
var wake: float = 1.0

var _time: float = randf() * 100.0
var _halo: Halo


func _init() -> void:
	texture = _light_circle()
	height = 26.0


func _ready() -> void:
	if halo_reach > 0.0:
		_halo = Halo.new(halo_reach, color)
		add_child(_halo)


func _process(delta: float) -> void:
	_time += delta
	var unrest: float = sin(_time * 9.1) * 0.5 + sin(_time * 14.3 + 1.7) * 0.3 + sin(_time * 23.0) * 0.2
	var share: float = lerpf(resting, 1.0, wake) * (1.0 + unrest * 0.16 * flicker)
	energy = strength * share
	if _halo:
		_halo.shine(halo_strength * share)


static func _light_circle() -> GradientTexture2D:
	if _circle == null:
		var fall: Gradient = Gradient.new()
		fall.offsets = PackedFloat32Array([0.0, 0.25, 0.55, 0.8, 1.0])
		fall.colors = PackedColorArray([Color.WHITE, Color(0.8, 0.8, 0.8), Color(0.4, 0.4, 0.4), Color(0.13, 0.13, 0.13), Color.BLACK])
		_circle = GradientTexture2D.new()
		_circle.gradient = fall
		_circle.width = int(_PICTURE_SIZE)
		_circle.height = int(_PICTURE_SIZE)
		_circle.fill = GradientTexture2D.FILL_RADIAL
		_circle.fill_from = Vector2(0.5, 0.5)
		_circle.fill_to = Vector2(1.0, 0.5)
	return _circle
