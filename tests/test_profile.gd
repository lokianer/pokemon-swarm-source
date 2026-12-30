extends TestCase
## The profile as the menus and the round use it: goals, booking a round, the player's numbers, saving, and what happens when the app is closed.

const FIRE: PokeType.Kind = PokeType.Kind.FIRE
const WATER: PokeType.Kind = PokeType.Kind.WATER
const FLYING: PokeType.Kind = PokeType.Kind.FLYING

var _folder: String = "user://test/profile%d/" % OS.get_process_id()
var _path: String = _folder + "profile.json"


func _notification(what: int) -> void:
	if what == NOTIFICATION_PREDELETE:
		for file: String in DirAccess.get_files_at(_folder) if DirAccess.dir_exists_absolute(_folder) else PackedStringArray():
			DirAccess.remove_absolute(_folder + file)
		DirAccess.remove_absolute(_folder)


func test_the_first_choice() -> void:
	var profile: Profile = Profile.new()
	check(profile.needs_first_choice(), "nobody is there")
	equal(Array(profile.first_choices()), [1, 4, 7], "Bisasam, Glumanda, Schiggy")
	profile.choose_first(150)
	check(profile.needs_first_choice(), "Mewtu is not one of them")
	profile.choose_first(4)
	equal([profile.owned(), profile.is_owned(4), profile.needs_first_choice()], [[4] as Array[int], true, false], "Glumanda")
	equal(profile.entry(4).origin_text(), "Dein erstes Pokémon", "where it comes from")
	profile.choose_first(1)
	check(not profile.is_owned(1), "there is only one first choice")
	equal(profile.partner(), 4, "it stands on the title picture")


## Everything a round changes, in one example: Garados beaten, Lavados driven away and then caught, Zapdos too strong.
func test_a_round_is_booked() -> void:
	var profile: Profile = _profile([4], { "nest": { "levels": 62 } })
	var told: Array[int] = [0]
	profile.changed.connect(func() -> void: told[0] += 1)
	var result: RoundResult = _result(42, { 16: 700, 17: 90, 60: 20 }, [4, 5, 6])
	result.stages = 3
	result.bosses = [130, 146]
	result.boss_damage = { 130: 1.0, 146: 1.0, 145: 0.3 }
	result.arenas = [_arena(WATER), _arena(FIRE), _arena(FLYING), _arena(PokeType.Kind.ELECTRIC)]
	result.damage_by_move = { "ember": 5000.0, "scratch": 1200.5 }
	result.director = 1.3
	var reward: RoundReward = profile.finish_round(result)
	equal([reward.levels, reward.bonus, reward.levels_before, reward.marks], [92, 50, 62, 1], "42 levels and 10 + 15 + 25 for three stages go into the nest")
	equal([profile.nest.levels, profile.nest.open_marks], [54, 1], "62 + 92 is a mark and 54")
	equal(reward.new_species, [5, 6, 146] as Array[int], "Glutexo, Glurak, and Lavados was caught")
	equal(reward.families.map(func(step: FamilyStep) -> Array: return [step.number, step.before, step.after, step.is_new_egg()]), [[16, 0, 790, true], [60, 0, 20, false]], "the egg of Taubsi is paid, Quapsel comes closer")
	equal(reward.legends.map(func(step: LegendStep) -> Array: return [step.number, step.has_joined()]), [[146, true], [145, false]], "Zapdos has only been hurt")
	near(profile.entry(145).health, 0.7, "it keeps the wound")
	equal(profile.entry(130).state, DexEntry.State.SEEN, "Garados was met")
	equal(profile.entry(6).origin_text(), "Entwickelt in Runde 1, %s" % ArenaBook.of_type(PokeType.Kind.ELECTRIC)[0].title, "where Glurak comes from")
	equal(profile.entry(146).origin_text(), "Besiegt in Runde 1, %s" % ArenaBook.of_type(FLYING)[0].title, "Lavados was caught in the third arena")
	for number: int in [4, 5, 6]:
		var entry: DexEntry = profile.entry(number)
		equal([entry.rounds, entry.best_level, entry.defeated_as_leader, entry.bosses], [1, 42, 810, 3], "%s has led" % entry.record().title)
	equal(profile.partner(), 6, "who led last stands on the title picture")
	equal(profile.setup_for(6, _arena(WATER)).director, 1.3, "the next round is as hard as this one ended")
	equal(told[0], 1, "everybody hears about it once")


