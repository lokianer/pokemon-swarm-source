class_name Progress
extends RefCounted
## Level and experience points of the leader. The strength of its kind grows up to the highest level. Every level beyond brings a
## single point for one of its values, see StatSheet.points.

## Never above the highest one.
var level: int
## Levels beyond.
var beyond: int = 0
var points: int = 0

var _data: RoundData


func _init(data: RoundData) -> void:
	_data = data
	level = data.start_level


## Points that lead from this level to the next.
func needed() -> int:
	return _data.points_for(shown())


## What the player reads: 104.
func shown() -> int:
	return level + beyond


func add(amount: int) -> void:
	points += amount


func can_rise() -> bool:
	return points >= needed()


func is_at_the_top() -> bool:
	return level >= _data.highest_level


## Uses up a full bar and goes up one level. Call it again until it says no.
func rise() -> bool:
	if not can_rise():
		return false
	points -= needed()
	if is_at_the_top():
		beyond += 1
	else:
		level += 1
	return true

