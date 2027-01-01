extends TestCase
## What the profile gives to a round and what it makes of the result.

const WATER: PokeType.Kind = PokeType.Kind.WATER


func test_who_lives_in_an_arena() -> void:
	var profile: Profile = _profile([4])
	var arena: ArenaTable.Arena = ArenaTable.find(_arena(WATER))
	var stage: StageSetup = profile.stage_for(arena.id)
	equal(stage.arena, arena.id, "the arena")
	equal(stage.families.size(), 18, "an entry for every type")
	for type: PokeType.Kind in stage.families:
		var living: PackedInt32Array = stage.families[type]
		var regional: Array = Array(living).filter(func(first: int) -> bool: return SpeciesBook.is_regional(first))
		var usual: Array = regional.map(func(first: int) -> int: return SpeciesBook.record(first).national)
		var room: int = 3 if type == WATER else 2 if type == arena.types[1] else 1
		check(living.size() >= room and living.size() <= room + regional.size(), "%d families on %s" % [living.size(), PokeType.title(type)])
		for first: int in living:
			check(SpeciesBook.record(first).hatches_with(1) and not FamilyBook.is_legend(first), "%s is a first stage" % SpeciesBook.record(first).title)
			check(first in FamilyBook.of(1).of_type(type) or first in usual, "%s belongs to %s" % [SpeciesBook.record(first).title, PokeType.title(type)])
	for first: int in stage.families[WATER]:
		equal([stage.defeated[first], stage.prices[first]], [0, profile.entry(first).price], "the panel knows the egg of %s" % SpeciesBook.record(first).title)


## Dratini has no arena of its own in generation 1. Where one goes to look for it, it also comes to the main ground.
func test_a_target_without_a_home_is_a_guest() -> void:
	var profile: Profile = _profile([4])
	profile.pinned = 147
	var offer: ArenaOffer = profile.offers()[1]
	equal([offer.number, offer.stage.target], [147, 147], "the offer is about Dratini")
	check(PokeType.Kind.DRAGON in offer.types and offer.types[0] != PokeType.Kind.DRAGON, "in an arena of another type with a little of its own")
	var beside: Array = Array(offer.stage.families[offer.types[0]])
	equal([beside[0], beside.size()], [147, 3 + beside.filter(func(first: int) -> bool: return SpeciesBook.is_regional(first)).size()], "as one of the three on the main ground, a regional form brings the usual one")
	check(not 147 in profile.stage_for(_arena(PokeType.Kind.ELECTRIC)).families[PokeType.Kind.ELECTRIC], "but not everywhere")


## An arena that is not open yet, for trying it out.
func test_closed_arenas_can_be_played_too() -> void:
	for arena: ArenaTable.Arena in ArenaTable.all():
		var stage: StageSetup = Profile.new().stage_for(arena.id)
		check(stage.boss > 0 and SpeciesBook.since(stage.boss) == 1, "%s has a boss" % arena.title)
		for type: PokeType.Kind in stage.families:
			check(not stage.families[type].is_empty(), "somebody lives on %s in %s" % [PokeType.title(type), arena.title])


## Arenas may get another key or disappear while somebody has them in the save file.
func test_arenas_that_are_gone() -> void:
	var profile: Profile = _profile([4, 16], { "arenas": ["gone_1", "gone_2"], "nest": { "levels": 5 } })
	equal(profile.offers().size(), 3, "offers")
	check(profile.setup_for(4, profile.offers()[0].arena).stage.boss > 0, "and a round")


func test_missing_ones_come_first() -> void:
	var owned: Array[int] = []
	for number: int in _everybody(1):
		if not number in [60, 116, 151]:
			owned.append(number)
	for round_number: int in 10:
		var stage: StageSetup = _profile(owned, { "numbers": { "rounds": round_number } }).stage_for(_arena(WATER))
		check(60 in stage.families[WATER] and 116 in stage.families[WATER], "Quapsel and Seeper are missing")
		equal(stage.prices.keys().filter(func(first: int) -> bool: return stage.is_missing(first) and not first in [60, 116]), [], "who is there has only the price of a second egg")
		check(stage.seconds.all(func(first: int) -> bool: return first in owned and stage.prices.has(first)), "and only who is there")


