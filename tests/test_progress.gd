extends TestCase
## What stays between two rounds: collection, nest, goals, numbers. The save file itself is in test_save.gd.

const EGG: FamilyBook.Way = FamilyBook.Way.EGG
const LEVEL: FamilyBook.Way = FamilyBook.Way.LEVEL
const THING: FamilyBook.Way = FamilyBook.Way.THING
const LEGEND: FamilyBook.Way = FamilyBook.Way.LEGEND


## Every species can be had, each in exactly one way. The numbers were counted from species.json with another program.
func test_there_is_a_way_to_everybody() -> void:
	var ways: Dictionary[FamilyBook.Way, int] = {}
	var collection: Collection = Collection.new()
	for generation: int in range(1, SpeciesBook.GENERATIONS + 1):
		equal(collection.generation, generation, "open generation")
		for record: SpeciesRecord in SpeciesBook.of_generation(generation):
			var way: FamilyBook.Way = collection.way_to(record.number)
			ways[way] = ways.get(way, 0) + 1
			if way == LEVEL or way == THING:
				check(record.evolves_from > 0 and collection.way_to(record.evolves_from) != FamilyBook.Way.LATER, record.title + " comes from somebody who can be had")
		if generation < SpeciesBook.GENERATIONS:
			equal(collection.way_to(SpeciesBook.last_of(generation) + 1), FamilyBook.Way.LATER, "the next generation has to wait")
		for record: SpeciesRecord in SpeciesBook.of_generation(generation):
			_give(collection, record.number)
	equal(collection.missing().size(), 57, "only the regional forms")
	for number: int in collection.missing().duplicate():
		var way: FamilyBook.Way = collection.way_to(number)
		ways[way] = ways.get(way, 0) + 1
		check(way != FamilyBook.Way.LATER, "a way to %s" % SpeciesBook.record(number).title)
		_give(collection, number)
	equal(ways, {EGG: 465, LEVEL: 350, LEGEND: 121, THING: 133, FamilyBook.Way.FRIENDSHIP: 13} as Dictionary[FamilyBook.Way, int], "ways")
	equal(collection.generation, SpeciesBook.GENERATIONS, "there is no tenth generation")
	equal(collection.missing().size(), 0, "nothing is missing")


func test_ways_of_a_few() -> void:
	var collection: Collection = Collection.new()
	equal(_ways(collection, [4, 5, 25, 26, 133, 134, 143, 144, 150, 151, 172]), [EGG, LEVEL, EGG, THING, EGG, THING, EGG, LEGEND, LEGEND, LEGEND, FamilyBook.Way.LATER], "in generation 1")
	collection = _with_all(1)
	equal(_ways(collection, [172, 25, 196, 169, 212]), [EGG, FamilyBook.Way.FRIENDSHIP, FamilyBook.Way.FRIENDSHIP, FamilyBook.Way.FRIENDSHIP, THING], "in generation 2 Pikachu comes from Pichu")


func test_first_stages_follow_the_open_generations() -> void:
	var collection: Collection = Collection.new()
	equal(collection.first_stage(26), 25, "Raichu belongs to Pikachu")
	equal(collection.first_stage(6), 4, "Glurak belongs to Glumanda")
	collection = _with_all(1)
	equal(collection.first_stage(26), 172, "with generation 2 to Pichu")


func test_prices_of_eggs() -> void:
	var collection: Collection = Collection.new()
	equal([collection.price(16), collection.price(25), collection.price(147), collection.price(143)], [784, 1053, 4444, 8000], "Taubsi, Pikachu, Dratini, Relaxo")
	equal([collection.price(5), collection.price(144)], [0, 0], "no egg for Glutexo and Arktos")
	var cheap: GrowthRules = GrowthRules.new()
	cheap.price_factor = 1000.0
	equal(Collection.new(cheap).price(16), cheap.lowest_price, "never cheaper than the lowest price")


func test_every_stage_of_the_family_counts() -> void:
	var collection: Collection = Collection.new()
	collection.count(10, 500)
	collection.count(11, 200)
	collection.count(12, 83)
	equal(collection.defeated_of_family(10), 783, "Raupy, Safcon and Smettbo together")
	equal(collection.defeated_of_family(12), 783, "the same for every member")
	equal([collection.entry(10).defeated, collection.entry(10).defeated_alone, collection.entry(12).defeated_alone], [783, 500, 83], "the entries know both")
	check(not collection.is_ready(10), "one is missing")
	collection.count(12, 1)
	check(collection.is_ready(10), "the egg is paid")
	check(not collection.is_ready(11), "but only for the first stage")
	_give(collection, 10)
	check(not collection.is_ready(10), "who is there needs no egg any more")


