class_name FusionBook
extends RefCounted
## What fused attacks are called: one name for each pair of types, whichever of them comes first. The list is made by hand.

const _DATA: String = "res://data/attacks/fusions.json"

static var _names: Dictionary = {}


static func title(first: PokeType.Kind, second: PokeType.Kind) -> String:
	if _names.is_empty():
		_names = JSON.parse_string(FileAccess.get_file_as_string(_DATA))
	return (_names[pair(first, second)] as Array)[1 if Say.is_english else 0]


## "ELECTRIC+STEEL", whichever of them comes first.
static func pair(first: PokeType.Kind, second: PokeType.Kind) -> String:
	var both: Array[String] = [PokeType.Kind.keys()[first], PokeType.Kind.keys()[second]]
	both.sort()
	return "+".join(both)
