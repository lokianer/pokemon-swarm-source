class_name Collection
extends RefCounted
## Which Pokémon the player has, how many of which family were defeated, how hurt the legends are and what lies in the bag.
## Only bookkeeping and what follows from the data, no luck.

const _HAIR: float = 0.01 # of the health of an ordinary boss

## Highest open generation. The next one opens when every species up to here is owned. Regional forms do not count for that.
var generation: int = 1
## The last round and its last arena: newcomers remember where they come from.
var round_number: int = 0
var round_arena: StringName = &""
## Gives the time of day, a test can put its own in here.
var clock: Callable = Time.get_unix_time_from_system

## Gym leaders that were beaten, by GymBook number.
var badges: Array[int] = []
## How often the rival was beaten.
var rival_wins: int = 0

var _rules: GrowthRules
var _entries: Dictionary[int, DexEntry] = {}
var _order: Array[int] = [] # owned species in the order they came
var _owned: Dictionary[int, bool] = {} # the same for looking up, and whether it is shiny
var _missing: Array[int] = [] # of the open generation, by number
var _defeated: Dictionary[int, int] = {} # each kind for itself
var _health: Dictionary[int, float] = {} # legends that are hurt
var _met: Dictionary[int, bool] = {} # were a boss once
var _bag: Array[EvolutionThing] = []
var _rounds: Dictionary[int, int] = {} # that somebody has led
var _by_type: Dictionary[int, int] = {} # defeated ones
var _fossils: Dictionary[int, bool] = {} # families whose egg is paid with one or a present of the rival
var _bright: Dictionary[int, bool] = {} # families whose next egg has the highest chance to be shiny
var _spent: Dictionary[int, int] = {} # defeated ones that have paid for eggs, by first stage
var _misses: Dictionary[int, int] = {} # second eggs in a row that were not shiny
var _is_copy: bool = false
var _strangers: Array[Dictionary] = [] # saved Pokémon that this version does not know
var _rest: Dictionary = {}


func _init(rules: GrowthRules = GrowthRules.values()) -> void:
	_rules = rules
	_open_generations()


## For trying something out: what happens to the copy does not touch this one.
## It knows nothing of single Pokémon and stays in its generation, as a running round does.
func copy() -> Collection:
	var twin: Collection = Collection.new(_rules)
	twin._is_copy = true
	twin.generation = generation
	twin._order = _order.duplicate()
	twin._owned = _owned.duplicate()
	twin._missing = _missing.duplicate()
	twin._defeated = _defeated.duplicate()
	twin._health = _health.duplicate()
	twin._met = _met.duplicate()
	twin._bag = _bag.duplicate()
	twin.badges = badges.duplicate()
	twin.rival_wins = rival_wins
	twin._rounds = _rounds.duplicate()
	twin._by_type = _by_type.duplicate()
	twin._fossils = _fossils.duplicate()
	twin._bright = _bright.duplicate()
	twin._spent = _spent.duplicate()
	twin._misses = _misses.duplicate()
	return twin


func owns(number: int) -> bool:
	return _owned.has(number)


func is_shiny(number: int) -> bool:
	return _owned.get(number, false)


## National numbers in the order they came.
func owned() -> Array[int]:
	return _order


func owned_in(wanted: int) -> int:
	var found: int = 0
	for number: int in _order:
		if SpeciesBook.generation_of(number) == wanted:
			found += 1
	return found


## Everybody who is still missing in the open generation, by number.
func missing() -> Array[int]:
	return _missing


## The same without the regional forms: who has to join before the next generation opens.
func missing_for_next() -> Array[int]:
	return _missing.filter(func(number: int) -> bool: return not SpeciesBook.is_regional(number))


## Says whether it is new. Nobody comes twice or before the own generation is open.
func add(number: int, shiny: bool, origin: DexEntry.Origin) -> bool:
	if not number in _missing:
		return false
	var new: DexEntry = _entry(number)
	new.origin = origin
	new.origin_round = round_number
	new.origin_arena = round_arena
	new.came_at = roundi(clock.call() as float)
	_note_spent(number)
	_order.append(number)
	_owned[number] = shiny
	_fossils.erase(number)
	_missing.erase(number)
	_health.erase(number)
	_bag = _bag.filter(func(thing: EvolutionThing) -> bool: return thing.into != number)
	_open_generations()
	return true


## An owned one becomes shiny. Says whether it was not before.
func make_shiny(number: int) -> bool:
	if not owns(number) or is_shiny(number):
		return false
	_owned[number] = true
	return true


