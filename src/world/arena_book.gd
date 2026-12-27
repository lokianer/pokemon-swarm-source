class_name ArenaBook
extends RefCounted
## All arenas there are: one file for each in data/arenas.

const _FOLDER: String = "res://data/arenas/"

static var _arenas: Array[ArenaData] = []


## In the order of the types, then by name. As a StringName the order would be another one at every start.
static func all() -> Array[ArenaData]:
	if _arenas.is_empty():
		for file: String in ResourceLoader.list_directory(_FOLDER):
			if file.ends_with(".tres"):
				_arenas.append(load(_FOLDER + file) as ArenaData)
		_arenas.sort_custom(func(a: ArenaData, b: ArenaData) -> bool: return a.main_type < b.main_type if a.main_type != b.main_type else String(a.id) < String(b.id))
	return _arenas


static func of_type(type: PokeType.Kind) -> Array[ArenaData]:
	return all().filter(func(arena: ArenaData) -> bool: return arena.main_type == type)


## Null if there is none with this name.
static func find(id: StringName) -> ArenaData:
	for arena: ArenaData in all():
		if arena.id == id:
			return arena
	return null


## The arena that belongs to the number of a world.
static func pick(world_seed: int) -> ArenaData:
	return all()[absi(hash(Vector2i(world_seed, 311))) % all().size()]
