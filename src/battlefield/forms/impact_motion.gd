class_name ImpactMotion
extends AttackMotion
## Falls onto the thickest crowd, its shadow grows on the ground, then it bursts. Rays and water come down as a column.

const _HIGH: float = 105.0 # pixels above the ground at the beginning
const _BURST: float = 0.48 # seconds
const _POUR: float = 0.14 # seconds before it lands a column begins to come down
const _POURS: float = 0.2 # seconds it stands afterwards
const _SPLINTERS: int = 9


func use(slot: AttackSlot) -> bool:
	var values: AttackLevel = slot.values()
	var from: Vector2 = _field.user(slot).middle()
	if _field.swarm.nearest(from, slot.attack.reach).is_empty():
		return false
	var places: PackedVector2Array = _places(slot, slot.attack.reach, values.count)
	for i: int in places.size():
		_add(slot, places[i], Vector2.RIGHT, values.time + _BURST, 0.1 * i)
	return true


func _move(body: Body, _delta: float) -> void:
	if body.left == 0 and body.time >= body.slot.values().time:
		body.left = 1 # it has landed
		_strike(body, _field.swarm.near(body.at, body.size), body.at)


func paint_ground(canvas: CanvasItem) -> void:
	for body: Body in bodies:
		if body.time < 0.0:
			continue
		var after: float = body.time - body.slot.values().time
		if after < 0.0:
			var near: float = body.time / body.slot.values().time
			AttackPaint.ring(canvas, body.at, body.size, Color(body.look.main, 0.35 + 0.4 * near), 2)
			AttackPaint.shadow(canvas, body.at + Vector2(0, 5), lerpf(8.0, body.size * 1.1, near), 0.6 + 0.4 * near)
		else:
			AttackPaint.puddle(canvas, body.at + Vector2(0, 3), body.size * 0.9, Color(body.look.dark, 0.7 * (1.0 - after / _BURST)))


func paint_air(canvas: CanvasItem) -> void:
	for body: Body in bodies:
		if body.time < 0.0:
			continue
		var after: float = body.time - body.slot.values().time
		if after >= 0.0:
			_burst(canvas, body, after)
			var fading: Color = Color(1.0, 1.0, 1.0, clampf((_BURST - after) * 6.0, 0.0, 1.0))
			if body.look.own.has(EffectBook.Part.LIE): # what is left of it
				body.look.lie.paint(canvas, body.at, 0, fading)
			elif body.look.own.has(EffectBook.Part.FALL) and body.look.fall.frames == 1: # it stays in the ground for a moment
				body.look.fall.paint(canvas, body.at - Vector2(0, body.look.fall.foot * 0.6), 0, fading)
		if body.look.himself:
			var high: float = _HIGH * (1.0 - pow(minf(1.0, body.time / body.slot.values().time), 2.0))
			AttackPaint.runner(canvas, _field.user(body.slot), body.at - Vector2(0, high), Vector2.DOWN, 0.0, Color(1.0, 1.0, 1.0, clampf((_BURST - after) * 6.0, 0.0, 1.0)))
		elif body.look.kind == PokeType.Kind.ELECTRIC and not body.look.own.has(EffectBook.Part.FALL):
			if after >= -0.03 and after < _POURS:
				AttackPaint.lightning(canvas, body.at - Vector2(0, 130), body.at, floori((after + 0.03) / (_POURS + 0.03) * 3.0), floori(after / 0.07) + 7)
		elif body.look.fall.varied or (body.look.kind == PokeType.Kind.WATER and not body.look.own.has(EffectBook.Part.FALL)):
			if after > -_POUR and after < _POURS:
				_pour(canvas, body, after)
		elif after < 0.0:
			var near: float = body.time / body.slot.values().time
			var fall: EffectPicture = body.look.fall
			var aside: float = 0.45 if body.look.kind in [PokeType.Kind.FIRE, PokeType.Kind.DRAGON] else 0.0
			var high: float = _HIGH * (1.0 - near * near)
			fall.paint(canvas, body.at + Vector2(high * aside, -high - fall.foot * 0.6), fall.frame_at(body.time), Color(1.0, 1.0, 1.0, minf(1.0, near * 5.0)), false, false, body.large)


## A column out of the sky: water, or a ray of small balls with a bright line in the middle.
func _pour(canvas: CanvasItem, body: Body, after: float) -> void:
	var fall: EffectPicture = body.look.fall
	var low: float = -_HIGH - 30.0 + (_HIGH + 30.0) * clampf((after + _POUR) / _POUR, 0.0, 1.0)
	var top: float = -_HIGH - 30.0 + (_HIGH + 30.0) * clampf((after - _POURS + 0.1) / 0.1, 0.0, 1.0)
	if not fall.varied:
		for i: int in ceili((low - top) / fall.size.y):
			for side: float in [-6.0, 6.0]:
				fall.paint(canvas, body.at + Vector2(side, low - (i + 0.5) * fall.size.y), posmod(floori(after * fall.speed) + i, fall.frames), Color.WHITE, side > 0.0)
		return
	AttackPaint.ray(canvas, body.at + Vector2(0, top), body.at + Vector2(0, low), body.look.light, true)
	var count: int = floori((low - top) / 4.0)
	for i: int in count:
		var at: Vector2 = Vector2(AttackPaint.swing(i, floori(after * 24.0)) * (5.0 + body.size * 0.16), lerpf(top, low, float(i) / count))
		fall.paint(canvas, body.at + at, floori(AttackPaint.noise(i, 9) * fall.frames))


## One picture in the middle, others around it a moment later, and small pieces that fly away.
func _burst(canvas: CanvasItem, body: Body, after: float) -> void:
	var middle: EffectPicture = body.look.burst
	var beside: EffectPicture = body.look.wave
	var around: int = floori(body.size / 6.0)
	for i: int in around:
		var age: float = after - 0.05 - 0.09 * AttackPaint.noise(i, 2)
		var way: Vector2 = Vector2.from_angle(TAU * i / around + 0.4)
		if age >= 0.0 and age < minf(_BURST - 0.12, beside.duration() if not beside.loops else 1.0):
			beside.paint(canvas, body.at + way * body.size * (0.62 + 0.12 * AttackPaint.swing(i)), beside.frame_at(age), Color.WHITE, way.x < 0.0)
	if after < (middle.duration() if not middle.loops else _BURST - 0.05):
		middle.paint(canvas, body.at + Vector2(0, mini(0, 8 - middle.foot)), middle.frame_at(after), Color.WHITE, false, false, body.large)
	var trail: EffectPicture = body.look.trail
	var over: float = after / _BURST
	for i: int in _SPLINTERS:
		var way: Vector2 = Vector2.from_angle(TAU * (i + 0.5 * AttackPaint.noise(i)) / _SPLINTERS)
		trail.paint(canvas, body.at + way * body.size * (0.25 + 0.95 * sqrt(over)) - Vector2(0, sin(over * PI) * 14.0), trail.frame_after(over))
