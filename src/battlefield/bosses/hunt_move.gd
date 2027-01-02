class_name HuntMove
extends BossMove
## Leaves a slow ball behind that follows the leader and bursts in the end. Whoever leads it into the boss itself knocks it out.

const _BURST: float = 0.34

var _ball: Vector2
var _way: Vector2 = Vector2.RIGHT
var _stops: float = INF # seconds after the strike, when it stands still and bursts a moment later
var _done: float = -1.0 # seconds since it has burst
var _was_near: bool = true # it has not left the boss yet


func _init(boss: Boss) -> void:
	super(boss)
	power = _rules.many_power


func reach() -> float:
	return 135.0


func begin() -> float:
	super()
	_choose_side()
	_done = -1.0
	_was_near = true
	_stops = _rules.hunt_time
	_way = (_boss.goal - _boss.position).normalized() if _boss.goal != _boss.position else Vector2.DOWN
	_ball = _boss.position + _way * (_boss.species.radius + 4.0)
	return _rules.hunt_warning


func strike() -> float:
	super()
	return _rules.hunt_time + _rules.hunt_fuse + _BURST


func step(delta: float) -> void:
	super(delta)
	var close: float = _ball.distance_to(_boss.position)
	_was_near = _was_near and close < _rules.hunt_radius + _boss.species.radius + 14.0
	if _struck < 0.0:
		return
	if _done >= 0.0:
		_done += delta
		return
	if _struck < _stops:
		var gap: Vector2 = _boss.goal - _ball
		if gap.length() > _rules.hunt_blind: # closer than that it goes straight on, so that a step aside is enough
			_way = _way.slerp(gap.normalized(), minf(1.0, _rules.hunt_turn * delta)).normalized()
		_ball += _way * _rules.hunt_speed * delta
		if gap.length() < _rules.hunt_radius * 0.5: # it has found somebody
			_done = 0.0
	elif _struck >= _stops + _rules.hunt_fuse:
		_done = 0.0
	if not _was_near and close < _rules.hunt_radius + _boss.species.radius * 0.8:
		_done = 0.0
		backfired = true


func sway(_delta: float) -> Vector2:
	return _orbit(_rules.hunt_pace)


func speed(_delta: float) -> Vector2:
	return _orbit(_rules.hunt_pace)


func threatens(point: Vector2) -> bool:
	if _done >= 0.0:
		return _hurts(_done) and point.distance_to(_ball) <= _size()
	if _struck >= _stops:
		return point.distance_to(_ball) <= _size()
	return Geometry2D.get_closest_point_to_segment(point, _ball, _ball + _way * _rules.hunt_speed * _rules.hunt_shows).distance_to(point) <= _rules.hunt_radius


func hits(point: Vector2) -> bool:
	if _struck < 0.0:
		return false
	if _done >= 0.0:
		return _hurts(_done) and point.distance_to(_ball) <= _size()
	return _struck < _stops and point.distance_to(_ball) <= _rules.hunt_radius


func places() -> PackedVector2Array:
	return [_ball]


func paint_ground(canvas: CanvasItem) -> void:
	if _done >= 0.0:
		return
	if _struck >= _stops:
		_paint_place(canvas, _ball, _rules.hunt_burst, clampf((_struck - _stops) / _rules.hunt_fuse, 0.0, 1.0))
		return
	RamMove.paint_lane(canvas, _ball, _way, _rules.hunt_speed * _rules.hunt_shows, _rules.hunt_radius, clampf(_shown / _rules.hunt_warning, 0.0, 1.0), _shown * 0.5)
	AttackPaint.shadow(canvas, _ball, _rules.hunt_radius * 2.0, 0.8)


func paint_air(canvas: CanvasItem) -> void:
	if _done >= 0.0:
		if _done < _BURST:
			_paint_burst(canvas, _ball, _size(), _done / _BURST)
		return
	var grown: float = clampf(_shown / _rules.hunt_warning, 0.2, 1.0)
	var middle: Vector2 = (_ball - Vector2(0, 9.0 + 2.0 * sin(_shown * 5.0))).round()
	var radius: float = roundf(_rules.hunt_radius * grown * (1.0 + 0.12 * sin(_shown * (22.0 if _struck >= _stops else 7.0))))
	for i: int in 4: # what it leaves behind
		if _struck > 0.0 and _struck < _stops:
			_look.trail.paint(canvas, middle - _way * (radius + 6.0 * i), _look.trail.frame_at(_shown + i * 0.1), Color(1.0, 1.0, 1.0, 0.7 - 0.15 * i))
	canvas.draw_circle(middle, radius, _look.dark)
	canvas.draw_circle(middle, radius - 2.0, _look.main)
	canvas.draw_circle(middle - Vector2(radius, radius) * 0.22, radius * 0.5, _look.light)
	for i: int in 3:
		var turn: float = _shown * 5.0 + TAU * i / 3.0
		var spark: Vector2 = middle + Vector2(cos(turn) * (radius + 5.0), sin(turn) * (radius * 0.5 + 2.0))
		canvas.draw_circle(spark, 3.0, _look.dark)
		canvas.draw_circle(spark, 2.0, _look.light)


func _size() -> float:
	return _rules.hunt_burst if _struck >= _stops else _rules.hunt_radius
