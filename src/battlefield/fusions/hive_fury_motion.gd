class_name HiveFuryMotion
extends FusionMotion
## A comb of light grows below the crowd and a swarm of hornets rages above it. Then the swarm moves on to the next crowd.

const _LASTS: float = 3.4 # seconds
const _MOVES: float = 1.6 # seconds until it moves on
const _WAY: float = 0.4
const _FADE: float = 0.35
const _AGAIN: float = 0.4
const _HORNETS: int = 20
const _STINGS: float = 0.31 # seconds

## Of each hornet: how fast it turns, where it begins, how far out it flies and how late it leaves.
var _ways: PackedVector4Array = []


func use(slot: AttackSlot) -> bool:
	var from: Vector2 = _field.user(slot).middle()
	if _field.swarm.nearest(from, slot.attack.reach).is_empty():
		return false
	_add(slot, _field.swarm.densest(from, slot.attack.reach), Vector2.RIGHT, _LASTS).points.append(from)
	return true


func _move(body: Body, _delta: float) -> void:
	if body.points.size() == 1 and body.time >= _MOVES:
		body.points.append(_next(body))
		body.points.append(body.at)
		body.at = body.points[1]
	if body.points.size() == 3 and body.time < _MOVES + _WAY:
		return
	if body.time > _FADE and body.time < _LASTS - _FADE:
		_hit_all(body, _field.swarm.near(body.at, body.size), body.at, _AGAIN)


func paint_ground(canvas: CanvasItem) -> void:
	for body: Body in bodies:
		_net(canvas, "hive_web", (body.at if body.points.size() == 1 else body.points[2]) + Vector2(0, 6), body.time, _MOVES, 4, 4, body.large)
		if body.points.size() == 3:
			_net(canvas, "hive_web", body.at + Vector2(0, 6), body.time - _MOVES - _WAY * 0.5, _LASTS - _MOVES - _WAY * 0.5 - 0.3, 4, 4, body.large)


func paint_air(canvas: CanvasItem) -> void:
	var hornet: EffectPicture = EffectBook.fusion("hornet")
	var sting: EffectPicture = EffectBook.fusion("sting")
	for body: Body in bodies:
		for i: int in _HORNETS:
			var at: Vector2 = _flies(body, i, body.time)
			hornet.paint(canvas, at, hornet.frame_at(body.time + i * 0.03, at - _flies(body, i, body.time - 0.03)), _clear(minf(body.time * 8.0, (_LASTS - body.time) * 5.0)), false, false, body.large)
		for enemy: Enemy in _field.swarm.near(body.at, body.size + 12.0):
			var age: float = body.time - body.hit.get(enemy.number, 999.0) - 0.02 * (enemy.number % 6)
			if age >= 0.0 and age < _STINGS and enemy.number % 2 == 0:
				_play(canvas, sting, enemy.middle(), age, Color.WHITE, enemy.number % 4 == 0)


## Where somebody stands who is not in this crowd, or here if there is nobody.
func _next(body: Body) -> Vector2:
	var best: Vector2 = body.at
	var most: int = 0
	for enemy: Enemy in _field.swarm.near(_field.user(body.slot).middle(), body.slot.attack.reach + 30.0):
		var at: Vector2 = enemy.middle()
		if at.distance_to(body.at) > body.size * 1.1:
			var others: int = _field.swarm.near(at, body.size * 0.7).size()
			if others > most:
				most = others
				best = at
	return best


## From the user to the crowd, in loops over it, and at last apart into all directions.
func _flies(body: Body, i: int, time: float) -> Vector2:
	if _ways.is_empty(): # the same for each swarm
		for number: int in _HORNETS:
			_ways.append(Vector4(lerpf(3.4, 6.2, AttackPaint.noise(number, 93)) * (1.0 if number % 2 == 0 else -1.0), TAU * AttackPaint.noise(number, 94), lerpf(0.35, 1.05, AttackPaint.noise(number, 95)), 0.12 * AttackPaint.noise(number, 96)))
	var own: Vector4 = _ways[i]
	var turn: float = time * own.x + own.y
	var out: float = body.size * own.z
	var middle: Vector2 = body.at if body.points.size() == 1 else body.points[2].lerp(body.at, smoothstep(0.0, _WAY, time - _MOVES - own.w))
	var loop: Vector2 = middle + Vector2(cos(turn) + 0.35 * cos(turn * 2.3 + i), 0.75 * sin(turn) + 0.3 * sin(turn * 1.7 + i)) * out * 0.8 - Vector2(0, 10)
	var leaves: float = maxf(0.0, time - _LASTS + _FADE) * 260.0
	return body.points[0].lerp(loop, smoothstep(0.0, 0.45, time)) + Vector2.from_angle(turn) * leaves