## A legend has the health of two or three bosses. When a fight has taken that of one, it flees with its wounds and the stage counts.
## It is caught when the wounds add up to everything. Only then it stands in RoundResult.bosses.
func test_a_legend_takes_several_fights() -> void:
	for number: int in [144, 150]:
		var title: String = SpeciesBook.record(number).title
		var profile: Profile = _profile([4], { "collection": { "met": [number] } })
		profile.pinned = number
		var fights: int = 2 if number == 144 else 3
		var left: float = 1.0
		for fight: int in fights + 1:
			var stage: StageSetup = profile.stage_for(profile.offers()[1].arena)
			equal([stage.boss, stage.boss_is_legend, stage.boss_fights], [number, true, fights], "%s waits" % title)
			near(stage.boss_health, left, "%s has kept its wounds before fight %d" % [title, fight + 1])
			var result: RoundResult = _result(30, { 16: 10 }, [4])
			var is_defeat: bool = fight == 1 # in the middle: the player falls, but the wound of this fight counts as well
			var damage: float = 0.1 if is_defeat else minf(left, 1.0 / fights)
			left -= damage
			result.arenas = [stage.arena]
			result.boss_damage = { number: damage }
			result.stages = 0 if is_defeat else 1
			if left < 0.001:
				result.bosses = [number]
			var reward: RoundReward = profile.finish_round(result)
			equal([reward.bonus, reward.legends.size()], [0 if is_defeat else 10, 1], "a stage counts also if %s flees" % title)
			near(reward.legends[0].after, left, "%s after fight %d" % [title, fight + 1])
			equal([reward.legends[0].has_joined(), reward.new_species, profile.is_owned(number)], [fight == fights, ([number] if fight == fights else []) as Array[int], fight == fights], "%s in fight %d" % [title, fight + 1])
			equal(profile.numbers.legends, 1 if fight == fights else 0, "legends")
		equal(profile.numbers.bosses, fights, "stages")


## Driven away and caught in the same round, with a rest between.
func test_a_legend_at_a_rest() -> void:
	var profile: Profile = _profile([4])
	profile.pinned = 150
	var so_far: RoundResult = _result(30, { 16: 10 }, [4])
	so_far.arenas = [_arena(PokeType.Kind.PSYCHIC)]
	so_far.stages = 1
	so_far.boss_damage = { 150: 0.35 }
	var stage: StageSetup = profile.stage_for(so_far.arenas[0], so_far)
	equal([stage.boss, stage.boss_fights], [150, 3], "Mewtu waits in the next stage too")
	near(stage.boss_health, 0.65, "with its wounds from a minute ago")
	equal(profile.offers(so_far)[1].sentence, "Noch 2 Kämpfe gegen Mewtu.", "that is what the offer says")
	equal(profile.entry(150).health, 1.0, "nothing is booked yet")


## Health points are whole numbers, so a third of them is never exact. A hair's breadth must not cost another fight.
func test_rounding_costs_no_fight() -> void:
	var profile: Profile = _profile([4])
	for i: int in 3:
		var result: RoundResult = _result(30, { 16: 10 }, [4])
		result.stages = 1
		result.boss_damage = { 150: 1600.0 / 4801.0 }
		profile.finish_round(result)
		if i == 1:
			equal(profile.entry(150).health, 1.0 / 3.0, "two thirds are two thirds")
	check(profile.is_owned(150), "Mewtu is caught after three")


func test_numbers_add_up() -> void:
	var profile: Profile = _profile([4])
	for i: int in 3:
		var result: RoundResult = _result(20 + i, { 10: 100, 16: 50 }, [4])
		result.seconds = 400
		result.won = i > 0
		result.stages = i
		result.damage_by_move = { "ember": 100.0 * i, "scratch": 150.0 }
		profile.finish_round(result)
	var numbers: PlayerNumbers = profile.numbers
	equal([numbers.rounds, numbers.wins, numbers.seconds, numbers.defeated, numbers.bosses], [3, 2, 1200, 450, 3], "sums")
	equal(numbers.levels, 63 + 10 + 25, "levels with what the bosses gave")
	equal([numbers.defeated_by_type[PokeType.Kind.BUG], numbers.defeated_by_type[PokeType.Kind.NORMAL], numbers.defeated_by_type[PokeType.Kind.FLYING]], [300, 150, 150], "Taubsi counts for both of its types")
	equal(numbers.time_text(), "20 Min.", "time")
	equal(numbers.strongest_moves(1).map(func(move: MoveRecord) -> String: return move.title), ["Kratzer"], "the attack with the most damage")
	equal(numbers.damage_by_move, { "ember": 300.0, "scratch": 450.0 } as Dictionary[String, float], "damage of each")
	equal(numbers.last_rounds.map(func(played: PlayedRound) -> Array: return [played.level, played.won, played.leader, played.defeated]), [[20, false, 4, 150], [21, true, 4, 150], [22, true, 4, 150]], "the last rounds, the newest at the end")
	equal(profile.most_defeated(2).map(func(entry: DexEntry) -> Array: return [entry.number, entry.defeated_alone]), [[10, 300], [16, 150]], "who was defeated most")
	for i: int in 20:
		profile.finish_round(_result(30, { 10: 1 }, [4]))
	equal(numbers.last_rounds.size(), GrowthRules.values().rounds_to_show, "only the newest ones are kept")