func test_a_generation_opens_when_everybody_is_there() -> void:
	var collection: Collection = Collection.new()
	for number: int in range(1, 151):
		check(_give(collection, number), "%d is new" % number)
	equal(collection.generation, 1, "without Mew generation 1 is not complete")
	equal(collection.missing_for_next(), [151], "Mew is missing")
	check(not _give(collection, 152), "nobody from generation 2 yet")
	_give(collection, 151)
	equal(collection.generation, 2, "generation 2 is open")
	equal(collection.missing_for_next().size(), 100, "with a hundred species")
	equal([collection.owned_in(1), collection.owned_in(2)], [151, 0], "owned in each generation")
	check(not _give(collection, 1), "nobody comes twice")


func test_entries() -> void:
	var collection: Collection = Collection.new()
	equal(collection.entry(16).state, DexEntry.State.UNKNOWN, "never met")
	collection.count(17, 3)
	equal(collection.entry(17).state, DexEntry.State.SEEN, "Tauboga evolves, so it is only seen")
	equal(collection.entry(16).state, DexEntry.State.COUNTING, "its defeats pay for the egg of Taubsi")
	near(collection.entry(16).share(), 3.0 / 784.0, "how far the egg is")
	collection.count(16, 800)
	equal(collection.entry(16).state, DexEntry.State.EGG_READY, "the egg is paid")
	equal(collection.entry(16).share(), 1.0, "more than enough is enough")
	_give(collection, 16)
	equal(collection.entry(16).state, DexEntry.State.OWNED, "it hatched")
	equal(collection.entry(18).state, DexEntry.State.UNKNOWN, "Tauboss was never met")
	equal(collection.entry(144).state, DexEntry.State.UNKNOWN, "neither was Arktos")
	collection.meet(144)
	equal(collection.entry(144).state, DexEntry.State.SEEN, "now it was the boss")
	equal(collection.entry(172).state, DexEntry.State.UNKNOWN, "Pichu comes later")


## German sentences for the Pokédex.
func test_how_to_get_them() -> void:
	var collection: Collection = Collection.new()
	collection.count(147, 1324)
	equal(collection.entry(147).how, "Besiege noch 3.120 Pokémon dieser Familie (Typ Drache) für das Ei.", "Dratini")
	collection.count(147, 9999)
	equal(collection.entry(147).how, "Ei bereit. Es fehlt eine Marke im Nest.", "a paid egg")
	equal(collection.entry(5).how, "Entwickelt sich aus Glumanda ab Level 16.", "Glutexo")
	equal(collection.entry(26).how, "Entwickelt sich aus Pikachu mit „Donnerstein“ aus dem Nest.", "Raichu")
	equal(collection.entry(144).how, "Arktos erscheint nach 800 weiteren Gegnern vom Typ Eis.", "Arktos was not called yet")
	collection.meet(144)
	equal(collection.entry(144).how, "Boss in Arenen vom Typ Eis oder Flug, noch 2 Kämpfe.", "Arktos")
	equal(collection.entry(150).how, "Mewtu erscheint, sobald du Arktos, Zapdos und Lavados hast.", "Mewtu")
	equal(collection.entry(151).how, "Erscheint als Boss, wenn sonst alle aus Generation 1 vorhanden sind.", "Mew")
	equal(collection.entry(152).how, "Gehört zu Generation 2. Dafür brauchst du alle bis Nr. 151.", "Endivie")


func test_legends_keep_their_wounds() -> void:
	var collection: Collection = Collection.new()
	equal([collection.fights(144), collection.fights(150), collection.fights(143)], [2, 3, 1], "Arktos, Mewtu and Relaxo in ordinary bosses")
	collection.hurt(144, 0.3)
	near(collection.health(144), 0.7, "it keeps the wound")
	near(collection.entry(144).share(), 0.3, "the entry shows how far it is")
	check(collection.entry(144).how.ends_with("noch 2 Kämpfe."), "1.4 fights are two")
	collection.hurt(144, 0.2)
	check(collection.entry(144).how.ends_with("noch 1 Kampf."), "exactly one is left")
	collection.hurt(144, 5.0)
	equal(collection.health(144), 0.0, "never below nothing")


