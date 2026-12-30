class_name MeteoriteMotion
extends FusionMotion
## One huge rock out of the sky. Its shadow grows, it comes down slantwise, breaks the ground and throws up dust and stones.

const _FALL: float = 0.75 # seconds
const _AFTER: float = 1.05
const _HIGH: float = 215.0 # pixels
const _ASIDE: float = 0.85 # to the right for each one it is high
const _ROCK: Vector2 = Vector2(-14, 14) # from the middle of its picture
const _FLAT: float = 0.62 # height of a circle on the ground
const _CHUNKS: int = 14


func use(slot: AttackSlot) -> bool:
	var from: Vector2 = _field.user(slot).middle()
	if _field.swarm.nearest(from, slot.attack.reach).is_empty():
		return false
	_add(slot, _field.swarm.densest(from, slot.attack.reach), Vector2.RIGHT, _FALL + _AFTER).left = 1
	return true


func _move(body: Body, _delta: float) -> void:
	if body.left > 0 and body.time >= _FALL:
		body.left = 0
		_hit_all(body, _field.swarm.near(body.at, body.size), body.at)


func paint_ground(canvas: CanvasItem) -> void:
	for body: Body in bodies:
		var after: float = body.time - _FALL
		if after < 0.0:
			var near: float = body.time / _FALL
			AttackPaint.ring(canvas, body.at, body.size, Color("ff7030", 0.3 + 0.5 * near), 2)
			AttackPaint.shadow(canvas, body.at + Vector2(0, 5), lerpf(8.0, 56.0, near), 0.4 + 0.6 * near)
			continue
		var fading: Color = _clear((_AFTER - after) * 3.0)
		_net(canvas, "impact_web", body.at + Vector2(0, 4), after, _AFTER - 0.3, 4, 3, body.large)
		EffectBook.fusion("crater").paint(canvas, body.at + Vector2(0, 4), 0, fading, false, false, body.large)


func paint_air(canvas: CanvasItem) -> void:
	for body: Body in bodies:
		var after: float = body.time - _FALL
		if after < 0.0:
			var share: float = body.time / _FALL
			var high: float = _HIGH * (1.0 - pow(share, 1.7))
			var meteor: EffectPicture = EffectBook.fusion("meteor")
			var at: Vector2 = body.at + Vector2(high * _ASIDE, -high)
			for i: int in range(3, 0, -1): # pieces of fire that stay behind
				var back: float = i * 17.0 + 28.0
				_play(canvas, EffectBook.fusion("lava_splash"), at + Vector2(back * _ASIDE, -back) + Vector2(AttackPaint.swing(i), AttackPaint.swing(i, 1)) * 6.0, 0.13 + i * 0.09)
			meteor.paint(canvas, at - _ROCK * body.large, meteor.frame_at(body.time), Color.WHITE, false, false, body.large)
		else:
			_burst(canvas, body, after)


func _burst(canvas: CanvasItem, body: Body, after: float) -> void:
	for i: int in 11:
		var way: Vector2 = Vector2.from_angle(TAU * i / 8.0) * (1.0 if i < 8 else 0.35)
		_burn(canvas, body.at + way * Vector2(26.0, 16.0) + Vector2(0, 6), after - 0.05 * AttackPaint.noise(i, 6), 0.45 + 0.35 * AttackPaint.noise(i, 5), i)
	var chunk: EffectPicture = EffectBook.fusion("chunk")
	for i: int in _CHUNKS:
		var flight: float = 0.55 + 0.3 * AttackPaint.noise(i, 1)
		var share: float = minf(1.0, after / flight)
		var way: Vector2 = Vector2.from_angle(TAU * (i + AttackPaint.noise(i, 2)) / _CHUNKS) * Vector2(1.0, _FLAT)
		var up: float = sin(share * PI) * (26.0 + 34.0 * AttackPaint.noise(i, 3))
		chunk.paint(canvas, body.at + way * body.size * (0.3 + 0.95 * share) - Vector2(0, up), i % chunk.frames, _clear((_AFTER - after) * 4.0))