func test_the_target_comes_more_often() -> void:
	var profile: Profile = _profile([4])
	profile.pinned = 9 # Turtok: the way begins with the egg of Schiggy
	var stage: StageSetup = profile.stage_for(_arena(WATER))
	equal([stage.target, stage.families[WATER][0]], [7, 7], "Schiggy")
	var rng: RandomNumberGenerator = RandomNumberGenerator.new()
	rng.seed = 5
	stage.families[WATER] = PackedInt32Array([7, 1, 4]) # all with catch rate 45
	var counted: Dictionary[int, int] = { 7: 0, 1: 0, 4: 0 }
	for i: int in 4000:
		counted[stage.family_on(WATER, rng)] += 1
	near(counted[7] / 4000.0, 0.5, "twice as often as each of the others", 0.03)
	near(counted[1] / 4000.0, 0.25, "the others", 0.03)
	stage.target = 0
	stage.families[WATER] = PackedInt32Array([129, 131]) # catch rates 255 and 45
	var rare: int = 0
	for i: int in 4000:
		rare += 1 if stage.family_on(WATER, rng) == 131 else 0
	near(rare / 4000.0, 0.353, "Lapras is rarer than Karpador, but not five times", 0.03)


func test_a_stage_stays_until_something_was_played() -> void:
	var profile: Profile = _profile([4])
	var first: StageSetup = profile.stage_for(_arena(PokeType.Kind.GRASS))
	var again: StageSetup = profile.stage_for(_arena(PokeType.Kind.GRASS))
	equal([first.families, first.boss, first.target], [again.families, again.boss, again.target], "asking twice gives the same")
	var different: int = 0
	for round_number: int in range(1, 11):
		var later: StageSetup = _profile([4], { "numbers": { "rounds": round_number } }).stage_for(_arena(PokeType.Kind.GRASS))
		different += 1 if later.families != first.families else 0
	check(different >= 8, "other families in other rounds: %d of 10" % different)


func test_ordinary_bosses() -> void:
	var seen: Dictionary[int, bool] = {}
	var from_main_ground: int = 0
	var count: int = 0
	for generation: int in [1, 4, 9]:
		for round_number: int in 6:
			var profile: Profile = _profile(_everybody(generation - 1) + ([4] as Array[int]), { "numbers": { "rounds": round_number } })
			for id: StringName in profile.arenas():
				var stage: StageSetup = profile.stage_for(id)
				if stage.boss_is_legend or stage.gym > 0:
					continue
				var boss: SpeciesRecord = SpeciesBook.record(stage.boss)
				var arena: ArenaTable.Arena = ArenaTable.find(id)
				seen[stage.boss] = true
				count += 1
				from_main_ground += 1 if arena.types[0] in boss.types else 0
				equal([stage.boss_fights, stage.boss_health], [1, 1.0], "an ordinary boss is fresh")
				check(boss.since <= generation and boss.evolutions_with(generation).is_empty() and not FamilyBook.is_legend(boss.number), "%s is a last stage" % boss.title)
				check(arena.is_near(boss.types), "%s suits %s" % [boss.title, id])
				check(boss.total() >= 400, "%s is strong (%d)" % [boss.title, boss.total()])
	check(seen.size() > 60, "many different ones: %d" % seen.size())
	check(from_main_ground > count * 0.6, "mostly from the main ground: %d of %d" % [from_main_ground, count])