## The last one of a generation shows up when nobody else is missing. In generation 7 that is Meltan, although Melmetal comes only after it.
func test_the_last_legend() -> void:
	var collection: Collection = Collection.new()
	equal(collection.legends(), [], "nobody was called")
	for number: int in [144, 145, 146, 150, 151, 1053, 1054, 1055]:
		collection.meet(number)
	equal(collection.legends(), [144, 145, 146, 150, 1053, 1054, 1055], "Mew does not come yet")
	collection = _with_all(1, [151, 26])
	equal(collection.legends(), [], "Raichu is still missing")
	_give(collection, 26)
	equal(collection.legends(), [151], "now Mew comes")
	collection = _with_all(7, [808, 809])
	equal(collection.legends(), [808], "only Meltan and what comes from it are missing")
	collection = _with_all(7, [808, 809, 807])
	collection.meet(807)
	equal(collection.legends(), [807], "somebody else is missing")


func test_legends_want_something_first() -> void:
	var collection: Collection = Collection.new()
	check(not collection.is_called(144) and not collection.is_called(150), "nobody is called")
	collection.count(124, 799) # Rossana is ice
	check(not collection.is_called(144), "one is missing")
	collection.count(124, 1)
	check(collection.is_called(144) and 144 in collection.legends(), "enough ice")
	for number: int in [144, 145]:
		_give(collection, number)
	equal(collection.open_needs(150), [146] as Array[int], "one bird is missing")
	_give(collection, 146)
	check(collection.is_called(150), "all three birds")
	collection = _with_all(1)
	equal(collection.open_needs(249), [144, 145, 146] as Array[int], "the birds have to lead a round for Lugia")
	check(collection.entry(249).how.ends_with("nach je einer Runde mit Arktos, Zapdos und Lavados."), collection.entry(249).how)
	collection = Collection.new()
	collection.hurt(150, 0.2)
	check(collection.is_called(150), "a wounded one stays")
	for number: int in LegendBook.all():
		for need: int in LegendBook.needs(number):
			check(FamilyBook.is_legend(need) and SpeciesBook.since(need) <= SpeciesBook.since(number), "%d is there for %d" % [need, number])


func test_things_for_the_bag() -> void:
	var collection: Collection = Collection.new()
	equal(collection.things().size(), 0, "nobody is there")
	_give(collection, 133)
	equal(_labels(collection.things()), ["Wasserstein für Evoli", "Donnerstein für Evoli", "Feuerstein für Evoli"], "Evoli has three ways in generation 1")
	collection.put_into_bag(EvolutionThing.new(133, 135))
	equal(_labels(collection.things()), ["Wasserstein für Evoli", "Feuerstein für Evoli"], "what is in the bag is not offered again")
	equal(_labels(collection.bag()), ["Donnerstein für Evoli"], "the bag")
	_give(collection, 135)
	equal(collection.bag().size(), 0, "it was used up")
	_give(collection, 136)
	equal(_labels(collection.things()), ["Wasserstein für Evoli"], "who is there needs no stone")


## Each evolution that does not come with the level has a thing with a German name.
func test_every_thing_has_a_name() -> void:
	var titles: Dictionary[String, int] = {}
	for number: int in range(1, SpeciesBook.count() + 1):
		for evolution: EvolutionRecord in SpeciesBook.record(number).evolutions:
			var thing: EvolutionThing = EvolutionThing.new(number, evolution.into)
			check(thing.title().length() > 3 and not "_" in thing.title(), "%s → %s: <%s>" % [SpeciesBook.record(number).title, SpeciesBook.record(evolution.into).title, thing.title()])
			titles[thing.title()] = titles.get(thing.title(), 0) + 1
	equal(titles["Sonderbonbon"], 356, "evolutions by level can only be helped with a candy: 350 species and six that got a baby later, like Elektek")
	equal(EvolutionThing.new(64, 65).label(), "Verbindungsschnur für Kadabra", "a trade")
	equal(EvolutionThing.new(113, 242).label(), "Sanftglocke für Chaneira", "friendship")
	equal(EvolutionThing.new(366, 368).label(), "Abyssschuppe für Perlu", "a thing it carries while being traded")


