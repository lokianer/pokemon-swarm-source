class_name LegendBook
extends RefCounted
## What has to be done before a legend shows up as a boss. Those that are not here want enough Pokémon of their type beaten.

## Those from the same generation have to be owned, those from an earlier one have to lead a round.
const _NEEDS: Dictionary[int, Array] = {
	150: [144, 145, 146],
	249: [144, 145, 146],
	250: [243, 244, 245],
	384: [382, 383],
	486: [377, 378, 379],
	487: [483, 484],
	491: [488],
	493: [483, 484, 487],
	645: [641, 642],
	646: [643, 644],
	647: [638, 639, 640],
	718: [716, 717],
	800: [791, 792],
	890: [888, 889],
	898: [896, 897],
	1007: [1001, 1002, 1003, 1004],
	1008: [1001, 1002, 1003, 1004],
	1017: [1014, 1015, 1016],
	1024: [1007, 1008],
}


static func needs(number: int) -> Array[int]:
	var found: Array[int] = []
	found.assign(_NEEDS.get(number, []) as Array)
	return found


static func all() -> Array[int]:
	return _NEEDS.keys()
