class_name CycloneMotion
extends FusionMotion
## A tall whirlwind wanders in bends through the crowd and draws everybody to it.

const _LASTS: float = 3.0 # seconds
const _FADE: float = 0.35
const _AGAIN: float = 0.4
const _BEND: float = 26.0 # pixels
const _GUSTS: int = 12


func use(slot: AttackSlot) -> bool:
	var from: Vector2 = _field.user(slot).middle()
	var way: Vector2 = _way_to_crowd(slot, from)
	if way == Vector2.ZERO:
		return false
	_add(slot, from + way * 24.0, way, _LASTS).points.append(from + way * 24.0)
	return true


func _move(body: Body, _delta: float) -> void:
	var gone: float = minf(body.slot.attack.reach, body.time * body.slot.attack.shot_speed)
	body.at = body.points[0] + body.way * gone + body.way.orthogonal() * _BEND * sin(body.time * 3.2)
	if body.time > _LASTS - _FADE:
		return
	for enemy: Enemy in _field.swarm.near(body.at, body.size):
		if body.time - body.hit.get(enemy.number, -9.0) >= _AGAIN:
			body.hit[enemy.number] = body.time
			_field.strike(enemy, body.slot, (body.at - enemy.middle()).normalized())


func paint_ground(canvas: CanvasItem) -> void:
	var web: EffectPicture = EffectBook.fusion("gale_web")
	for body: Body in bodies:
		web.paint(canvas, body.at + Vector2(0, 10), web.frame_at(body.time), _clear(_shown(body)), false, false, body.large)


func paint_air(canvas: CanvasItem) -> void:
	var cyclone: EffectPicture = EffectBook.fusion("cyclone")
	var gust: EffectPicture = EffectBook.fusion("gust")
	for body: Body in bodies:
		for before: bool in [true, false]: # what flies around it, first behind and then in front of it
			for i: int in _GUSTS:
				var way: Vector2 = Vector2.from_angle(TAU * i / _GUSTS + body.time * 6.0)
				if (way.y < 0.0) == before:
					var share: float = fposmod(body.time * 0.8 + AttackPaint.noise(i, 91), 1.0)
					gust.paint(canvas, body.at + way * Vector2(1.0, 0.35) * lerpf(20.0, 46.0, share) + Vector2(0, 8.0 - 84.0 * share), mini(gust.frames - 1, floori(share * gust.frames)), _clear(_shown(body)), way.y < 0.0)
			if before:
				cyclone.stand(canvas, body.at + Vector2(0, 14), cyclone.frame_at(body.time), _clear(_shown(body)), false, body.large)


func _shown(body: Body) -> float:
	return clampf(minf(body.time, _LASTS - body.time) / _FADE, 0.0, 1.0)