func test_records() -> void:
	var profile: Profile = _profile([4])
	profile.clock = func() -> float: return 1798300800.0
	var first: RoundResult = _result(30, { 10: 500 }, [4, 5])
	first.fastest_boss = 50
	first.stages = 1
	var reward: RoundReward = profile.finish_round(first)
	equal(reward.records, [] as Array[PlayerRecord], "the first round has nothing to beat")
	equal(profile.numbers.highest_level.value, 30, "but it sets the marks")
	var second: RoundResult = _result(35, { 10: 400 }, [4, 5])
	second.seconds = 200
	second.fastest_boss = 38
	second.stages = 1
	reward = profile.finish_round(second)
	equal(reward.records.map(func(record: PlayerRecord) -> PlayerRecord.Kind: return record.kind), [PlayerRecord.Kind.HIGHEST_LEVEL, PlayerRecord.Kind.FASTEST_BOSS], "two of them fell")
	var level: PlayerRecord = reward.records[0]
	equal([level.value, level.before, level.round_number, level.leader, level.at], [35, 30, 2, 5, 1798300800], "with the moment")
	equal([level.title(), level.value_text(), level.before_text()], ["Höchstes Level", "Lv. 35", "Lv. 30"], "in words")
	equal([reward.records[1].value_text(), reward.records[1].before_text()], ["0:38", "0:50"], "a time")
	equal(profile.finish_round(_result(35, { 10: 1 }, [4])).records.size(), 0, "reaching it again is no record")
	equal(profile.finish_round(_result(1, { 10: 1 }, [4])).records.size(), 0, "a round without a boss is not the fastest")
	equal(profile.numbers.fastest_boss.value, 38, "still the same")
	equal(profile.numbers.records().map(func(record: PlayerRecord) -> String: return record.value_text()), ["Lv. 35", "500", "1", "0:38", "5:00"], "all five")
	equal(PlayerNumbers.new().records().map(func(record: PlayerRecord) -> String: return record.value_text()), ["–", "–", "–", "–", "–"], "nothing yet")


## Opening the nest counts too, and the menus hear about it.
func test_a_card_is_booked() -> void:
	var profile: Profile = _profile([25], { "nest": { "open_marks": 3 }, "collection": { "defeated": { "16": 800 } }, "numbers": { "rounds": 7 } })
	var told: Array[int] = [0]
	profile.changed.connect(func() -> void: told[0] += 1)
	var egg: int = profile.nest.choices().find_custom(func(card: NestCard) -> bool: return card.kind == NestCard.Kind.EGG)
	var result: NestResult = profile.nest.take(egg)
	equal([result.number, profile.is_owned(16), told[0]], [16, true, 1], "Taubsi hatched")
	equal(profile.entry(16).origin_text(), "Geschlüpft nach Runde 7", "after the last round")
	equal(profile.numbers.eggs, 1, "an egg")
	profile.nest.take(profile.nest.choices().find_custom(func(card: NestCard) -> bool: return card.kind == NestCard.Kind.THING))
	equal(profile.bag().map(func(thing: EvolutionThing) -> String: return thing.label()), ["Donnerstein für Pikachu"], "a thing in the bag")
	var reward: RoundReward = profile.finish_round(_result(20, { 16: 5 }, [25, 26]))
	equal([reward.new_species, profile.bag().size(), profile.numbers.evolutions], [[26] as Array[int], 0, 1], "it was used up when Pikachu led")


func _wanted_card(profile: Profile) -> NestCard:
	return profile.nest.choices().filter(profile.nest.is_wanted)[0]


## The pinned one is marked in the nest.
func test_pinning() -> void:
	var profile: Profile = _profile([25, 16], { "nest": { "levels": 90 }, "collection": { "defeated": { "19": 9999, "21": 9999, "23": 9999, "27": 9999, "41": 9999, "143": 9999 } } })
	profile.pinned = 143
	profile.finish_round(_result(20, { 10: 1 }, [16]))
	equal(_wanted_card(profile).number, 143, "Relaxo is what the player waits for")
	profile.pinned = 26
	profile.nest.add_levels(100)
	equal(_wanted_card(profile).into, 26, "the stone for Pikachu")
	profile.pinned = 9999
	equal(profile.pinned, 0, "there is nobody with this number")


## The whole line stays shiny, and shiny is counted by looking, never by adding.
func test_shiny_ones_stay_shiny() -> void:
	var profile: Profile = _profile([4, 5], {}, [4])
	equal(profile.numbers.shinies, 1, "one of them")
	var reward: RoundReward = profile.finish_round(_result(40, { 10: 1 }, [4, 5, 6]))
	equal([reward.new_species, reward.new_shinies], [[6] as Array[int], [5] as Array[int]], "Glurak is new, Glutexo turned shiny")
	check(profile.is_shiny(5) and profile.is_shiny(6) and profile.entry(6).shiny, "all three")
	equal(profile.numbers.shinies, 3, "three now")


## The round tells what happened. What cannot have happened is left out.
func test_strange_results() -> void:
	var profile: Profile = _profile([4])
	var result: RoundResult = _result(-5, { 10: -7, 99999: 5, 0: 3, 152: 40 }, [4, 25, 152, 6, 77777])
	result.seconds = -100
	result.stages = -1
	result.fastest_boss = -3
	result.bosses = [0, 99999]
	result.boss_damage = { 144: NAN, 145: INF, 146: -0.5, 150: 7.0, 99999: 0.5 }
	result.arenas = [&"nowhere"]
	result.damage_by_move = { "ember": NAN, "scratch": INF, "tackle": -4.0, "gone": 3.0 }
	result.director = NAN
	result.defeated = 30
	var reward: RoundReward = profile.finish_round(result)
	equal([reward.levels, reward.marks, profile.nest.levels], [0, 0, 0], "no levels")
	equal(profile.owned(), [4, 150] as Array[int], "nobody evolves into somebody else, only Mewtu was really beaten")
	equal([profile.entry(144).health, profile.entry(145).health, profile.entry(146).health], [1.0, 1.0, 1.0], "no wounds from nowhere")
	equal(profile.numbers.damage_by_move, { "gone": 3.0 } as Dictionary[String, float], "only real damage")
	equal(profile.numbers.strongest_moves().size(), 0, "an attack nobody knows is not shown")
	equal(profile.setup_for(4, _arena(WATER)).director, 0.8, "the director stays")
	equal([profile.numbers.seconds, profile.numbers.bosses, profile.numbers.fastest_boss.value], [0, 0, 0], "sums never fall")
	equal(SaveFile.write(_path, profile.to_table()), OK, "and all of that can be saved")