## The arenas come from the ArenaBook. Only what the collection needs is worked out here: who lives there and how often.
func test_arenas_come_from_the_book() -> void:
	equal(ArenaTable.all().size(), ArenaBook.all().size(), "all of them")
	for data: ArenaData in ArenaBook.all():
		var arena: ArenaTable.Arena = ArenaTable.find(data.id)
		equal([arena.title, arena.types[0]], [data.title, data.main_type], "title and main type of %s" % data.id)
		var sum: float = 0.0
		for i: int in arena.types.size():
			sum += arena.shares[arena.types[i]]
			if i > 1:
				check(arena.shares[arena.types[i]] <= arena.shares[arena.types[i - 1]], "%s: the most frequent first" % data.id)
		near(sum, 1.0, "%s: all shares together" % data.id)
		check(arena.shares[data.main_type] > 0.4 and arena.types.size() > 1, "%s has a main ground and others" % data.id)
	equal(ArenaTable.find(&"nowhere"), null, "no such arena")
	for i: int in range(1, ArenaBook.all().size()):
		var before: ArenaData = ArenaBook.all()[i - 1]
		var after: ArenaData = ArenaBook.all()[i]
		check(before.main_type < after.main_type or before.main_type == after.main_type and String(before.id) < String(after.id), "%s comes before %s at every start" % [before.id, after.id])
	var volcano: ArenaTable.Arena = ArenaTable.find(&"volcano")
	equal(volcano.types.slice(0, 2), [PokeType.Kind.FIRE, PokeType.Kind.ROCK] as Array[PokeType.Kind], "rock is the neighbour of the volcano")


func test_arenas_open_with_three_families() -> void:
	var closed: Array[Array] = []
	for generation: int in range(1, 5):
		var types: Dictionary[PokeType.Kind, bool] = {}
		for arena: ArenaTable.Arena in ArenaTable.open_in(generation):
			types[arena.types[0]] = true
		closed.append(PokeType.Kind.values().filter(func(type: PokeType.Kind) -> bool: return not types.has(type)).map(func(type: PokeType.Kind) -> String: return PokeType.title(type)))
	equal(closed, [["Geist", "Drache"], [], [], []] as Array[Array], "types that are not a main ground yet")
	equal(Array(FamilyBook.of(1).of_type(PokeType.Kind.ICE)), [124, 131, 1029, 1031, 1052], "the regional forms make it an arena")
	equal(FamilyBook.of(1).of_type(PokeType.Kind.FLYING).find(4), -1, "there are enough birds without Glumanda")


## Whoever has an egg or is a legend is at home in an arena that is open: on the main ground or the one beside it.
func test_everybody_has_a_home() -> void:
	var homeless: Array[String] = []
	for generation: int in range(1, SpeciesBook.GENERATIONS + 1):
		var book: FamilyBook = FamilyBook.of(generation)
		for number: int in SpeciesBook.numbers_up_to(generation):
			if book.first_stage(number) != number:
				continue
			var title: String = SpeciesBook.record(number).title
			var homes: Array[ArenaTable.Arena] = ArenaTable.homes_of(number, generation)
			check(not homes.is_empty(), "%s has a home in generation %d" % [title, generation])
			if not homes[0].is_near(book.grounds_of(number)):
				homeless.append("%s %d" % [title, generation])
			for home: ArenaTable.Arena in homes:
				check(home.share_of(book.grounds_of(number)) > 0.0, "the ground of %s is in %s" % [title, home.title])
	equal(homeless, ["Dratini 1"], "there is no arena for dragons yet")
	equal(FamilyBook.of(1).grounds_of(86), [PokeType.Kind.WATER] as Array[PokeType.Kind], "there is enough ice without Jurob")


func test_levels_fill_the_nest() -> void:
	var nest: Nest = Nest.new(Collection.new(), 1)
	equal([nest.levels, nest.open_marks, nest.is_golden_next], [0, 0, false], "at the beginning")
	equal(nest.add_levels(74), 0, "no mark yet")
	equal(nest.choices().size(), 0, "no mark, no cards")
	equal(nest.take(0), null, "nothing to take")
	equal(nest.add_levels(62), 1, "the first mark")
	equal([nest.levels, nest.total_levels, nest.open_marks], [36, 136, 1], "the rest is kept")
	equal(nest.add_levels(264), 3, "three at once")
	equal([nest.levels, nest.total_levels, nest.open_marks], [0, 400, 4], "exactly full")


