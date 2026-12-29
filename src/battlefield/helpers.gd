class_name Helpers
extends Node2D
## Up to two Pokémon from the collection that walk along behind the leader.

signal changed

const _HELPER: PackedScene = preload("res://src/battlefield/helper.tscn")
const _TURN: float = 3.0 # how quickly their places swing round when the leader turns
## Where they walk: pixels behind the leader and to the side. The third place is for rounds that were saved before there were only two.
const _PLACES: Array[Vector2] = [Vector2(24, 13), Vector2(24, -13), Vector2(38, 0)]

var present: Array[Helper] = []
## National numbers of those that can still come, who is new comes first.
var waiting: Array[int] = []
## Those of them that are shiny.
var shiny: Array[int] = []

## Factor on their attacks, from an item of the leader.
var power: float = 1.0:
	set(next):
		power = next
		for helper: Helper in present:
			helper.slot.sheet.power = next

var _attacks: Attacks
var _share: float = 0.5
var _back: Vector2 = Vector2.UP


## Everybody goes home, and these ones wait to be asked.
func setup(attacks: Attacks, numbers: Array[int], share: float, shiny_ones: Array[int] = []) -> void:
	_attacks = attacks
	_share = share
	waiting = numbers.duplicate()
	shiny = shiny_ones
	for helper: Helper in present:
		helper.queue_free()
	present.clear()
	power = 1.0
	_attacks.guests.clear()


func add(number: int, leader: Player, level: int, trained: int = 1) -> void:
	waiting.erase(number)
	var helper: Helper = _HELPER.instantiate()
	add_child(helper)
	helper.join(SpeciesData.of(number, number in shiny), _place(leader, present.size()), level, _share)
	helper.slot.level = clampi(trained, 1, helper.slot.attack.levels.size())
	helper.slot.sheet.power = power
	present.append(helper)
	_attacks.guests.append(helper.slot)
	changed.emit()


func strengthen(slot: AttackSlot) -> void:
	slot.level = mini(slot.level + 1, slot.attack.levels.size())
	changed.emit()


func step(delta: float, leader: Player, level: int) -> void:
	if present.is_empty():
		return
	if leader.move != Vector2.ZERO:
		_back = _back.slerp(-leader.move.normalized(), minf(1.0, _TURN * delta)).normalized()
	for i: int in present.size():
		present[i].slot.sheet.level = level
		present[i].step(delta, _place(leader, i))


## All of them stand next to the leader at once: in a new arena.
func gather(leader: Player) -> void:
	for i: int in present.size():
		present[i].position = _place(leader, i)
		present[i].reset_physics_interpolation()


func _place(leader: Player, i: int) -> Vector2:
	return leader.position + _back * _PLACES[i].x + _back.orthogonal() * _PLACES[i].y