func test_no_ultra_beast_before_the_fifth_stage() -> void:
	var rules: GrowthRules = GrowthRules.values()
	var pace: float = rules.legend_pace
	rules.legend_pace = 10000.0
	var profile: Profile = _profile(_everybody(6), { "collection": { "met": UltraWorld.BEASTS + ([785, 786, 787, 788] as Array[int]) } })
	for played: int in [0, 3, 4]:
		var so_far: RoundResult = RoundResult.new()
		so_far.mode = RoundMode.Kind.JOURNEY
		so_far.leader_stages = [4]
		for i: int in played:
			so_far.arenas.append(profile.arenas()[i])
		var beasts: int = 0
		var legends: int = 0
		for arena: StringName in profile.arenas():
			var stage: StageSetup = profile.stage_for(arena, so_far if played > 0 else null)
			legends += 1 if stage.boss_is_legend else 0
			beasts += 1 if stage.boss in UltraWorld.BEASTS else 0
		check(legends > 0, "other legends can be there, stage %d" % (played + 1))
		equal(beasts > 0, played >= 4, "ultra beasts in stage %d: %d" % [played + 1, beasts])
	profile.pinned = UltraWorld.BEASTS[0]
	check(profile.arenas().any(func(arena: StringName) -> bool: return profile.stage_for(arena).boss == UltraWorld.BEASTS[0]), "who hunts one finds it at once")
	rules.legend_pace = pace


func test_legends_as_bosses() -> void:
	var profile: Profile = _profile([4])
	for arena: StringName in profile.arenas():
		check(not profile.stage_for(arena).boss_is_legend, "none in the first rounds")
	profile = _profile([4], { "collection": { "met": [146] } })
	profile.pinned = 146
	var stage: StageSetup = profile.stage_for(_arena(PokeType.Kind.FIRE))
	equal([stage.boss, stage.boss_is_legend, stage.boss_fights, stage.boss_health], [146, true, 2, 1.0], "Lavados waits for who wants it")
	profile = _profile([4], { "collection": { "health": { "146": 0.35 } } })
	stage = profile.stage_for(_arena(PokeType.Kind.FIRE))
	equal([stage.boss, stage.boss_health], [146, 0.35], "a wounded one waits and keeps its wound")
	check(not profile.stage_for(_arena(WATER)).boss_is_legend, "but not where it does not belong")
	var owned: Array[int] = _everybody(1)
	for number: int in [144, 151]:
		owned.erase(number)
	profile = _profile(owned, { "collection": { "met": [144] } })
	for home: ArenaTable.Arena in ArenaTable.homes_of(144, 1):
		equal(profile.stage_for(home.id).boss, 144, "when hardly anybody is missing it always waits in %s" % home.title)
	check(not profile.stage_for(_arena(PokeType.Kind.PSYCHIC)).boss_is_legend, "Mew comes last")
	owned.append(144)
	equal(_profile(owned).stage_for(_arena(PokeType.Kind.PSYCHIC)).boss, 151, "now it comes")


## In the middle of a generation legends show up now and then.
func test_legends_show_up_by_chance() -> void:
	var owned: Array[int] = []
	for number: int in range(1, 60):
		owned.append(number)
	var met: int = 0
	for round_number: int in 300:
		var profile: Profile = _profile(owned, { "numbers": { "rounds": round_number }, "collection": { "met": [144, 145, 146] } })
		met += 1 if profile.stage_for(_arena(PokeType.Kind.FLYING)).boss_is_legend else 0
	check(met > 15 and met < 200, "now and then: in %d of 300 rounds" % met)


## At a rest what the round has brought so far counts already.
func test_a_running_round_counts() -> void:
	var profile: Profile = _profile([4])
	var so_far: RoundResult = _result(profile, { 60: 1700, 61: 100 }, 40)
	so_far.leader_stages = [4, 5, 6]
	so_far.boss_damage = { 146: 0.25 }
	so_far.arenas = [_arena(WATER), _arena(PokeType.Kind.FIRE)]
	profile.pinned = 60
	equal(profile.stage_for(_arena(WATER)).target, 60, "Quapsel is wanted")
	var stage: StageSetup = profile.stage_for(_arena(WATER), so_far)
	check(stage.target != 60, "its egg is paid now, so somebody else is hunted")
	if 60 in stage.families[WATER]:
		equal(stage.defeated[60], 1800, "with what the round has brought")
	equal(profile.stage_for(_arena(PokeType.Kind.FIRE), so_far).boss_health, 0.75, "Lavados was wounded a minute ago")
	for offer: ArenaOffer in profile.offers(so_far):
		check(not offer.arena in so_far.arenas, "somewhere else than just now")
	equal([profile.is_owned(5), profile.entry(60).defeated, profile.numbers.rounds], [false, 0, 0], "but nothing is booked yet")


