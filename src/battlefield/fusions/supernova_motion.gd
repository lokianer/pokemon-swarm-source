class_name SupernovaMotion
extends FusionMotion
## A star above the user draws in everything around it, gets smaller and whiter, and bursts in rings of fire.

const _COLLAPSE: float = 0.7 # seconds
const _AFTER: float = 0.85
const _ABOVE: float = 34.0 # pixels
const _DUST: int = 26
const _FIRST: float = 26.0 # pixels to the first ring of fire: the user stays visible
const _RING: float = 32.0
const _BESIDE: float = 32.0
const _ASTRAY: float = 9.0


func use(slot: AttackSlot) -> bool:
	var from: Vector2 = _field.user(slot).middle()
	if _field.swarm.nearest(from, slot.attack.reach).is_empty():
		return false
	_add(slot, from, Vector2.RIGHT, _COLLAPSE + _AFTER)
	return true


## It goes with the user until it bursts.
func _move(body: Body, _delta: float) -> void:
	if body.time < _COLLAPSE:
		body.at = _field.user(body.slot).middle()
		return
	var radius: float = minf(body.size, (body.time - _COLLAPSE) * body.slot.attack.shot_speed)
	if body.time - _COLLAPSE < body.size / body.slot.attack.shot_speed + 0.05:
		_hit_all(body, _field.swarm.near(body.at, radius), body.at)


func paint_ground(canvas: CanvasItem) -> void:
	for body: Body in bodies:
		var after: float = body.time - _COLLAPSE
		if after < 0.0:
			AttackPaint.ring(canvas, body.at, body.size, Color("ffb040", 0.25 + 0.45 * body.time / _COLLAPSE), 3)
		else:
			for i: int in 12: # smaller veins where the large net ends
				var way: Vector2 = Vector2.from_angle(TAU * (i + 0.6 * AttackPaint.noise(i, 7)) / 12.0) * Vector2(1.0, 0.9)
				_play(canvas, EffectBook.fusion("ember_trail"), body.at + way * body.size * (0.78 + 0.24 * AttackPaint.swing(i, 8)) + Vector2(0, 6), after - 0.2 - 0.12 * AttackPaint.noise(i, 9), Color.WHITE, way.x > 0.0)
			_net(canvas, "nova_web", body.at + Vector2(0, 6), after, _AFTER - 0.3, 4, 3, body.large)


func paint_air(canvas: CanvasItem) -> void:
	for body: Body in bodies:
		if body.time < _COLLAPSE:
			_fall_in(canvas, body, body.time / _COLLAPSE)
		else:
			_burst(canvas, body, body.time - _COLLAPSE)


func _fall_in(canvas: CanvasItem, body: Body, share: float) -> void:
	var middle: Vector2 = body.at - Vector2(0, _ABOVE)
	var dot: EffectPicture = EffectBook.shared("dot")
	for i: int in _DUST: # a spiral that gets faster
		var near: float = fposmod(share * 1.6 + AttackPaint.noise(i, 3), 1.0)
		var out: float = 78.0 * (1.0 - near * near)
		dot.paint(canvas, middle + Vector2.from_angle(TAU * i / _DUST + near * 2.6) * Vector2(out, out * 0.75), 0 if near < 0.6 else 1, Color("ffe890") if i % 2 == 0 else Color("ff9040"))
	AttackPaint.ring(canvas, middle, maxf(8.0, 64.0 * (1.0 - fposmod(share * 2.0, 1.0))), Color("ffd070", 0.6), 2)
	var star: EffectPicture = EffectBook.fusion("star")
	var trembles: Vector2 = Vector2(AttackPaint.swing(floori(body.time * 30.0)), AttackPaint.swing(floori(body.time * 30.0), 1)) * 2.0 * share
	star.paint(canvas, middle + trembles, mini(star.frames - 1, floori(pow(share, 1.4) * star.frames)), _clear(body.time * 9.0))


func _burst(canvas: CanvasItem, body: Body, after: float) -> void:
	var speed: float = body.slot.attack.shot_speed
	for ring: int in ceili((body.size - _FIRST) / _RING) + 1:
		var out: float = minf(_FIRST + ring * _RING, body.size)
		var count: int = floori(TAU * out / _BESIDE)
		for i: int in count:
			var way: Vector2 = Vector2.from_angle(TAU * (i + 0.5 * (ring % 2)) / count)
			var astray: Vector2 = Vector2(AttackPaint.swing(i, ring, 1), AttackPaint.swing(i, ring, 2)) * _ASTRAY
			_burn(canvas, body.at + way * out + astray + Vector2(0, 8), after - out / speed - 0.1 * AttackPaint.noise(i, ring), 0.3 + 0.2 * AttackPaint.noise(i, ring, 5), i)
	for i: int in 3: # three thin rings, one after the other
		var radius: float = (after - i * 0.07) * speed * 0.8
		if radius > 8.0 and radius < body.size * 1.35:
			AttackPaint.ring(canvas, body.at, radius, Color("fff4c0", 1.0 - radius / (body.size * 1.4)))
	_play(canvas, EffectBook.fusion("glare"), body.at - Vector2(0, _ABOVE * maxf(0.0, 1.0 - after * 12.0)), after)
	var dot: EffectPicture = EffectBook.shared("dot")
	for i: int in 24: # embers
		var share: float = after / _AFTER
		dot.paint(canvas, body.at + Vector2.from_angle(TAU * i / 24.0 + AttackPaint.noise(i)) * body.size * (0.4 + 0.95 * sqrt(share) * (0.6 + 0.5 * AttackPaint.noise(i, 1))), 0 if share < 0.6 else 1, Color("ffb040", 1.0 - share))
