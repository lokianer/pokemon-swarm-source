class_name FossilBook
extends RefCounted
## Fossils lie in arenas of the type rock now and then. Each is the egg of one family.

const _FAMILIES: Array[int] = [138, 140, 142, 345, 347, 408, 410, 564, 566, 696, 698, 880, 881, 882, 883]


## First stages, by number.
static func all() -> Array[int]:
	return _FAMILIES


static func picture(number: int) -> Texture2D:
	return load("res://assets/items/fossil_%d.png" % number)
