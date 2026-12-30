class_name ThousandBladesMotion
extends FusionMotion
## Swords appear in a ring around the user, turn their points outwards and fly through everybody. Three rings, each a bit turned.

const _WAVES: int = 3
const _BETWEEN: float = 0.34 # seconds
const _BLADES: int = 18
const _READY: float = 0.36
const _RING: float = 30.0 # pixels
const _FLAT: float = 0.85
const _GHOSTS: int = 1
const _CUTS: float = 0.24 # seconds


func use(slot: AttackSlot) -> bool:
	var from: Vector2 = _field.user(slot).middle()
	if _field.swarm.nearest(from, slot.attack.reach).is_empty():
		return false
	_add(slot, from, Vector2.RIGHT, _READY + _BETWEEN * (_WAVES - 1) + slot.attack.reach / slot.attack.shot_speed + _CUTS).left = 0
	return true


## `points` are the places from which the rings have left. `left` tells who has been hit by which ring.
func _move(body: Body, _delta: float) -> void:
	body.at = _field.user(body.slot).middle()
	if body.points.size() < _WAVES and body.time >= _READY + body.points.size() * _BETWEEN:
		body.points.append(body.at)
	for wave: int in body.points.size():
		var out: float = _out(body, wave)
		if out > body.slot.attack.reach:
			continue
		var from: Vector2 = body.points[wave]
		for enemy: Enemy in _field.swarm.near(from, out + body.size):
			var number: int = enemy.number * _WAVES + wave
			if not body.hit.has(number) and enemy.middle().distance_to(from) + enemy.species.radius + body.size >= out - 14.0:
				body.hit[number] = body.time
				if enemy.number % 2 == wave % 2:
					_show_hit(body, enemy.middle())
				_field.strike(enemy, body.slot, (enemy.middle() - from).normalized())


func _out(body: Body, wave: int) -> float:
	return _RING + (body.time - _READY - wave * _BETWEEN) * body.slot.attack.shot_speed


func paint_ground(canvas: CanvasItem) -> void:
	for body: Body in bodies:
		_net(canvas, "blade_seal", body.at + Vector2(0, 6), body.time, _READY + _BETWEEN * (_WAVES - 1), 4, 4, body.large)


func paint_air(canvas: CanvasItem) -> void:
	var blade: EffectPicture = EffectBook.fusion("blade")
	var glint: EffectPicture = EffectBook.fusion("glint")
	for body: Body in bodies:
		var reach: float = body.slot.attack.reach
		for wave: int in _WAVES:
			var age: float = body.time - wave * _BETWEEN
			if age < 0.0:
				continue
			for i: int in _BLADES:
				var way: Vector2 = Vector2.from_angle(TAU * (i + wave / float(_WAVES)) / _BLADES)
				if wave >= body.points.size(): # they appear one after the other and turn outwards
					var here: float = age - 0.16 * i / _BLADES
					if here > 0.0:
						var turn: float = PI * 0.5 * (1.0 - smoothstep(0.05, 0.2, here))
						var at: Vector2 = body.at + way * Vector2(1.0, _FLAT) * _RING
						blade.paint(canvas, at, blade.frame_at(0.0, way.rotated(turn)), _clear(here * 12.0), false, false, body.large)
						_play(canvas, glint, at + way * 8.0, here)
					continue
				var out: float = _out(body, wave)
				if out < reach:
					for ghost: int in range(_GHOSTS, -1, -1):
						var behind: float = out - ghost * 9.0
						if behind >= _RING:
							blade.paint(canvas, body.points[wave] + way * behind, blade.frame_at(0.0, way), _clear((1.0 if ghost == 0 else 0.34 - 0.09 * ghost) * minf(1.0, (reach - out) / 20.0)), false, false, body.large)
		_paint_hits(canvas, body, EffectBook.fusion("cut"))
