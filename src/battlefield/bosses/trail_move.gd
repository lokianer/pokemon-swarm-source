class_name TrailMove
extends BossMove
## Runs around the leader and drops something that bursts a moment later, once under itself and once where the leader is.

const _BURST: float = 0.34

var _places: PackedVector2Array = []


func _init(boss: Boss) -> void:
	super(boss)
	power = _rules.many_power


func reach() -> float:
	return 150.0


func begin() -> float:
	super()
	_choose_side()
	_places.clear()
	_drop()
	return _rules.trail_warning


func strike() -> float:
	super()
	return _rules.trail_gap * (_rules.trail_count - 1) + _BURST


func step(delta: float) -> void:
	super(delta)
	if _places.size() < _rules.trail_count and _shown >= _rules.trail_gap * _places.size():
		_drop()


func sway(_delta: float) -> Vector2:
	return _orbit(_rules.trail_pace)


## It slows down when it has nothing left.
func speed(_delta: float) -> Vector2:
	return _orbit(_rules.trail_pace * (1.0 if _places.size() < _rules.trail_count else 0.35))


func threatens(point: Vector2) -> bool:
	for i: int in _places.size():
		if _since(i) < _rules.hurts_for and point.distance_to(_places[i]) <= _rules.trail_radius:
			return true
	return false


func hits(point: Vector2) -> bool:
	for i: int in _places.size():
		if _hurts(_since(i)) and point.distance_to(_places[i]) <= _rules.trail_radius:
			return true
	return false


func places() -> PackedVector2Array:
	return _places.slice(-4)


func paint_ground(canvas: CanvasItem) -> void:
	for i: int in _places.size():
		if _since(i) < 0.0:
			_paint_place(canvas, _places[i], _rules.trail_radius, clampf(1.0 + _since(i) / _rules.trail_warning, 0.0, 1.0))
			_look.trail.paint(canvas, _places[i], _look.trail.frame_at(_shown + i * 0.1))


func paint_air(canvas: CanvasItem) -> void:
	for i: int in _places.size():
		var since: float = _since(i)
		if since >= 0.0 and since < _BURST:
			_paint_burst(canvas, _places[i], _rules.trail_radius, since / _BURST)


func _drop() -> void:
	_places.append(_boss.goal if _places.size() % 2 == 0 else _boss.position)


## Seconds since this one has burst, below zero until then.
func _since(i: int) -> float:
	return _shown - _rules.trail_warning - _rules.trail_gap * i
