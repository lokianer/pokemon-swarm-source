class_name Nest
extends RefCounted
## Collects the levels of all rounds. Every 100 make a mark, every mark is a choice of everything that helps now, every second one is golden.
##
## No mark is worthless: a card is always something that is still missing. If everything is on its way already, the mark waits.

## A mark was opened.
signal opened(result: NestResult)

const _OLD_CHANCE: float = 0.1
const _OLD_STEP: float = 0.05

## Levels in the current mark, 0 to 99.
var levels: int = 0
var total_levels: int = 0
## Marks that wait for a choice.
var open_marks: int = 0
## The next mark to be opened is golden: a shiny can hatch.
var is_golden_next: bool:
	get:
		return is_golden(0)
## Chance of the next golden mark, 0 to 1. It grows with every miss.
var shiny_chance: float = 0.0
## Species the player has pinned, 0 for none.
var wanted: int = 0

var _rules: GrowthRules
var _collection: Collection
var _luck: int
var _opened: int = 0
var _hand: Array[NestCard] = []
var _rest: Dictionary = {}


## The same luck gives the same cards and the same shiny ones.
func _init(collection: Collection, luck: int, rules: GrowthRules = GrowthRules.values()) -> void:
	_collection = collection
	_luck = luck
	_rules = rules
	shiny_chance = rules.shiny_chance


## Says how many marks were filled.
func add_levels(amount: int) -> int:
	total_levels += amount
	levels += amount
	var filled: int = floori(float(levels) / _rules.mark_levels)
	levels -= filled * _rules.mark_levels
	open_marks += filled
	refresh()
	return filled


## Whether the mark after so many others is golden: 0 is the next one to be opened, open_marks the one that is being filled.
func is_golden(marks: int) -> bool:
	return (_opened + marks + 1) % _rules.golden_every == 0


## What the next open mark can bring: eggs, things or trails, second eggs.
## Empty if no mark is open, or if everything that is missing is on its way already.
func choices() -> Array[NestCard]:
	return _hand


## It is the next step on the way to the pinned species.
func is_wanted(card: NestCard) -> bool:
	return wanted > 0 and not card.is_second and _collection.next_step_to(wanted) == card.brings()


## Chance that a shiny hatches if this card is taken now.
func chance_of(card: NestCard) -> float:
	return 1.0 if card.is_shiny else maxf(shiny_chance if is_golden_next else 0.0, card.chance)


## Opens the next mark with one of its choices. Null if there is no such choice.
func take(index: int) -> NestResult:
	if index < 0 or index >= _hand.size():
		return null
	var card: NestCard = _hand[index]
	var generation: int = _collection.generation
	var result: NestResult = NestResult.new()
	result.card = card
	result.golden = is_golden_next
	if result.golden:
		result.shiny = _is_lucky(card.chance)
	elif card.chance > 0.0:
		result.shiny = Luck.of(_luck, "second", _opened).randf() < card.chance
	result.shiny = result.shiny or card.is_shiny
	if card.is_second:
		_collection.use_second(card.number, result.shiny)
	if card.kind == NestCard.Kind.EGG:
		_collection.dim_egg(card.number)
	_opened += 1
	open_marks -= 1
	match card.kind:
		NestCard.Kind.EGG:
			result.number = card.number
		NestCard.Kind.THING:
			result.thing = card.thing()
			_collection.put_into_bag(result.thing)
		NestCard.Kind.LEGEND:
			result.legend = _track(card.number)
	if result.shiny and result.number == 0: # the shiny egg comes on top
		result.number = _shiny_extra(Luck.of(_luck, "extra", _opened))
		result.shiny = result.number > 0
	if result.number > 0 and not _collection.add(result.number, result.shiny, DexEntry.Origin.EGG) and result.shiny:
		_collection.make_shiny(result.number)
	result.shiny = result.number > 0 and (result.shiny or _collection.is_shiny(result.number))
	if _collection.generation > generation:
		result.opened_generation = _collection.generation
	_hand.clear()
	refresh()
	opened.emit(result)
	return result


## A shiny egg from somewhere else, for example the lottery. It hatches at once and takes no mark. Says who it was, 0 if everybody shines.
func hatch_shiny(rng: RandomNumberGenerator) -> int:
	var number: int = _shiny_extra(rng)
	if number > 0 and not _collection.add(number, true, DexEntry.Origin.EGG):
		_collection.make_shiny(number)
	refresh()
	return number


## Call it after everything that changes the collection: what waits for an open mark is always up to date.
func refresh() -> void:
	_hand.clear()
	if open_marks > 0:
		_hand = _everything()
	for card: NestCard in _hand:
		card.is_last_fight = card.kind == NestCard.Kind.LEGEND and _collection.fights_left(card.number) <= 1
		card.chance = _collection.egg_chance(card.number) if card.kind == NestCard.Kind.EGG and not card.is_shiny else 0.0


