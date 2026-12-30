class_name DanseMacabreMotion
extends FusionMotion
## Skeletons in cloaks dance around the user in a circle that opens and closes. At the end they burst into mist.

const _DANCERS: int = 7
const _APPEAR: float = 0.35 # seconds
const _STAYS: float = 3.0
const _AGAIN: float = 0.6
const _NEAREST: float = 0.5 # share of the reach at which the circle is closed
const _BREATH: float = 1.35 # seconds from open to open
const _FLAT: float = 0.8
const _FLAMES: int = 10
const _WAIL: float = 0.5


func use(slot: AttackSlot) -> bool:
	var from: Vector2 = _field.user(slot).middle()
	if _field.swarm.nearest(from, slot.attack.reach + slot.values().size).is_empty():
		return false
	_add(slot, from, Vector2.RIGHT, _STAYS + _WAIL)
	return true


func _move(body: Body, _delta: float) -> void:
	body.at = _field.user(body.slot).middle()
	if body.time < _APPEAR * 0.5 or body.time > _STAYS:
		return
	for i: int in _DANCERS:
		_hit_all(body, _field.swarm.near(_place(body, i), body.size), body.at, _AGAIN)


func _place(body: Body, i: int) -> Vector2:
	var reach: float = body.slot.attack.reach
	var time: float = minf(body.time, _STAYS)
	var out: float = reach * lerpf(_NEAREST, 1.0, 0.5 - 0.5 * cos(time / _BREATH * TAU)) * minf(1.0, 0.4 + time * 2.0)
	return body.at + Vector2.from_angle(TAU * i / _DANCERS + time * body.slot.attack.shot_speed / reach) * Vector2(1.0, _FLAT) * out


func paint_ground(canvas: CanvasItem) -> void:
	for body: Body in bodies:
		_net(canvas, "grave_web", body.at + Vector2(0, 8), body.time, _STAYS, 5, 3, body.large)
		if body.time < _STAYS:
			for i: int in _DANCERS:
				AttackPaint.shadow(canvas, _place(body, i) + Vector2(0, 14), 26.0, 0.8 * _shown(body))


func paint_air(canvas: CanvasItem) -> void:
	var dancer: EffectPicture = EffectBook.fusion("dancer")
	var flame: EffectPicture = EffectBook.fusion("ghost_flame")
	var wail: EffectPicture = EffectBook.fusion("wail")
	for body: Body in bodies:
		var order: Array[int] = []
		order.assign(range(_DANCERS))
		order.sort_custom(func(a: int, b: int) -> bool: return _place(body, a).y < _place(body, b).y)
		if body.time < _STAYS:
			for i: int in _FLAMES: # the other way round, further inside
				var way: Vector2 = Vector2.from_angle(TAU * i / _FLAMES - body.time * 1.8)
				flame.stand(canvas, body.at + way * Vector2(1.0, _FLAT) * body.slot.attack.reach * 0.42 + Vector2(0, 8.0 + 3.0 * sin(body.time * 5.0 + i)), flame.frame_at(body.time + 0.1 * i), _clear(_shown(body)))
		for i: int in order:
			var at: Vector2 = _place(body, i)
			if body.time < _STAYS:
				var hop: float = 5.0 * absf(sin(body.time * 7.5 + i * 0.9))
				dancer.stand(canvas, at + Vector2(0, 15.0 - hop), dancer.frame_at(body.time + 0.11 * i), _clear(_shown(body)), i % 2 == 0, body.large)
			_play(canvas, wail, at, body.time - _STAYS, _clear(0.95), i % 2 == 0, body.large)
			_play(canvas, wail, at, body.time + 0.12, _clear(0.7), i % 2 == 0)


func _shown(body: Body) -> float:
	return clampf(body.time / _APPEAR, 0.0, 1.0)
