class_name NovaMove
extends BossMove
## Waves run outwards from it, one ring after the other. Where one has just passed it is safe.

var _middle: Vector2


func reach() -> float:
	return _rules.nova_radii[-1] * 0.72


func begin() -> float:
	super()
	_middle = _boss.position
	return _rules.nova_warning


func strike() -> float:
	super()
	return _rules.nova_gap * (_rules.nova_radii.size() - 1) + _rules.nova_time


func step(delta: float) -> void:
	var before: float = _shown
	super(delta)
	for i: int in _rules.nova_radii.size():
		var lands: float = _rules.nova_warning + _rules.nova_gap * i
		if before < lands and _shown >= lands:
			tremor = _rules.nova_tremor


func threatens(point: Vector2) -> bool:
	var i: int = _ring_of(point)
	return i >= 0 and _since(i) < _rules.hurts_for


func hits(point: Vector2) -> bool:
	var i: int = _ring_of(point)
	return i >= 0 and _hurts(_since(i))


func places() -> PackedVector2Array:
	return _around(_middle, _rules.nova_radii[1])


func paint_ground(canvas: CanvasItem) -> void:
	for i: int in range(_rules.nova_radii.size() - 1, -1, -1):
		if _since(i) >= 0.0:
			continue
		var near: float = clampf(1.0 + _since(i) / (_rules.nova_warning + _rules.nova_gap * i), 0.0, 1.0)
		var color: Color = WARN.lerp(NOW, near)
		var inner: float = _rules.nova_radii[i - 1] if i > 0 else 0.0
		var outer: float = _rules.nova_radii[i]
		canvas.draw_arc(_middle, (inner + outer) * 0.5, 0.0, TAU, 64, Color(color, 0.08 + 0.26 * near * near), outer - inner)
		AttackPaint.ring(canvas, _middle.round(), outer + 1.0, _EDGE)
		AttackPaint.ring(canvas, _middle.round(), outer, color)
		if i > 0 and _since(i - 1) >= 0.0: # the hole in which it is safe now
			AttackPaint.ring(canvas, _middle.round(), inner, color)


func paint_air(canvas: CanvasItem) -> void:
	for i: int in _rules.nova_radii.size():
		var since: float = _since(i)
		if since >= 0.0 and since < _rules.nova_time:
			_paint_burst(canvas, _middle, _rules.nova_radii[i] * 0.85, since / _rules.nova_time)


## Which wave passes here, -1 for none.
func _ring_of(point: Vector2) -> int:
	var far: float = point.distance_to(_middle)
	for i: int in _rules.nova_radii.size():
		if far <= _rules.nova_radii[i]:
			return i
	return -1


## Seconds since this wave has passed, below zero until then.
func _since(i: int) -> float:
	return _shown - _rules.nova_warning - _rules.nova_gap * i