func test_a_mark_is_a_choice() -> void:
	var collection: Collection = _team()
	for number: int in [16, 19, 21, 147]:
		collection.count(number, 9999)
	var nest: Nest = Nest.new(collection, 1)
	nest.add_levels(200)
	equal(nest.choices().filter(func(card: NestCard) -> bool: return card.kind == NestCard.Kind.EGG).map(func(card: NestCard) -> int: return card.number), [16, 19, 21, 147], "every egg that is paid")
	var kinds: Array[NestCard.Kind] = []
	for card: NestCard in nest.choices():
		kinds.append(card.kind)
		check(not card.is_gift and card.title() != "" and card.text() != "", "a paid egg or a thing with a text")
	check(NestCard.Kind.EGG in kinds and NestCard.Kind.THING in kinds, "eggs and things are both there")
	var before: Array[String] = _titles(nest)
	equal(_titles(nest), before, "asking again changes nothing")
	collection.count(41, 9999)
	nest.refresh()
	equal(nest.choices().size(), before.size() + 1, "another one that is paid joins them")
	var egg: int = nest.choices()[0].number
	var result: NestResult = nest.take(0)
	equal([result.number, result.golden, result.thing, result.legend], [egg, false, null, null], "an egg hatched")
	check(collection.owns(egg), "it belongs to the player")
	equal(nest.open_marks, 1, "one mark is used up")
	equal(nest.choices().filter(func(card: NestCard) -> bool: return card.number == egg and not card.is_second).size(), 0, "the first egg hatches only once")
	check(nest.is_golden_next, "the second mark is golden")
	var things: Array[NestCard] = nest.choices().filter(func(card: NestCard) -> bool: return card.kind == NestCard.Kind.THING)
	result = nest.take(nest.choices().find(things[0]))
	equal(_labels([result.thing]), _labels(collection.bag()), "a thing lies in the bag")
	check(result.golden and nest.open_marks == 0 and nest.choices().is_empty(), "all marks are used up")


func test_the_wanted_one_is_among_the_cards() -> void:
	for seed_number: int in 20:
		var collection: Collection = _team()
		for record: SpeciesRecord in SpeciesBook.of_generation(1):
			collection.count(record.number, 9999)
		var nest: Nest = Nest.new(collection, seed_number)
		nest.wanted = [147, 26, 143, 134][seed_number % 4]
		nest.add_levels(100)
		check(nest.choices().any(nest.is_wanted), "%s is there" % SpeciesBook.record(nest.wanted).title)


func test_without_a_paid_egg_the_nest_helps() -> void:
	var collection: Collection = Collection.new()
	_give(collection, 4)
	collection.count(147, 2000) # 45 %
	collection.count(16, 300) # 38 %
	var nest: Nest = Nest.new(collection, 1)
	nest.add_levels(100)
	equal(_titles(nest), ["Ei von Dratini"], "the nearest egg, and nobody can evolve with a thing")
	check(nest.choices()[0].is_gift, "the nest gives the rest")
	nest.take(0)
	check(collection.owns(147), "Dratini hatched")


func test_only_legends_are_missing() -> void:
	var collection: Collection = _with_all(1, [144, 150, 151])
	collection.hurt(144, 0.4)
	var nest: Nest = Nest.new(collection, 1)
	nest.add_levels(500)
	equal(_sorted(_titles(nest)), ["Spur von Arktos"], "Mewtu wants Arktos first, and Mew comes last")
	var result: NestResult = nest.take(_titles(nest).find("Spur von Arktos"))
	equal(result.legend.number, 144, "Arktos lost a fight")
	near(result.legend.after, 0.1, "one of two")
	check(not result.legend.has_joined() and not collection.owns(144), "not enough yet")
	result = nest.take(_titles(nest).find("Spur von Arktos"))
	check(result.legend.has_joined() and collection.owns(144), "now it joined")
	equal(collection.entry(144).origin, DexEntry.Origin.TRAIL, "because of its trail")


## Nothing but evolutions by level is missing: a candy brings them early.
func test_only_late_evolutions_are_missing() -> void:
	var collection: Collection = _with_all(1, [149, 6])
	var nest: Nest = Nest.new(collection, 1)
	nest.add_levels(300)
	equal(_sorted(_titles(nest)), ["Sonderbonbon für Dragonir", "Sonderbonbon für Glutexo"], "candies")
	nest.take(0)
	equal(nest.choices().size(), 1, "the other one")
	nest.take(0)
	equal([nest.choices().size(), nest.open_marks], [0, 1], "everything is in the bag, so the mark waits")
	_give(collection, 149)
	_give(collection, 6)
	nest.refresh()
	check(not nest.choices().is_empty() and collection.generation == 2, "generation 2 brings new cards for it")


