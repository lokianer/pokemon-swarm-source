class_name DragonEmperorMotion
extends FusionMotion
## A long dragon rises from the user, winds around him in a spiral that gets wider, and flies off through the thickest crowd.

const _TURNS: float = 1.35 # around the user
const _SPIRAL: float = 0.62 # share of the reach that it has at the end of the spiral
const _FLAT: float = 0.82
const _PIECES: int = 14
const _APART: float = 10.0 # pixels from one piece to the next
const _CLAWS: Array[int] = [3, 9]
const _AGAIN: float = 0.45
const _POINT: float = 4.0 # pixels from one point of the way to the next
const _SMOKES: float = 26.0
const _BEND: float = 0.55 # share of the reach that it needs to turn in
const _FAR: float = 1.35 # and how far it flies in the end
const _WAVES: float = 9.0 # pixels to both sides on the way out


func use(slot: AttackSlot) -> bool:
	var from: Vector2 = _field.user(slot).middle()
	var way: Vector2 = _way_to_crowd(slot, from)
	if way == Vector2.ZERO:
		return false
	var body: Body = _add(slot, from, way, 0.0)
	_lay(body)
	body.until = (body.points.size() * _POINT + _PIECES * _APART) / slot.attack.shot_speed
	return true


## Its way, around the user: points at even distances. The spiral ends behind him, from there it turns in and flies past him
## straight into the crowd.
func _lay(body: Body) -> void:
	var reach: float = body.slot.attack.reach
	var last: Vector2 = Vector2.ZERO
	var end: float = body.way.angle() + PI
	body.points.append(last)
	for i: int in range(1, 241):
		var share: float = i / 240.0
		var at: Vector2 = Vector2.from_angle(end - (1.0 - share) * _TURNS * TAU) * Vector2(1.0, _FLAT) * reach * _SPIRAL * sqrt(share)
		while last.distance_to(at) >= _POINT:
			last = last.move_toward(at, _POINT)
			body.points.append(last)
	var from: Vector2 = last
	var turn: Vector2 = from + body.way.orthogonal() * reach * _BEND
	for i: int in range(1, 121):
		var share: float = i / 120.0
		var at: Vector2 = from.bezier_interpolate(turn, -body.way * reach * 0.3, body.way * reach * _FAR, share)
		at += body.way.orthogonal() * _WAVES * sin(share * TAU * 1.5) * share
		while last.distance_to(at) >= _POINT:
			last = last.move_toward(at, _POINT)
			body.points.append(last)


func _move(body: Body, _delta: float) -> void:
	body.at = _field.user(body.slot).middle()
	for i: int in range(0, _PIECES + 1, 2):
		var along: float = body.time * body.slot.attack.shot_speed - i * _APART
		if along >= 0.0 and along < (body.points.size() - 1) * _POINT:
			_hit_all(body, _field.swarm.near(_on_the_way(body, along), body.size), _on_the_way(body, along), _AGAIN)


func _on_the_way(body: Body, along: float) -> Vector2:
	var place: float = clampf(along / _POINT, 0.0, body.points.size() - 1.001)
	var i: int = floori(place)
	return body.at + body.points[i].lerp(body.points[i + 1], place - i)


func paint_ground(canvas: CanvasItem) -> void:
	for body: Body in bodies:
		_net(canvas, "dragon_web", body.at + Vector2(0, 8), body.time, body.until - 0.9, 5, 3, body.large)
		for i: int in range(0, _PIECES + 1, 2):
			var along: float = body.time * body.slot.attack.shot_speed - i * _APART
			if along >= 0.0 and along < body.points.size() * _POINT:
				AttackPaint.shadow(canvas, _on_the_way(body, along) + Vector2(0, 16), 26.0, 0.7)


func paint_air(canvas: CanvasItem) -> void:
	var fire: EffectPicture = EffectBook.fusion("dragon_fire")
	for body: Body in bodies:
		var head: float = body.time * body.slot.attack.shot_speed
		var whole: float = (body.points.size() - 1) * _POINT
		for i: int in floori(minf(head, whole) / _SMOKES) + 1:
			var aside: Vector2 = Vector2(AttackPaint.swing(i, 71), AttackPaint.swing(i, 72)) * 9.0
			_play(canvas, fire, _on_the_way(body, i * _SMOKES) + aside, body.time - (i * _SMOKES + 14.0) / body.slot.attack.shot_speed, Color.WHITE, i % 2 == 0)
		for i: int in range(_PIECES + 1, -1, -1): # the tail first
			var along: float = head - (i * _APART + (4.0 if i > 0 else 0.0)) * body.large
			if along < 0.0 or along > whole:
				continue
			var ahead: Vector2 = _on_the_way(body, along + 5.0) - _on_the_way(body, along - 5.0)
			var part: EffectPicture = EffectBook.fusion("dragon_head" if i == 0 else "dragon_tail" if i == _PIECES + 1 else "dragon_claw" if i in _CLAWS else "dragon_body")
			var frame: int = part.frame_at(0.0, ahead)
			if i == 0 and fposmod(body.time, 0.5) > 0.22:
				frame += 1
			part.paint(canvas, _on_the_way(body, along) - Vector2(0, 4), frame, _clear(minf(along / 12.0, (whole - along) / 24.0)), false, false, body.large)
