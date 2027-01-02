class_name CircleMove
extends BossMove
## Runs once around the leader. When the circle is closed, everything inside it bursts. Behind the boss the way out is free.

const _STEPS: int = 40

var _middle: Vector2
var _angle: float = 0.0 # where it begins
var _turn: float = 1.0
var _from: Vector2


func reach() -> float:
	return 150.0


## It needs room all around.
func is_open() -> bool:
	for i: int in 12:
		if _boss.world.is_blocked(_boss.goal + Vector2.from_angle(TAU * i / 12.0) * _rules.circle_radius, _boss.species.blocked_by):
			return false
	return true


func begin() -> float:
	super()
	_middle = _boss.goal
	_from = _boss.position
	_angle = (_from - _middle).angle() if _from != _middle else 0.0
	_turn = 1.0 if _boss.rng.randf() < 0.5 else -1.0
	return _rules.circle_warning


func strike() -> float:
	super()
	return _round() + _rules.circle_rest


## It takes its place while it warns.
func sway(delta: float) -> Vector2:
	var left: float = _rules.circle_warning * 0.8 - _shown
	return (_at(0.0) - _boss.position) / maxf(left, delta) if _shown < _rules.circle_warning else Vector2.ZERO


func speed(delta: float) -> Vector2:
	return (_at(minf(_struck / _round(), 1.0)) - _boss.position) / delta if _struck <= _round() else Vector2.ZERO


func looks() -> Vector2:
	return (_at(0.0) - _middle).rotated(PI * 0.5 * _turn + TAU * _turn * clampf(_struck / _round(), 0.0, 1.0))


func threatens(point: Vector2) -> bool:
	if _struck >= _round() + _rules.hurts_for:
		return false
	var gap: Vector2 = point - _middle
	if gap.length() <= _inner():
		return true
	if absf(gap.length() - _rules.circle_radius) >= _rules.circle_half_width or _struck >= _round():
		return false
	return _struck < 0.0 or _share_of(gap) > _struck / _round() or point.distance_to(_at(_struck / _round())) < _rules.circle_half_width


func hits(point: Vector2) -> bool:
	if _struck < 0.0:
		return false
	if _struck < _round():
		return point.distance_to(_at(_struck / _round())) < _rules.circle_half_width
	return _hurts(_struck - _round()) and point.distance_to(_middle) <= _inner()


func step(delta: float) -> void:
	var before: float = _struck
	super(delta)
	if before >= 0.0 and before < _round() and _struck >= _round():
		tremor = _rules.stomp_tremor


func places() -> PackedVector2Array:
	return _around(_middle, _inner() * 0.6)


func paint_ground(canvas: CanvasItem) -> void:
	if _struck >= _round():
		return
	var near: float = clampf((_shown / _rules.circle_warning) if _struck < 0.0 else 1.0, 0.0, 1.0)
	var color: Color = WARN.lerp(NOW, near)
	_paint_place(canvas, _middle, _inner(), clampf((_shown / (_rules.circle_warning + _round())), 0.0, 1.0))
	var line: PackedVector2Array = []
	var done: float = maxf(0.0, _struck / _round())
	for i: int in _STEPS + 1:
		line.append(_at(lerpf(done, 1.0, float(i) / _STEPS)))
	canvas.draw_polyline(line, Color(color, 0.14 + 0.2 * near), _rules.circle_half_width * 2.0)
	for far: float in [-1.0, 1.0]:
		canvas.draw_polyline(_beside(line, far * _rules.circle_half_width), color, 1.0)
	for i: int in 8: # arrows run ahead
		var share: float = fposmod(float(i) / 8.0 + _shown * 0.25, 1.0)
		if share > done:
			var way: Vector2 = (_at(share) - _middle).normalized().orthogonal() * -_turn
			for side: float in [0.75, -0.75]:
				AttackPaint.ray(canvas, _at(share), _at(share) + way.rotated(PI * side) * 9.0, Color(color, 0.9))


func paint_air(canvas: CanvasItem) -> void:
	if _struck >= _round():
		_paint_burst(canvas, _middle, _inner(), clampf((_struck - _round()) / _rules.circle_rest, 0.0, 1.0))
	elif _struck >= 0.0:
		for i: int in range(1, 4):
			var back: float = _struck / _round() - i * 0.045
			if back > 0.0:
				AttackPaint.runner(canvas, _boss, _at(back) + _boss.middle() - _boss.position, looks().normalized(), i * 17.0, Color(_look.light, 0.42 - 0.11 * i))


func _beside(line: PackedVector2Array, far: float) -> PackedVector2Array:
	var found: PackedVector2Array = []
	for at: Vector2 in line:
		found.append(at + (at - _middle).normalized() * far)
	return found


func _inner() -> float:
	return _rules.circle_radius - _rules.circle_half_width


func _round() -> float:
	return TAU * _rules.circle_radius / _rules.circle_speed


func _at(share: float) -> Vector2:
	return _middle + Vector2.from_angle(_angle + TAU * share * _turn) * _rules.circle_radius


## Which part of the round passes here.
func _share_of(gap: Vector2) -> float:
	return fposmod((gap.angle() - _angle) * _turn, TAU) / TAU
