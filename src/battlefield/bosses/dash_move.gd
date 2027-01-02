class_name DashMove
extends BossMove
## Shows three lanes in a zigzag around the leader and runs along them without a break.

var _points: PackedVector2Array = []


func _init(boss: Boss) -> void:
	super(boss)
	power = _rules.many_power


func reach() -> float:
	return _rules.dash_length


func is_open() -> bool:
	var gap: Vector2 = _boss.goal - _boss.position
	return _boss.free_way(gap.normalized(), gap.length()) >= gap.length() - 1.0


func begin() -> float:
	super()
	_points = [_boss.position]
	var side: float = 1.0 if _boss.rng.randf() < 0.5 else -1.0
	for i: int in _rules.dash_count:
		var from: Vector2 = _points[-1]
		var gap: Vector2 = _boss.goal - from
		var way: Vector2 = gap.normalized() if gap else Vector2.DOWN
		if i > 0: # past the leader, once on this side and once on the other
			way = (gap + way.orthogonal() * side * _rules.dash_beside).normalized()
			side = -side
		var far: float = _boss.world.free_way(from, way, minf(_rules.dash_length, gap.length() + _rules.dash_beyond), Swarm.HALF, _boss.species.blocked_by)
		if far > _rules.dash_half_width:
			_points.append(from + way * far)
	return _rules.dash_warning


func strike() -> float:
	super()
	return _length() / _rules.dash_speed + 0.1


func speed(delta: float) -> Vector2:
	return (_at(_struck * _rules.dash_speed) - _boss.position) / delta


func looks() -> Vector2:
	var done: float = maxf(0.0, _struck) * _rules.dash_speed
	for i: int in _points.size() - 1:
		done -= _points[i].distance_to(_points[i + 1])
		if done < 0.0 or i == _points.size() - 2:
			return _points[i + 1] - _points[i]
	return super()


func stamping() -> float:
	return 3.0 if _struck < 0.0 else 0.0


func threatens(point: Vector2) -> bool:
	if _is_over():
		return false
	var done: float = maxf(0.0, _struck) * _rules.dash_speed
	for i: int in _points.size() - 1:
		var long: float = _points[i].distance_to(_points[i + 1])
		if done < long:
			var from: Vector2 = _points[i].move_toward(_points[i + 1], maxf(0.0, done))
			if Geometry2D.get_closest_point_to_segment(point, from, _points[i + 1]).distance_to(point) < _rules.dash_half_width:
				return true
		done -= long
	return false


func hits(point: Vector2) -> bool:
	return _struck >= 0.0 and not _is_over() and point.distance_to(_at(_struck * _rules.dash_speed)) < _rules.dash_half_width


func places() -> PackedVector2Array:
	return _points.slice(1, 5)


func tired_text() -> String:
	return Say.text("%s ist benommen!")


func paint_ground(canvas: CanvasItem) -> void:
	if _struck >= 0.0:
		return
	for i: int in _points.size() - 1:
		var way: Vector2 = _points[i].direction_to(_points[i + 1])
		RamMove.paint_lane(canvas, _points[i], way, _points[i].distance_to(_points[i + 1]), _rules.dash_half_width, clampf(_shown / _rules.dash_warning, 0.0, 1.0), _shown)


func paint_air(canvas: CanvasItem) -> void:
	if _struck < 0.0 or _is_over():
		return
	for i: int in range(1, 4):
		var back: float = _struck * _rules.dash_speed - i * 17.0
		if back > 0.0:
			AttackPaint.runner(canvas, _boss, _at(back) + _boss.middle() - _boss.position, looks().normalized(), i * 17.0, Color(_look.light, 0.42 - 0.11 * i))


func _length() -> float:
	var sum: float = 0.0
	for i: int in _points.size() - 1:
		sum += _points[i].distance_to(_points[i + 1])
	return sum


## Where it is after so many pixels.
func _at(done: float) -> Vector2:
	for i: int in _points.size() - 1:
		var long: float = _points[i].distance_to(_points[i + 1])
		if done <= long:
			return _points[i].move_toward(_points[i + 1], done)
		done -= long
	return _points[-1]


func _is_over() -> bool:
	return _struck >= _length() / _rules.dash_speed
