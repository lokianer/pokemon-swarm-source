class_name Director
extends RefCounted
## Keeps a round exciting for everybody: whoever loses little gets tougher enemies, whoever loses much gets weaker ones.
## It never changes how many come, because more enemies also mean more experience. What it has learned stays for the next round.

## 1 is as designed, 2 is twice as hard.
var factor: float

var _data: RoundData


## 0 if nothing is known about the player yet.
func _init(remembered: float, data: RoundData) -> void:
	_data = data
	factor = clampf(remembered if remembered > 0.0 else data.director_first, data.director_least, data.director_most)


## `lost` is the share of its full health that the leader has lost in a wave. Healing does not make it less.
func after_wave(lost: float) -> void:
	var i: int = 0
	while i < _data.director_limits.size() and lost >= _data.director_limits[i]:
		i += 1
	factor = clampf(factor * _data.director_steps[i], _data.director_least, _data.director_most)


## Factor for the health of enemies.
func toughness() -> float:
	return pow(factor, _data.director_on_health)


## Factor for what a hit costs the leader.
func touch() -> float:
	return pow(factor, _data.director_on_touch)
