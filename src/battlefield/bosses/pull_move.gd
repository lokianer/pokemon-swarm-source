class_name PullMove
extends BossMove
## Draws everybody towards itself while it warns, then the ground around it bursts. Walking away is faster than it pulls.

const _MERCY: float = 6.0 # pixels at the edge that do not hurt, because one is pulled back over it all the time

var _middle: Vector2


func reach() -> float:
	return _rules.pull_radius + _rules.pull_speed * _rules.pull_warning * 0.8


func begin() -> float:
	super()
	_middle = _boss.position
	return _rules.pull_warning


func strike() -> float:
	super()
	tremor = _rules.stomp_tremor
	return _rules.stomp_time


## Inside the circle only a little, so that everybody gets out again.
func pull(point: Vector2) -> Vector2:
	var gap: Vector2 = _middle - point
	if _struck >= 0.0 or gap.length() < 12.0 or gap.length() > _rules.pull_reach:
		return Vector2.ZERO
	return gap.normalized() * _rules.pull_speed * (1.0 if gap.length() > _rules.pull_radius * 0.8 else _rules.pull_inside)


func threatens(point: Vector2) -> bool:
	return _struck < _rules.hurts_for and point.distance_to(_middle) <= _rules.pull_radius


func hits(point: Vector2) -> bool:
	return _hurts(_struck) and point.distance_to(_middle) <= _rules.pull_radius - _MERCY


func places() -> PackedVector2Array:
	return _around(_middle, _rules.pull_radius * 0.6)


func paint_ground(canvas: CanvasItem) -> void:
	if _struck >= 0.0:
		return
	_paint_place(canvas, _middle, _rules.pull_radius, clampf(_shown / _rules.pull_warning, 0.0, 1.0))
	for i: int in 3: # rings run inwards
		var share: float = fposmod(i / 3.0 + _shown * 0.7, 1.0)
		AttackPaint.ring(canvas, _middle.round(), lerpf(_rules.pull_reach, _rules.pull_radius, share), Color(_look.light, 0.75 * sin(PI * share)), 2)


func paint_air(canvas: CanvasItem) -> void:
	if _struck >= 0.0:
		_paint_burst(canvas, _middle, _rules.pull_radius * 0.9, clampf(_struck / _rules.stomp_time, 0.0, 1.0))
		return
	for i: int in 40: # wind and leaves, straight towards it and faster the closer they are
		var share: float = fposmod(AttackPaint.noise(i, 7) + _shown * (0.7 + 0.3 * AttackPaint.noise(i, 2)), 1.0)
		var way: Vector2 = Vector2.from_angle(TAU * (i + AttackPaint.noise(i, 4)) / 40.0)
		var far: float = lerpf(_rules.pull_reach, 10.0, share * share)
		var at: Vector2 = _middle + way * far
		var color: Color = Color(_look.light, minf(1.0, 1.7 * sin(PI * share)))
		if i % 3 == 0:
			_look.trail.paint(canvas, at, _look.trail.frame_at(_shown + i * 0.13), Color(1.0, 1.0, 1.0, color.a))
		else:
			AttackPaint.ray(canvas, at + Vector2(0, 1), at + Vector2(0, 1) + way * (10.0 + 22.0 * share), Color(_EDGE, color.a * 0.5))
			AttackPaint.ray(canvas, at, at + way * (10.0 + 22.0 * share), color, i % 3 == 1)
