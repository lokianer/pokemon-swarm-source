class_name OrbitMotion
extends AttackMotion
## Bodies that circle the user and hit whoever comes close.

const _FADE: float = 0.25
const _GHOSTS: Array[float] = [1.0, 0.42, 0.2] # how strong the picture and those that follow it are
const _GHOST: float = 0.24 # radians from one to the next
const _CHANGES: float = 1.6 # times per second different pictures take turns
const _LOST: int = 3 # small pieces on the way behind it


func use(slot: AttackSlot) -> bool:
	var values: AttackLevel = slot.values()
	if _field.swarm.nearest(_field.user(slot).middle(), slot.attack.reach * 2.0).is_empty():
		return false
	for i: int in values.count:
		_add(slot, _field.user(slot).middle(), Vector2.from_angle(TAU * i / values.count), values.time)
	return true


func _move(body: Body, _delta: float) -> void:
	body.at = _field.user(body.slot).middle() + Vector2.from_angle(_angle(body)) * _radius(body)
	_strike(body, _field.swarm.near(body.at, body.size), _field.user(body.slot).middle())


func paint_air(canvas: CanvasItem) -> void:
	for body: Body in bodies:
		var alpha: float = clampf((body.until - body.time) / _FADE, 0.0, 1.0)
		var angle: float = _angle(body)
		var middle: Vector2 = _field.user(body.slot).middle()
		var radius: float = _radius(body)
		var trail: EffectPicture = body.look.trail
		for i: int in range(_LOST, 0, -1):
			trail.paint(canvas, middle + Vector2.from_angle(angle - 0.36 - i * 0.2) * (radius + 3.0 * AttackPaint.swing(i, floori(body.time * 9.0))),
					mini(trail.frames - 1, i - 1), Color(1.0, 1.0, 1.0, alpha))
		var picture: EffectPicture = body.look.orbit
		var own: int = roundi(fposmod(body.way.angle(), TAU) * 10.0) + floori(body.time * _CHANGES) # another one for each body, and now and then
		for i: int in range(_GHOSTS.size() - 1, -1, -1):
			var here: float = angle - i * _GHOST
			var frame: int = own % picture.frames if picture.varied else picture.frame_at(body.time - i * 0.05, Vector2.from_angle(here + PI * 0.5))
			picture.paint(canvas, middle + Vector2.from_angle(here) * radius, frame, Color(1.0, 1.0, 1.0, alpha * _GHOSTS[i]), false, false, body.large)
		if body.look.own.has(EffectBook.Part.AREA) and is_zero_approx(body.way.angle()): # around the user himself, only once
			var around: EffectPicture = body.look.area
			around.paint(canvas, middle + Vector2(0, 2.0 + 7.0 * sin(body.time * 9.0)), around.frame_at(body.time), Color(1.0, 1.0, 1.0, alpha))


func _angle(body: Body) -> float:
	return body.way.angle() + body.time * body.slot.attack.shot_speed / body.slot.attack.reach


## Unwinds at the beginning.
func _radius(body: Body) -> float:
	return body.slot.attack.reach * minf(1.0, 0.35 + body.time * 3.0)
