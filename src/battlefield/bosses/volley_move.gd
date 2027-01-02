class_name VolleyMove
extends BossMove
## Walks around the leader and leaves lights behind. Each of them shoots a ray to where the leader was when it appeared.

const _RAY: float = 0.3 # seconds it can be seen

var _from: PackedVector2Array = []
var _ways: PackedVector2Array = []


func _init(boss: Boss) -> void:
	super(boss)
	power = _rules.many_power


func reach() -> float:
	return _rules.volley_length * 0.75


func begin() -> float:
	super()
	_choose_side()
	_from.clear()
	_ways.clear()
	_light()
	return _rules.volley_warning


func strike() -> float:
	super()
	return _rules.volley_gap * (_rules.volley_count - 1) + _RAY


func step(delta: float) -> void:
	super(delta)
	if _from.size() < _rules.volley_count and _shown >= _rules.volley_gap * _from.size():
		_light()


func sway(_delta: float) -> Vector2:
	return _orbit(_rules.volley_pace)


func speed(_delta: float) -> Vector2:
	return _orbit(_rules.volley_pace)


func threatens(point: Vector2) -> bool:
	for i: int in _from.size():
		if _since(i) < _rules.hurts_for and _is_in(i, point):
			return true
	return false


func hits(point: Vector2) -> bool:
	for i: int in _from.size():
		if _hurts(_since(i)) and _is_in(i, point):
			return true
	return false


func places() -> PackedVector2Array:
	var found: PackedVector2Array = []
	for i: int in mini(4, _from.size()):
		found.append(_from[i] + _ways[i] * 70.0)
	return found


func paint_ground(canvas: CanvasItem) -> void:
	for i: int in _from.size():
		if _since(i) < 0.0:
			RamMove.paint_lane(canvas, _from[i], _ways[i], _rules.volley_length, _rules.volley_half_width, clampf(1.0 + _since(i) / _rules.volley_warning, 0.0, 1.0), _shown)


func paint_air(canvas: CanvasItem) -> void:
	for i: int in _from.size():
		var since: float = _since(i)
		if since < 0.0:
			_look.fly.paint(canvas, _from[i] - Vector2(0, 8.0), _look.fly.frame_at(_shown, _ways[i]))
		elif since < _RAY:
			var share: float = since / _RAY
			var side: Vector2 = _ways[i].orthogonal() * _rules.volley_half_width * (1.0 - share)
			var last: Vector2 = _from[i] + _ways[i] * _rules.volley_length
			if share < 0.9:
				canvas.draw_colored_polygon([_from[i] + side, last + side, last - side, _from[i] - side], Color(_look.light, 0.75 * (1.0 - share)))
			var far: float = 12.0
			while far < _rules.volley_length:
				_look.hit.paint(canvas, _from[i] + _ways[i] * far, _look.hit.frame_after(share), Color(1.0, 1.0, 1.0, 1.0 - share * share))
				far += 24.0


func _light() -> void:
	_from.append(_boss.position)
	_ways.append((_boss.goal - _boss.position).normalized() if _boss.goal != _boss.position else Vector2.DOWN)


func _is_in(i: int, point: Vector2) -> bool:
	return Geometry2D.get_closest_point_to_segment(point, _from[i], _from[i] + _ways[i] * _rules.volley_length).distance_to(point) < _rules.volley_half_width


## Seconds since this one has shot, below zero until then.
func _since(i: int) -> float:
	return _shown - _rules.volley_warning - _rules.volley_gap * i
