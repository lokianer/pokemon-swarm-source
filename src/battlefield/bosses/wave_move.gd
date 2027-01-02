class_name WaveMove
extends BossMove
## A wide wave rolls towards the leader, and the boss runs behind it. It has one gap, beside the leader.

var _from: Vector2
var _way: Vector2 = Vector2.RIGHT
var _gap: float = 0.0 # how far beside the middle it is


func reach() -> float:
	return 140.0


func begin() -> float:
	super()
	_from = _boss.position
	_way = (_boss.goal - _from).normalized() if _boss.goal != _from else Vector2.DOWN
	_choose_side()
	_gap = _rules.wave_gap_beside * _side
	if _is_blocked_at(_gap) and not _is_blocked_at(-_gap):
		_gap = -_gap
	return _rules.wave_warning


func strike() -> float:
	super()
	return _rules.wave_length / _rules.wave_speed + 0.15


func speed(_delta: float) -> Vector2:
	return _way * _rules.wave_speed * _rules.wave_follows


func looks() -> Vector2:
	return _way


func stamping() -> float:
	return 3.0 if _struck < 0.0 else 0.0


func threatens(point: Vector2) -> bool:
	var along: float = (point - _from).dot(_way)
	return along > maxf(0.0, _front() - _rules.wave_thick) and along < _rules.wave_length and _is_in_wave(point)


func hits(point: Vector2) -> bool:
	return _struck >= 0.0 and threatens(point) and (point - _from).dot(_way) < _front()


func places() -> PackedVector2Array:
	var side: Vector2 = _way.orthogonal()
	return [_from + _way * 90.0 - side * _gap, _from + _way * 170.0 - side * _gap, _from + _way * 130.0]


func paint_ground(canvas: CanvasItem) -> void:
	var near: float = clampf(_shown / _rules.wave_warning, 0.0, 1.0)
	var color: Color = WARN.lerp(NOW, near)
	var begins: Vector2 = _from + _way * maxf(0.0, _front())
	var ends: Vector2 = _from + _way * _rules.wave_length
	if (ends - begins).dot(_way) <= 1.0:
		return
	var side: Vector2 = _way.orthogonal()
	for part: Vector2 in _parts():
		var corners: PackedVector2Array = [begins + side * part.x, ends + side * part.x, ends + side * part.y, begins + side * part.y]
		canvas.draw_colored_polygon(corners, Color(color, 0.12 + 0.18 * near))
		for i: int in 4:
			AttackPaint.ray(canvas, corners[i], corners[(i + 1) % 4], color)
	# the way through
	var far: float = fmod(_shown * 60.0, 26.0) + 10.0
	while far < _rules.wave_length:
		var tip: Vector2 = _from + side * _gap + _way * far
		if far > _front():
			for turn: float in [0.75, -0.75]:
				AttackPaint.ray(canvas, tip, tip - _way.rotated(PI * turn) * 9.0, SAFE)
		far += 26.0


func paint_air(canvas: CanvasItem) -> void:
	if _struck < 0.0 or _front() > _rules.wave_length:
		return
	var side: Vector2 = _way.orthogonal()
	for part: Vector2 in _parts():
		var count: int = maxi(2, roundi((part.y - part.x) / 11.0))
		for row: int in 3: # the crest in front, foam behind
			for i: int in count:
				var beside: float = lerpf(part.x + 5.0, part.y - 5.0, (i + 0.5 * (row % 2)) / (count - 0.5))
				var high: float = (11.0 - 4.0 * row) * (0.6 + 0.4 * sin(_struck * 13.0 + i * 0.9))
				var picture: EffectPicture = _look.hit if row == 0 else _look.trail
				picture.paint(canvas, _from + _way * (_front() - 3.0 - row * 9.0) + side * beside - Vector2(0, high), picture.frame_at(fmod(_struck + i * 0.07, 0.3), _way), Color(1.0, 1.0, 1.0, 1.0 - 0.28 * row))


## How far it has come.
func _front() -> float:
	return maxf(0.0, _struck) * _rules.wave_speed


## Left and right of the gap, as distances beside the middle.
func _parts() -> Array[Vector2]:
	return [Vector2(-_rules.wave_half_width, _gap - _rules.wave_gap_half), Vector2(_gap + _rules.wave_gap_half, _rules.wave_half_width)]


func _is_in_wave(point: Vector2) -> bool:
	var beside: float = (point - _from).dot(_way.orthogonal())
	return absf(beside) < _rules.wave_half_width and absf(beside - _gap) > _rules.wave_gap_half


func _is_blocked_at(beside: float) -> bool:
	return _boss.world.is_blocked(_boss.goal + _way.orthogonal() * beside, _boss.species.blocked_by)
