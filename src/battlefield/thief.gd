class_name Thief
extends Enemy
## Somebody of Team Rocket: runs to the experience on the ground and does not care about the leader. The RocketRaid says where to go.

var goal: Vector2 = Vector2.ZERO
var is_fleeing: bool = false
## Points it has taken.
var loot: int = 0
var detour: Detour = Detour.new()

var _way: Vector2 = Vector2.ZERO


func steer(_to_leader: Vector2, _distance: float, _delta: float) -> Vector2:
	var gap: Vector2 = goal - position
	_way = gap.normalized() if gap.length() > 2.0 else Vector2.ZERO
	return _way * species.speed * (1.35 if is_fleeing else 1.1)


## It looks where it goes, not at the leader.
func walk(way: Vector2) -> void:
	super(_way * way.length())
