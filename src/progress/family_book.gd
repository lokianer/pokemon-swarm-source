class_name FamilyBook
extends RefCounted
## Families as they are while only the generations up to one are open: FamilyBook.of(1) knows nothing of Pichu.

## How a species can be had.
enum Way {
	LATER, ## Its generation is not open yet.
	EGG,
	LEVEL, ## Evolves in a round at its level.
	THING, ## Evolves in a round with a thing from the nest.
	LEGEND, ## Has to be beaten as a boss.
	FRIENDSHIP, ## Evolves in a round after it has led often enough.
}

static var _books: Dictionary[int, FamilyBook] = {}

## The legend of the newest generation that shows up last, by its number.
var last_legend: int = 0
## First stages that come out of an egg, by number.
var eggs: PackedInt32Array = []

var _everybody: PackedInt32Array = []
var _first: PackedInt32Array = []
var _ways: Array[Way] = []
var _members: Dictionary[int, PackedInt32Array] = {}
var _by_type: Dictionary[PokeType.Kind, PackedInt32Array] = {}
var _strongest: Dictionary[PokeType.Kind, PackedInt32Array] = {}


func _init(generation: int) -> void:
	_first.resize(SpeciesBook.count() + 1)
	_ways.resize(_first.size())
	_everybody = SpeciesBook.numbers_up_to(generation)
	for number: int in _everybody:
		var first: int = SpeciesBook.record(number).first_stage(generation).number
		_first[number] = first
		_ways[number] = _find_way(number, first)
		if not _members.has(first):
			_members[first] = PackedInt32Array()
		_members[first].append(number)
		if _ways[number] == Way.EGG:
			eggs.append(number)
		elif _ways[number] == Way.LEGEND and SpeciesBook.generation_of(number) == generation:
			last_legend = number
	for type: PokeType.Kind in PokeType.Kind.values():
		_by_type[type] = _find_inhabitants(type)
	_find_strongest()


static func of(generation: int) -> FamilyBook:
	if not _books.has(generation):
		_books[generation] = FamilyBook.new(generation)
	return _books[generation]


static func exists(number: int) -> bool:
	return number >= 1 and number <= SpeciesBook.count()


## Legendary, mythical, ultra beast or paradox: they have no egg and wait as bosses.
static func is_legend(number: int) -> bool:
	var record: SpeciesRecord = SpeciesBook.record(number)
	return record.is_legendary or record.is_mythical or record.is_ultra_beast or record.is_paradox


func way_to(number: int) -> Way:
	return _ways[number] if number < _ways.size() else Way.LATER


func first_stage(number: int) -> int:
	return _first[number]


## The first stage and everybody who comes from it, by number.
func members(first: int) -> PackedInt32Array:
	return _members[first]


## Families that live on a ground of this type, by their first stage: who hatches with the type.
## If these are not enough for an arena, also who gets it by evolving, for example Jurob on ice.
func of_type(type: PokeType.Kind) -> PackedInt32Array:
	return _by_type[type]


## The same the other way round: on which grounds somebody lives who hatches or waits as a legend.
func grounds_of(number: int) -> Array[PokeType.Kind]:
	if is_legend(number):
		return SpeciesBook.record(number).types
	var found: Array[PokeType.Kind] = []
	for type: PokeType.Kind in PokeType.Kind.values():
		if number in _by_type[type]:
			found.append(type)
	return found


## Last stages with this type that are strong enough for a boss. No legends. The strongest of all if nobody has the type yet.
func strongest_of(type: PokeType.Kind) -> PackedInt32Array:
	return _strongest[type]


func _find_way(number: int, first: int) -> Way:
	if first == number:
		return Way.LEGEND if is_legend(number) else Way.EGG
	for evolution: EvolutionRecord in SpeciesBook.record(SpeciesBook.record(number).evolves_from).evolutions:
		if evolution.into == number and evolution.level > 0 and not evolution.regional:
			return Way.LEVEL
		if evolution.into == number and evolution.kind == EvolutionRecord.Kind.FRIENDSHIP and not evolution.regional:
			return Way.FRIENDSHIP
	return Way.THING


func _find_inhabitants(type: PokeType.Kind) -> PackedInt32Array:
	var born: PackedInt32Array = []
	var grown: PackedInt32Array = []
	for first: int in eggs:
		if type in SpeciesBook.record(first).types:
			born.append(first)
		for member: int in _members[first]:
			if type in SpeciesBook.record(member).types:
				grown.append(first)
				break
	return born if born.size() >= GrowthRules.values().families_for_main_ground else grown


func _find_strongest() -> void:
	var rules: GrowthRules = GrowthRules.values()
	var last_stages: Array[SpeciesRecord] = []
	for number: int in _everybody:
		var record: SpeciesRecord = SpeciesBook.record(number)
		if not is_legend(number) and not record.evolutions.any(func(evolution: EvolutionRecord) -> bool: return _ways[evolution.into] != Way.LATER):
			last_stages.append(record)
	last_stages.sort_custom(func(a: SpeciesRecord, b: SpeciesRecord) -> bool: return a.total() > b.total() if a.total() != b.total() else a.number < b.number)
	for type: PokeType.Kind in PokeType.Kind.values():
		_strongest[type] = PackedInt32Array()
		for record: SpeciesRecord in last_stages:
			if type in record.types and (record.total() >= rules.boss_total or _strongest[type].size() < rules.boss_choices):
				_strongest[type].append(record.number)
		if _strongest[type].is_empty():
			for record: SpeciesRecord in last_stages.slice(0, rules.boss_choices):
				_strongest[type].append(record.number)