## Only the first three can be on a card, so they have to be others in every round.
func test_helpers_come_by_chance_alone() -> void:
	var team: Array[int] = []
	team.assign(range(1, 41))
	var first: Dictionary[int, int] = {}
	for played: int in 400:
		var setup: RoundSetup = _profile(team, { "numbers": { "rounds": played } }).setup_for(25, _arena(PokeType.Kind.ELECTRIC))
		for helper: int in setup.helpers.slice(0, 3):
			first[helper] = first.get(helper, 0) + 1
	equal(first.size(), team.size() - 1, "everybody but the leader gets a turn")
	check(first.values().max() < 70, "nobody far more often than the usual 31 times: %d" % first.values().max())


func test_a_whole_setup() -> void:
	var profile: Profile = _profile([4, 16, 25, 133, 1, 7, 43, 60, 66, 92, 95, 98, 129, 147, 79], { "director": 1.25 }, [25, 147])
	var setup: RoundSetup = profile.setup_for(25, _arena(PokeType.Kind.ELECTRIC))
	equal([setup.leader, setup.shiny, setup.generation, setup.director], [25, true, 1, 1.25], "the leader")
	equal(setup.stage.arena, _arena(PokeType.Kind.ELECTRIC), "the first stage")
	equal(setup.helpers.size(), 12, "twelve helpers at most")
	check(not 25 in setup.helpers, "nobody helps himself")
	equal(setup.shiny_helpers, [147] if 147 in setup.helpers else [], "Dratini is shiny")
	var all: Dictionary[int, bool] = {}
	for helper: int in setup.helpers:
		all[helper] = true
		check(profile.is_owned(helper), "only owned ones")
	equal(all.size(), 12, "everybody once")
	check(setup.world_seed > 0 and setup.world_seed < 1000000, "a world with six digits")
	equal(profile.setup_for(25, _arena(PokeType.Kind.ELECTRIC)).world_seed, setup.world_seed, "the same until something was played")
	equal(_profile([4]).setup_for(4, _arena(PokeType.Kind.FIRE)).helpers, [], "nobody else is there")
	equal(_profile([4]).setup_for(4, _arena(PokeType.Kind.FIRE)).director, 0.8, "the very first round is easier")


func test_evolutions_by_level() -> void:
	var setup: RoundSetup = _profile([4]).setup_for(4, _arena(PokeType.Kind.FIRE))
	equal([setup.next_stage(4, 15), setup.next_stage(4, 16), setup.next_stage(5, 35), setup.next_stage(5, 36), setup.next_stage(6, 100)], [0, 5, 0, 6, 0], "Glumanda, Glutexo, Glurak")
	setup = _profile([10]).setup_for(10, _arena(PokeType.Kind.BUG))
	equal([setup.next_stage(10, 99), setup.next_stage(11, 99)], [11, 12], "Raupy")
	setup = _profile([25]).setup_for(25, _arena(PokeType.Kind.ELECTRIC))
	equal([setup.next_stage(25, 100), setup.prepared], [0, null], "Pikachu needs a thing")
	setup = _profile([42]).setup_for(42, _arena(PokeType.Kind.POISON))
	equal(setup.next_stage(42, 100), 0, "Iksbat does not exist in generation 1")


