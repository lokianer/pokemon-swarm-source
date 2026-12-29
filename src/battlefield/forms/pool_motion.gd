class_name PoolMotion
extends AttackMotion
## Stays on the ground for a while and hurts everybody who stands in it, again and again.

const _GROW: float = 0.18
const _FADE: float = 0.4
const _DOWN: Vector2 = Vector2(0, 5) # the ground is a little lower than the middle of the Pokémon
const _FLAT: Vector2 = Vector2(1.0, 0.84)
const _MOST_BOUND: int = 14
const _TINY: float = 20.0 # pixels
const _AROUND: int = 3
const _RISING: int = 5 # small things that come out of it
const _WHIRL: float = 0.9 # times per second a piece rises to the top of a whirl
const _TALL: float = 26.0 # pixels


func use(slot: AttackSlot) -> bool:
	var values: AttackLevel = slot.values()
	var from: Vector2 = _field.user(slot).middle()
	if _field.swarm.nearest(from, slot.attack.reach).is_empty():
		return false
	for place: Vector2 in _places(slot, slot.attack.reach, values.count):
		_add(slot, place + _DOWN, Vector2.RIGHT, values.time)
	return true


func _move(body: Body, _delta: float) -> void:
	_strike(body, _field.swarm.near(body.at - _DOWN, body.size), body.at)


func paint_ground(canvas: CanvasItem) -> void:
	for body: Body in bodies:
		var alpha: float = _strength(body)
		AttackPaint.puddle(canvas, body.at, _grown(body), Color(body.look.main.lerp(body.look.dark, 0.35), alpha))
		if _binds(body):
			continue
		if _whirls(body):
			_whirl(canvas, body, false)
		else:
			_lying(canvas, body, false)


## What lies in front covers the feet of the Pokémon that stand in it, small things rise in between.
func paint_air(canvas: CanvasItem) -> void:
	for body: Body in bodies:
		if _binds(body):
			_bind(canvas, body)
			continue
		if _whirls(body):
			_whirl(canvas, body, true)
			continue
		_lying(canvas, body, true)
		var trail: EffectPicture = body.look.trail
		for i: int in _RISING:
			var age: float = fposmod(body.time * 0.9 + i / float(_RISING), 1.0)
			var at: Vector2 = body.at + Vector2.from_angle(i * 2.4 + 1.0) * _FLAT * _grown(body) * (0.2 + 0.13 * i) - Vector2(0, age * 14.0)
			trail.paint(canvas, at, trail.frame_after(age), Color(1.0, 1.0, 1.0, _strength(body)))


## Larger pictures lie there less often, very large ones only once in the middle.
func _lying(canvas: CanvasItem, body: Body, front: bool) -> void:
	var picture: EffectPicture = body.look.lie
	var tint: Color = Color(1.0, 1.0, 1.0, _strength(body))
	if picture.size.x > 40 and picture.size.y > 40:
		if not front:
			picture.paint(canvas, body.at, picture.frame_at(body.time), Color(tint, tint.a * 0.8))
		return
	var count: int = clampi(roundi(body.size * 4.4 / picture.size.x), 3, 14)
	for i: int in count:
		var out: Vector2 = Vector2.from_angle(i * 2.4 + 0.6) * _FLAT * sqrt((i + 0.5) / count) * 0.86
		var age: float = body.time - 0.05 * i
		if (out.y > 0.15) == front and age >= 0.0:
			picture.stand(canvas, body.at + out * _grown(body) + Vector2(0, 4), picture.frame_at(age + (AttackPaint.noise(i) if picture.loops else 0.0)), tint, i % 2 == 1)


## Attacks that hold somebody turn around him: fire, water, sand.
func _whirls(body: Body) -> bool:
	var move: MoveRecord = body.slot.attack.move
	return move != null and move.has_extra(MoveExtra.Kind.HOLD) and not move.contact


## With pictures of its own it winds around everybody who stands there.
func _binds(body: Body) -> bool:
	var move: MoveRecord = body.slot.attack.move
	return move != null and move.has_extra(MoveExtra.Kind.HOLD) and move.contact and body.look.own.has(EffectBook.Part.LIE)


func _bind(canvas: CanvasItem, body: Body) -> void:
	var picture: EffectPicture = body.look.lie
	var tint: Color = Color(1.0, 1.0, 1.0, _strength(body))
	var held: Array[Enemy] = _field.swarm.near(body.at - _DOWN, _grown(body))
	for enemy: Enemy in held.slice(0, _MOST_BOUND):
		if picture.size.x > _TINY:
			picture.paint(canvas, enemy.middle() + Vector2(0, 2), picture.frame_at(body.time + 0.2 * (enemy.number % 5)), tint)
			continue
		for i: int in _AROUND: # small animals buzz around him
			var way: Vector2 = Vector2.from_angle(body.time * 6.0 + TAU * i / _AROUND + enemy.number)
			picture.paint(canvas, enemy.middle() + way * Vector2(12.0, 7.0), picture.frame_at(body.time + 0.1 * i), tint, way.y > 0.0)
	if held.is_empty():
		picture.paint(canvas, body.at, picture.frame_at(body.time), tint)


func _whirl(canvas: CanvasItem, body: Body, front: bool) -> void:
	var picture: EffectPicture = body.look.lie
	var count: int = clampi(roundi(body.size * 6.5 / picture.size.x), 7, 24)
	for i: int in count:
		var age: float = fposmod(body.time * _WHIRL + float(i) / count, 1.0)
		var way: Vector2 = Vector2.from_angle(i * 2.4 + body.time * 5.5)
		if (way.y > 0.0) == front:
			var at: Vector2 = body.at + way * _FLAT * _grown(body) * (0.9 - 0.45 * age) - Vector2(0, age * _TALL)
			picture.paint(canvas, at, picture.frame_at(body.time + i * 0.13), Color(1.0, 1.0, 1.0, _strength(body) * minf(1.0, (1.0 - age) * 3.0)), way.y < 0.0)


func _grown(body: Body) -> float:
	return body.size * minf(1.0, 0.4 + body.time / _GROW * 0.6)


func _strength(body: Body) -> float:
	return clampf((body.until - body.time) / _FADE, 0.0, 1.0)