func to_table() -> Dictionary:
	var data: Dictionary = _rest.duplicate()
	data["levels"] = levels
	data["total_levels"] = total_levels
	data["open_marks"] = open_marks
	data["opened"] = _opened
	data["shiny_chance"] = shiny_chance
	data["shiny_from"] = _rules.shiny_chance
	return data


## The collection has to be restored before.
func restore(data: Dictionary) -> void:
	levels = clampi(SaveFile.take_int(data, "levels"), 0, _rules.mark_levels - 1)
	total_levels = maxi(0, SaveFile.take_int(data, "total_levels"))
	open_marks = maxi(0, SaveFile.take_int(data, "open_marks"))
	_opened = maxi(0, SaveFile.take_int(data, "opened"))
	shiny_chance = clampf(SaveFile.take_float(data, "shiny_chance", _rules.shiny_chance), 0.0, 1.0)
	if not data.has("shiny_from") and shiny_chance > 0.0 and shiny_chance < 1.0: # up to 1.0.8 it began at 10 % and grew by 5: the misses stay
		shiny_chance = minf(_rules.highest_shiny_chance, _rules.shiny_chance + _rules.shiny_step * maxf(0.0, roundf((shiny_chance - _OLD_CHANCE) / _OLD_STEP)))
	if data.has("shiny_from"):
		shiny_chance = minf(shiny_chance, _rules.highest_shiny_chance)
	data.erase("shiny_from")
	data.erase("cards") # up to 1.1.1 three were drawn and kept
	_rest = data
	refresh()


## The egg can have a better chance of its own. Both together are not more than the better one.
func _is_lucky(own: float) -> bool:
	if Luck.of(_luck, "shiny", _opened).randf() < maxf(shiny_chance, own):
		shiny_chance = _rules.shiny_chance
		return true
	shiny_chance = roundf(minf(_rules.highest_shiny_chance, shiny_chance + _rules.shiny_step) * 1000.0) / 1000.0 # a file keeps no more places
	return false


## All eggs that are paid and all things that help, then the second eggs. Whoever has a thing to choose can choose its other ways too. Else what helps with the last ones. If nobody is
## missing, a shiny egg of everybody who is not shiny yet.
func _everything() -> Array[NestCard]:
	var things: Array[EvolutionThing] = _collection.things()
	things.append_array(_collection.candies().filter(func(candy: EvolutionThing) -> bool: return things.any(func(thing: EvolutionThing) -> bool: return thing.from == candy.from)))
	var all: Array[NestCard] = _eggs() + _things(things)
	if all.is_empty():
		all = _trails() + _things(_collection.candies())
	if all.is_empty() and _collection.missing().is_empty():
		return _shiny_eggs()
	for number: int in _collection.second_eggs():
		all.append(NestCard.for_second(number))
	return all


func _eggs() -> Array[NestCard]:
	var found: Array[NestCard] = []
	for number: int in _collection.ready_eggs():
		found.append(NestCard.for_egg(number))
	if found.is_empty():
		for number: int in _collection.unpaid_eggs().slice(0, 1): # only the nearest is a present
			found.append(NestCard.for_egg(number))
			found[0].is_gift = true
	found.sort_custom(func(a: NestCard, b: NestCard) -> bool: return a.number < b.number)
	return found


func _things(things: Array[EvolutionThing]) -> Array[NestCard]:
	var found: Array[NestCard] = []
	for thing: EvolutionThing in things:
		found.append(NestCard.for_thing(thing))
	return found


func _trails() -> Array[NestCard]:
	var found: Array[NestCard] = []
	for number: int in _collection.trails():
		found.append(NestCard.for_legend(number))
	return found


func _shiny_eggs() -> Array[NestCard]:
	var found: Array[NestCard] = []
	for number: int in _dull_ones():
		var card: NestCard = NestCard.for_egg(number)
		card.is_shiny = true
		found.append(card)
	return found


## Owned first stages that are not shiny yet.
func _dull_ones() -> Array[int]:
	var found: Array[int] = []
	for number: int in FamilyBook.of(_collection.generation).eggs:
		if _collection.owns(number) and not _collection.is_shiny(number):
			found.append(number)
	return found


## Who comes out of the shiny egg on top: somebody who is missing if there is an egg, else one of the player's own turns shiny. 0 if all are.
func _shiny_extra(rng: RandomNumberGenerator) -> int:
	var eggs: Array[int] = _collection.ready_eggs()
	if eggs.is_empty():
		eggs = _collection.unpaid_eggs().slice(0, 1)
	if eggs.is_empty():
		eggs = _dull_ones()
	return eggs[rng.randi_range(0, eggs.size() - 1)] if not eggs.is_empty() else 0


## A legend loses one fight.
func _track(number: int) -> LegendStep:
	var step: LegendStep = LegendStep.new()
	step.number = number
	step.before = _collection.health(number)
	_collection.hurt(number, 1.0 / _collection.fights(number))
	step.after = _collection.health(number)
	if _collection.fights_left(number) == 0:
		step.after = 0.0
		_collection.add(number, false, DexEntry.Origin.TRAIL)
	return step
