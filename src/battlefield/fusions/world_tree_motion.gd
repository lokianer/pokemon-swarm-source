class_name WorldTreeMotion
extends FusionMotion
## Shining roots spread over the ground and lash at the crowd. A tree of light grows out of them and bursts into a whirl of leaves.

const _SPREADS: float = 0.42 # seconds
const _TREE: float = 0.28
const _BURSTS: float = 1.7
const _WHIRL: float = 0.75
const _FLAT: float = 0.72
const _WHIPS: Array[Vector2] = [Vector2(-39, -3), Vector2(35, -15), Vector2(31, 18), Vector2(-15, 27), Vector2(-42, 17), Vector2(-10, -28), Vector2(50, 1), Vector2(-23, 45)] # where they stand on the picture of the roots
const _LEAVES: int = 20
const _MOTES: int = 18


func use(slot: AttackSlot) -> bool:
	var from: Vector2 = _field.user(slot).middle()
	if _field.swarm.nearest(from, slot.attack.reach).is_empty():
		return false
	_add(slot, _field.swarm.densest(from, slot.attack.reach), Vector2.RIGHT, _BURSTS + _WHIRL).left = 2
	return true


## Once by the roots while they spread, once by the leaves while they fly out.
func _move(body: Body, _delta: float) -> void:
	if body.left == 2:
		_hit_all(body, _field.swarm.near(body.at, body.size * minf(1.0, body.time / _SPREADS)), body.at)
		if body.time >= _SPREADS:
			body.left = 1
			body.hit.clear()
	elif body.left == 1 and body.time >= _BURSTS:
		_hit_all(body, _field.swarm.near(body.at, body.size * minf(1.0, 0.2 + (body.time - _BURSTS) / _WHIRL * 1.6)), body.at)


func paint_ground(canvas: CanvasItem) -> void:
	var web: EffectPicture = EffectBook.fusion("root_web")
	for body: Body in bodies:
		var frame: int = web.frame_at(body.time)
		if body.time >= 5.0 / web.speed: # the light runs through them until the tree bursts
			frame = 5 + floori(body.time * 9.0) % 3 if body.time < _BURSTS + 0.25 else mini(web.frames - 1, 8 + floori((body.time - _BURSTS - 0.25) * 6.0))
		web.paint(canvas, body.at, frame, _clear((body.until - body.time) / 0.25), false, false, body.large)


func paint_air(canvas: CanvasItem) -> void:
	for body: Body in bodies:
		_whips(canvas, body, true)
		_tree(canvas, body)
		_whips(canvas, body, false)
		_light(canvas, body)


func _tree(canvas: CanvasItem, body: Body) -> void:
	var tree: EffectPicture = EffectBook.fusion("light_tree")
	var age: float = body.time - _TREE
	var frame: int = floori(age * tree.speed)
	if frame >= 6:
		frame = 6 + floori(age * 5.0) % 2
	if body.time >= _BURSTS:
		frame = 8 + floori((body.time - _BURSTS) * tree.speed)
	if age >= 0.0 and frame < tree.frames:
		tree.stand(canvas, body.at + Vector2(0, 6), frame, Color.WHITE, false, body.large)


## They lash away from the tree, one after the other, some of them twice.
func _whips(canvas: CanvasItem, body: Body, before: bool) -> void:
	var whip: EffectPicture = EffectBook.fusion("root_whip")
	for i: int in _WHIPS.size():
		if (_WHIPS[i].y < 0.0) == before:
			var age: float = body.time - 0.3 - 0.085 * i
			if age > 0.8:
				age -= 0.8
			if age >= 0.0 and age < whip.duration() and body.time < _BURSTS + 0.3:
				whip.stand(canvas, body.at + _WHIPS[i] * body.large + Vector2(0, 5), whip.frame_at(age), Color.WHITE, _WHIPS[i].x < 0.0, body.large)


## Points of light rise from the roots. In the end the leaves of the crown fly out in a spiral.
func _light(canvas: CanvasItem, body: Body) -> void:
	var mote: EffectPicture = EffectBook.fusion("mote")
	var leaf: EffectPicture = EffectBook.fusion("light_leaf")
	var flash: EffectPicture = EffectBook.fusion("leaf_flash")
	for i: int in _MOTES:
		var age: float = body.time - 0.2 - 0.065 * i
		if age > 0.0 and age < 0.8:
			mote.paint(canvas, body.at + Vector2(AttackPaint.swing(i, 6) * 76.0 + 4.0 * sin(age * 7.0 + i), AttackPaint.swing(i, 7) * 50.0 - age * 40.0), mote.frame_at(age + i * 0.1), _clear((0.8 - age) * 4.0))
	var after: float = body.time - _BURSTS
	if after < 0.0:
		return
	for i: int in _LEAVES:
		var share: float = clampf(after / _WHIRL * lerpf(0.85, 1.15, AttackPaint.noise(i, 8)), 0.0, 1.0)
		var at: Vector2 = _whirl(body, i, share)
		leaf.paint(canvas, at, leaf.frame_at(0.0, at - _whirl(body, i, share - 0.03)), _clear((1.0 - share) * 5.0), false, false, body.large)
	for i: int in 6:
		_play(canvas, flash, body.at + Vector2.from_angle(TAU * i * 0.382) * Vector2(1.0, _FLAT) * body.size * lerpf(0.35, 0.95, i / 5.0), after - 0.05 * i, Color.WHITE, i % 2 == 0, body.large)


## The place of one leaf: from the crown down to the edge of the place, and once half around it.
func _whirl(body: Body, i: int, share: float) -> Vector2:
	var out: float = body.size * lerpf(0.25, lerpf(0.8, 1.25, AttackPaint.noise(i, 9)), share)
	var high: float = lerpf(20.0, 100.0, AttackPaint.noise(i, 10)) * (1.0 - share) * (1.0 - share)
	return body.at + Vector2.from_angle(TAU * i * 0.382 + share * 3.4) * Vector2(1.0, _FLAT) * out - Vector2(0, high)
