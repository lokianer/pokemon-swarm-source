class_name MachineBook
extends RefCounted
## Which attacks a kind can learn from a TM. The lists come from PokéAPI, see tools/fetch_machines.py: every TM, HM and TR of all
## games that does damage.

const _DATA: String = "res://assets/pokemon/machines.json"
const _PICTURE: String = "res://assets/items/tm_%s.png"
const _DITTO: int = 132 # copies everybody, so it can learn all of them
const _MAGIKARP: int = 129 # nothing but water
const _WEIGHT: float = 1.5 # how much more often a better one comes

static var _moves: Array[String] = []
static var _kinds: Dictionary = {}
static var _pictures: Dictionary[PokeType.Kind, Texture2D] = {} # a picture that nobody holds is gone before it is drawn


## Keys of all attacks there is a TM for. The place in this list stands for the TM on the ground.
static func moves() -> Array[String]:
	_open()
	return _moves


## The TM with this place in the list, null if the game does without its attack. The places stay as they are for saved rounds.
static func at(place: int) -> MoveRecord:
	return SpeciesBook.move(moves()[place]) if place < moves().size() and SpeciesBook.has_move(moves()[place]) else null


## Keys of those that this kind can learn, empty for the few that cannot learn any.
static func of(record: SpeciesRecord) -> Array[String]:
	_open()
	if record.number == _DITTO:
		return _moves.filter(SpeciesBook.has_move)
	var found: Array[String] = []
	for place: float in _kinds.get(str(record.number) if record.region == "" else record.key, []) as Array:
		var key: String = _moves[int(place)]
		if not SpeciesBook.has_move(key):
			continue
		if record.number != _MAGIKARP or SpeciesBook.move(key).type == PokeType.Kind.WATER:
			found.append(key)
	return found


## One of the three strongest that this leader can learn and does not know yet, empty if there is none.
static func best(sheet: StatSheet, slots: Array[AttackSlot], rng: RandomNumberGenerator) -> String:
	var worth: Dictionary[String, float] = {}
	for key: String in of(sheet.record):
		if not slots.any(func(slot: AttackSlot) -> bool: return key in slot.attack.keys()):
			worth[key] = CardDeck.worth(AttackBook.for_move(SpeciesBook.move(key)), sheet)
	var found: Array[String] = worth.keys()
	found.sort_custom(func(a: String, b: String) -> bool: return worth[a] > worth[b])
	return found[rng.randi() % mini(3, found.size())] if not found.is_empty() else ""


## One that this leader can learn and does not know yet, empty if there is none. None of `without`.
static func pick(sheet: StatSheet, slots: Array[AttackSlot], rng: RandomNumberGenerator, without: Array[String] = []) -> String:
	var found: Array[String] = []
	var weights: PackedFloat32Array = []
	for key: String in of(sheet.record):
		if not key in without and not slots.any(func(slot: AttackSlot) -> bool: return key in slot.attack.keys()):
			found.append(key)
			weights.append(pow(CardDeck.worth(AttackBook.for_move(SpeciesBook.move(key)), sheet), _WEIGHT))
	return found[rng.rand_weighted(weights)] if not found.is_empty() else ""


static func picture(type: PokeType.Kind) -> Texture2D:
	if not _pictures.has(type):
		_pictures[type] = load(_PICTURE % (PokeType.Kind.keys()[type] as String).to_lower())
	return _pictures[type]


static func _open() -> void:
	if not _moves.is_empty():
		return
	var data: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(_DATA))
	_moves.assign(data["moves"] as Array)
	_kinds = data["kinds"]
