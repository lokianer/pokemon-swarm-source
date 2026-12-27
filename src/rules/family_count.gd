class_name FamilyCount
extends RefCounted
## Counts how far the families of a stage are from their eggs. Says so at once, but only a few times per second for each.

## One more of a family was defeated. The egg costs `price` of them.
signal counted(number: int, defeated: int, price: int)

const _PAUSE: float = 0.25 # seconds between two calls for the same family

var _stage: StageSetup
var _generation: int
var _defeated: Dictionary[int, int] = {} # in this stage, by first stage
var _waiting: Dictionary[int, bool] = {} # families that have something new
var _quiet: Dictionary[int, float] = {} # seconds until a family may be told again


func _init(stage: StageSetup, generation: int) -> void:
	_stage = stage
	_generation = generation


## Somebody was defeated. Every stage of a family counts, but only as long as its egg is missing.
func add(number: int) -> void:
	var family: int = SpeciesBook.record(number).first_stage(_generation).number
	if _stage.prices.has(family):
		_defeated[family] = _defeated.get(family, 0) + 1
		_waiting[family] = true


## What this stage has brought, for going on later.
func to_table() -> Dictionary:
	return _defeated.duplicate()


func restore(data: Dictionary) -> void:
	var known: Dictionary[int, float] = RoundMemory.numbers(data)
	for family: int in known:
		if _stage.prices.has(family):
			_defeated[family] = int(known[family])


func step(delta: float) -> void:
	for family: int in _quiet.keys():
		_quiet[family] -= delta
		if _quiet[family] <= 0.0:
			_quiet.erase(family)
	for family: int in _waiting.keys():
		if not _quiet.has(family):
			_waiting.erase(family)
			_quiet[family] = _PAUSE
			counted.emit(family, _stage.defeated.get(family, 0) + _defeated[family], _stage.prices[family])