func test_branches() -> void:
	var team: Array[int] = _everybody(1) + ([236, 265] as Array[int])
	var taken: Dictionary[int, int] = {}
	for round_number: int in 60:
		var into: int = _profile(team, { "numbers": { "rounds": round_number } }).setup_for(236, _arena(PokeType.Kind.FIGHTING)).next_stage(236, 20)
		taken[into] = taken.get(into, 0) + 1
	equal(_keys(taken), [237], "of the three ways of Rabauz only Kapoera is missing")
	taken.clear()
	for round_number: int in 60:
		var into: int = _profile(_everybody(2), { "numbers": { "rounds": round_number } }).setup_for(236, _arena(PokeType.Kind.FIGHTING)).next_stage(236, 20)
		taken[into] = taken.get(into, 0) + 1
	equal(_keys(taken), [106, 107, 237], "all are there, so chance decides")


## What the player got once can be chosen again.
func test_ways_to_choose_from() -> void:
	var setup: RoundSetup = _profile([236, 106]).setup_for(236, _arena(PokeType.Kind.FIGHTING))
	equal(_sorted(setup.stages(236, 20)), [106, 107], "Kapoera does not exist in generation 1")
	setup = _profile([133, 134]).setup_for(133, _arena(WATER))
	equal(setup.stages(133, 20), [134], "Aquana was there before, so it needs no stone")
	setup = _profile([133, 134], { "collection": { "bag": [[133, 135]] } }).setup_for(133, _arena(WATER))
	equal([setup.stages(133, 20), setup.prepared.into], [[135, 134], 135], "and a new stone comes first")
	equal(_profile([133]).setup_for(133, _arena(WATER)).stages(133, 99), [], "without anything it stays Evoli")


## Gengar needs the cord only once, also when the round begins with Nebulak.
func test_a_thing_is_needed_only_once() -> void:
	var setup: RoundSetup = _profile([92, 93, 94]).setup_for(92, _arena(PokeType.Kind.POISON))
	equal([setup.stages(92, 25), setup.stages(93, 25), setup.prepared], [[93], [94], null], "Nebulak, Alpollo, Gengar")
	setup = _profile([25, 26]).setup_for(25, _arena(PokeType.Kind.ELECTRIC))
	equal([setup.stages(25, 15), setup.stages(25, 16)], [[], [26]], "Raichu was there before, so it needs no stone")
	equal(_profile([92, 93]).setup_for(92, _arena(PokeType.Kind.POISON)).stages(93, 99), [], "without the cord Alpollo stays as it is")


func test_everybody_who_was_there_can_be_reached_again() -> void:
	var profile: Profile = _profile(_everybody(9))
	equal(profile.open_generation(), 9, "all generations are open")
	var lost: Array[String] = []
	for number: int in _everybody(9):
		var ways: Array[EvolutionRecord] = SpeciesBook.record(number).evolutions_with(9)
		if ways.is_empty():
			continue
		var open: Array[int] = profile.setup_for(number, _arena(PokeType.Kind.FIRE)).stages(number, 100)
		for way: EvolutionRecord in ways:
			if not way.into in open:
				lost.append("%d to %d" % [number, way.into])
	equal(lost, [], "every evolution is offered")


func _sorted(numbers: Array[int]) -> Array[int]:
	numbers.sort()
	return numbers


func test_things_from_the_bag() -> void:
	var profile: Profile = _profile([25, 79, 92, 93], { "collection": { "bag": [[25, 26], [93, 94]] } })
	var setup: RoundSetup = profile.setup_for(25, _arena(PokeType.Kind.ELECTRIC))
	equal(setup.prepared.label(), "Donnerstein für Pikachu", "the stone comes along")
	equal([setup.next_stage(25, 15), setup.next_stage(25, 16)], [0, 26], "and works at level 16")
	setup = profile.setup_for(92, _arena(PokeType.Kind.POISON))
	equal([setup.next_stage(92, 24), setup.next_stage(92, 25), setup.next_stage(93, 26)], [0, 93, 94], "Nebulak becomes Alpollo, and that has a thing too")
	equal(setup.prepared.from, 93, "it is used in this round")
	equal(profile.setup_for(79, _arena(WATER)).prepared, null, "nothing for Flegmon")
	profile = _profile(_everybody(1) + ([] as Array[int]), { "collection": { "bag": [[79, 199]] } })
	setup = profile.setup_for(79, _arena(WATER))
	equal(setup.next_stage(79, 37), 199, "what was prepared goes before the evolution by level")


