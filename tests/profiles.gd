class_name Profiles
extends RefCounted
## Saves of people who have played for a while, for tests and pictures. None of them has a path, so nothing is ever written.

const _STAGE: int = 1150 # enemies of a stage

static var _known: Dictionary[StringName, Dictionary] = {}


## Nobody has played yet.
static func fresh() -> Profile:
	return Profile.new({ "luck": 7 })


## Somebody who has just played the very first round and lost it.
static func newcomer() -> Profile:
	return _copy(&"newcomer", func() -> Profile:
		var profile: Profile = fresh()
		profile.choose_first(4)
		profile.finish_round(result_of(profile, profile.offers()[0].arena, 4, 0, RandomNumberGenerator.new()))
		return profile)


## Some evenings: about half of the first generation is there.
static func evenings() -> Profile:
	return _copy(&"evenings", func() -> Profile: return _played(26, 11))


## The tasks of this week are done already, so a round brings nothing but its own levels.
static func without_tasks(profile: Profile) -> Profile:
	for task: ResearchTask in profile.research().tasks:
		task.done = task.goal
	return profile


## The same with a mark that waits to be opened.
static func with_a_mark() -> Profile:
	return _copy(&"mark", func() -> Profile:
		var profile: Profile = evenings()
		profile.nest.add_levels(100)
		return profile)


## Somebody who has everything.
static func everything() -> Profile:
	return _copy(&"everything", func() -> Profile:
		var profile: Profile = evenings()
		var data: Dictionary = profile.to_table()
		var pokemon: Array[Dictionary] = []
		for number: int in range(1, SpeciesBook.count() + 1):
			pokemon.append({ "number": number, "origin": "egg", "shiny": number % 5 == 0, "best_level": 40 + number % 60, "rounds": number % 4 })
		(data["collection"] as Dictionary)["pokemon"] = pokemon
		return Profile.new(data))


## Every call gives a new one, so nobody spoils it for the next test.
static func _copy(title: StringName, make: Callable) -> Profile:
	if not _known.has(title):
		_known[title] = (make.call() as Profile).to_table()
	var copy: Profile = Profile.new(JSON.parse_string(JSON.stringify(_known[title])) as Dictionary)
	copy.lottery.day = copy.today() # the lot is drawn already
	return copy


static func _played(rounds: int, luck: int) -> Profile:
	var rng: RandomNumberGenerator = RandomNumberGenerator.new()
	rng.seed = luck
	var profile: Profile = Profile.new({ "luck": luck })
	profile.clock = func() -> float: return 1766700000.0 + profile.numbers.rounds * 40000.0
	profile.choose_first(4)
	for i: int in rounds:
		var offer: ArenaOffer = profile.offers()[i % 3]
		profile.finish_round(result_of(profile, offer.arena, offer.leader, 1 + rng.randi() % 3, rng))
		while profile.nest.open_marks > 0 and not profile.nest.choices().is_empty():
			profile.nest.take(rng.randi() % profile.nest.choices().size())
	var data: Dictionary = profile.to_table()
	(data["nest"] as Dictionary)["levels"] = 72
	return Profile.new(data)


## A round as the battlefield would tell it, played without a battlefield.
static func result_of(profile: Profile, arena: StringName, leader: int, stages: int, rng: RandomNumberGenerator) -> RoundResult:
	var setup: RoundSetup = profile.setup_for(leader, arena)
	var result: RoundResult = RoundResult.new()
	result.won = stages > 0
	result.level = 18 + 24 * maxi(1, stages) + rng.randi() % 9
	result.leader_stages = [setup.leader]
	for i: int in 2:
		var next: int = setup.next_stage(result.leader_stages[-1], result.level)
		if next > 0:
			result.leader_stages.append(next)
	for number: int in result.leader_stages:
		for attack: AttackData in AttackBook.learnable(SpeciesBook.record(number), result.level).slice(0, 4):
			result.learned[number] = result.learned.get(number, PackedStringArray()) + PackedStringArray([attack.key])
	result.species = SpeciesData.leader(result.leader_stages[-1])
	result.director = 1.0
	var stage: StageSetup = setup.stage
	for done: int in maxi(1, stages):
		result.arenas.append(stage.arena)
		result.seconds += 372 + rng.randi() % 60
		var home: ArenaTable.Arena = ArenaTable.find(stage.arena)
		for type: PokeType.Kind in home.types:
			for i: int in ceili(_STAGE * home.shares[type] * rng.randf_range(0.8, 1.2) / 40.0):
				var number: int = stage.family_on(type, rng)
				result.defeated_by_species[number] = (result.defeated_by_species.get(number, 0) as int) + 40
				result.defeated += 40
		result.boss_damage[stage.boss] = 1.0 if stages > 0 else 0.4
		if stages > 0:
			result.stages += 1
			result.bosses.append(stage.boss)
			result.fastest_boss = 21 + rng.randi() % 20
		stage = profile.stage_for(profile.offers(result)[rng.randi() % 3].arena, result)
	for key: String in ["scratch", "ember", "flame-wheel", "water-gun", "thunder-shock"]:
		if SpeciesBook.has_move(key):
			result.damage_by_move[key] = result.defeated * rng.randf_range(4.0, 30.0)
	for i: int in floori(float(result.seconds) / RoundResult.STEP):
		result.history.append(300 + i * i * 9 + (i % 6) * 120 + (4000 if i > 20 else 0))
	result.cards = [[3, "scratch"], [20, "ember"]]
	var place: int = 0
	for attack: AttackData in AttackBook.learnable(SpeciesBook.record(result.leader_stages[-1]), result.level).slice(0, 4):
		result.attacks.append(AttackSlot.new(attack))
		result.attacks[-1].level = 5 - place
		place += 1
	var helped: Array[int] = [25, 134]
	for number: int in helped:
		result.helpers.append(AttackSlot.new(AttackBook.learnable(SpeciesBook.record(number), 50)[0], SpeciesData.of(number)))
		result.helpers[-1].level = 2
	for item: StatUpgrade in (load("res://data/round.tres") as RoundData).upgrades.slice(5, 10):
		result.items[item] = 2
	return result
