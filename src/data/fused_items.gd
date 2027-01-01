class_name FusedItems
extends RefCounted
## Which items can become one, for everybody who only shows it. The recipes are in data/items/fused/ and belong to RoundData.


static func all() -> Array[StatUpgrade]:
	return (load("res://data/round.tres") as RoundData).fusions


## The items with which this one can be fused.
static func partners(item: StatUpgrade) -> Array[StatUpgrade]:
	var found: Array[StatUpgrade] = []
	for fused: StatUpgrade in all():
		if fused.first == item:
			found.append(fused.second)
		elif fused.second == item:
			found.append(fused.first)
	return found


## "Überreste + Seegesang."
static func origin(fused: StatUpgrade) -> String:
	return "%s + %s." % [fused.first.title, fused.second.title]
