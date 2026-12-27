class_name AttackSlot
extends RefCounted
## An attack that has been learned, with its level and the time until it is used again.

var attack: AttackData
var level: int = 1
var wait: float = 0.0
## Who uses it and with which values. Null is the leader.
var user: Walker
var sheet: StatSheet
## The kind of the helper it belongs to, null for the leader.
var helper: SpeciesData
## Factor on its damage.
var share: float = 1.0

var _rest: float = 0.5


func _init(learned: AttackData, belongs_to: SpeciesData = null) -> void:
	attack = learned
	helper = belongs_to


func values() -> AttackLevel:
	return attack.levels[level - 1]


## Whole points of damage for a hit that is worth `exact`. What is cut off is added to the next hit, so that rounding changes
## nothing about how strong the attack is.
func whole(exact: float) -> int:
	_rest += exact
	var amount: int = maxi(1, floori(_rest))
	_rest = maxf(0.0, _rest - amount)
	return amount


func is_complete() -> bool:
	return level >= attack.levels.size()
