class_name ShelterMove
extends BossMove
## Everything around the leader is going to burst, only a few small places stay whole. The boss leaps into the middle to do it.

var _middle: Vector2
var _shelters: PackedVector2Array = []


func reach() -> float:
	return 150.0


## At least one place has to be there that the leader can walk to.
func is_open() -> bool:
	return not _find(_boss.goal).is_empty()


func begin() -> float:
	super()
	_choose_side()
	_middle = _boss.goal
	_shelters = _find(_middle)
	return _rules.shelter_warning


func strike() -> float:
	super()
	tremor = _rules.stomp_tremor
	return _rules.shelter_rest


func sway(delta: float) -> Vector2:
	if not is_away():
		return _orbit(_rules.shelter_pace)
	return (_middle - _boss.position) / maxf((_rules.shelter_warning - _shown) * haste, delta)


func looks() -> Vector2:
	return _middle - _boss.position if is_away() else super()


func height() -> float:
	return _rules.leap_height * sin(PI * clampf(1.0 - (_rules.shelter_warning - _shown) / _rules.shelter_leap, 0.0, 1.0)) if is_away() else 0.0


func is_away() -> bool:
	return _struck < 0.0 and _shown > _rules.shelter_warning - _rules.shelter_leap


func threatens(point: Vector2) -> bool:
	if _struck >= _rules.hurts_for or point.distance_to(_middle) > _rules.shelter_reach:
		return false
	for at: Vector2 in _shelters:
		if point.distance_to(at) < _rules.shelter_radius:
			return false
	return true


func hits(point: Vector2) -> bool:
	return _hurts(_struck) and threatens(point)


func places() -> PackedVector2Array:
	return [_middle]


func paint_ground(canvas: CanvasItem) -> void:
	if _struck >= 0.0:
		return
	var near: float = clampf(_shown / _rules.shelter_warning, 0.0, 1.0)
	var color: Color = WARN.lerp(NOW, near)
	var middle: Vector2 = _middle.round()
	_fill(canvas, Color(color, 0.1 + 0.24 * near * near))
	AttackPaint.ring(canvas, middle, _rules.shelter_reach + 1.0, _EDGE)
	AttackPaint.ring(canvas, middle, _rules.shelter_reach, color)
	AttackPaint.ring(canvas, middle, maxf(3.0, _rules.shelter_reach * (1.0 - near)), Color(color, 0.7), 2)
	for at: Vector2 in _shelters:
		var wide: float = _rules.shelter_radius + 1.5 * sin(_shown * 8.0)
		canvas.draw_circle(at.round(), wide - 1.0, Color(SAFE, 0.3))
		AttackPaint.ring(canvas, at.round(), wide + 1.0, _EDGE)
		AttackPaint.ring(canvas, at.round(), wide, SAFE)
		AttackPaint.ring(canvas, at.round(), wide - 1.0, SAFE)


func paint_air(canvas: CanvasItem) -> void:
	if _struck < 0.0:
		return
	var share: float = clampf(_struck / _rules.shelter_rest, 0.0, 1.0)
	if share < 0.3:
		_fill(canvas, Color(_look.light, 0.34 * (1.0 - share / 0.3)))
	var apart: float = 24.0
	var rows: int = ceili(_rules.shelter_reach / apart)
	for x: int in range(-rows, rows + 1):
		for y: int in range(-rows, rows + 1):
			var at: Vector2 = _middle + Vector2(x + 0.35 * AttackPaint.swing(x, y), y + 0.35 * AttackPaint.swing(y, x, 1)) * apart
			if at.distance_to(_middle) > _rules.shelter_reach - 8.0 or _is_sheltered(at, 8.0):
				continue
			var late: float = clampf(share * 1.5 - 0.5 * at.distance_to(_middle) / _rules.shelter_reach, 0.0, 1.0) # from the middle outwards
			_look.hit.paint(canvas, at - Vector2(0, 16.0 * sin(PI * late)), _look.hit.frame_after(late), Color(1.0, 1.0, 1.0, 1.0 - late * late))
	for at: Vector2 in _shelters:
		AttackPaint.ring(canvas, at.round(), _rules.shelter_radius, Color(SAFE, 1.0 - share))


func _is_sheltered(point: Vector2, more: float) -> bool:
	for at: Vector2 in _shelters:
		if point.distance_to(at) < _rules.shelter_radius + more:
			return true
	return false


## All but the places that stay whole, in thin rows.
func _fill(canvas: CanvasItem, color: Color) -> void:
	const ROW: float = 2.0
	var reach_: float = _rules.shelter_reach
	var middle: Vector2 = _middle.round()
	var y: float = -reach_
	while y < reach_:
		var wide: float = sqrt(maxf(0.0, reach_ * reach_ - (y + ROW * 0.5) * (y + ROW * 0.5)))
		var from: float = -wide
		var holes: Array[Vector2] = []
		for at: Vector2 in _shelters:
			var beside: Vector2 = at.round() - middle
			var high: float = y + ROW * 0.5 - beside.y
			if absf(high) < _rules.shelter_radius:
				var half: float = sqrt(_rules.shelter_radius * _rules.shelter_radius - high * high)
				holes.append(Vector2(beside.x - half, beside.x + half))
		holes.sort()
		for hole: Vector2 in holes:
			if hole.x > from:
				canvas.draw_rect(Rect2(middle + Vector2(from, y), Vector2(hole.x - from, ROW)), color)
			from = maxf(from, hole.y)
		if wide > from:
			canvas.draw_rect(Rect2(middle + Vector2(from, y), Vector2(wide - from, ROW)), color)
		y += ROW


## Places around somebody with a free way to them, far apart from each other.
func _find(around: Vector2) -> PackedVector2Array:
	var found: PackedVector2Array = []
	var turn: float = (around - _boss.position).angle() + 0.5
	for i: int in 9:
		var way: Vector2 = Vector2.from_angle(turn + TAU * i / 9.0)
		var at: Vector2 = around + way * _rules.shelter_beside
		if found.size() < _rules.shelter_count and _boss.world.free_way(around, way, _rules.shelter_beside, Swarm.HALF, _boss.species.blocked_by) >= _rules.shelter_beside - 1.0:
			var is_alone: bool = true
			for other: Vector2 in found:
				is_alone = is_alone and at.distance_to(other) > _rules.shelter_radius * 2.0 + 24.0
			if is_alone:
				found.append(at)
	return found
