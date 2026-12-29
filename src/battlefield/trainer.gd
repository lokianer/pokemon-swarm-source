class_name Trainer
extends Walker
## A trainer, such as the rival or somebody of Team Rocket, stands at the edge of the fight and watches the own team. Nobody can hurt anybody here: only the team fights.

const _NEAR: float = 90.0 # pixels from the leader
const _FAR: float = 125.0
const _PACE: float = 62.0 # pixels per second
const _HURRY: float = 130.0

var is_leaving: bool = false

var _detour: Detour = Detour.new()


func step(delta: float, leader: Vector2, world: World) -> void:
	var gap: Vector2 = leader - position
	var way: Vector2 = Vector2.ZERO
	if is_leaving:
		way = -gap.normalized() * _HURRY
	elif gap.length() > _FAR:
		way = gap.normalized() * (_HURRY if gap.length() > _FAR * 1.6 else _PACE)
	elif gap.length() < _NEAR:
		way = -gap.normalized() * _PACE
	var before: Vector2 = position
	position = _detour.step(world, position, way * delta, delta)
	walk(position - before)
	if way == Vector2.ZERO:
		turn(gap)
