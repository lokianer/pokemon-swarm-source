class_name FanMove
extends BossMove
## Shows three lanes that start at its feet, then rays shoot along all of them at once. Between them it is safe.

var _from: Vector2
var _ways: PackedVector2Array = []


func reach() -> float:
	return _rules.fan_length * 0.75


func begin() -> float:
	super()
	_from = _boss.position
	var middle: Vector2 = (_boss.goal - _from).normalized() if _boss.goal != _from else Vector2.DOWN
	_ways = [middle, middle.rotated(_rules.fan_angle), middle.rotated(-_rules.fan_angle)]
	return _rules.fan_warning


func strike() -> float:
	super()
	return _rules.fan_time


func looks() -> Vector2:
	return _ways[0]


func threatens(point: Vector2) -> bool:
	if _struck >= _rules.hurts_for:
		return false
	for way: Vector2 in _ways:
		var along: float = (point - _from).dot(way)
		if along > 0.0 and along < _rules.fan_length and absf((point - _from).dot(way.orthogonal())) < _rules.fan_half_width:
			return true
	return false


func hits(point: Vector2) -> bool:
	return _hurts(_struck) and threatens(point)


func places() -> PackedVector2Array:
	return [_from + _ways[0] * 70.0, _from + _ways[0] * 140.0, _from + _ways[1] * 110.0, _from + _ways[2] * 110.0]


func paint_ground(canvas: CanvasItem) -> void:
	if _struck >= 0.0:
		return
	var near: float = clampf(_shown / _rules.fan_warning, 0.0, 1.0)
	var color: Color = WARN.lerp(NOW, near)
	for way: Vector2 in _ways:
		var side: Vector2 = way.orthogonal() * _rules.fan_half_width
		var last: Vector2 = _from + way * _rules.fan_length
		canvas.draw_colored_polygon([_from + side, last + side, last - side, _from - side], Color(color, 0.12 + 0.2 * near))
		for edge: Vector2 in [side, -side]:
			AttackPaint.ray(canvas, _from + edge * 1.1, last + edge * 1.1, _EDGE)
			AttackPaint.ray(canvas, _from + edge, last + edge, color)
		AttackPaint.ray(canvas, last + side, last - side, color)


func paint_air(canvas: CanvasItem) -> void:
	if _struck < 0.0:
		return
	var share: float = clampf(_struck / _rules.fan_time, 0.0, 1.0)
	for way: Vector2 in _ways:
		var side: Vector2 = way.orthogonal() * _rules.fan_half_width * (1.0 - share)
		var last: Vector2 = _from + way * _rules.fan_length
		if share < 0.9:
			canvas.draw_colored_polygon([_from + side, last + side, last - side, _from - side], Color(_look.light, 0.75 * (1.0 - share)))
		var far: float = 18.0
		while far < _rules.fan_length:
			_look.hit.paint(canvas, _from + way * far, _look.hit.frame_after(share), Color(1.0, 1.0, 1.0, 1.0 - share * share))
			far += 24.0