## Chance 2 %, 1 point more after every miss.
func test_every_second_mark_can_bring_a_shiny() -> void:
	var golden: int = 0
	var shinies: int = 0
	for seed_number: int in 12:
		var collection: Collection = Collection.new()
		_give(collection, 1)
		var nest: Nest = Nest.new(collection, seed_number)
		nest.add_levels(100 * 60)
		var chance: float = 0.02
		for i: int in range(1, 61):
			equal(nest.is_golden_next, i % 2 == 0, "mark %d" % i)
			near(nest.shiny_chance, chance, "chance at mark %d" % i)
			var result: NestResult = nest.take(0)
			equal(collection.is_shiny(result.number), result.shiny, "it stays shiny")
			if result.golden:
				golden += 1
				shinies += 1 if result.shiny else 0
				chance = 0.02 if result.shiny else minf(0.1, chance + 0.01)
			else:
				check(not result.shiny, "only at golden marks")
	near(float(shinies) / golden, 0.09, "it grows up to one in ten", 0.05)


## Up to 1.0.8 the chance began at 10 % and grew by 5 points. Whoever has waited keeps the misses.
func test_an_old_chance_is_put_right() -> void:
	for pair: Array in [[0.1, 0.02], [0.15, 0.03], [0.3, 0.06], [0.9, 0.1]]:
		var nest: Nest = Nest.new(_team(), 1)
		nest.restore({ "shiny_chance": pair[0] })
		near(nest.shiny_chance, pair[1] as float, "%s before" % pair[0])
		var again: Nest = Nest.new(_team(), 1)
		again.restore(JSON.parse_string(JSON.stringify(nest.to_table())) as Dictionary)
		near(again.shiny_chance, pair[1] as float, "only once")


## A golden mark that hits always brings a shiny Pokémon, also when the card was a thing.
func test_a_shiny_egg_on_top() -> void:
	var extra: int = 0
	for seed_number: int in 200:
		var collection: Collection = _team()
		collection.count(147, 9999)
		var nest: Nest = Nest.new(collection, seed_number)
		nest.add_levels(200)
		nest.take(0)
		var result: NestResult = nest.take(nest.choices().find_custom(func(card: NestCard) -> bool: return card.kind == NestCard.Kind.THING))
		check(result.golden and result.thing != null, "a golden thing")
		equal(result.number > 0, result.shiny, "an egg on top only if it is shiny")
		if result.shiny:
			extra += 1
			check(collection.owns(result.number) and collection.is_shiny(result.number), "it hatched")
	check(extra > 0 and extra < 12, "about one in fifty: %d of 200" % extra)


## Whoever is there already can hatch once more, and then it can be shiny.
func test_a_second_egg() -> void:
	var collection: Collection = Collection.new()
	collection.count(50, 300)
	collection.count(51, 100)
	var price: int = collection.price(50)
	_give(collection, 50)
	equal([collection.wants_second(50), collection.paid_for_second(50), collection.is_second_ready(50)], [true, 0, false], "what the first one has used up is gone")
	collection.count(51, price - 1)
	check(not collection.is_second_ready(50), "one is missing")
	collection.count(50, 1)
	equal(collection.second_eggs(), [50] as Array[int], "every stage of the family counts")
	equal(collection.copy().second_eggs(), [50] as Array[int], "also for a copy")
	var twin: Collection = Collection.new()
	twin.restore(JSON.parse_string(JSON.stringify(collection.to_table())) as Dictionary)
	equal([twin.second_eggs(), twin.paid_for_second(50)], [[50], price], "also after a restart")
	collection.make_shiny(50)
	check(not collection.wants_second(50) and collection.second_eggs().is_empty(), "a shiny one needs none")


