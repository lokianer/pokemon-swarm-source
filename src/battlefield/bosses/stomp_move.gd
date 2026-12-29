class_name StompMove
extends BossMove
## Lifts off and drops on its belly. The ground around it shakes.

const _LIFT: float = 0.35 # seconds before
const _HIGH: float = 22.0
const _SLEEP: Texture2D = preload("res://assets/effects/sleep.png")


func reach() -> float:
	return _rules.stomp_radius * 0.8


func begin() -> float:
	super()
	return _rules.stomp_warning


func strike() -> float:
	super()
	tremor = _rules.stomp_tremor
	return _rules.stomp_time


func height() -> float:
	var left: float = _rules.stomp_warning - _shown
	return _HIGH * clampf(1.0 - left / _LIFT, 0.0, 1.0) if _struck < 0.0 else 0.0


func threatens(point: Vector2) -> bool:
	return _struck < _rules.hurts_for and point.distance_to(_boss.position) <= _rules.stomp_radius


func hits(point: Vector2) -> bool:
	return _hurts(_struck) and threatens(point)


func places() -> PackedVector2Array:
	return _around(_boss.position, _rules.stomp_radius * 0.6)


func tired_text() -> String:
	return Say.text("%s schläft!")


func paint_ground(canvas: CanvasItem) -> void:
	if _struck < 0.0:
		_paint_place(canvas, _boss.position, _rules.stomp_radius, clampf(_shown / _rules.stomp_warning, 0.0, 1.0))


func paint_air(canvas: CanvasItem) -> void:
	if _struck >= 0.0:
		_paint_burst(canvas, _boss.position, _rules.stomp_radius * 0.8, clampf(_struck / _rules.stomp_time, 0.0, 1.0))


func paint_tired(canvas: CanvasItem, time: float) -> void:
	var head: Vector2 = _boss.position + Vector2(18.0, -2.0 * _boss.species.middle - 8.0)
	canvas.draw_texture(_SLEEP, (head - Vector2(0, fmod(time, 1.0) * 10.0) - _SLEEP.get_size() * 0.5).round())
