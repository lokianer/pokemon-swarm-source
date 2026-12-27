class_name Progress
extends RefCounted
## Level and experience points of the leader. At the highest level a full bar still brings a card, but no further level.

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
	return points >= needed()


func is_at_the_top() -> bool:
	return level >= _data.highest_level


## Uses up a full bar and goes up one level, except at the top. Call it again until it says no.
func rise() -> bool:
	if not can_rise():
		return false
	points -= needed()
	if not is_at_the_top():
		level += 1
	return true


## Nothing is left to choose at the top: the bar stays as good as full, and the next point asks again.
func wait_at_the_top() -> void:
	points = needed() - 1