## 2 %, 2 points more after every miss, but never more than 10 %.
func test_a_second_egg_can_be_shiny() -> void:
	var needed: Array[int] = []
	needed.resize(12)
	for seed_number: int in 200:
		var collection: Collection = Collection.new()
		_give(collection, 50)
		collection.count(50, collection.price(50) * needed.size())
		var nest: Nest = Nest.new(collection, seed_number, _never_golden())
		nest.add_levels(100 * needed.size())
		for i: int in needed.size():
			near(collection.egg_chance(50), minf(0.1, 0.02 + 0.02 * i), "chance of egg %d" % i)
			var at: int = nest.choices().find_custom(func(card: NestCard) -> bool: return card.is_second)
			check(at >= 0 and nest.choices()[at].title() != "" and nest.choices().size() > 1, "beside those that are missing")
			var paid: int = collection.paid_for_second(50)
			var result: NestResult = nest.take(at)
			equal([result.number, result.shiny, result.is_exciting()], [50, collection.is_shiny(50), true], "what is said is true")
			equal(collection.owned().count(50), 1, "nobody is there twice")
			if result.shiny:
				needed[i] += 1
				break
			equal(collection.paid_for_second(50), paid - collection.price(50), "it is used up")
	check(needed[0] < 12, "hardly ever at once: %d of 200" % needed[0])
	var half: int = needed[0] + needed[1] + needed[2] + needed[3] + needed[4]
	check(half > 32 and half < 76, "every fourth one after five eggs: %d of 200" % half)


## Everything that is missing lies in the bag. The mark offers second eggs, and something new as soon as that is possible again.
func test_second_eggs_do_not_block_a_mark() -> void:
	var collection: Collection = _with_all(1, [6])
	collection.put_into_bag(EvolutionThing.new(5, 6))
	collection.count(50, 9999)
	var nest: Nest = Nest.new(collection, 1)
	nest.add_levels(100)
	equal(_titles(nest), ["Weiteres Ei von Digda"], "better than waiting")
	_give(collection, 6)
	nest.refresh()
	check(nest.choices().any(func(card: NestCard) -> bool: return not card.is_second), "generation 2 is open: %s" % [_titles(nest)])


## Saved before there were second eggs: what was beaten beyond the price of the first egg counts.
func test_second_eggs_in_an_old_save() -> void:
	var collection: Collection = Collection.new()
	collection.count(50, 5000)
	_give(collection, 50)
	var data: Dictionary = collection.to_table()
	data.erase("spent")
	data.erase("misses")
	var old: Collection = Collection.new()
	old.restore(data)
	equal(old.paid_for_second(50), 5000 - old.price(50), "all the others")


func _never_golden() -> GrowthRules:
	var rules: GrowthRules = GrowthRules.new()
	rules.golden_every = 1000
	return rules


## Everything is there: from now on the nest brings shiny ones.
func test_the_nest_never_runs_dry() -> void:
	var collection: Collection = _with_all(9)
	var nest: Nest = Nest.new(collection, 1)
	nest.add_levels(300)
	var collection_size: int = nest.choices().size()
	check(collection_size > 400, "all of them")
	for i: int in 3:
		equal(nest.choices().size(), collection_size - i, "everybody who is not shiny yet")
		var result: NestResult = nest.take(1)
		check(result.shiny and collection.is_shiny(result.number), "a shiny one, for sure")


func _titles(nest: Nest) -> Array[String]:
	var found: Array[String] = []
	for card: NestCard in nest.choices():
		found.append(card.title())
	return found


func _sorted(list: Array[String]) -> Array[String]:
	var copy: Array[String] = list.duplicate()
	copy.sort()
	return copy


## Pikachu, Evoli and Nebulak: things for four evolutions.
func _team() -> Collection:
	var collection: Collection = Collection.new()
	for number: int in [25, 133, 92]:
		_give(collection, number)
	return collection


func _ways(collection: Collection, numbers: Array[int]) -> Array[FamilyBook.Way]:
	var found: Array[FamilyBook.Way] = []
	for number: int in numbers:
		found.append(collection.way_to(number))
	return found


func _labels(things: Array[EvolutionThing]) -> Array[String]:
	var found: Array[String] = []
	for thing: EvolutionThing in things:
		found.append(thing.label())
	return found


func _give(collection: Collection, number: int) -> bool:
	return collection.add(number, false, DexEntry.Origin.EGG)


## Everybody up to this generation, except these.
func _with_all(generation: int, without: Array[int] = []) -> Collection:
	var collection: Collection = Collection.new()
	for number: int in SpeciesBook.numbers_up_to(generation):
		if not number in without:
			_give(collection, number)
	return collection
