class_name Detour
extends RefCounted
## Leads people around trees, water and lava to wherever they want. Whoever finds no way for too long walks straight through,
## and whoever stands inside of something comes out again.

const _BLOCKED_BY: int = WorldGenerator.SOLID | WorldGenerator.WET
const _PATIENCE: float = 3.0 # seconds
const _TURNS: Array[float] = [0.0, 0.6, 1.2, 1.8, 2.4] # radians to one side
const _AHEAD: float = 6.0 # pixels

var _side: float = 1.0
var _time: float = 0.0 # that the straight way has been blocked


## The next place on the way.
func step(world: World, at: Vector2, move: Vector2, delta: float) -> Vector2:
	if move == Vector2.ZERO or world.is_blocked(at, _BLOCKED_BY):
		return at + move
	if _is_open(world, at + move.normalized() * _AHEAD):
		_time = maxf(0.0, _time - delta)
		return at + move
	_time += delta
	if _time > _PATIENCE:
		return at + move
	for side: float in [_side, -_side]:
		for turn: float in _TURNS:
			var other: Vector2 = move.rotated(turn * side)
			if _is_open(world, at + other.normalized() * _AHEAD):
				_side = side
				return at + other
	return at


static func _is_open(world: World, at: Vector2) -> bool:
	for corner: Vector2 in [Vector2(-1, -1), Vector2(1, -1), Vector2(-1, 1), Vector2(1, 1)]:
		if world.is_blocked(at + corner * Swarm.HALF, _BLOCKED_BY):
			return false
	return true
