class_name RushMotion
extends AttackMotion
## The user races straight through the crowd: shadows of himself, dust from his feet and what his type loses on the way.

const _AFTER: float = 0.2 # seconds the last shadows and the dust stay
const _SHADOWS: Array[float] = [0.85, 0.45, 0.2] # how strong they are, the first one is in front
const _BEHIND: float = 13.0 # pixels from one shadow to the next
const _DROP: float = 11.0 # pixels between two things that stay behind
const _STAYS: float = 0.26 # seconds
const _AROUND: int = 3
const _LARGE: int = 23 # pixels, wider pictures would hide the user


func use(slot: AttackSlot) -> bool:
	var values: AttackLevel = slot.values()
	var from: Vector2 = _field.user(slot).middle()
	var way: Vector2 = _way_to_crowd(slot, from)
	if way == Vector2.ZERO:
		return false
	for i: int in values.count:
		var body: Body = _add(slot, from, way.rotated(TAU * i / values.count), slot.attack.reach / slot.attack.shot_speed + _AFTER)
		body.points.append(from)
	return true


func _move(body: Body, _delta: float) -> void:
	var next: Vector2 = body.points[0] + body.way * minf(body.time * body.slot.attack.shot_speed, body.slot.attack.reach)
	if next != body.at:
		_strike(body, _field.swarm.in_line(body.at, next, body.size), body.points[0])
	body.at = next


## Dust, on both sides of the way.
func paint_ground(canvas: CanvasItem) -> void:
	var dust: EffectPicture = EffectBook.shared("dust")
	for body: Body in bodies:
		for i: int in _lost(body):
			var age: float = _age(body, i)
			if age < _STAYS:
				var side: float = (1.0 if i % 2 == 0 else -1.0) * (4.0 + age * 26.0)
				dust.paint(canvas, _place(body, i) + body.way.orthogonal() * side + Vector2(0, 7), dust.frame_after(age / _STAYS), Color(1.0, 1.0, 1.0, 0.8))


func paint_air(canvas: CanvasItem) -> void:
	for body: Body in bodies:
		var trail: EffectPicture = body.look.trail
		for i: int in _lost(body):
			var age: float = _age(body, i)
			if age < _STAYS:
				for side: float in [-1.0, 1.0]:
					var out: float = body.size * (0.35 + 0.65 * AttackPaint.noise(i, int(side) + 1)) * side
					trail.paint(canvas, _place(body, i) + body.way.orthogonal() * out, trail.frame_after(age / _STAYS))
		var gone: float = body.at.distance_to(body.points[0])
		var over: float = clampf((body.until - body.time) / _AFTER, 0.0, 1.0)
		for i: int in range(_SHADOWS.size() - 1, -1, -1):
			var back: float = gone - i * _BEHIND * over
			if back > 4.0:
				AttackPaint.runner(canvas, _field.user(body.slot), body.points[0] + body.way * back, body.way, back, Color(body.look.light.lerp(Color.WHITE, 0.4), _SHADOWS[i] * over))
		if over >= 1.0 and (body.look.kind != PokeType.Kind.NORMAL or body.look.own.has(EffectBook.Part.FAN)):
			_surround(canvas, body)


## What its type is made of is around it: a point ahead, or flames, drops and sparks that circle.
func _surround(canvas: CanvasItem, body: Body) -> void:
	var picture: EffectPicture = body.look.fan
	if picture.directions > 1 or picture.size.x > _LARGE:
		picture.paint(canvas, body.at + body.way * 13.0, picture.frame_at(body.time, body.way), Color(1.0, 1.0, 1.0, 0.8), body.way.x < 0.0 and picture.directions == 1)
		return
	for i: int in _AROUND:
		var angle: float = body.time * 16.0 + TAU * i / _AROUND
		picture.paint(canvas, body.at + Vector2(cos(angle), sin(angle) * 0.7) * 13.0, i % picture.frames if picture.varied else picture.frame_at(body.time + 0.1 * i))


## How many things have been lost so far.
func _lost(body: Body) -> int:
	return floori(minf(body.time * body.slot.attack.shot_speed, body.slot.attack.reach) / _DROP)


func _place(body: Body, i: int) -> Vector2:
	return body.points[0] + body.way * (i + 1) * _DROP


func _age(body: Body, i: int) -> float:
	return body.time - (i + 1) * _DROP / body.slot.attack.shot_speed
