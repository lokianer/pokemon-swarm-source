class_name LearnedMove
extends RefCounted
## A move and the level a kind of Pokémon learns it at.

## 1: knows it from the start, 0: learns it when it evolves.
var level: int = 1
var move: MoveRecord


func _init(at_level: int, learned: MoveRecord) -> void:
	level = at_level
	move = learned
