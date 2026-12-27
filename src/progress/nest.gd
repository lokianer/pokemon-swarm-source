class_name Nest
extends RefCounted
## Collects the levels of all rounds. Every 100 make a mark, every mark is a choice of up to three cards, every second one is golden.
##
## No mark is worthless: a card is always something that is still missing. If everything is on its way already, the mark waits.

## A mark was opened.
signal opened(result: NestResult)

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
## Species the player has pinned. If the next step on the way to it can be had here, it is among the cards.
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


## The cards of the next open mark. They stay the same until one is taken, also after a restart.
## Empty if no mark is open, or if everything that is missing is on its way already.
func choices() -> Array[NestCard]:
	return _hand


## Opens the next mark with one of its choices. Null if there is no such choice.
func take(index: int) -> NestResult:
	if index < 0 or index >= _hand.size():
		return null
	var card: NestCard = _hand[index]
	var generation: int = _collection.generation
	var result: NestResult = NestResult.new()
	result.card = card
	result.golden = is_golden_next
	result.shiny = card.is_shiny or result.golden and _is_lucky()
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
		result.number = _shiny_extra()
		result.shiny = result.number > 0
	if result.number > 0 and not _collection.add(result.number, result.shiny, DexEntry.Origin.EGG):
		_collection.make_shiny(result.number)
	result.shiny = result.number > 0 and (result.shiny or _collection.is_shiny(result.number))
	if _collection.generation > generation:
		result.opened_generation = _collection.generation
	_hand.clear()
	refresh()
	opened.emit(result)
	return result


## Call it after everything that changes the collection: cards that have become useless go, and an open mark gets its cards.
func refresh() -> void:
	_hand = _hand.filter(_is_useful)
	if open_marks > 0 and _hand.is_empty():
		_hand = _draw()
	for card: NestCard in _hand:
		card.is_last_fight = card.kind == NestCard.Kind.LEGEND and _collection.fights_left(card.number) <= 1


func to_table() -> Dictionary:
	var data: Dictionary = _rest.duplicate()
	data["levels"] = levels
	data["total_levels"] = total_levels
	data["open_marks"] = open_marks
	data["opened"] = _opened
	data["shiny_chance"] = shiny_chance
	data["cards"] = _hand.map(func(card: NestCard) -> Dictionary: return card.to_table())
	return data


## The collection has to be restored before.
func restore(data: Dictionary) -> void:
	levels = clampi(SaveFile.take_int(data, "levels"), 0, _rules.mark_levels - 1)
	total_levels = maxi(0, SaveFile.take_int(data, "total_levels"))
	open_marks = maxi(0, SaveFile.take_int(data, "open_marks"))
	_opened = maxi(0, SaveFile.take_int(data, "opened"))
	shiny_chance = clampf(SaveFile.take_float(data, "shiny_chance", _rules.shiny_chance), 0.0, 1.0)
	_hand.clear()
	for saved: Variant in SaveFile.take_list(data, "cards"):
		var card: NestCard = NestCard.from_table(saved as Dictionary) if saved is Dictionary else null
		if card != null and open_marks > 0:
			_hand.append(card)
	_rest = data
	refresh()


func _is_lucky() -> bool:
	if Luck.of(_luck, "shiny", _opened).randf() < shiny_chance:
		shiny_chance = _rules.shiny_chance
		return true
	shiny_chance = minf(1.0, shiny_chance + _rules.shiny_step)
	return false


func _is_useful(card: NestCard) -> bool:
	match card.kind:
		NestCard.Kind.THING:
			return not _collection.owns(card.into) and not _collection.is_in_bag(card.into) and _collection.owns(card.number)
		NestCard.Kind.LEGEND:
			return card.number in _collection.trails()
	return not _collection.is_shiny(card.number) if card.is_shiny else not _collection.owns(card.number)


## Eggs and things if there are any, both kinds if possible. Else what helps with the last ones. If nobody is missing, shiny ones.
func _draw() -> Array[NestCard]:
	var rng: RandomNumberGenerator = Luck.of(_luck, "cards", _opened)
	var hand: Array[NestCard] = _mix(_eggs(), _things(_collection.things()), rng)
	if hand.is_empty():
		hand = _mix(_trails(), _things(_collection.candies()), rng)
	if hand.is_empty() and _collection.missing().is_empty():
		hand = _mix(_shiny_eggs(), [], rng)
	return hand


## At least one of both, the wanted one for sure, the rest by chance.
func _mix(first: Array[NestCard], second: Array[NestCard], rng: RandomNumberGenerator) -> Array[NestCard]:
	var hand: Array[NestCard] = []
	var rest: Array[NestCard] = []
	var next: int = _collection.next_step_to(wanted) if wanted > 0 else 0
	for pile: Array[NestCard] in [first, second]:
		Luck.shuffle(pile, rng)
		var at: int = pile.find_custom(func(card: NestCard) -> bool: return next > 0 and next == card.brings())
		if not pile.is_empty():
			hand.append(pile.pop_at(maxi(0, at)))
		rest.append_array(pile)
	Luck.shuffle(rest, rng)
	while hand.size() < _rules.cards and not rest.is_empty():
		hand.append(rest.pop_back())
	hand.sort_custom(func(a: NestCard, b: NestCard) -> bool: return a.kind < b.kind if a.kind != b.kind else a.number * 10000 + a.into < b.number * 10000 + b.into)
	return hand


func _eggs() -> Array[NestCard]:
	var found: Array[NestCard] = []
	for number: int in _collection.ready_eggs():
		found.append(NestCard.for_egg(number))
	if found.is_empty():
		for number: int in _collection.unpaid_eggs().slice(0, 1):
			found.append(NestCard.for_egg(number))
			found[0].is_gift = true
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
func _shiny_extra() -> int:
	var eggs: Array[int] = _collection.ready_eggs()
	if eggs.is_empty():
		eggs = _collection.unpaid_eggs().slice(0, 1)
	if eggs.is_empty():
		eggs = _dull_ones()
	return eggs[Luck.of(_luck, "extra", _opened).randi_range(0, eggs.size() - 1)] if not eggs.is_empty() else 0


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
