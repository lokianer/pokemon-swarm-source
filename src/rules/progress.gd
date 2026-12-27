class_name Progress
extends RefCounted
## Level and experience points of the leader.

var level: int
var points: int = 0

var _data: RoundData


func _init(data: RoundData) -> void:
	_data = data
	level = data.start_level


## Points that lead from this level to the next.
func needed() -> int:
	return _data.points_for(level)


func add(amount: int) -> void:
	points += amount


func can_rise() -> bool:
	return points >= needed() and level < _data.highest_level


## Goes up one level if there are enough points. Call it again until it says no.
func rise() -> bool:
	if not can_rise():
		return false
	points -= needed()
	level += 1
	return true