## Los, and home again at once: that is no round. Otherwise the offers could be rolled again and again.
func test_a_round_without_a_defeat_does_not_count() -> void:
	var profile: Profile = _profile([4])
	var before: Dictionary = profile.to_table()
	var arenas: Array = profile.offers().map(func(offer: ArenaOffer) -> StringName: return offer.arena)
	var reward: RoundReward = profile.finish_round(_result(5, {}, [4]))
	equal([reward.levels, reward.marks, profile.numbers.rounds], [0, 0, 0], "nothing is booked")
	equal(profile.to_table(), before, "nothing has changed")
	equal(profile.offers().map(func(offer: ArenaOffer) -> StringName: return offer.arena), arenas, "the same offers")


func test_a_generation_opens() -> void:
	var owned: Array[int] = _everybody(1)
	owned.erase(6)
	var profile: Profile = _profile(owned)
	var reward: RoundReward = profile.finish_round(_result(40, { 10: 1 }, [5, 6]))
	equal([reward.opened_generation, profile.open_generation(), profile.owned_in(1), profile.owned_in(2)], [2, 2, 151, 0], "Glurak was the last one")
	equal(profile.finish_round(_result(40, { 10: 1 }, [5, 6])).opened_generation, 0, "only once")


func test_every_new_generation_brings_a_starter() -> void:
	for generation: int in range(1, SpeciesBook.generation_of(SpeciesBook.last_of(9)) + 1):
		equal(RivalBook.starters(generation).size(), 3, "three in generation %d" % generation)
	equal(_profile([4]).starters(), [] as Array[int], "the first one was chosen already")
	var profile: Profile = _profile(_everybody(1))
	equal([profile.open_generation(), profile.starters()], [2, [152, 155, 158] as Array[int]], "Endivie, Feurigel, Karnimani")
	profile.choose_starter(153)
	equal(profile.owned_in(2), 0, "Lorblatt is not one of them")
	profile.choose_starter(155)
	equal([profile.is_owned(155), profile.is_owned(152), profile.starters()], [true, false, [] as Array[int]], "only one of them")
	equal(profile.entry(155).origin, DexEntry.Origin.STARTER, "and it knows where it is from")
	equal(Profile.new(profile.to_table()).entry(155).origin, DexEntry.Origin.STARTER, "also after the next start")
	profile.choose_starter(152)
	check(not profile.is_owned(152), "not a second one")
	equal(_profile(_everybody(1) + ([158] as Array[int])).starters(), [] as Array[int], "whoever has hatched one has one")
	equal(_profile(_everybody(3)).starters(), [387, 390, 393] as Array[int], "in every generation")


func test_goals_at_the_beginning() -> void:
	var profile: Profile = Profile.new({ "luck": 7 })
	equal(profile.goals().size(), 0, "nobody is there yet")
	profile.choose_first(4)
	var goals: Array[Goal] = profile.goals()
	equal([goals[0].kind, goals[0].sentence, goals[0].number, goals[0].leader], [Goal.Kind.EVOLVE, "Glumanda entwickelt sich ab Level 16 zu Glutexo.", 5, 4], "the first goal takes one round")
	var nest: Goal = _goals_of(goals, Goal.Kind.NEST)[0]
	equal([nest.sentence, nest.number, nest.share], ["Noch 100 Level bis zur nächsten Marke.", 0, 0.0], "the nest is empty")
	var eggs: Array[Goal] = _goals_of(goals, Goal.Kind.EGG)
	equal(eggs.size(), GrowthRules.values().goals_per_kind, "not all 73 eggs")
	check(eggs[0].sentence.begins_with("Noch 784 Gegner bis zum Ei von "), "cheap ones first: %s" % eggs[0].sentence)
	equal(_goals_of(goals, Goal.Kind.LEGEND).size(), 0, "legends are far away")


## Nearest first, counted in rounds. If it takes equally many: nest, evolution, egg, legend.
func test_goals_are_sorted() -> void:
	var profile: Profile = _profile([4, 16, 25], {
		"nest": { "levels": 74 }, "collection": { "defeated": { "147": 3120, "19": 700, "143": 7999 }, "health": { "144": 0.5 }, "bag": [[25, 26]] },
	})
	var goals: Array[Goal] = profile.goals()
	equal(goals.map(func(goal: Goal) -> String: return goal.sentence), [
		"Noch 26 Level bis zur nächsten Marke.",
		"Glumanda entwickelt sich ab Level 16 zu Glutexo.",
		"Spiele mit Pikachu. Durch „Donnerstein“ wird es zu Raichu.",
		"Taubsi entwickelt sich ab Level 18 zu Tauboga.",
		"Noch 1 Gegner bis zum Ei von Relaxo.",
		"Noch 84 Gegner bis zum Ei von Rattfratz.",
		"Noch 784 Gegner bis zum Ei von Raupy.",
		"Noch 784 Gegner bis zum Ei von Hornliu.",
		"Noch 784 Gegner bis zum Ei von Habitak.",
		"Noch 1 Kampf gegen Arktos.",
	], "in this order")
	near(goals[0].share, 0.74, "share of the nest")
	near(_goal_about(goals, 143).share, 7999.0 / 8000.0, "share of an egg")
	near(_goal_about(goals, 144).share, 0.5, "share of a legend")
	equal(_goal_about(goals, 26).share, 1.0, "the thing lies ready")
	for i: int in range(1, goals.size()):
		check(ceili(goals[i - 1].rounds) <= ceili(goals[i].rounds), "%s takes longer than %s" % [goals[i].sentence, goals[i - 1].sentence])


