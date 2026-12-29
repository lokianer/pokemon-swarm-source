class_name BlastMove
extends BossMove
## Gathers strength for a long time, then everything around it bursts. Whoever is strong enough breaks it off before.

const _BAR: Vector2 = Vector2(44, 5)
const _MOTES: int = 14


func _init(boss: Boss) -> void:
	super(boss)
	power = _rules.blast_power


func begin() -> float:
	super()
	return _rules.blast_warning


func strike() -> float:
	super()
	tremor = _rules.blast_tremor
	return _rules.blast_time


func threatens(point: Vector2) -> bool:
	return _struck < _rules.hurts_for and point.distance_to(_boss.position) <= _rules.blast_radius


func hits(point: Vector2) -> bool:
	return _hurts(_struck) and threatens(point)


func places() -> PackedVector2Array:
	return _around(_boss.position, _rules.blast_radius * 0.6)


func paint_ground(canvas: CanvasItem) -> void:
	if _struck < 0.0:
		_paint_place(canvas, _boss.position, _rules.blast_radius, clampf(_shown / _rules.blast_warning, 0.0, 1.0))


func paint_air(canvas: CanvasItem) -> void:
	if _struck >= 0.0:
		var share_of_time: float = clampf(_struck / _rules.blast_time, 0.0, 1.0)
		for far: float in [0.4, 0.7, 1.0]:
			_paint_burst(canvas, _boss.position, _rules.blast_radius * far, share_of_time)
		return
	for i: int in _MOTES: # everything runs towards it
		var left: float = 1.0 - fposmod(_shown * 0.9 + float(i) / _MOTES, 1.0)
		_look.trail.paint(canvas, _boss.middle() + Vector2.from_angle(i * 2.4) * (8.0 + 62.0 * left), _look.trail.frame_at(_shown + i * 0.07), Color(1.0, 1.0, 1.0, 1.0 - left))
	var corner: Vector2 = (_boss.position - Vector2(_BAR.x * 0.5, 2.0 * _boss.species.middle + 16.0)).round()
	canvas.draw_rect(Rect2(corner - Vector2.ONE, _BAR + Vector2(2, 2)), Color(0.06, 0.04, 0.06, 0.9))
	canvas.draw_rect(Rect2(corner, Vector2(roundf(_BAR.x * (1.0 - _boss.broken())), _BAR.y)), NOW if _shown > _rules.blast_warning * 0.7 else WARN)
