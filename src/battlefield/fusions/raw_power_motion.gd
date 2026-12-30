class_name RawPowerMotion
extends FusionMotion
## The head of a spirit beast appears above the user and roars: waves of pressure run through everybody in front of it.

const _WAVES: int = 4
const _FIRST: float = 0.3 # seconds
const _BETWEEN: float = 0.24
const _WIDE: float = 0.72 # radians to each side
const _ARCS: int = 7 # pieces of a wave
const _HIGH: float = 40.0
const _ROARS: float = 1.25 # seconds until the head is torn apart


func use(slot: AttackSlot) -> bool:
	var from: Vector2 = _field.user(slot).middle()
	var way: Vector2 = _way_to_crowd(slot, from)
	if way == Vector2.ZERO:
		return false
	_add(slot, from, way, _FIRST + _BETWEEN * _WAVES + slot.attack.reach / slot.attack.shot_speed + 0.2)
	return true


func _move(body: Body, _delta: float) -> void:
	body.at = _field.user(body.slot).middle()
	for wave: int in _WAVES:
		var out: float = _out(body, wave)
		if out < 0.0 or out > body.slot.attack.reach:
			continue
		for enemy: Enemy in _field.swarm.near(body.at, out + body.size):
			var number: int = enemy.number * _WAVES + wave
			var to: Vector2 = enemy.middle() - body.at
			if not body.hit.has(number) and to.length() > out - body.size and (to.length() < 24.0 or absf(body.way.angle_to(to)) < _WIDE):
				body.hit[number] = body.time
				_field.strike(enemy, body.slot, to.normalized())


func _out(body: Body, wave: int) -> float:
	return (body.time - _FIRST - wave * _BETWEEN) * body.slot.attack.shot_speed


func paint_ground(canvas: CanvasItem) -> void:
	var web: EffectPicture = EffectBook.fusion("force_web")
	for body: Body in bodies:
		_play(canvas, web, body.at + Vector2(0, 6), body.time - _FIRST, Color.WHITE, body.way.x < 0.0, body.large)


func paint_air(canvas: CanvasItem) -> void:
	var ring: EffectPicture = EffectBook.fusion("force_ring")
	var beast: EffectPicture = EffectBook.fusion("beast")
	for body: Body in bodies:
		for wave: int in _WAVES:
			var out: float = _out(body, wave)
			if out <= 0.0 or out > body.slot.attack.reach:
				continue
			var share: float = out / body.slot.attack.reach
			for i: int in _ARCS:
				var way: Vector2 = body.way.rotated(_WIDE * (2.0 * i / (_ARCS - 1.0) - 1.0))
				ring.paint(canvas, body.at + way * out, clampi(1 + floori(share * (ring.frames - 1) + 0.8 * AttackPaint.noise(i, wave)), 1, ring.frames - 1), _clear((1.0 - share) * 4.0), way.x < 0.0, i % 2 == 0, body.large)
		var frame: int = floori(body.time * beast.speed)
		if frame >= 3:
			frame = 3 + (frame - 3) % 3
		if body.time >= _ROARS:
			frame = 6 + floori((body.time - _ROARS) * beast.speed * 0.7)
		if frame < beast.frames:
			beast.paint(canvas, body.at - Vector2(0, _HIGH), frame, Color.WHITE, body.way.x < 0.0, false, body.large)
