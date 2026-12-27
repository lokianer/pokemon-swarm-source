class_name Spotlight
extends Sprite2D
## Darkens the field around somebody, for the moments when only one Pokémon counts.

const _ABOVE: int = 10 # nothing on the field is drawn higher
const _SPEED: float = 3.0 # of getting dark and bright again, per second

var _star: Walker
var _goal: float = 0.0


func _ready() -> void:
	modulate.a = 0.0
	visible = false


func shine_on(star: Walker) -> void:
	if _star and _star != star:
		_star.z_index = 0
	_star = star
	_star.z_index = _ABOVE
	z_index = _ABOVE - 1
	_goal = 1.0
	visible = true
	position = star.middle()
	reset_physics_interpolation()


func fade() -> void:
	_goal = 0.0


func _process(delta: float) -> void:
	if not visible:
		return
	modulate.a = move_toward(modulate.a, _goal, delta * _SPEED)
	if is_instance_valid(_star):
		position = _star.middle()
	if modulate.a <= 0.0 and _goal <= 0.0:
		visible = false
		if is_instance_valid(_star):
			_star.z_index = 0
		_star = null
