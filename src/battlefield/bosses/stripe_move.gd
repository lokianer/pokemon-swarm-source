class_name StripeMove
extends BossMove
## The ground is divided into stripes. Every second one strikes, then the others, then the first ones again. Safe is where it has just struck.

const _BURST: float = 0.34

var _middle: Vector2
var _way: Vector2 = Vector2.RIGHT


func _init(boss: Boss) -> void:
	super(boss)
	power = _rules.many_power


func reach() -> float:
	return 150.0


func begin() -> float:
	super()
	_choose_side()
	_middle = _boss.goal
	_way = (_boss.goal - _boss.position).normalized() if _boss.goal != _boss.position else Vector2.DOWN
	return _rules.stripe_warning


func strike() -> float:
	super()
	return _rules.stripe_beat * (_rules.stripe_beats - 1) + _BURST


func sway(_delta: float) -> Vector2:
	return _orbit(_rules.stripe_pace)


func speed(_delta: float) -> Vector2:
	return _orbit(_rules.stripe_pace)


func threatens(point: Vector2) -> bool:
	var stripe: int = _stripe_of(point)
	var beat: int = _next_beat()
	return stripe >= 0 and beat < _rules.stripe_beats and stripe % 2 == beat % 2


func hits(point: Vector2) -> bool:
	return threatens(point) and _hurts(_since(_next_beat()))


func places() -> PackedVector2Array:
	var side: Vector2 = _way.orthogonal() * _rules.stripe_width
	return [_middle + _way * 50.0, _middle - _way * 50.0, _middle + side * 2.0, _middle - side * 2.0]


func paint_ground(canvas: CanvasItem) -> void:
	var beat: int = _next_beat()
	if beat >= _rules.stripe_beats:
		return
	var near: float = clampf(1.0 + _since(beat) / (_rules.stripe_warning if beat == 0 else _rules.stripe_beat), 0.0, 1.0)
	var color: Color = WARN.lerp(NOW, near)
	for i: int in _rules.stripe_count:
		var corners: PackedVector2Array = _corners(i)
		if i % 2 == beat % 2:
			canvas.draw_colored_polygon(corners, Color(color, 0.13 + 0.24 * near * near))
			for k: int in 4:
				AttackPaint.ray(canvas, corners[k], corners[(k + 1) % 4], color)
		elif beat + 1 < _rules.stripe_beats: # its turn comes next
			for k: int in [0, 2] as Array[int]:
				canvas.draw_dashed_line(corners[k], corners[k + 1], Color(WARN, 0.35), 1.0, 5.0)


func paint_air(canvas: CanvasItem) -> void:
	for beat: int in _rules.stripe_beats:
		var since: float = _since(beat)
		if since < 0.0 or since >= _BURST:
			continue
		var share: float = since / _BURST
		for i: int in _rules.stripe_count:
			if i % 2 != beat % 2:
				continue
			var corners: PackedVector2Array = _corners(i)
			if share < 0.35:
				canvas.draw_colored_polygon(corners, Color(_look.light, 0.55 * (1.0 - share / 0.35)))
			var count: int = floori(_rules.stripe_length * 2.0 / 22.0)
			for k: int in count:
				var at: Vector2 = corners[0].lerp(corners[1], (k + 0.5) / count) + (corners[3] - corners[0]) * (0.5 + 0.24 * AttackPaint.swing(k, i, beat))
				_look.hit.paint(canvas, at - Vector2(0, 10.0 * sin(PI * share)), _look.hit.frame_after(share), Color(1.0, 1.0, 1.0, 1.0 - share * share))


func _corners(stripe: int) -> PackedVector2Array:
	var wide: float = _rules.stripe_width
	var side: Vector2 = _way.orthogonal()
	var begins: Vector2 = _middle + side * wide * (stripe - _rules.stripe_count * 0.5)
	var long: Vector2 = _way * _rules.stripe_length
	return [begins - long, begins + long, begins + long + side * wide, begins - long + side * wide]


## -1 for beside all of them.
func _stripe_of(point: Vector2) -> int:
	var gap: Vector2 = point - _middle
	var stripe: int = floori(gap.dot(_way.orthogonal()) / _rules.stripe_width + _rules.stripe_count * 0.5)
	return stripe if absf(gap.dot(_way)) < _rules.stripe_length and stripe >= 0 and stripe < _rules.stripe_count else -1


## The one that is striking or comes next.
func _next_beat() -> int:
	return maxi(0, ceili((_shown - _rules.stripe_warning - _rules.hurts_for) / _rules.stripe_beat))


func _since(beat: int) -> float:
	return _shown - _rules.stripe_warning - _rules.stripe_beat * beat
