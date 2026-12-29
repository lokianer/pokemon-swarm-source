class_name LeapMove
extends BossMove
## Leaps, or disappears if it is a ghost or thinks a lot, and comes down where the leader was.

const _CROUCH: float = 0.25 # seconds at the end of the warning
const _FADE: float = 0.3 # share of the way in which somebody disappears

var _place: Vector2
var _fades: bool = false


func _init(boss: Boss) -> void:
	super(boss)
	_fades = not PokeType.Kind.FLYING in boss.species.types


func reach() -> float:
	return 190.0


func begin() -> float:
	super()
	_place = _boss.goal
	return _rules.leap_warning


func strike() -> float:
	super()
	return _flight() + _rules.leap_rest


func step(delta: float) -> void:
	var was_away: bool = is_away()
	super(delta)
	if _struck < 0.0:
		_place = _boss.goal
	elif was_away and not is_away() and not _fades:
		tremor = _rules.leap_tremor


func speed(delta: float) -> Vector2:
	var left: float = _flight() - _struck
	return (_place - _boss.position) / maxf(left, delta) if left > 0.0 else Vector2.ZERO


func looks() -> Vector2:
	return _place - _boss.position


func height() -> float:
	if _struck < 0.0:
		return -2.0 if _shown > _rules.leap_warning - _CROUCH else 0.0
	return _rules.leap_height * sin(PI * _way()) if is_away() and not _fades else 0.0


func alpha() -> float:
	if not _fades or not is_away():
		return 1.0
	return clampf(maxf(1.0 - _way() / _FADE, (_way() - 1.0 + _FADE) / _FADE), 0.0, 1.0)


func is_away() -> bool:
	return _struck >= 0.0 and _struck < _flight()


func threatens(point: Vector2) -> bool:
	return _struck < _flight() + _rules.hurts_for and point.distance_to(_place) <= _rules.leap_radius


func hits(point: Vector2) -> bool:
	return _hurts(_struck - _flight()) and threatens(point)


func places() -> PackedVector2Array:
	return _around(_place, _rules.leap_radius * 0.7)


func paint_ground(canvas: CanvasItem) -> void:
	if _struck < _flight():
		_paint_place(canvas, _place, _rules.leap_radius, clampf((_shown - _rules.leap_warning) / _flight(), 0.0, 1.0))


func paint_air(canvas: CanvasItem) -> void:
	if _struck >= _flight():
		_paint_burst(canvas, _place, _rules.leap_radius, clampf((_struck - _flight()) / _rules.leap_rest, 0.0, 1.0))
	elif _fades and is_away():
		for i: int in 10:
			var way: Vector2 = Vector2.from_angle(TAU * i / 10.0 + _struck * 5.0)
			var close: float = 26.0 * absf(1.0 - 2.0 * _way())
			_look.trail.paint(canvas, _boss.middle() + way * (6.0 + close), _look.trail.frame_at(_struck + i * 0.07))


## 0 where it leaps, 1 where it lands.
func _way() -> float:
	return clampf(_struck / _flight(), 0.0, 1.0)


## The place is fixed when it leaps, so this is the real warning.
func _flight() -> float:
	return _rules.leap_time * haste
