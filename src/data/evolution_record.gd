class_name EvolutionRecord
extends RefCounted
## One way a kind of Pokémon evolves in the games.

enum Kind { LEVEL, STONE, TRADE, FRIENDSHIP, ITEM, MOVE, PLACE, BATTLE, STEPS, PARTY, SPLIT, BEAUTY, COLLECT, CANDY, OTHER }

## National number of the next stage.
var into: int = 0
var kind: Kind = Kind.LEVEL
## 0 for everything that does not depend on the level.
var level: int = 0
## English name of a stone or another thing it takes: "fire_stone". Often empty.
var item: String = ""
## Leads to a regional form, although it is none itself: Pikachu becomes Alola-Raichu. In the games the region decides, here a
## souvenir from there.
var regional: bool = false


func _init(data: Dictionary) -> void:
	into = int(data["into"] as float)
	kind = Kind[(data["kind"] as String).to_upper()]
	level = int(data["level"] as float) if data["level"] != null else 0
	item = data["item"] if data["item"] != null else ""
	regional = data["regional"]