func test_a_candy_never_makes_it_later() -> void:
	var owned: Array[int] = _everybody(1)
	for number: int in [12, 149]:
		owned.erase(number)
	var profile: Profile = _profile(owned, { "collection": { "bag": [[148, 149], [11, 12]] } })
	equal(profile.setup_for(148, _arena(PokeType.Kind.FIRE)).evolves_at[148], 16, "Dragonir does not have to wait for level 55")
	equal(profile.setup_for(11, _arena(PokeType.Kind.BUG)).evolves_at[11], 10, "Safcon evolves at level 10 anyway")


func test_offers() -> void:
	var profile: Profile = _profile([4], { "collection": { "defeated": { "147": 4000, "16": 100 }, "met": [144] } })
	var offers: Array[ArenaOffer] = profile.offers()
	equal(offers.map(func(offer: ArenaOffer) -> ArenaOffer.Kind: return offer.kind), [ArenaOffer.Kind.NEXT_GOAL, ArenaOffer.Kind.PINNED, ArenaOffer.Kind.SURPRISE], "three kinds")
	equal(offers[0].number, 147, "the nearest egg")
	check(PokeType.Kind.DRAGON in offers[0].types, "where Dratini lives")
	equal([offers[0].stage.target, offers[0].sentence], [147, "Noch 444 Gegner bis zum Ei von Dratini."], "it is about Dratini")
	profile.pinned = 143
	offers = profile.offers()
	equal([offers[1].number, offers[1].types[0]], [143, PokeType.Kind.NORMAL], "the pinned one")
	profile.pinned = 144
	offers = profile.offers()
	equal([offers[1].number, offers[1].stage.boss, offers[1].sentence], [144, 144, "Noch 2 Kämpfe gegen Arktos."], "a pinned legend is the boss there")
	profile.pinned = 6
	offers = profile.offers()
	equal([offers[1].number, offers[1].leader, offers[1].sentence], [5, 4, "Glumanda entwickelt sich ab Level 16 zu Glutexo."], "the way to Glurak begins with Glumanda")
	for round_number: int in 60:
		profile = _profile([4, 16, 60], { "numbers": { "rounds": round_number }, "arenas": [String(_arena(WATER)), String(_arena(PokeType.Kind.NORMAL)), String(_arena(PokeType.Kind.BUG))] })
		profile.pinned = [0, 7, 144, 26][round_number % 4]
		offers = profile.offers()
		equal(offers.size(), 3, "three offers")
		var arenas: Dictionary[StringName, bool] = {}
		for offer: ArenaOffer in offers:
			arenas[offer.arena] = true
			check(not offer.arena in [_arena(PokeType.Kind.NORMAL), _arena(PokeType.Kind.BUG)], "not the two that were played last")
			check(offer.arena in profile.arenas() and profile.is_owned(offer.leader) and offer.title != "" and offer.sentence != "", "a complete offer")
			equal(offer.stage.arena, offer.arena, "with the right stage")
			equal([offer.stage.boss, offer.stage.families], [profile.stage_for(offer.arena).boss, profile.stage_for(offer.arena).families], "the same as when chosen freely")
		equal(arenas.size(), 3, "three different arenas")