## Says in words how somebody can be had.
func hints() -> DexHints:
	return DexHints.new(self, _rules)


## Everything a round has changed.
func book(result: RoundResult) -> RoundReward:
	return RoundBooking.new(self).book(result)


## Something else than defeated enemies has paid for all of it.
func pay_egg(first: int) -> void:
	_fossils[first] = true


## The next egg of the family has the highest chance to be shiny. Says whether that is new.
func brighten_egg(first: int) -> bool:
	if _bright.has(first) or is_shiny(first) or way_to(first) != FamilyBook.Way.EGG:
		return false
	_bright[first] = true
	return true


## It has led a round.
func note_lead(number: int, result: RoundResult) -> void:
	var leader: DexEntry = _entry(number)
	leader.rounds += 1
	_rounds[number] = leader.rounds
	leader.note_level(result.level)
	leader.defeated_as_leader += maxi(0, result.defeated)
	leader.bosses += maxi(0, result.stages)
	if result.deeds.has(number):
		leader.deeds.add(result.deeds[number])
	leader.unlock(result.learned.get(number, PackedStringArray()) as PackedStringArray)


## False if it has one already.
func crown(number: int) -> bool:
	var winner: DexEntry = _entry(number)
	if winner.has_crown:
		return false
	winner.has_crown = true
	return true


## Those that were defeated most, each kind for itself.
func most_defeated(most: int) -> Array[int]:
	var order: PackedVector2Array = []
	for number: int in _defeated:
		order.append(Vector2(-_defeated[number], number))
	order.sort()
	var found: Array[int] = []
	for place: Vector2 in order.slice(0, most):
		found.append(roundi(place.y))
	return found


func count_shinies() -> int:
	return _owned.values().count(true)


func way_to(number: int) -> FamilyBook.Way:
	return FamilyBook.of(generation).way_to(number)


## The first stage of its family in the open generations.
func first_stage(number: int) -> int:
	return FamilyBook.of(generation).first_stage(number)


## The species that has to come next on the way to this one: 4 for Glurak as long as Glumanda is missing.
## 0 if it is owned already or its generation is not open yet.
func next_step_to(number: int) -> int:
	if owns(number) or way_to(number) == FamilyBook.Way.LATER:
		return 0
	while first_stage(number) != number and not owns(SpeciesBook.record(number).evolves_from):
		number = SpeciesBook.record(number).evolves_from
	return number


## What its egg costs in defeated enemies, 0 if it has none.
func price(number: int) -> int:
	if way_to(number) != FamilyBook.Way.EGG:
		return 0
	var catch_rate: int = maxi(_rules.rarest_catch_rate, SpeciesBook.record(number).catch_rate)
	return maxi(_rules.lowest_price, roundi(_rules.price_factor / catch_rate))


func count(number: int, amount: int) -> void:
	_defeated[number] = _defeated.get(number, 0) + amount
	for type: PokeType.Kind in SpeciesBook.record(number).types:
		_by_type[type] = _by_type.get(type, 0) + amount


## The same, but a fossil or the rival pays for all of it.
func paid_of_family(number: int) -> int:
	var defeated: int = defeated_of_family(number)
	return maxi(defeated, price(first_stage(number))) if _fossils.has(first_stage(number)) else defeated


## The legend can show up: what it wants is done, or it has been a boss before.
func is_called(number: int) -> bool:
	if _met.has(number) or health(number) < 1.0 or number == FamilyBook.of(generation).last_legend:
		return true
	return open_needs(number).is_empty() if not LegendBook.needs(number).is_empty() else left_to_call(number) == 0


## Those that are still missing or have not led a round yet, for a legend that wants somebody.
func open_needs(number: int) -> Array[int]:
	return LegendBook.needs(number).filter(func(need: int) -> bool: return not owns(need) or SpeciesBook.since(need) < SpeciesBook.since(number) and rounds_led(need) == 0)


## Enemies of its type that still have to be beaten.
func left_to_call(number: int) -> int:
	return maxi(0, _rules.legend_call - (_by_type.get(SpeciesBook.record(number).types[0], 0) as int))


func defeated_of_family(number: int) -> int:
	var sum: int = 0
	for member: int in FamilyBook.of(generation).members(first_stage(number)):
		sum += _defeated.get(member, 0)
	return sum


## The egg is paid and waits for a mark of the nest.
func is_ready(number: int) -> bool:
	return way_to(number) == FamilyBook.Way.EGG and not owns(number) and paid_of_family(number) >= price(number)


