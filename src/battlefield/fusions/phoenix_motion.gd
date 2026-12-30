class_name PhoenixMotion
extends FusionMotion
## A bird of fire rises from the user, flies straight through the crowd and comes back in an arc. Its way burns for a moment.

const _FLIGHT: float = 1.25 # seconds
const _AFTER: float = 0.5
const _WIDE: float = 0.5 # how far aside it comes back for each pixel of its way
const _TURNS: float = 0.35 # share of the flight after which it leaves the straight line
const _STEP: float = 0.045 # seconds between two flames it leaves
const _BURNS: float = 0.6
const _AGAIN: float = 0.35
const _ABOVE: float = 10.0 # pixels it flies above the ground


func use(slot: AttackSlot) -> bool:
	var from: Vector2 = _field.user(slot).middle()
	var way: Vector2 = _way_to_crowd(slot, from)
	if way == Vector2.ZERO:
		return false
	_add(slot, from, way, _FLIGHT + _AFTER)
	return true


func _move(body: Body, _delta: float) -> void:
	if body.time > _FLIGHT:
		return
	body.at = _place(body, body.time)
	if body.points.size() * _STEP <= body.time:
		body.points.append(body.at)
	_hit_all(body, _field.swarm.near(body.at, body.size), body.at, _AGAIN)


## Begins and ends with the user, wherever he is by then.
func _place(body: Body, time: float) -> Vector2:
	var share: float = clampf(time / _FLIGHT, 0.0, 1.0)
	share = share * share * (3.0 - 2.0 * share) * 0.35 + share * 0.65
	var far: float = body.slot.attack.reach
	var aside: float = sin(PI * clampf((share - _TURNS) / (1.0 - _TURNS), 0.0, 1.0)) * (1.0 if body.way.x >= 0.0 else -1.0)
	return _field.user(body.slot).middle() + body.way * far * sin(share * PI) + body.way.orthogonal() * far * _WIDE * aside


func paint_ground(canvas: CanvasItem) -> void:
	for body: Body in bodies:
		for i: int in range(0, body.points.size(), 3):
			_play(canvas, EffectBook.fusion("ember_trail"), body.points[i] + Vector2(0, 8), body.time - i * _STEP, Color.WHITE, i % 2 == 0, body.large)
		if body.time < _FLIGHT:
			AttackPaint.shadow(canvas, body.at + Vector2(0, 12), 40.0, 0.8)


func paint_air(canvas: CanvasItem) -> void:
	var flame: EffectPicture = EffectBook.fusion("flame")
	var feather: EffectPicture = EffectBook.fusion("feather")
	for body: Body in bodies:
		for i: int in body.points.size():
			var age: float = body.time - i * _STEP
			var aside: Vector2 = Vector2(AttackPaint.swing(i), AttackPaint.swing(i, 1)) * 7.0
			if age > 0.05 and age < _BURNS:
				flame.stand(canvas, body.points[i] + aside + Vector2(0, 8), flame.frame_at(body.time + 0.13 * i), _clear((_BURNS - age) * 5.0))
			if i % 3 == 0 and age > 0.05 and age < 0.8: # feathers sink slowly
				feather.paint(canvas, body.points[i] - aside * 1.6 + Vector2(sin(age * 7.0 + i) * 4.0, age * 18.0 - 16.0), feather.frame_at(age + 0.2 * i), _clear((0.8 - age) * 4.0))
		if body.time < _FLIGHT + 0.12:
			var bird: EffectPicture = EffectBook.fusion("phoenix")
			var ahead: Vector2 = _place(body, body.time + 0.03) - _place(body, body.time - 0.03)
			bird.paint(canvas, body.at - Vector2(0, _ABOVE), bird.frame_at(body.time), _clear(minf(body.time * 9.0, (_FLIGHT + 0.12 - body.time) * 9.0)), ahead.x > 0.0, false, body.large)
		_play(canvas, EffectBook.fusion("lava_splash"), _field.user(body.slot).middle() - Vector2(0, _ABOVE), body.time)