## How many rounds it takes follows from the last five.
func test_goals_know_the_player() -> void:
	var profile: Profile = _profile([4], { "collection": { "defeated": { "147": 2764 } }, "pinned": 147 })
	near(_goal_about(profile.goals(), 147).rounds, 1680.0 / (2400.0 * 0.35), "two rounds for somebody who has not played yet")
	for i: int in 5:
		profile.finish_round(_result(20, { 10: 300 }, [4]))
	near(_goal_about(profile.goals(), 147).rounds, 1680.0 / (300.0 * 0.35), "sixteen for a slow one")
	near(_goals_of(profile.goals(), Goal.Kind.NEST)[0].rounds if profile.nest.open_marks == 0 else 0.0, 0.0, "a hundred levels are a mark")
	profile.nest.take(0)
	near(_goals_of(profile.goals(), Goal.Kind.NEST)[0].rounds, 5.0, "100 levels at 20 a round")


func test_open_marks_come_first() -> void:
	var profile: Profile = _profile([4], { "nest": { "open_marks": 1, "levels": 99 } })
	var goals: Array[Goal] = profile.goals()
	equal([goals[0].kind, goals[0].sentence, goals[0].share], [Goal.Kind.CARD, "Im Nest ist 1 Marke bereit.", 1.0], "one")
	equal([goals[1].kind, goals[1].sentence], [Goal.Kind.NEST, "Noch 1 Level bis zur goldenen Marke."], "the next one is golden")
	profile.nest.add_levels(201)
	equal(profile.goals()[0].sentence, "Im Nest sind 4 Marken bereit." if profile.nest.open_marks == 4 else "Im Nest sind 3 Marken bereit.", "several")


## The pinned one stands at the top as soon as it is near, whatever has to happen next.
func test_the_pinned_goal() -> void:
	var profile: Profile = _profile([25, 1], { "nest": { "levels": 60 }, "collection": { "defeated": { "147": 3000, "143": 9999 } } })
	profile.pinned = 147
	equal([profile.goals()[0].sentence, profile.goals()[0].is_pinned], ["Noch 1.444 Gegner bis zum Ei von Dratini.", true], "two rounds away")
	profile.pinned = 131
	check(not profile.goals()[0].is_pinned, "Lapras is still far away")
	equal(_goal_about(profile.goals(), 131).sentence, "Noch 4.444 Gegner bis zum Ei von Lapras.", "but it is in the list")
	profile.pinned = 143
	equal([profile.goals()[0].sentence, profile.goals()[0].number], ["Noch 40 Level bis zum Ei von Relaxo.", 143], "the egg is paid, so the nest is the goal")
	profile.pinned = 26
	equal([profile.goals()[0].sentence, profile.goals()[0].number], ["Noch 40 Level bis „Donnerstein“ für Pikachu.", 26], "a thing comes from the nest too")
	profile.pinned = 3
	equal([profile.goals()[0].sentence, profile.goals()[0].leader], ["Bisasam entwickelt sich ab Level 16 zu Bisaknosp.", 1], "the way to Bisaflor")
	profile.pinned = 150
	equal(_goal_about(profile.goals(), 150).sentence, "Mewtu erscheint, sobald du Arktos, Zapdos und Lavados hast.", "a legend that waits for others")
	profile = _profile([25, 1], { "collection": { "met": [150] } })
	profile.pinned = 150
	equal(profile.goals()[0].sentence, "Noch 3 Kämpfe gegen Mewtu.", "a legend")
	profile.pinned = 25
	equal(profile.goals().filter(func(goal: Goal) -> bool: return goal.is_pinned).size(), 0, "who is there is no goal any more")
	profile.pinned = 152
	equal(profile.goals().filter(func(goal: Goal) -> bool: return goal.is_pinned).size(), 0, "a later generation has to wait")


