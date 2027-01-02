class_name HopMove
extends LeapMove
## Leaps three times in a row, each time to where the leader is then.

var _left: int = 0


func _init(boss: Boss) -> void:
	super(boss)
	_radius = _rules.hop_radius
	power = _rules.many_power


func strike() -> float:
	_left = _rules.hop_count - 1
	super()
	return (_flight() + _rules.hop_rest) * _left + _flight() + _rules.leap_rest


func step(delta: float) -> void:
	super(delta)
	if _left > 0 and _struck >= _flight() + _rules.hop_rest:
		_left -= 1
		_struck = 0.0
		_shown = _rules.leap_warning
		_place = _boss.goal


## Never so short that nobody can walk away.
func _flight() -> float:
	return maxf(_rules.hop_shortest, _rules.hop_time * haste)
