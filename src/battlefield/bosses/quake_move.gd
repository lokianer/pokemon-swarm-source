class_name QuakeMove
extends BossMove
## The ground breaks open in a jagged line, from its feet to the leader and far beyond.

const _BURST: float = 0.34

var _places: PackedVector2Array = []


func reach() -> float:
	return _rules.quake_step * _rules.quake_count * 0.7


func begin() -> float:
	super()
	var way: Vector2 = (_boss.goal - _boss.position).normalized() if _boss.goal != _boss.position else Vector2.DOWN
	_places.clear()
	for i: int in _rules.quake_count:
		_places.append(_boss.position + way * _rules.quake_step * (i + 1) + way.orthogonal() * _rules.quake_jag * (1.0 if i % 2 == 0 else -1.0))
	return _rules.quake_warning


func strike() -> float:
	super()
	return _rules.quake_gap * _places.size() + _BURST


func threatens(point: Vector2) -> bool:
	for i: int in _places.size():
		if _since(i) < _rules.hurts_for and point.distance_to(_places[i]) <= _rules.quake_radius:
			return true
	return false


func hits(point: Vector2) -> bool:
	for i: int in _places.size():
		if _hurts(_since(i)) and point.distance_to(_places[i]) <= _rules.quake_radius:
			return true
	return false


func places() -> PackedVector2Array:
	var found: PackedVector2Array = []
	for i: int in range(1, _places.size(), 2):
		found.append(_places[i])
	return found


func paint_ground(canvas: CanvasItem) -> void:
	for i: int in _places.size():
		if _since(i) < 0.0:
			_paint_place(canvas, _places[i], _rules.quake_radius, clampf(1.0 + _since(i) / (_rules.quake_warning + _rules.quake_gap * i), 0.0, 1.0))


func paint_air(canvas: CanvasItem) -> void:
	for i: int in _places.size():
		var since: float = _since(i)
		if since >= 0.0 and since < _BURST:
			_paint_burst(canvas, _places[i], _rules.quake_radius, since / _BURST)


## Seconds since it broke open here, below zero until then.
func _since(i: int) -> float:
	return _shown - _rules.quake_warning - _rules.quake_gap * i
