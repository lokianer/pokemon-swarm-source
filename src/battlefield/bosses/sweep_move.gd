class_name SweepMove
extends BossMove
## Turns with a long ray in front of itself, from one side of what it has shown to the other.

var _from: Vector2
var _middle: float = 0.0


func reach() -> float:
	return _rules.sweep_length * 0.75


func begin() -> float:
	super()
	_choose_side()
	_from = _boss.position
	_middle = (_boss.goal - _from).angle() if _boss.goal != _from else PI * 0.5
	return _rules.sweep_warning


func strike() -> float:
	super()
	return _rules.sweep_time + 0.2


func looks() -> Vector2:
	return Vector2.from_angle(_angle())


func threatens(point: Vector2) -> bool:
	if _struck >= _rules.sweep_time:
		return false
	var gap: Vector2 = point - _from
	if gap.length() > _rules.sweep_length:
		return false
	if _is_in_ray(gap, _angle()) or _is_in_ray(gap, _middle + _rules.sweep_half_angle * _side):
		return true
	var ahead: float = angle_difference(_middle, gap.angle()) * _side # where this place is on its way
	return ahead > angle_difference(_middle, _angle()) * _side and ahead < _rules.sweep_half_angle


func hits(point: Vector2) -> bool:
	return _struck >= 0.0 and _struck < _rules.sweep_time and (point - _from).length() <= _rules.sweep_length and _is_in_ray(point - _from, _angle())


func places() -> PackedVector2Array:
	var found: PackedVector2Array = []
	for i: int in 4:
		found.append(_from + Vector2.from_angle(_middle + _rules.sweep_half_angle * (i - 1.5) / 1.5) * _rules.sweep_length * (0.55 if i % 2 == 0 else 0.85))
	return found


func paint_ground(canvas: CanvasItem) -> void:
	if _struck >= _rules.sweep_time:
		return
	var near: float = clampf(_shown / _rules.sweep_warning, 0.0, 1.0)
	var color: Color = WARN.lerp(NOW, near)
	var last: float = _middle + _rules.sweep_half_angle * _side
	var area: PackedVector2Array = [_from]
	for i: int in 25:
		area.append(_from + Vector2.from_angle(lerpf(_angle(), last, i / 24.0)) * _rules.sweep_length)
	if absf(last - _angle()) > 0.03:
		canvas.draw_colored_polygon(area, Color(color, 0.12 + 0.18 * near))
		for i: int in range(1, area.size() - 1):
			AttackPaint.ray(canvas, area[i], area[i + 1], color)
		AttackPaint.ray(canvas, _from, area[-1], color)
		AttackPaint.ray(canvas, _from, area[1], color)
		for k: int in 3: # arrows show which way it turns
			for i: int in 3:
				var share: float = fposmod(i / 3.0 + _shown * 0.35, 1.0)
				var turn: float = lerpf(_angle(), last, share)
				var at: Vector2 = _from + Vector2.from_angle(turn) * _rules.sweep_length * (0.4 + 0.24 * k)
				var way: Vector2 = Vector2.from_angle(turn + PI * 0.5 * _side)
				for bend: float in [0.75, -0.75]:
					AttackPaint.ray(canvas, at, at + way.rotated(PI * bend) * 8.0, Color(color, 0.9))


func paint_air(canvas: CanvasItem) -> void:
	if _struck < 0.0:
		return
	var fades: float = clampf((_struck - _rules.sweep_time) / 0.2, 0.0, 1.0)
	for i: int in range(3, -1, -1): # the ray, and what one still sees of it
		var turn: float = _angle() - 0.07 * i * _side
		if (turn - _middle) * _side < -_rules.sweep_half_angle:
			continue
		var way: Vector2 = Vector2.from_angle(turn)
		var side: Vector2 = way.orthogonal() * _rules.sweep_half_width * (1.0 - fades) * (1.0 - 0.12 * i)
		var last: Vector2 = _from + way * _rules.sweep_length
		if fades < 0.9:
			canvas.draw_colored_polygon([_from + side * 0.4, last + side, last - side, _from - side * 0.4], Color(_look.main if i > 0 else _look.light, 0.7 if i == 0 else 0.3 - 0.07 * i))
	var ahead: Vector2 = Vector2.from_angle(_angle())
	var far: float = 16.0
	while far < _rules.sweep_length:
		_look.hit.paint(canvas, _from + ahead * far, _look.hit.frame_at(fmod(_struck + far * 0.01, 0.35)), Color(1.0, 1.0, 1.0, 1.0 - fades))
		far += 20.0


func _angle() -> float:
	return _middle + _rules.sweep_half_angle * _side * (2.0 * clampf(_struck / _rules.sweep_time, 0.0, 1.0) - 1.0)


func _is_in_ray(gap: Vector2, angle: float) -> bool:
	var way: Vector2 = Vector2.from_angle(angle)
	return gap.dot(way) > 0.0 and absf(gap.dot(way.orthogonal())) < _rules.sweep_half_width