## Missing first stages whose egg is paid, by number.
func ready_eggs() -> Array[int]:
	return _missing.filter(is_ready)


## Missing first stages whose egg is not paid yet, the nearest first. If they are equally far, the cheaper one.
func unpaid_eggs() -> Array[int]:
	var order: PackedVector3Array = [] # sorts by x, then y, then z
	for number: int in _missing:
		if way_to(number) == FamilyBook.Way.EGG:
			var cost: int = price(number)
			var paid: int = paid_of_family(number)
			if paid < cost:
				order.append(Vector3(-float(paid) / cost, cost, number))
	order.sort()
	var found: Array[int] = []
	for place: Vector3 in order:
		found.append(roundi(place.z))
	return found


## Somebody who hatched and is not shiny. More defeated ones of the family pay for another egg that can be.
func wants_second(first: int) -> bool:
	return owns(first) and not is_shiny(first) and way_to(first) == FamilyBook.Way.EGG


## Defeated since the last egg of the family.
func paid_for_second(first: int) -> int:
	return maxi(0, defeated_of_family(first) - (_spent.get(first, 0) as int))


func is_second_ready(first: int) -> bool:
	return wants_second(first) and paid_for_second(first) >= price(first)


## Those that are paid, the family that was hunted most first.
func second_eggs() -> Array[int]:
	var found: Array[int] = []
	for number: int in _order:
		if is_second_ready(number):
			found.append(number)
	found.sort_custom(func(a: int, b: int) -> bool:
		var first: float = float(paid_for_second(a)) / price(a)
		var second: float = float(paid_for_second(b)) / price(b)
		return first > second if first != second else a < b)
	return found


## Of the next egg of a family to be shiny, without what a golden mark adds. The first one has a chance only after a shiny one was beaten.
func egg_chance(first: int) -> float:
	if _bright.has(first):
		return _rules.highest_shiny_chance
	return minf(_rules.highest_shiny_chance, _rules.second_chance + _rules.second_step * (_misses.get(first, 0) as int)) if owns(first) else 0.0


## An egg was opened, so a beaten shiny one has done its work.
func dim_egg(first: int) -> void:
	_bright.erase(first)


## A second egg was opened.
func use_second(first: int, was_shiny: bool) -> void:
	_spent[first] = (_spent.get(first, 0) as int) + price(first)
	if was_shiny:
		_misses.erase(first)
	else:
		_misses[first] = (_misses.get(first, 0) as int) + 1


## What the first egg of a family has cost. One that came as a present has used up only what was there.
func _note_spent(number: int) -> void:
	if way_to(number) == FamilyBook.Way.EGG:
		_spent[number] = mini(defeated_of_family(number), price(number))


## Up to date.
func entry(number: int) -> DexEntry:
	var found: DexEntry = _entry(number)
	var way: FamilyBook.Way = way_to(number)
	found.shiny = is_shiny(number)
	found.defeated_alone = _defeated.get(number, 0)
	found.defeated = paid_of_family(number) if way != FamilyBook.Way.LATER else found.defeated_alone
	found.price = price(number)
	found.health = health(number)
	if owns(number):
		found.state = DexEntry.State.OWNED
	elif way == FamilyBook.Way.EGG and found.defeated > 0:
		found.state = DexEntry.State.EGG_READY if found.defeated >= found.price else DexEntry.State.COUNTING
	else:
		found.state = DexEntry.State.SEEN if found.defeated_alone > 0 or _met.has(number) else DexEntry.State.UNKNOWN
	found.wants_second = wants_second(number)
	if found.wants_second:
		found.second_left = maxi(0, found.price - paid_for_second(number))
		found.second_chance = egg_chance(number)
	found.how = hints().how_to_get(found, way)
	return found


## Rounds this one has led.
func rounds_led(number: int) -> int:
	return _rounds.get(number, 0)


func nickname(number: int) -> String:
	return _entry(number).nickname


func rename(number: int, name_: String) -> void:
	if owns(number):
		_entry(number).nickname = DexEntry.clean_name(name_)


## Gives its golden frame away. Whether it can: Prestige.is_ready().
func take_star(number: int) -> void:
	_entry(number).take_star()


func set_favorite(number: int, is_one: bool) -> void:
	if owns(number):
		_entry(number).is_favorite = is_one


