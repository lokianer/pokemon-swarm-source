class_name ThrowMove
extends BossMove
## Throws its type high up and walks around the leader meanwhile. It comes down in circles, one of them where the leader stands.

const _FALL: float = 0.42 # seconds from the sky to the ground
const _HIGH: float = 150.0
const _BURST: float = 0.34

var _places: PackedVector2Array = []


func reach() -> float:
	return 170.0


func begin() -> float:
	super()
	_choose_side()
	_places = [_boss.goal]
	var turn: float = _boss.rng.randf() * TAU
	for i: int in range(1, _rules.throw_count):
		var far: float = _boss.rng.randf_range(_rules.throw_nearest, _rules.throw_farthest)
		_places.append(_boss.goal + Vector2.from_angle(turn + TAU * i / (_rules.throw_count - 1)) * far)
	return _rules.throw_warning


func strike() -> float:
	super()
	return _rules.throw_gap * _places.size() + _rules.throw_time


func sway(_delta: float) -> Vector2:
	return _orbit(_rules.throw_pace)


func speed(_delta: float) -> Vector2:
	return _orbit(_rules.throw_pace)


func threatens(point: Vector2) -> bool:
	for i: int in _places.size():
		if _since(i) < _rules.hurts_for and point.distance_to(_places[i]) <= _rules.throw_radius:
			return true
	return false


func hits(point: Vector2) -> bool:
	for i: int in _places.size():
		if _hurts(_since(i)) and point.distance_to(_places[i]) <= _rules.throw_radius:
			return true
	return false


func places() -> PackedVector2Array:
	return _places.slice(0, 4)


func tired_text() -> String:
	return Say.text("%s ist erschöpft!")


func paint_ground(canvas: CanvasItem) -> void:
	for i: int in _places.size():
		if _since(i) < 0.0:
			_paint_place(canvas, _places[i], _rules.throw_radius, clampf(1.0 + _since(i) / (_rules.throw_warning + _rules.throw_gap * i), 0.0, 1.0))


func paint_air(canvas: CanvasItem) -> void:
	for i: int in _places.size():
		var since: float = _since(i)
		if since >= 0.0 and since < _BURST:
			_paint_burst(canvas, _places[i], _rules.throw_radius, since / _BURST)
		elif since > -_FALL and since < 0.0:
			var high: float = _HIGH * -since / _FALL
			AttackPaint.shadow(canvas, _places[i], lerpf(_rules.throw_radius * 1.2, 8.0, -since / _FALL), 0.7)
			_look.fly.paint(canvas, _places[i] - Vector2(0, high), _look.fly.frame_at(_shown, Vector2.DOWN))
			_look.fly.paint(canvas, _places[i] - Vector2(0, high + 11.0), _look.fly.frame_at(_shown, Vector2.DOWN), Color(1.0, 1.0, 1.0, 0.5))


## Seconds since this one has landed, below zero until then.
func _since(i: int) -> float:
	return _shown - _rules.throw_warning - _rules.throw_gap * i
