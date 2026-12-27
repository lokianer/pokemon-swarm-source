class_name SpeciesBook
extends RefCounted
## All 1025 kinds of Pokémon. SpeciesBook.record(4).title is "Glumanda". From 1026 on follow the regional forms, for example
## Hisui-Fukano: kinds of their own with their own evolutions, but nobody needs them to open the next generation.
##
## The file comes from tools/import_assets.py. It is read on first use, single records and sheets when somebody asks for them.

const GENERATIONS: int = 9
## Stands for the regional forms wherever a generation is asked for.
const REGIONAL: int = 10
const _DATA: String = "res://assets/pokemon/species.json"
const _SHEET: String = "res://assets/pokemon/gen%d%s.png"
const _FORMS: String = "res://assets/pokemon/forms%s.png"

static var _raw: Array = []
static var _raw_moves: Dictionary = {}
static var _raw_usual: Dictionary = {}
static var _last: PackedInt32Array = []
static var _records: Array[SpeciesRecord] = []
static var _moves: Dictionary[String, MoveRecord] = {}
static var _usual: Dictionary[PokeType.Kind, Array] = {}
static var _up_to: Dictionary[int, PackedInt32Array] = {}
static var _sheets: Dictionary[String, Texture2D] = {}
static var _lists: Dictionary[Vector2i, Array] = {} # (generation, type or -1): records
static var _numbers: Dictionary[Vector2i, PackedInt32Array] = {} # the same as numbers


static func count() -> int:
	_open()
	return _raw.size()


## By national number, 1 to count().
static func record(number: int) -> SpeciesRecord:
	_open()
	if _records[number] == null:
		_records[number] = SpeciesRecord.new(_raw[number - 1] as Dictionary)
	return _records[number]


## What the file says about a kind.
static func raw(number: int) -> Dictionary:
	return _raw_of(number)


## National number of the last kind of a generation: 151 for 1.
static func last_of(generation: int) -> int:
	_open()
	return _last[generation - 1]


static func generation_of(number: int) -> int:
	_open()
	return _last.bsearch(number) + 1


## Generation that has to be open before it can be met. For a regional form that of its usual one.
static func since(number: int) -> int:
	return int(_raw_of(number).get("since", generation_of(number)) as float)


## Everybody who can be met while the generations up to this one are open, by number.
static func numbers_up_to(generation: int) -> PackedInt32Array:
	if not _up_to.has(generation):
		var found: PackedInt32Array = PackedInt32Array(range(1, last_of(generation) + 1))
		for number: int in range(last_of(GENERATIONS) + 1, count() + 1):
			if since(number) <= generation:
				found.append(number)
		_up_to[generation] = found
	return _up_to[generation]


static func is_regional(number: int) -> bool:
	return number > last_of(GENERATIONS)


## All kinds of a generation. The list is shared and cannot be changed, duplicate() it for that.
static func of_generation(generation: int) -> Array[SpeciesRecord]:
	return _list(Vector2i(generation, -1))


## All kinds of a generation that have this type, first or second. Shared like of_generation().
static func of_type(type: PokeType.Kind, generation: int) -> Array[SpeciesRecord]:
	return _list(Vector2i(generation, type))


static func has_move(key: String) -> bool:
	_open()
	return _raw_moves.has(key)


## By its key: move("ember").title is "Glut". Only moves that do damage and are learned by level or from a machine, and "struggle".
static func move(key: String) -> MoveRecord:
	_open()
	if not _moves.has(key):
		_moves[key] = MoveRecord.new(key, _raw_moves[key] as Dictionary)
	return _moves[key]


## Keys of all moves.
static func move_keys() -> Array[String]:
	_open()
	var keys: Array[String] = []
	keys.assign(_raw_moves.keys())
	return keys


## The four moves of a type that most kinds learn, with the level that is usual, in that order. Shared like of_generation().
static func usual_moves(type: PokeType.Kind) -> Array[LearnedMove]:
	_open()
	if not _usual.has(type):
		var found: Array[LearnedMove] = []
		for learned: Array in _raw_usual[PokeType.Kind.keys()[type]] as Array:
			found.append(LearnedMove.new(int(learned[0] as float), move(learned[1] as String)))
		found.make_read_only()
		_usual[type] = found
	return _usual[type]


## Walking pictures of a whole generation, 0 for those of the SpeciesForms. SpeciesRecord.picture() cuts out one kind.
static func sheet(generation: int, shiny: bool = false) -> Texture2D:
	var path: String = _SHEET % [generation, "_shiny" if shiny else ""] if generation > 0 else _FORMS % ("_shiny" if shiny else "")
	if not _sheets.has(path):
		_sheets[path] = load(path)
	return _sheets[path]


static func _raw_of(number: int) -> Dictionary:
	_open()
	return _raw[number - 1]


static func _list(key: Vector2i) -> Array[SpeciesRecord]:
	_open()
	if not _lists.has(key):
		var found: Array[SpeciesRecord] = []
		for number: int in _numbers.get(key, PackedInt32Array()) as PackedInt32Array:
			found.append(record(number))
		found.make_read_only()
		_lists[key] = found
	return _lists[key]


static func _open() -> void:
	if not _raw.is_empty():
		return
	var data: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(_DATA))
	_raw = data["species"]
	_raw_moves = data["moves"]
	_raw_usual = data["usual_moves"]
	_last = PackedInt32Array(data["generations"] as Array)
	_records.resize(_raw.size() + 1)
	for entry: Dictionary in _raw:
		var number: int = int(entry["number"] as float)
		var generation: int = int(entry["generation"] as float)
		_note(Vector2i(generation, -1), number)
		for type: String in entry["types"] as Array:
			_note(Vector2i(generation, PokeType.Kind[type] as int), number)


static func _note(key: Vector2i, number: int) -> void:
	if not _numbers.has(key):
		_numbers[key] = PackedInt32Array()
	_numbers[key].append(number)