## Without a check whether it has this one, see Profile.choose_nature().
func choose_nature(number: int, key: String) -> void:
	if owns(number):
		_entry(number).nature = key


## Generations whose badges are all there.
func open_leagues() -> Array[int]:
	var found: Array[int] = []
	for wanted: int in range(1, generation + 1):
		if GymBook.of(wanted).all(func(gym: GymBook.Gym) -> bool: return gym.id in badges):
			found.append(wanted)
	return found


## The gym leader who waits in arenas of this type, null if there is none.
func next_gym(type: PokeType.Kind) -> GymBook.Gym:
	return GymBook.next(type, generation, badges) if _order.size() >= _rules.gyms_from else null


## It was the boss of a stage.
func meet(number: int) -> void:
	_met[number] = true


## How many ordinary bosses its full health is worth.
func fights(number: int) -> int:
	if not FamilyBook.is_legend(number):
		return 1
	return _rules.strong_legend_fights if SpeciesBook.record(number).total() >= _rules.strong_legend_total else _rules.legend_fights


## Share of its health that is left.
func health(number: int) -> float:
	return _health.get(number, 1.0)


## Fights until it joins, a started one counts.
func fights_left(number: int) -> int:
	return ceili(health(number) * fights(number) - _HAIR)


## Takes a share of the full health. The wound stays.
func hurt(number: int, share: float) -> void:
	var left: float = clampf(health(number) - share, 0.0, 1.0) * fights(number)
	if absf(left - roundf(left)) < _HAIR: # health points are whole numbers, so shares are never exact
		left = roundf(left)
	_health[number] = left / fights(number)


## Missing legends that can be a boss now, by number. The last one of a generation comes only when nobody else is missing.
func legends() -> Array[int]:
	var last: int = FamilyBook.of(generation).last_legend
	var found: Array[int] = []
	var is_alone: bool = true
	for number: int in _missing:
		if way_to(number) == FamilyBook.Way.LEGEND and is_called(number):
			found.append(number)
		if first_stage(number) != last and not SpeciesBook.is_regional(number):
			is_alone = false
	if not is_alone:
		found.erase(last)
	return found


## Legends whose trail the nest can show. If none was called, the trail leads to one of the others, so that a mark is always of use.
func trails() -> Array[int]:
	var called: Array[int] = legends()
	if not called.is_empty():
		return called
	var last: int = FamilyBook.of(generation).last_legend
	return _missing.filter(func(number: int) -> bool: return way_to(number) == FamilyBook.Way.LEGEND and number != last)


## What the nest can put into the bag: things for owned Pokémon that can become somebody who is missing.
func things() -> Array[EvolutionThing]:
	return steps(FamilyBook.Way.THING).filter(func(thing: EvolutionThing) -> bool: return not is_in_bag(thing.into))


## The same for those that evolve by level: a candy makes it happen early.
func candies() -> Array[EvolutionThing]:
	return (steps(FamilyBook.Way.LEVEL) + steps(FamilyBook.Way.FRIENDSHIP)).filter(func(thing: EvolutionThing) -> bool: return not is_in_bag(thing.into))


## Every single evolution from somebody who is owned to somebody who is missing.
func steps(way: FamilyBook.Way) -> Array[EvolutionThing]:
	var found: Array[EvolutionThing] = []
	for number: int in _missing:
		if way_to(number) == way and owns(SpeciesBook.record(number).evolves_from):
			found.append(EvolutionThing.new(SpeciesBook.record(number).evolves_from, number))
	return found


func bag() -> Array[EvolutionThing]:
	return _bag


func put_into_bag(thing: EvolutionThing) -> void:
	_bag.append(thing)


## Something in the bag turns somebody into this species.
func is_in_bag(number: int) -> bool:
	return _bag.any(func(thing: EvolutionThing) -> bool: return thing.into == number)


func to_table() -> Dictionary:
	var data: Dictionary = _rest.duplicate()
	var pokemon: Array[Dictionary] = []
	for number: int in _order:
		pokemon.append(_entry(number).to_table(is_shiny(number)))
	data["pokemon"] = pokemon + _strangers
	SaveFile.put_table(data, "defeated", _by_text(_defeated))
	SaveFile.put_table(data, "health", _by_text(_health))
	data["met"] = _met.keys()
	data["badges"] = badges.duplicate()
	data["rival_wins"] = rival_wins
	data["fossils"] = _fossils.keys()
	data["bright"] = _bright.keys()
	SaveFile.put_table(data, "spent", _by_text(_spent))
	SaveFile.put_table(data, "misses", _by_text(_misses))
	data["bag"] = _bag.map(func(thing: EvolutionThing) -> Array: return [thing.from, thing.into])
	return data