## The button next to a goal starts exactly the right round.
func test_every_goal_starts_its_round() -> void:
	var count: int = 0
	for owned: Array[int] in [[4] as Array[int], [4, 16, 25, 133, 60] as Array[int], _without([130, 149, 144, 145, 150, 151, 26]), _everybody(3), _everybody(8), _everybody(9)]:
		for round_number: int in 3:
			var profile: Profile = _profile(owned, { "numbers": { "rounds": round_number }, "nest": { "levels": 30 }, "collection": { "defeated": { "60": 500, "147": 4000, "387": 900 }, "health": { "144": 0.5, "145": 0.4, "483": 0.7, "484": 0.7 } } })
			for goal: Goal in profile.goals():
				count += 1
				check(goal.sentence != "" and goal.share >= 0.0 and goal.share <= 1.0 and goal.rounds >= 0.0, "a complete goal")
				check(goal.arena in profile.arenas() and profile.is_owned(goal.leader), "%s: an open arena and an owned leader" % goal.sentence)
				var setup: RoundSetup = profile.setup_for(goal.leader, goal.arena, goal.number)
				match goal.kind:
					Goal.Kind.EGG:
						equal(setup.stage.target, goal.number, goal.sentence)
						check(setup.stage.families.values().any(func(living: PackedInt32Array) -> bool: return goal.number in living), "%s lives there" % goal.number)
					Goal.Kind.LEGEND:
						if goal.sentence.begins_with("Noch"): # the others want something else first
							equal(setup.stage.boss, goal.number, goal.sentence)
					Goal.Kind.EVOLVE:
						equal(setup.evolves_into.get(setup.leader), goal.number, goal.sentence)
	check(count > 100, "%d goals" % count)


## What was saved comes back exactly, and goes on exactly the same way.
func test_saved_and_loaded_is_the_same() -> void:
	var profile: Profile = Profile.load_or_new(_path)
	profile.clock = func() -> float: return 1798300800.0
	profile.choose_first(4)
	_play(profile, 12)
	profile.pinned = 143
	profile.settings.music = 0.25
	profile.settings.light = 0.5
	profile.settings.stick_size = 1.2
	equal(profile.save(), OK, "saving")
	var twin: Profile = Profile.load_or_new(_path)
	twin.clock = profile.clock
	equal(_text(twin), _text(profile), "the same content")
	equal([twin.settings.music, twin.settings.light, twin.settings.stick_size], [0.25, 0.5, 1.2], "the settings")
	_play(profile, 12)
	_play(twin, 12)
	equal(_text(twin), _text(profile), "and the same after twelve more rounds")
	check(profile.owned().size() > 15 and profile.numbers.rounds == 24, "something has happened: %d species" % profile.owned().size())


func test_nothing_is_missing_before_the_first_pokemon() -> void:
	var profile: Profile = Profile.new()
	var goals: Array[Goal] = profile.goals()
	equal(goals.size(), 0, "no goals yet")
	equal(profile.bag().size(), 0, "nothing in the bag")
	equal(profile.most_defeated().size(), 0, "nobody defeated")
	check(not profile.arenas().is_empty(), "but arenas")


func test_the_light_never_goes_out() -> void:
	var settings: GameSettings = GameSettings.new()
	settings.light = 0.0
	equal(settings.light, GameSettings.WEAKEST_LIGHT, "still to be seen")
	settings.light = 7.0
	equal(settings.light, 1.0, "never brighter than the screen")


## Nobody has to think of saving.
func test_everything_saves_by_itself() -> void:
	var profile: Profile = Profile.load_or_new(_path)
	profile.choose_first(7)
	check(Profile.load_or_new(_path).is_owned(7), "after the first choice")
	profile.pinned = 25
	equal(Profile.load_or_new(_path).pinned, 25, "after pinning")
	profile.finish_round(_result(100, { 25: 2000 }, [7]))
	equal(Profile.load_or_new(_path).numbers.rounds, 1, "after a round")
	profile.nest.take(0)
	check(Profile.load_or_new(_path).is_owned(25), "after a card")


## Somebody plays with a newer version, then with this one again.
func test_unknown_things_survive() -> void:
	var data: Dictionary = {
		"version": 7, "luck": 5, "weather": "rain",
		"collection": {
			"pokemon": [{ "number": 4, "origin": "egg", "friend": 3 }, { "number": 1026, "shiny": true }],
			"defeated": { "16": 5, "1026": 40 }, "health": { "2000": 0.5 }, "berries": [1, 2],
		},
		"nest": { "levels": 12, "warmth": 3 },
		"numbers": { "steps": 99, "damage": { "new_attack": 7.0 }, "defeated_by_type": { "sound": 4 }, "records": { "highest_level": { "value": 9, "weather": "sun" }, "most_eggs": { "value": 2 } } },
		"settings": { "music": 0.5, "language": "de" },
	}
	var expected: Dictionary = data.duplicate(true)
	var saved: Dictionary = JSON.parse_string(JSON.stringify(Profile.new(data).to_table()))
	_check_part_of(expected, saved, "")
	equal(saved["version"], 7.0, "a newer version stays a newer version")


## Whatever stands in the file, the game starts.
func test_nonsense_in_the_file() -> void:
	var good: Dictionary = JSON.parse_string(_text(_played()))
	var nonsense: Array[Variant] = [null, "text", -1, 1.5e300, [], [null, "x", -3, {}, []], { "x": "y", "4": "z", "-1": 2, "1.5": 3, "999999": 1 }]
	for path: String in _paths(good, ""):
		for value: Variant in nonsense:
			var data: Dictionary = good.duplicate(true)
			_put(data, path, value)
			var profile: Profile = Profile.new(data)
			profile.finish_round(_result(120, { 16: 3 }, [4]))
			if not profile.nest.choices().is_empty():
				profile.nest.take(0)
			check(profile.offers().size() == 3 and profile.setup_for(0, &"").leader > 0, "%s = %s" % [path, value])


