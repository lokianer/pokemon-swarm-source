class_name ArenaTable
extends RefCounted
## The arenas of the ArenaBook as the collection sees them: which types come from there and how often, and who is at home there.


class Arena:
	extends RefCounted
	var id: StringName = &""
	var title: String:
		get:
			return ArenaBook.find(id).title
	## The main type, then all others, the most frequent first. The second one is the ground beside the main ground.
	var types: Array[PokeType.Kind] = []
	## How often each type appears, all together 1. A guess, see GrowthRules.first_ground.
	var shares: Dictionary[PokeType.Kind, float] = {}


	func _init(data: ArenaData) -> void:
		id = data.id
		shares[data.main_type] = 0.0
		var sizes: PackedFloat32Array = _sizes_of(data.grounds)
		for i: int in sizes.size():
			var whole: float = 0.0
			for type: PokeType.Kind in data.grounds[i].types:
				whole += data.grounds[i].types[type]
			for type: PokeType.Kind in data.grounds[i].types:
				shares[type] = shares.get(type, 0.0) + sizes[i] * data.grounds[i].types[type] / whole
		types.assign(shares.keys())
		types.sort_custom(func(a: PokeType.Kind, b: PokeType.Kind) -> bool:
			if (a == data.main_type) != (b == data.main_type):
				return a == data.main_type
			return shares[a] > shares[b] if shares[a] != shares[b] else a < b)


	## How much of the arena brings one of these types, 0 to 1.
	func share_of(wanted: Array[PokeType.Kind]) -> float:
		var sum: float = 0.0
		for type: PokeType.Kind in wanted:
			sum += shares.get(type, 0.0)
		return sum


	## One of these types is the main ground or the one beside it.
	func is_near(wanted: Array[PokeType.Kind]) -> bool:
		return types[0] in wanted or types.size() > 1 and types[1] in wanted


	static func _sizes_of(grounds: Array[GroundData]) -> PackedFloat32Array:
		var rules: GrowthRules = GrowthRules.values()
		var sizes: PackedFloat32Array = []
		var others: float = 0.0
		for i: int in grounds.size():
			sizes.append(1.0 / (i + 1) * (1.0 if grounds[i].way == GroundData.Way.FREE else rules.barred_ground))
			if i > 0:
				others += sizes[i]
		for i: int in range(1, sizes.size()):
			sizes[i] *= (1.0 - rules.first_ground) / others
		if not sizes.is_empty():
			sizes[0] = rules.first_ground if sizes.size() > 1 else 1.0
		return sizes


static var _arenas: Array[Arena] = []
static var _homes: Dictionary[Vector2i, Array] = {} # by number and generation


static func all() -> Array[Arena]:
	if _arenas.is_empty():
		for data: ArenaData in ArenaBook.all():
			_arenas.append(Arena.new(data))
	return _arenas


## Null if there is no such arena.
static func find(id: StringName) -> Arena:
	for arena: Arena in all():
		if arena.id == id:
			return arena
	return null


## An arena opens as soon as enough families of the open generations live on its main ground.
static func open_in(generation: int) -> Array[Arena]:
	var book: FamilyBook = FamilyBook.of(generation)
	return all().filter(func(arena: Arena) -> bool: return book.of_type(arena.types[0]).size() >= GrowthRules.values().families_for_main_ground)


## The open arenas where an egg or a legend is at home: on the main ground or the one beside it.
## Is there none yet, then where its ground can be found at all.
static func homes_of(number: int, generation: int) -> Array[Arena]:
	var key: Vector2i = Vector2i(number, generation)
	if not _homes.has(key):
		var grounds: Array[PokeType.Kind] = FamilyBook.of(generation).grounds_of(number)
		var open: Array[Arena] = open_in(generation)
		var found: Array[Arena] = open.filter(func(arena: Arena) -> bool: return arena.is_near(grounds))
		if found.is_empty():
			found = open.filter(func(arena: Arena) -> bool: return arena.share_of(grounds) > 0.0)
		_homes[key] = found if not found.is_empty() else open
	return _homes[key]
