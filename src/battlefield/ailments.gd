class_name Ailments
extends RefCounted
## What attacks do besides the damage: burning, freezing and so on. How long and how much is in data/attacks/rules.tres,
## what somebody who is held or slowed does is up to Enemy.pace().

const _MOST: int = 60 # who suffer from fire or poison at the same time
const _COLORS: Dictionary[MoveExtra.Kind, Color] = {
	MoveExtra.Kind.BURN: Color("ffb08a"),
	MoveExtra.Kind.POISON: Color("d8a0ff"),
	MoveExtra.Kind.FREEZE: Color("9ad8ff"),
	MoveExtra.Kind.PARALYSIS: Color("fff08a"),
	MoveExtra.Kind.SLEEP: Color("a8a8d0"),
	MoveExtra.Kind.CONFUSION: Color("ffc0e8"),
	MoveExtra.Kind.SOFT: Color("d8b8a0"),
}


class Sickness:
	extends RefCounted
	var enemy: Enemy
	## Of the enemy when it began: the same object comes back as somebody else.
	var number: int = 0
	var slot: AttackSlot
	var amount: float = 0.0
	var rest: float = 0.5
	var wait: float = 0.0
	var ticks: int = 0


var _sick: Array[Sickness] = []
var _spare: Array[Sickness] = []
var _field: Attacks
var _rules: AttackRules = AttackBook.rules()


func _init(field: Attacks) -> void:
	_field = field


## `amount` is the damage of the hit that brought it. Without a slot it comes from the leader itself, not from an attack.
func afflict(kind: MoveExtra.Kind, enemy: Enemy, amount: int, slot: AttackSlot) -> void:
	var weight: float = enemy.lightness() # nothing holds a boss
	var held: float = _rules.held_for.get(kind, 0.0) * weight
	var slowed: float = _rules.slowed_for.get(kind, 0.0) * weight
	var softened: float = _rules.softened_for if kind == MoveExtra.Kind.SOFT else 0.0
	var sick: float = 0.0
	if kind == MoveExtra.Kind.BURN or kind == MoveExtra.Kind.POISON:
		sick = _rules.sick_every * _rules.sick_ticks
		_begin(enemy, amount * _rules.sick_share, slot)
	if held + slowed + softened + sick > 0.0:
		enemy.suffer(held, slowed, softened, sick, _COLORS.get(kind, Color.WHITE))
		enemy.in_ice = enemy.in_ice or kind == MoveExtra.Kind.FREEZE


func step(delta: float) -> void:
	for i: int in range(_sick.size() - 1, -1, -1):
		var one: Sickness = _sick[i]
		var is_there: bool = one.enemy.alive and one.enemy.number == one.number
		one.wait -= delta
		if is_there and one.wait <= 0.0:
			one.wait += _rules.sick_every
			one.ticks -= 1
			one.rest += one.amount
			var amount: int = floori(one.rest)
			one.rest -= amount
			if amount > 0:
				if one.slot:
					_field.struck.emit(one.enemy, one.slot, amount)
				_field.swarm.hurt(one.enemy, amount, Vector2.ZERO)
		if not is_there or one.ticks <= 0:
			_sick.remove_at(i)
			one.slot = null
			_spare.append(one)


func count() -> int:
	return _sick.size()


func clear() -> void:
	_sick.clear()


## Again before it is over: it begins anew, and the stronger one counts.
func _begin(enemy: Enemy, amount: float, slot: AttackSlot) -> void:
	var found: Sickness = null
	for one: Sickness in _sick:
		if one.enemy == enemy and one.number == enemy.number:
			found = one
			break
	if found == null:
		if _sick.size() >= _MOST:
			return
		found = _spare.pop_back() if not _spare.is_empty() else Sickness.new()
		found.enemy = enemy
		found.number = enemy.number
		found.amount = 0.0
		found.rest = 0.5
		found.wait = _rules.sick_every
		_sick.append(found)
	found.slot = slot
	found.amount = maxf(found.amount, amount)
	found.ticks = _rules.sick_ticks