## The very file cannot be read: the older copy knows everything except the last step.
func test_a_broken_file() -> void:
	var profile: Profile = Profile.load_or_new(_path)
	profile.choose_first(4)
	profile.finish_round(_result(30, { 16: 100 }, [4]))
	var file: FileAccess = FileAccess.open(_path, FileAccess.WRITE)
	file.store_string("{\"version\": 1, \"colle")
	file.close()
	profile = Profile.load_or_new(_path)
	check(profile.is_owned(4), "Glumanda is still there")


## The app is closed in the middle of a round.
func test_an_interrupted_round_counts() -> void:
	var profile: Profile = Profile.load_or_new(_path)
	profile.choose_first(4)
	Profiles.without_tasks(profile)
	profile.save()
	var so_far: RoundResult = _result(33, { 16: 800, 144: 1 }, [4, 5])
	so_far.arenas = [_arena(FIRE), _arena(WATER)]
	so_far.boss_damage = { 144: 0.25 }
	so_far.stages = 1
	so_far.bosses = [130]
	so_far.won = true
	so_far.damage_by_move = { "ember": 12.5 }
	so_far.director = 1.25
	so_far.fastest_boss = 44
	profile.checkpoint(_result(12, { 16: 10 }, [4]))
	profile.checkpoint(so_far)
	equal([profile.numbers.rounds, profile.is_owned(5)], [0, false], "nothing is booked while the round runs")
	profile = null # as if the app was closed
	profile = Profile.load_or_new(_path)
	check(profile.recovered != null, "the round was not lost")
	equal([profile.recovered.levels, profile.recovered.new_species, profile.nest.levels], [43, [5] as Array[int], 43], "with everything it brought")
	equal([profile.numbers.rounds, profile.numbers.wins, profile.numbers.seconds, profile.numbers.damage_by_move["ember"], profile.numbers.fastest_boss.value], [1, 1, 300, 12.5, 44], "in the numbers")
	equal([profile.entry(16).defeated, profile.entry(144).health], [800, 0.75], "in the collection")
	equal(profile.setup_for(5, _arena(FIRE)).director, 1.25, "the director too")
	profile = Profile.load_or_new(_path)
	equal([profile.recovered, profile.numbers.rounds], [null, 1], "but it counts only once")


func test_a_finished_round_needs_no_checkpoint() -> void:
	var profile: Profile = Profile.load_or_new(_path)
	profile.choose_first(4)
	profile.checkpoint(_result(12, { 16: 10 }, [4]))
	profile.finish_round(_result(20, { 16: 30 }, [4]))
	profile = Profile.load_or_new(_path)
	equal([profile.numbers.rounds, profile.entry(16).defeated, profile.recovered], [1, 30, null], "only the real end counts")
	profile.checkpoint(_result(12, { 16: 10 }, [4]))
	profile.finish_round(_result(5, {}, [4]))
	equal(Profile.load_or_new(_path).numbers.rounds, 1, "neither does a checkpoint of a round that did not count in the end")


## Power off right after the round was booked, before the checkpoint was deleted.
func test_a_booked_round_is_not_booked_again() -> void:
	var profile: Profile = Profile.load_or_new(_path)
	profile.choose_first(4)
	profile.checkpoint(_result(12, { 16: 10 }, [4]))
	profile = null
	var left: PackedStringArray = Array(DirAccess.get_files_at(_folder)).filter(func(title: String) -> bool: return title != "profile.json" and not title.ends_with(".old"))
	equal(left.size(), 1, "one file for the running round: %s" % left)
	var bytes: PackedByteArray = FileAccess.get_file_as_bytes(_folder + left[0])
	profile = Profile.load_or_new(_path)
	profile = null
	var file: FileAccess = FileAccess.open(_folder + left[0], FileAccess.WRITE)
	file.store_buffer(bytes)
	file.close()
	profile = Profile.load_or_new(_path)
	equal([profile.recovered, profile.numbers.rounds], [null, 1], "the file belongs to a round that is booked already")


## No room on the device, for example. The checkpoint stays then, because the round is in no other file.
func test_a_round_that_cannot_be_saved() -> void:
	var profile: Profile = Profile.load_or_new(_path)
	profile.choose_first(4)
	equal(profile.save_error, OK, "saved")
	profile.checkpoint(_result(12, { 16: 10 }, [4]))
	DirAccess.make_dir_absolute(_path + ".new") # nobody can write a file there now
	profile.finish_round(_result(20, { 16: 30 }, [4]))
	check(profile.save_error != OK, "the menu can say so")
	DirAccess.remove_absolute(_path + ".new")
	profile = null # waits until the checkpoint is written
	profile = Profile.load_or_new(_path)
	equal([profile.numbers.rounds, profile.entry(16).defeated], [1, 10], "at least the checkpoint counts")


## Nothing is written without a path: tests and bots never touch the player's file.
func test_a_profile_without_a_path_writes_nothing() -> void:
	var before: bool = FileAccess.file_exists(Profile.PATH)
	var profile: Profile = _played()
	profile.checkpoint(_result(12, { 16: 10 }, [4]))
	equal(profile.save(), OK, "saving does nothing")
	profile = null
	equal(FileAccess.file_exists(Profile.PATH), before, "no file appeared")