## Tests, bots and the first start have no save file.
func test_a_profile_without_a_file() -> void:
	var profile: Profile = Profile.new()
	check(profile.needs_first_choice(), "nobody is there")
	var setup: RoundSetup = profile.setup_for(25, &"")
	equal([setup.leader, setup.shiny, setup.generation, setup.helpers], [25, false, 1, []], "any leader will do for a try")
	check(setup.stage.arena in profile.arenas(), "no arena means any arena")
	equal(profile.offers().size(), 3, "offers without a Pokémon")
	equal(profile.stage_for(&"").families.size(), 18, "a stage in any arena")
	profile.choose_first(7)
	equal(profile.setup_for(0, _arena(PokeType.Kind.FIRE)).leader, 7, "no leader means the best one")


## At a rest somebody leads already, so that another one could evolve is no reason to go anywhere.
func test_no_offer_at_a_rest_is_about_another_leader() -> void:
	var owned: Array[int] = _everybody(1)
	for number: int in [8, 9, 11, 12, 146]:
		owned.erase(number)
	for pinned: int in [0, 8, 12]:
		var profile: Profile = _profile(owned)
		profile.pinned = pinned
		check(profile.offers().any(func(offer: ArenaOffer) -> bool: return "entwickelt sich" in offer.sentence), "before a round it is one")
		var so_far: RoundResult = _result(profile, { 16: 100 }, 40)
		so_far.leader_stages = [25]
		so_far.arenas = [_arena(PokeType.Kind.FIRE)]
		for offer: ArenaOffer in profile.offers(so_far):
			check(offer.sentence != "" and not "entwickelt sich" in offer.sentence and not "Spiele mit" in offer.sentence, "%s: %s" % [offer.title, offer.sentence])


## The next generation opens after the round, so its Pokémon must not appear at a rest.
func test_a_running_round_opens_no_generation() -> void:
	var owned: Array[int] = _everybody(1)
	owned.erase(6)
	var profile: Profile = _profile(owned)
	var so_far: RoundResult = _result(profile, { 16: 100 }, 40)
	so_far.leader_stages = [5, 6]
	so_far.arenas = [_arena(PokeType.Kind.FIRE)]
	for offer: ArenaOffer in profile.offers(so_far):
		check(SpeciesBook.since(offer.stage.boss) == 1 and offer.sentence != "", "a boss of generation 1")
		for type: PokeType.Kind in offer.stage.families:
			for first: int in offer.stage.families[type]:
				check(SpeciesBook.since(first) == 1, "%s lives there" % SpeciesBook.record(first).title)


## Several legends fit into the same arenas. An offer about one of them must not lead to another.
func test_the_right_legend_waits() -> void:
	var late: Array[int] = _everybody(1)
	for number: int in [144, 145, 146, 150, 151]:
		late.erase(number)
	var early: Array[int] = [4]
	var about: Dictionary[int, bool] = {}
	for round_number: int in 40:
		var profile: Profile = _profile(early if round_number % 2 == 0 else late, {
			"numbers": { "rounds": round_number },
			"collection": { "health": { "144": 0.5, "145": 0.5, "146": 0.4, "150": 0.9 } },
		})
		for number: int in [0, 145, 150]:
			profile.pinned = number
			for offer: ArenaOffer in profile.offers():
				if offer.number > 0 and FamilyBook.is_legend(offer.number):
					about[offer.number] = true
					equal(offer.stage.boss, offer.number, "%s waits in %s" % [SpeciesBook.record(offer.number).title, offer.arena])
	check(about.has(144) and about.has(145) and about.has(150), "offers about %s" % [about.keys()])


## No egg and no legend is missing any more, only somebody who evolves.
func test_offers_at_the_end_of_a_generation() -> void:
	var owned: Array[int] = _everybody(1)
	for number: int in [6, 149, 151]:
		owned.erase(number)
	var offers: Array[ArenaOffer] = _profile(owned).offers()
	check(offers[0].number in [6, 149] and offers[1].number in [6, 149] and offers[0].number != offers[1].number, "two evolutions")
	equal([offers[0].leader, offers[1].leader], [offers[0].number - 1, offers[1].number - 1], "with the right leaders")
	owned.append_array([6, 149])
	offers = _profile(owned).offers()
	equal([offers[0].number, offers[0].stage.boss], [151, 151], "only Mew is missing")
	offers = _profile(_everybody(9)).offers()
	equal(offers.map(func(offer: ArenaOffer) -> int: return offer.number), [0, 0, 0], "nobody is missing")
	for offer: ArenaOffer in offers:
		check(offer.sentence != "" and offer.leader > 0 and offer.stage.boss > 0, "but it goes on in %s" % offer.arena)


