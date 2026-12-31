class_name Wildlife
extends RefCounted
## Who lives in an arena. The ground decides the type, the type the family, the wild level how far it has evolved.

var stage: StageSetup
## So many times as many shiny ones.
var luck: float = 1.0
## Share of all who come that are ghosts, whatever the ground says. Above 0 at night and at Halloween.
var ghosts: float = 0.0

var _generation: int
var _data: RoundData
var _rng: RandomNumberGenerator
var _beaten: Dictionary[int, int] = {} # by family
var _everybody: Dictionary[PokeType.Kind, PackedInt32Array] = {}


## Nobody from a later generation appears.
func _init(own_stage: StageSetup, generation: int, data: RoundData, rng: RandomNumberGenerator) -> void:
	stage = own_stage
	_generation = generation
	_data = data
	_rng = rng


## Loads the pictures of everybody who can appear here, so that it does not happen in the middle of a fight.
func load_pictures(others: Array[int] = []) -> void:
	var generations: Dictionary[int, bool] = {SpeciesBook.generation_of(boss()): true}
	for family: int in others:
		_note_generations(family, generations)
	for type: PokeType.Kind in PokeType.Kind.values():
		for family: int in stage.families.get(type, PackedInt32Array()):
			_note_generations(family, generations)
	for generation: int in generations:
		SpeciesBook.sheet(generation)
		SpeciesBook.sheet(generation, true)


func _note_generations(family: int, generations: Dictionary[int, bool]) -> void:
	var members: Array[int] = [family]
	while not members.is_empty():
		var record: SpeciesRecord = SpeciesBook.record(members.pop_back() as int)
		generations[record.generation] = true
		for evolution: EvolutionRecord in record.evolutions_with(_generation):
			members.append(evolution.into)


## Somebody who comes out of a ground with these types. The numbers say how often each of them comes.
func somebody(types: Dictionary[PokeType.Kind, float], level: int) -> SpeciesData:
	return one_of(family_on(types), level)


## One of a family, about as strong as the wild level says.
func one_of(family: int, level: int) -> SpeciesData:
	var shiny: bool = _rng.randi() % shiny_every(family) == 0
	return SpeciesData.of(grown(family, level + _rng.randi_range(-_data.level_spread, _data.level_spread)), shiny)


## Beaten ones make shiny ones of the same family more likely.
func note_beaten(number: int, amount: int = 1) -> void:
	var family: int = SpeciesBook.record(number).first_stage(_generation).number
	_beaten[family] = _beaten.get(family, 0) + amount


## A shiny one can take more: the same order for somebody like that, or as it is for all others.
func order_for(kind: SpeciesData, order: WaveDirector.Order) -> WaveDirector.Order:
	if not kind.shiny:
		return order
	var tough: WaveDirector.Order = WaveDirector.Order.new()
	tough.level = order.level
	tough.touch = order.touch
	tough.strength = order.strength * _data.shiny_health
	return tough


## One of so many is shiny.
func shiny_every(family: int) -> int:
	return maxi(1, roundi(_data.shiny_every / luck / (1.0 + float(_beaten.get(family, 0)) / _data.shiny_hunt)))


## First stage of a family that lives on a ground with these types.
func family_on(types: Dictionary[PokeType.Kind, float]) -> int:
	var type: PokeType.Kind = PokeType.Kind.NORMAL
	if ghosts > 0.0 and _rng.randf() < ghosts:
		types = {PokeType.Kind.GHOST: 1.0}
	if types.size() == 1:
		type = types.keys()[0] as PokeType.Kind
	elif not types.is_empty():
		type = types.keys()[_rng.rand_weighted(PackedFloat32Array(types.values()))] as PokeType.Kind
	if stage.families.has(type) and not stage.families[type].is_empty():
		return stage.family_on(type, _rng)
	var all: PackedInt32Array = _all_of(type)
	return all[_rng.randi() % all.size()]


## First stages that live on a ground with these types: the one the stage is about, then those of the most frequent type.
func families_on(types: Dictionary[PokeType.Kind, float], count: int = 3) -> Array[int]:
	var order: Array[PokeType.Kind] = types.keys()
	order.sort_custom(func(a: PokeType.Kind, b: PokeType.Kind) -> bool: return types[a] > types[b] if types[a] != types[b] else a < b)
	var found: Array[int] = []
	for type: PokeType.Kind in order:
		for family: int in stage.families.get(type, PackedInt32Array()):
			if family in found:
				continue
			if family == stage.target:
				found.push_front(family)
			else:
				found.append(family)
	return found.slice(0, count)


## What somebody of this family is at a wild level.
func grown(family: int, level: int) -> int:
	var record: SpeciesRecord = SpeciesBook.record(family)
	while true:
		var ready: Array[int] = _next_of(record, level)
		if ready.is_empty():
			break
		record = SpeciesBook.record(ready[0] if ready.size() == 1 else ready[_rng.randi() % ready.size()])
	return record.number


## Everybody of a family who can come at these wild levels, the earliest first.
func members_between(family: int, from: int, to: int) -> Array[int]:
	var found: Array[int] = []
	for level: int in range(from, to + 1):
		var waiting: Array[int] = [family]
		while not waiting.is_empty():
			var number: int = waiting.pop_front()
			var ready: Array[int] = _next_of(SpeciesBook.record(number), level)
			waiting.append_array(ready)
			if ready.is_empty() and not number in found:
				found.append(number)
	return found


func _next_of(record: SpeciesRecord, level: int) -> Array[int]:
	var ready: Array[int] = []
	for evolution: EvolutionRecord in record.evolutions_with(_generation):
		if level >= (evolution.level if evolution.level > 0 else _level_without_one(record)):
			ready.append(evolution.into)
	return ready


## National number of the boss. If the stage names none, some strong last stage.
func boss() -> int:
	if stage.boss > 0:
		return stage.boss
	var strong: PackedInt32Array = []
	for number: int in SpeciesBook.numbers_up_to(_generation):
		var record: SpeciesRecord = SpeciesBook.record(number)
		if record.total() >= _data.boss_total and record.evolutions_with(_generation).is_empty() and not _is_special(record):
			strong.append(number)
	return strong[_rng.randi() % strong.size()]


func _level_without_one(record: SpeciesRecord) -> int:
	return _data.level_without_one if record.first_stage(_generation) == record else _data.level_without_one_later


## All families with this type, for a stage that names none.
func _all_of(type: PokeType.Kind) -> PackedInt32Array:
	if not _everybody.has(type):
		var found: PackedInt32Array = []
		for number: int in SpeciesBook.numbers_up_to(_generation):
			var record: SpeciesRecord = SpeciesBook.record(number)
			if type in record.types and not _is_special(record) and not found.has(record.first_stage(_generation).number):
				found.append(record.first_stage(_generation).number)
		_everybody[type] = found if not found.is_empty() else _all_of(PokeType.Kind.NORMAL)
	return _everybody[type]


func _is_special(record: SpeciesRecord) -> bool:
	return record.is_legendary or record.is_mythical or record.is_ultra_beast or record.is_paradox
