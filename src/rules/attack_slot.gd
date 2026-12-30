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
## Its values with the items of the leader, null without any. And what they were made for.
var _changed: AttackLevel
var _made_for: Array = []


func _init(learned: AttackData, belongs_to: SpeciesData = null) -> void:
	attack = learned
	helper = belongs_to


func values() -> AttackLevel:
	return _changed if _changed else attack.levels[level - 1]


## How much larger than usual it is because of the items.
func large() -> float:
	return _changed.size / attack.levels[level - 1].size if _changed else 1.0


## Larger, longer on the ground, or one more of those that come several at a time.
func change(size: float, stay: float, count: int) -> void:
	if size == 0.0 and stay == 0.0 and count == 0:
		_changed = null
		return
	var wanted: Array = [level, size, stay, count]
	if _changed and _made_for == wanted:
		return
	_made_for = wanted
	_changed = attack.levels[level - 1].duplicate()
	_changed.size *= 1.0 + size
	if attack.form == AttackData.Form.POOL:
		_changed.time *= 1.0 + stay
	if attack.show:
		_changed.power *= attack.show.worth_of(count)
	elif _changed.count > 1:
		_changed.count += count


## Whole points of damage for a hit that is worth `exact`. What is cut off is added to the next hit, so that rounding changes
## nothing about how strong the attack is.
func whole(exact: float) -> int:
	_rest += exact
	var amount: int = maxi(1, floori(_rest))
	_rest = maxf(0.0, _rest - amount)
	return amount


func is_complete() -> bool:
	return level >= attack.levels.size()
