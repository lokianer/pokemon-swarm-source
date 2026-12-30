class_name RailgunMotion
extends FusionMotion
## Rings of magnets line up, sparks gather, then one shot goes through everything. The rings burst open, lightning stays for a moment.

const _CHARGE: float = 0.42 # seconds
const _AFTER: float = 0.62
const _FAST: float = 2600.0 # pixels per second
const _COILS: Array[float] = [20.0, 33.0, 46.0] # pixels in front of the user
const _APART: float = 34.0 # pixels from one ring along the shot to the next
const _PIECE: float = 16.0
const _WAYS: int = 32 # of half a turn
const _THIN_FROM: float = 0.14 # seconds after the shot
const _THREAD_FROM: float = 0.24
const _GONE_FROM: float = 0.36
const _SPARKS: int = 10


func use(slot: AttackSlot) -> bool:
	var from: Vector2 = _field.user(slot).middle()
	var way: Vector2 = _way_to_crowd(slot, from)
	if way == Vector2.ZERO:
		return false
	_add(slot, from, way, _CHARGE + _AFTER).left = 1
	return true


## It goes with the user until it is fired.
func _move(body: Body, _delta: float) -> void:
	if body.left == 0:
		return
	body.at = _field.user(body.slot).middle()
	if body.time >= _CHARGE:
		body.left = 0
		_hit_all(body, _field.swarm.in_line(body.at, body.at + body.way * body.slot.attack.reach, body.size), body.at)


func paint_ground(canvas: CanvasItem) -> void:
	for body: Body in bodies:
		var after: float = body.time - _CHARGE
		_play(canvas, EffectBook.fusion("arc_web"), body.at + Vector2(0, 6), after, Color.WHITE, false, body.large)
		if after >= 0.0: # the ground is burnt along the shot
			for i: int in floori(body.slot.attack.reach / 24.0):
				AttackPaint.shadow(canvas, body.at + body.way * (26.0 + i * 24.0) + Vector2(0, 7), 26.0, 0.9 * (1.0 - after / _AFTER))


func paint_air(canvas: CanvasItem) -> void:
	for body: Body in bodies:
		if body.time < _CHARGE:
			_charge(canvas, body)
		else:
			_shoot(canvas, body, body.time - _CHARGE)


func _charge(canvas: CanvasItem, body: Body) -> void:
	var share: float = body.time / _CHARGE
	var coil: EffectPicture = EffectBook.fusion("coil")
	var ring: int = coil.frame_at(0.0, body.way)
	for i: int in _COILS.size():
		if share > i * 0.22:
			var trembles: float = AttackPaint.swing(i, floori(body.time * 40.0)) * share * 1.4
			coil.paint(canvas, body.at + body.way * (_COILS[i] + trembles), ring + (2 if share < i * 0.22 + 0.12 else 1 if share < 0.85 else 0), Color.WHITE, false, false, body.large)
	var muzzle: Vector2 = body.at + body.way * _COILS[0]
	for i: int in _SPARKS:
		var near: float = fposmod(share * 2.2 + AttackPaint.noise(i, 4), 1.0)
		var place: Vector2 = muzzle + Vector2.from_angle(TAU * i / _SPARKS + 1.3 * near) * 30.0 * (1.0 - near)
		EffectBook.shared("dot").paint(canvas, place, 0 if near > 0.5 else 1, Color("a0ecff"))
	if share > 0.35:
		var beat: int = floori(body.time / 0.05)
		for side: float in [-1.0, 1.0]:
			var aside: Vector2 = body.way.orthogonal() * 11.0 * side
			AttackPaint.lightning(canvas, muzzle + aside, body.at + body.way * _COILS[2] + aside, 0, beat + int(side))


func _shoot(canvas: CanvasItem, body: Body, after: float) -> void:
	var reach: float = body.slot.attack.reach
	var head: float = minf(reach, 14.0 + after * _FAST)
	if after < _GONE_FROM:
		var tail: float = 14.0 + reach * maxf(0.0, after - _THREAD_FROM) / (_GONE_FROM - _THREAD_FROM)
		_rail(canvas, body.at + body.way * minf(tail, head), body.at + body.way * head, 0 if after < _THIN_FROM else 1 if after < _THREAD_FROM else 2, body.large)
	var coil: EffectPicture = EffectBook.fusion("coil")
	var ring: int = coil.frame_at(0.0, body.way)
	for i: int in floori((head - _COILS[0]) / _APART) + 1:
		var age: float = after - i * _APART / _FAST
		if age >= 0.0 and age < 0.3:
			coil.paint(canvas, body.at + body.way * (_COILS[0] + i * _APART + age * 26.0), ring + mini(2, floori(age * 10.0)), _clear((0.3 - age) * 9.0), false, false, body.large)
	if after > 0.1 and after < _AFTER - 0.06: # what is left of it jumps along the way
		var beat: int = floori(after / 0.06)
		for i: int in 3:
			var start: float = 20.0 + (reach - 70.0) * AttackPaint.noise(beat, i, 11)
			var side: Vector2 = body.way.orthogonal()
			AttackPaint.lightning(canvas, body.at + body.way * start + side * 9.0 * AttackPaint.swing(beat, i), body.at + body.way * (start + 46.0) + side * 9.0 * AttackPaint.swing(beat, i, 3), 0, beat * 3 + i, Color(1.0, 1.0, 1.0, minf(1.0, (_AFTER - after) * 3.5)))
	var flash: EffectPicture = EffectBook.fusion("flash")
	_play(canvas, flash, body.at + body.way * 22.0, after)
	_play(canvas, flash, body.at + body.way * reach, after - reach / _FAST)


## A thick straight beam out of pieces that join.
func _rail(canvas: CanvasItem, from: Vector2, to: Vector2, age: int, large: float) -> void:
	var way: Vector2 = to - from
	var far: float = maxf(absf(way.x), absf(way.y))
	if far < 1.0:
		return
	var piece: EffectPicture = EffectBook.fusion("rail")
	var frame: int = posmod(roundi(way.angle() / PI * _WAYS), _WAYS) * 3 + age
	var stride: Vector2 = way / far * _PIECE * large
	for i: int in ceili(far / _PIECE / large):
		piece.paint(canvas, from.round() + stride * (i + 0.5), frame, Color.WHITE, false, false, large)
