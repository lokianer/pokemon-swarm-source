class_name GhostShipMotion
extends FusionMotion
## Out of the fog comes a ship, sails through the thickest crowd and vanishes again. Souls rise where it was.

const _APPEAR: float = 0.35 # seconds
const _AGAIN: float = 0.42
const _FLAT: float = 0.6
const _SOUL_EVERY: float = 0.13
const _SOUL_LIVES: float = 0.9
const _WAKE_EVERY: float = 0.32
const _FOG_EVERY: float = 0.09
const _FOG_STAYS: float = 0.75


func use(slot: AttackSlot) -> bool:
	var from: Vector2 = _field.user(slot).middle()
	if _field.swarm.nearest(from, slot.attack.reach).is_empty():
		return false
	var place: Vector2 = _field.swarm.densest(from, slot.attack.reach)
	var way: Vector2 = Vector2.RIGHT if place.x >= from.x else Vector2.LEFT
	var body: Body = _add(slot, place, way, slot.attack.reach / slot.attack.shot_speed + _APPEAR * 2.0)
	body.points.append(place - way * (slot.attack.reach * 0.5 + _APPEAR * slot.attack.shot_speed))
	body.at = body.points[0]
	return true


func _move(body: Body, _delta: float) -> void:
	body.at = body.points[0] + body.way * body.time * body.slot.attack.shot_speed
	if body.time > _APPEAR * 0.5 and body.time < body.until - _APPEAR * 0.5:
		_hit_all(body, _field.swarm.near(body.at, body.size), body.at, _AGAIN)


func paint_ground(canvas: CanvasItem) -> void:
	for body: Body in bodies:
		for i: int in ceili(body.time / _WAKE_EVERY):
			var born: Vector2 = body.points[0] + body.way * i * _WAKE_EVERY * body.slot.attack.shot_speed
			_play(canvas, EffectBook.fusion("soul_wake"), born + Vector2(0, 20.0 + 5.0 * AttackPaint.swing(i, 9)), body.time - i * _WAKE_EVERY, Color.WHITE, (i % 2 == 0) == (body.way.x > 0.0), body.large)
		AttackPaint.shadow(canvas, body.at + Vector2(0, 22), 56.0, _shown(body))
		_mist(canvas, body, false)


func paint_air(canvas: CanvasItem) -> void:
	var ship: EffectPicture = EffectBook.fusion("ship")
	var spirit: EffectPicture = EffectBook.fusion("spirit")
	for body: Body in bodies:
		var sways: float = 2.0 * sin(body.time * 4.2)
		ship.stand(canvas, body.at + Vector2(0, 21.0 + sways), ship.frame_at(body.time), Color(1.0, 1.0, 1.0, 0.92 * _shown(body)), body.way.x > 0.0, body.large)
		_mist(canvas, body, true)
		for i: int in ceili(body.time / _SOUL_EVERY):
			var age: float = body.time - i * _SOUL_EVERY
			if age > 0.0 and age < _SOUL_LIVES:
				var born: Vector2 = body.points[0] + body.way * i * _SOUL_EVERY * body.slot.attack.shot_speed
				var aside: Vector2 = Vector2(AttackPaint.swing(i, 2) * 34.0, AttackPaint.swing(i, 5) * 20.0)
				spirit.paint(canvas, born + aside + Vector2(sin(age * 6.0 + i) * 4.0, -46.0 * age), spirit.frame_at(age + 0.2 * i), _clear(minf(age * 6.0, (_SOUL_LIVES - age) * 3.0) * 0.95), i % 2 == 0)


## Fog around its hull, half of it behind and half of it in front.
func _mist(canvas: CanvasItem, body: Body, before: bool) -> void:
	var fog: EffectPicture = EffectBook.fusion("fog")
	for i: int in ceili(body.time / _FOG_EVERY):
		if (i % 2 == 0) != before:
			continue
		var age: float = body.time - i * _FOG_EVERY
		if age < _FOG_STAYS:
			var born: Vector2 = body.points[0] + body.way * i * _FOG_EVERY * body.slot.attack.shot_speed
			var aside: Vector2 = Vector2(AttackPaint.swing(i, 7) * 30.0 - body.way.x * age * 12.0, (22.0 if before else 8.0) + AttackPaint.swing(i, 8) * 8.0 * _FLAT)
			fog.paint(canvas, born + aside, i % fog.frames, _clear(minf(age * 6.0, (_FOG_STAYS - age) * 3.0)))


func _shown(body: Body) -> float:
	return clampf(minf(body.time, body.until - body.time) / _APPEAR, 0.0, 1.0)