## Leaves out what makes no sense, so that a damaged file costs as little as possible. Only for a new collection.
func restore(data: Dictionary) -> void:
	for saved: Variant in SaveFile.take_list(data, "pokemon"):
		if not saved is Dictionary:
			continue
		var pokemon: Dictionary = saved
		var number: int = SaveFile.take_int(pokemon, "number")
		if not FamilyBook.exists(number):
			pokemon["number"] = number
			_strangers.append(pokemon)
		elif not owns(number):
			_order.append(number)
			_owned[number] = SaveFile.take_bool(pokemon, "shiny")
			_entry(number).restore(pokemon)
			_rounds[number] = _entry(number).rounds
	for number: int in _known_numbers(data, "defeated"):
		_defeated[number] = maxi(0, SaveFile.take_int(data["defeated"] as Dictionary, str(number)))
		for type: PokeType.Kind in SpeciesBook.record(number).types:
			_by_type[type] = _by_type.get(type, 0) + _defeated[number]
	for number: int in RoundMemory.species(SaveFile.take_list(data, "fossils")):
		if not owns(number) and FamilyBook.exists(number):
			_fossils[number] = true
	rival_wins = maxi(0, SaveFile.take_int(data, "rival_wins"))
	for number: int in RoundMemory.species(SaveFile.take_list(data, "bright")):
		_bright[number] = true
	for number: int in _known_numbers(data, "health"):
		var left: float = clampf(SaveFile.take_float(data["health"] as Dictionary, str(number), 1.0), 0.0, 1.0)
		if not owns(number):
			_health[number] = left
	for number: Variant in SaveFile.take_list(data, "met"):
		if (number is float or number is int) and FamilyBook.exists(int(number as float)):
			_met[int(number as float)] = true
	for id: Variant in SaveFile.take_list(data, "badges"):
		if RoundMemory.is_number(id) and GymBook.find(int(id as float)) and not int(id as float) in badges:
			badges.append(int(id as float))
	_missing.clear() # was right for nobody owned
	_open_generations()
	for number: int in _known_numbers(data, "spent"):
		_spent[number] = maxi(0, SaveFile.take_int(data["spent"] as Dictionary, str(number)))
	for number: int in _known_numbers(data, "misses"):
		_misses[number] = maxi(0, SaveFile.take_int(data["misses"] as Dictionary, str(number)))
	for number: int in _order: # hatched before there were second eggs
		if not _spent.has(number):
			_note_spent(number)
	for pair: Variant in SaveFile.take_list(data, "bag"):
		var thing: EvolutionThing = _thing_from(pair)
		if thing != null and not owns(thing.into) and not is_in_bag(thing.into):
			_bag.append(thing)
	_rest = data


func _entry(number: int) -> DexEntry:
	if not _entries.has(number):
		_entries[number] = DexEntry.new(number)
	return _entries[number]


## Opens the next generation as long as nobody is missing, and notes who is missing there.
func _open_generations() -> void:
	while missing_for_next().is_empty():
		_missing.clear()
		for number: int in SpeciesBook.numbers_up_to(generation):
			if not owns(number):
				_missing.append(number)
		if not missing_for_next().is_empty() or generation == SpeciesBook.GENERATIONS or _is_copy:
			return
		generation += 1


## JSON knows only text as a key.
static func _by_text(table: Dictionary) -> Dictionary:
	var data: Dictionary = {}
	for key: int in table:
		data[str(key)] = table[key]
	return data


## The species that a saved table tells something about. Afterwards it is a table for sure.
static func _known_numbers(data: Dictionary, key: String) -> Array[int]:
	data[key] = SaveFile.take_table(data, key)
	var found: Array[int] = []
	for text: String in data[key] as Dictionary:
		if text == str(int(text)) and FamilyBook.exists(int(text)):
			found.append(int(text))
	return found


## Null if it is no pair of species where one becomes the other.
static func _thing_from(pair: Variant) -> EvolutionThing:
	if not pair is Array or (pair as Array).size() != 2 or not (pair[0] is float or pair[0] is int) or not (pair[1] is float or pair[1] is int):
		return null
	var thing: EvolutionThing = EvolutionThing.new(int(pair[0] as float), int(pair[1] as float))
	return thing if FamilyBook.exists(thing.from) and thing.evolution() != null else null