## Plays rounds as the menus would: take the first offer with its leader, then open the nest.
func _play(profile: Profile, rounds: int) -> void:
	for i: int in rounds:
		var offer: ArenaOffer = profile.offers()[i % 3]
		var setup: RoundSetup = profile.setup_for(offer.leader, offer.arena)
		var rng: RandomNumberGenerator = RandomNumberGenerator.new()
		rng.seed = setup.world_seed
		var result: RoundResult = _result(60, {}, [setup.leader])
		while setup.next_stage(result.leader_stages[-1], result.level) > 0:
			result.leader_stages.append(setup.next_stage(result.leader_stages[-1], result.level))
		for k: int in 900:
			var number: int = setup.stage.family_on(offer.types[0 if k % 5 > 0 else 1], rng)
			result.defeated_by_species[number] = result.defeated_by_species.get(number, 0) + 1
			result.defeated += 1
		result.stages = 1
		result.boss_damage = { setup.stage.boss: minf(setup.stage.boss_health, 1.0 / setup.stage.boss_fights) }
		if setup.stage.boss_health * setup.stage.boss_fights < 1.001: # else it flees
			result.bosses = [setup.stage.boss]
		result.arenas = [offer.arena]
		result.damage_by_move = { "tackle": 1000.5 }
		result.director = setup.director + 0.01
		profile.finish_round(result)
		while not profile.nest.choices().is_empty():
			profile.nest.take(rng.randi_range(0, profile.nest.choices().size() - 1))


## Somebody who has done a bit of everything.
func _played() -> Profile:
	var profile: Profile = _profile([4, 25, 133, 16], { "collection": { "health": { "144": 0.5 }, "bag": [[25, 26]], "met": [130] }, "nest": { "open_marks": 2 }, "pinned": 26 }, [4])
	_play(profile, 3)
	profile.nest.add_levels(200)
	return profile


func _text(profile: Profile) -> String:
	return JSON.stringify(profile.to_table(), " ", true, true)


## Every value of the first table is in the second one.
func _check_part_of(part: Variant, whole: Variant, path: String) -> void:
	if part is Dictionary:
		for key: Variant in part as Dictionary:
			check(whole is Dictionary and (whole as Dictionary).has(key), "%s/%s is still there" % [path, key])
			if whole is Dictionary and (whole as Dictionary).has(key):
				_check_part_of(part[key], whole[key], "%s/%s" % [path, key])
	elif part is Array:
		equal((whole as Array).size(), (part as Array).size(), "%s has as many" % path)
		for i: int in mini((part as Array).size(), (whole as Array).size()):
			_check_part_of(part[i], whole[i], "%s/%d" % [path, i])
	else:
		equal(whole, part if not part is int else float(part as int), path)


## All places in a table: "nest/levels", "collection/pokemon/0/number". One example is enough for lists and for tables by number.
func _paths(value: Variant, path: String) -> Array[String]:
	var found: Array[String] = []
	var keys: Array = (value as Dictionary).keys() if value is Dictionary else range((value as Array).size()) if value is Array else []
	if value is Array or not keys.is_empty() and str(keys[0]).is_valid_int():
		keys = keys.slice(0, 1)
	for key: Variant in keys:
		var place: String = "%s/%s" % [path, key] if path != "" else str(key)
		found.append(place)
		found.append_array(_paths(value[key], place))
	return found


func _put(data: Dictionary, path: String, value: Variant) -> void:
	var at: Variant = data
	var steps: PackedStringArray = path.split("/")
	for step: String in steps.slice(0, -1):
		at = at[int(step)] if at is Array else at[step]
	if at is Array:
		at[int(steps[-1])] = value
	else:
		at[steps[-1]] = value


func _result(level: int, defeated: Dictionary[int, int], stages: Array[int]) -> RoundResult:
	var result: RoundResult = RoundResult.new()
	result.level = level
	result.seconds = 300
	result.defeated_by_species = defeated
	for number: int in defeated:
		result.defeated += defeated[number]
	result.leader_stages = stages
	return result


## An arena with this main type.
func _arena(type: PokeType.Kind) -> StringName:
	return ArenaBook.of_type(type)[0].id


## Everybody of generation 1 except these.
func _without(missing: Array[int]) -> Array[int]:
	return _everybody(1).filter(func(number: int) -> bool: return not number in missing)


func _goals_of(goals: Array[Goal], kind: Goal.Kind) -> Array[Goal]:
	return goals.filter(func(goal: Goal) -> bool: return goal.kind == kind)


func _goal_about(goals: Array[Goal], number: int) -> Goal:
	for goal: Goal in goals:
		if goal.number == number:
			return goal
	check(false, "there is a goal about %d" % number)
	return Goal.new()


func _everybody(generation: int) -> Array[int]:
	var found: Array[int] = []
	found.assign(Array(SpeciesBook.numbers_up_to(generation)))
	return found


## A profile that owns these and is never written. More: what else is in the save file.
func _profile(owned: Array[int], more: Dictionary = {}, shiny: Array[int] = []) -> Profile:
	var data: Dictionary = { "version": 1, "luck": 7 }
	data.merge(more.duplicate(true))
	var collection: Dictionary = data.get_or_add("collection", {})
	collection["pokemon"] = owned.map(func(number: int) -> Dictionary: return { "number": number, "origin": "egg", "shiny": number in shiny })
	return Profiles.without_tasks(Profile.new(data))
