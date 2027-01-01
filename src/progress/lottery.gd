class_name Lottery
extends RefCounted
## One lot a day. Every Pokémon of the player has some numbers, every day one is drawn, and what counts is whose last digits fit best.
## So each further Pokémon makes every prize more likely.
## All numbers come from the luck of the save file, so starting the app again changes nothing.

enum Prize { NONE, LEVELS, ITEM, THING, MARK, SHINY }

const DIGITS: int = 5
const EACH: int = 3 ## Numbers of one Pokémon.
const _SLIP: int = 200 # a last day so far ahead comes from a clock that was wrong, see LocalText.day_number()

## Day of the last lot, as LocalText.day_number(). 0 for none.
var day: int = 0
## What it brought: how many last digits fitted, those of whom, and the prize.
var hits: int = 0
var winner: int = 0
var prize: Prize = Prize.NONE
## Levels of the prize, or the species that hatched or can come out of the thing.
var amount: int = 0
## Items that were won and wait for a round, by the name of their file. Each round takes one.
var items: Array[String] = []


## The numbers of a Pokémon, for good.
static func numbers_of(luck: int, pokemon: int) -> PackedInt32Array:
	var rng: RandomNumberGenerator = Luck.of(luck, "lottery id", pokemon)
	var found: PackedInt32Array = []
	for i: int in EACH:
		found.append(rng.randi_range(0, 99999))
	return found


## The one of them that fits best on this day.
static func best_number(luck: int, pokemon: int, on_day: int) -> int:
	var drawn: int = drawn_on(luck, on_day)
	var best: int = -1
	for number: int in numbers_of(luck, pokemon):
		if best < 0 or fitting(number, drawn) > fitting(best, drawn):
			best = number
	return best


## How likely it is that somebody with so many Pokémon gets at least so many digits.
static func chance(digits: int, pokemon: int) -> float:
	return 1.0 - pow(1.0 - pow(0.1, digits), pokemon * EACH)


## The number of a day.
static func drawn_on(luck: int, on_day: int) -> int:
	return Luck.of(luck, "lottery", on_day).randi_range(0, 99999)


static func text_of(number: int) -> String:
	return "%05d" % number


## How many digits are the same, from the last one on.
static func fitting(a: int, b: int) -> int:
	var found: int = 0
	while found < DIGITS and a % 10 == b % 10:
		a = floori(a / 10.0)
		b = floori(b / 10.0)
		found += 1
	return found


## Null if there is no such item any more.
static func item(key: String) -> StatUpgrade:
	for one: StatUpgrade in _possible():
		if key_of(one) == key:
			return one
	return null


static func key_of(one: StatUpgrade) -> String:
	return one.resource_path.get_file().get_basename()


## Items that are good for everybody: nothing cursed, nothing for a single type, nothing that only works at once.
static func _possible() -> Array[StatUpgrade]:
	return (load("res://data/round.tres") as RoundData).upgrades.filter(func(one: StatUpgrade) -> bool:
		return not one.is_cursed and one.price == 0 and one.most_levels > 0 and one.stat != StatUpgrade.Stat.TYPE)


## Nobody gets a second one on the same day, nor by setting the clock back.
func is_open(today: int) -> bool:
	return today > day or day > today + _SLIP


## Draws the lot of this day and hands out the prize. Says whether there was one to draw.
func draw(today: int, luck: int, collection: Collection, nest: Nest) -> bool:
	if not is_open(today) or collection.owned().is_empty():
		return false
	day = today
	hits = -1
	for number: int in collection.owned():
		var fits: int = fitting(best_number(luck, number, today), drawn_on(luck, today))
		if fits > hits:
			hits = fits
			winner = number
	_hand_out(Luck.of(luck, "lottery prize", today), collection, nest)
	return true


func _hand_out(rng: RandomNumberGenerator, collection: Collection, nest: Nest) -> void:
	var rules: GrowthRules = GrowthRules.values()
	match hits:
		0, 1:
			_give_levels(rules.lot_levels.x, nest)
		2:
			_give_levels(rules.lot_levels.y, nest)
		3:
			var possible: Array[StatUpgrade] = _possible()
			prize = Prize.ITEM
			amount = 0
			items.append(key_of(possible[rng.randi_range(0, possible.size() - 1)]))
		4:
			var things: Array[EvolutionThing] = collection.things()
			if things.is_empty():
				_give_mark(nest)
				return
			var thing: EvolutionThing = things[rng.randi_range(0, things.size() - 1)]
			collection.put_into_bag(thing)
			nest.refresh()
			prize = Prize.THING
			amount = thing.into
		_:
			amount = nest.hatch_shiny(rng)
			prize = Prize.SHINY
			if amount == 0: # everybody shines already
				_give_mark(nest)


func _give_levels(levels: int, nest: Nest) -> void:
	prize = Prize.LEVELS
	amount = levels
	nest.add_levels(levels)


func _give_mark(nest: Nest) -> void:
	_give_levels(GrowthRules.values().mark_levels, nest)
	prize = Prize.MARK


func to_table() -> Dictionary:
	return { "day": day, "hits": hits, "winner": winner, "prize": prize, "amount": amount, "items": items.duplicate() }


func restore(data: Dictionary) -> void:
	day = maxi(0, SaveFile.take_int(data, "day"))
	hits = clampi(SaveFile.take_int(data, "hits"), 0, DIGITS)
	winner = SaveFile.take_int(data, "winner")
	prize = clampi(SaveFile.take_int(data, "prize"), 0, Prize.size() - 1) as Prize
	amount = maxi(0, SaveFile.take_int(data, "amount"))
	if not FamilyBook.exists(winner) or prize in [Prize.THING, Prize.SHINY] and not FamilyBook.exists(amount):
		prize = Prize.NONE
	for key: Variant in SaveFile.take_list(data, "items"):
		if key is String and item(key as String):
			items.append(key as String)
	if prize == Prize.ITEM and items.is_empty(): # it was used on the same day
		amount = 1