## The surprise says what is special there.
func test_a_surprise_says_what_is_there() -> void:
	var profile: Profile = _profile([4])
	var offer: ArenaOffer = profile.offers()[2]
	var living: Dictionary[int, bool] = {}
	for type: PokeType.Kind in offer.types:
		for first: int in offer.stage.families[type]:
			living[first] = true
	equal(offer.sentence, "Neu dort: %d Familien." % living.size(), "in the beginning everybody on its grounds is missing")
	var with_legend: int = 0
	for round_number: int in 60:
		profile = _profile(_everybody(1) + ([152] as Array[int]), { "numbers": { "rounds": round_number }, "collection": { "met": [243, 244, 245, 249, 250] } })
		offer = profile.offers()[2]
		if offer.stage.boss_is_legend:
			with_legend += 1
			equal(offer.sentence, "Boss: %s." % SpeciesBook.record(offer.stage.boss).title, "a legend is worth more words")
	check(with_legend > 0, "legends in %d surprises" % with_legend)
	equal(_profile(_everybody(9)).offers()[2].sentence, "Länger nicht gespielt.", "nobody is missing")


func test_who_should_lead() -> void:
	var profile: Profile = _profile([4, 7, 25, 143])
	equal(profile.best_leader(_arena(PokeType.Kind.FIRE)), 7, "Schiggy can evolve and is good against fire")
	equal(profile.best_leader(_arena(PokeType.Kind.GRASS)), 4, "Glumanda burns the berries")
	profile = _profile(_everybody(1))
	var leader: SpeciesRecord = SpeciesBook.record(profile.best_leader(_arena(PokeType.Kind.ELECTRIC)))
	check(leader.evolutions_with(2).any(func(way: EvolutionRecord) -> bool: return way.into > 151 and (way.level > 0 or way.kind == EvolutionRecord.Kind.FRIENDSHIP)) or PokeType.Kind.GROUND in leader.types, "%s has a reason to lead" % leader.title)
	profile = _profile([25, 26, 50, 51])
	check(profile.best_leader(_arena(PokeType.Kind.ELECTRIC)) in [50, 51], "ground is safe from lightning")


func _result(profile: Profile, defeated: Dictionary[int, int], level: int) -> RoundResult:
	var result: RoundResult = RoundResult.new()
	result.level = level
	result.seconds = 300
	result.director = 1.0
	result.defeated_by_species = defeated
	for number: int in defeated:
		result.defeated += defeated[number]
	result.leader_stages = [profile.owned()[0]]
	return result


func _everybody(generation: int) -> Array[int]:
	var found: Array[int] = []
	if generation > 0:
		found.assign(Array(SpeciesBook.numbers_up_to(generation)))
	return found


func _keys(counted: Dictionary[int, int]) -> Array[int]:
	var found: Array[int] = counted.keys()
	found.sort()
	return found


## A profile that owns these and is never written. More: what else is in the save file.
func _profile(owned: Array[int], more: Dictionary = {}, shiny: Array[int] = []) -> Profile:
	var data: Dictionary = { "version": 1, "luck": 7 }
	data.merge(more.duplicate(true))
	var collection: Dictionary = data.get_or_add("collection", {})
	collection["pokemon"] = owned.map(func(number: int) -> Dictionary: return { "number": number, "origin": "egg", "shiny": number in shiny })
	return Profile.new(data)


## An arena with this main type.
func _arena(type: PokeType.Kind) -> StringName:
	return ArenaBook.of_type(type)[0].id
