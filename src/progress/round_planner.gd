class_name RoundPlanner
extends RefCounted
## Puts rounds together: who lives in an arena, who is the boss there, what the leader turns into, and which arenas are worth it.
## The same question gets the same answer until something was played.

const _WORLDS: int = 999999 # a world has a number up to here

var _collection: Collection
var _rules: GrowthRules
var _luck: int
var _round: int
var _stage: int = 0
var _is_resting: bool = false # the leader is on its way already, so nothing can be about another one
var _pinned: int
var _wanted: int # next step on the way to the pinned species
var _last_arenas: Array[StringName] = []
var _eggs: Array[int] # that are not paid yet, the nearest first
var _legends: Array[int] # that wait in every arena of their type
var _leaders: Dictionary[StringName, int] = {} # who is best where, found out only once


## The arenas are those that were played, the last one at the end.
func _init(collection: Collection, luck: int, round_number: int, pinned: int, arenas: Array[StringName], rules: GrowthRules = GrowthRules.values()) -> void:
	_collection = collection
	_rules = rules
	_luck = luck
	_round = round_number
	_pinned = pinned
	_wanted = collection.next_step_to(pinned) if pinned > 0 else 0
	_last_arenas = arenas.slice(-rules.arenas_to_skip)
	_eggs = collection.unpaid_eggs()
	_legends = _find_certain_legends()


## At a rest: as if the round were over already. Nothing is booked for real.
func during(so_far: RoundResult) -> RoundPlanner:
	var preview: Collection = _collection.copy()
	preview.book(so_far)
	var planner: RoundPlanner = RoundPlanner.new(preview, _luck, _round, _pinned, _last_arenas + so_far.arenas, _rules)
	planner._stage = so_far.arenas.size()
	planner._is_resting = true
	return planner


## Without a leader the best one is taken, without an arena any one. The target is a species that the round is about.
func setup_for(leader: int, arena: StringName, director: float, target: int = 0, mode: RoundMode.Kind = RoundMode.Kind.JOURNEY, grade: int = 0) -> RoundSetup:
	var setup: RoundSetup = RoundSetup.new()
	setup.stage = stage_for(arena, target)
	setup.leader = leader if FamilyBook.exists(leader) else best_leader(setup.stage.arena)
	setup.shiny = _collection.is_shiny(setup.leader)
	setup.generation = _collection.generation
	setup.world_seed = Luck.of(_luck, "world", _round).randi_range(1, _WORLDS)
	setup.director = director
	setup.is_first = _round == 0
	setup.helpers = _helpers(setup.leader)
	setup.shiny_helpers = setup.helpers.filter(func(number: int) -> bool: return _collection.is_shiny(number))
	setup.rival_wins = _collection.rival_wins
	setup.starters_from.assign(range(1, setup.generation + 1).filter(func(generation: int) -> bool: return RivalBook.starters(generation).any(_collection.owns)))
	setup.badges = _collection.badges.size()
	setup.hearts = _rules.hearts_after(_collection.rounds_led(setup.leader))
	setup.stars = _collection.entry(setup.leader).stars
	setup.nickname = _collection.entry(setup.leader).nickname
	setup.nature = _collection.entry(setup.leader).nature if _collection.entry(setup.leader).nature in NatureBook.of(_luck, setup.leader, setup.hearts) else ""
	setup.fossils = FossilBook.all().filter(func(number: int) -> bool: return number in _collection.missing() and _collection.way_to(number) == FamilyBook.Way.EGG and not _collection.is_ready(number))
	_plan_evolutions(setup)
	RoundMode.prepare(setup, mode, grade)
	return setup


## The round of a day. The day alone decides about arena, world, who lives there, the bosses and how hard it is, so that all tries
## of a day can be compared. Only the open generation counts too.
func daily_for(leader: int, day: int) -> RoundSetup:
	var arenas: Array[ArenaTable.Arena] = ArenaTable.open_in(_collection.generation)
	var arena: ArenaTable.Arena = arenas[Luck.of(day, "daily arena", 0).randi_range(0, arenas.size() - 1)]
	var setup: RoundSetup = setup_for(leader, arena.id, _rules.first_director)
	setup.day = day
	setup.starters_from.assign(range(1, setup.generation + 1)) # the same gangs for everybody
	setup.world_seed = Luck.of(day, "daily world", 0).randi_range(1, _WORLDS)
	setup.stage = _stage_by(Luck.of(day, "daily families", 0), arena)
	_note_prices(setup.stage)
	RoundMode.prepare(setup, RoundMode.Kind.DAILY, 0)
	return setup


## Who lives there by this luck alone.
func _stage_by(rng: RandomNumberGenerator, arena: ArenaTable.Arena) -> StageSetup:
	var stage: StageSetup = StageSetup.new()
	stage.arena = arena.id
	for type: PokeType.Kind in PokeType.Kind.values():
		var living: Array = Array(_families_on(type, arena))
		Luck.shuffle(living, rng)
		stage.families[type] = _settled(PackedInt32Array(living), type, arena, [])
	return stage


## What the code says decides about everything, and nothing that the player has makes the leader stronger. Only who leads and who can help is
## their own. A stranger who has nothing yet looks who lives there, so it is the same for everybody.
func challenge_for(leader: int, challenge: Challenge) -> RoundSetup:
	var setup: RoundSetup = setup_for(leader, challenge.arena, _rules.first_director)
	var stranger: Collection = Collection.new()
	stranger.generation = challenge.generation
	var planner: RoundPlanner = RoundPlanner.new(stranger, challenge.world, 0, 0, [] as Array[StringName], _rules)
	setup.stage = planner._stage_by(Luck.of(challenge.world, "challenge families", 0), ArenaTable.find(challenge.arena))
	_note_prices(setup.stage)
	setup.challenge = challenge
	setup.generation = challenge.generation
	setup.world_seed = Luck.of(challenge.world, "challenge world", 0).randi_range(1, _WORLDS)
	setup.is_first = false
	setup.starters_from.assign(range(1, challenge.generation + 1))
	setup.rival_wins = 0
	setup.badges = 0
	setup.hearts = 0
	setup.stars = 0
	setup.nature = ""
	if challenge.has(Challenge.Rule.NO_HELPERS):
		setup.helpers.clear()
		setup.shiny_helpers.clear()
	if challenge.has(Challenge.Rule.NO_EVOLUTION):
		setup.prepared = null
		setup.evolves_into.clear()
		setup.evolves_at.clear()
		setup.branches.clear()
	RoundMode.prepare(setup, RoundMode.Kind.CHALLENGE, challenge.grade)
	return setup


## Against the Elite Four of a generation, in an arena that fits the champion.
func league_for(leader: int, league: int, director: float, grade: int) -> RoundSetup:
	var arena: ArenaTable.Arena = ArenaTable.open_in(_collection.generation)[0]
	for other: ArenaTable.Arena in ArenaTable.open_in(_collection.generation):
		if other.types[0] == LeagueBook.champion(league).type:
			arena = other
			break
	var setup: RoundSetup = setup_for(leader, arena.id, director)
	setup.league = league
	RoundMode.prepare(setup, RoundMode.Kind.LEAGUE, grade)
	return setup


## Without an arena any one is taken. Without a target it is about the pinned species or the nearest egg.
func stage_for(id: StringName, target: int = 0) -> StageSetup:
	var arena: ArenaTable.Arena = ArenaTable.find(id)
	assert(arena != null or id == &"", "There is no arena %s." % id)
	if arena == null:
		arena = _surprises()[0]
	var rng: RandomNumberGenerator = Luck.of(_luck, "stage %d %s" % [_stage, arena.id], _round)
	var stage: StageSetup = StageSetup.new()
	stage.arena = arena.id
	var hunted: Array[int] = _hunted_in(arena, target)
	stage.target = hunted[0] if not hunted.is_empty() else 0
	for type: PokeType.Kind in PokeType.Kind.values():
		stage.families[type] = _settled(_inhabitants(type, arena, hunted, rng), type, arena, hunted)
	if stage.target > 0 and not arena.is_near(FamilyBook.of(_collection.generation).grounds_of(stage.target)):
		# its own ground is rare here, so it is a guest on the main ground
		stage.families[arena.types[0]] = _with_usual(PackedInt32Array([stage.target]) + stage.families[arena.types[0]].slice(0, _rules.families_main - 1))
	_note_prices(stage)
	stage.boss = _legend_in(arena)
	stage.boss_is_legend = stage.boss > 0
	if stage.boss_is_legend:
		stage.boss_fights = _collection.fights(stage.boss)
		stage.boss_health = _collection.health(stage.boss)
	else:
		stage.boss = _strong_one_in(arena, rng)
		var gym: GymBook.Gym = _collection.next_gym(arena.types[0])
		if gym:
			stage.gym = gym.id
			stage.boss = gym.species
	return stage


## The last fight of the running round, in the best arena for whoever waits there. Nobody else lives in it.
func finale() -> StageSetup:
	var data: RoundData = load("res://data/round.tres")
	var homes: Array[ArenaTable.Arena] = ArenaTable.homes_of(data.finale_boss, _collection.generation)
	var own: Array[ArenaTable.Arena] = homes.filter(func(arena: ArenaTable.Arena) -> bool: return arena.types[0] == SpeciesBook.record(data.finale_boss).types[0])
	var stage: StageSetup = stage_for((own if not own.is_empty() else homes)[0].id)
	stage.is_finale = true
	stage.boss = data.finale_boss
	stage.boss_is_legend = true
	stage.boss_fights = 1
	stage.boss_health = 1.0
	stage.gym = 0
	return stage


## How far the eggs are of those who live there.
func _note_prices(stage: StageSetup) -> void:
	for type: PokeType.Kind in stage.families:
		for first: int in stage.families[type]:
			if _collection.way_to(first) == FamilyBook.Way.LATER: # in a challenge of somebody who is further
				continue
			if not _collection.owns(first):
				stage.defeated[first] = _collection.paid_of_family(first)
				stage.prices[first] = _collection.price(first)
			elif _collection.wants_second(first):
				stage.defeated[first] = _collection.paid_for_second(first)
				stage.prices[first] = _collection.price(first)
				if not first in stage.seconds:
					stage.seconds.append(first)


## The home of the nearest egg, the way to the pinned species, and a surprise. Is there no egg any more, then a legend or an evolution.
func offers() -> Array[ArenaOffer]:
	var steps: Array[int] = []
	if not _is_resting:
		for step: EvolutionThing in _collection.steps(FamilyBook.Way.LEVEL):
			steps.append(step.into)
	var goals: Array[int] = _eggs + _legends + steps
	var found: Array[ArenaOffer] = []
	found.append(_offer(ArenaOffer.Kind.NEXT_GOAL, goals[0] if not goals.is_empty() else 0, found))
	var other: int = _wanted if not _collection.is_ready(_wanted) and not (_is_resting and _needs_a_leader(_wanted)) else 0
	if other == 0: # nothing to hunt for the pinned one, so something else that is near
		goals = _legends + _eggs + steps
		goals.erase(found[0].number)
		other = goals[0] if not goals.is_empty() else 0
	found.append(_offer(ArenaOffer.Kind.PINNED, other, found))
	found.append(_offer(ArenaOffer.Kind.SURPRISE, 0, found))
	return found


## Only a round with somebody certain in front brings this species nearer.
func _needs_a_leader(number: int) -> bool:
	match _collection.way_to(number):
		FamilyBook.Way.LEVEL, FamilyBook.Way.THING, FamilyBook.Way.FRIENDSHIP:
			return true
		FamilyBook.Way.LEGEND:
			return not _collection.is_called(number)
	return false


## Open arenas to go to for a species, the best first: where its egg lives, where the legend is really the boss, or where the one
## that evolves into it does well. Those that were played last come at the end.
func arenas_for(number: int) -> Array[ArenaTable.Arena]:
	match _collection.way_to(number):
		FamilyBook.Way.EGG:
			return _homes(number)
		FamilyBook.Way.LEGEND:
			if not _collection.is_called(number):
				var needs: Array[int] = _collection.open_needs(number)
				if needs.is_empty():
					return _homes(number)
				return _good_arenas_for(needs[0]) if _collection.owns(needs[0]) else arenas_for(needs[0])
			return _homes(number).filter(func(arena: ArenaTable.Arena) -> bool: return _legend_in(arena) == number)
		FamilyBook.Way.LEVEL, FamilyBook.Way.THING, FamilyBook.Way.FRIENDSHIP:
			return _good_arenas_for(SpeciesBook.record(number).evolves_from)
	return []


## Who should lead when it is about this species: the one that evolves into it, else the best one for the arena.
func leader_for(number: int, arena: StringName) -> int:
	if number > 0 and _collection.way_to(number) in [FamilyBook.Way.LEVEL, FamilyBook.Way.THING, FamilyBook.Way.FRIENDSHIP]:
		return SpeciesBook.record(number).evolves_from
	if number > 0 and _collection.way_to(number) == FamilyBook.Way.LEGEND and not _collection.is_called(number):
		var needs: Array[int] = _collection.open_needs(number)
		if not needs.is_empty():
			return needs[0] if _collection.owns(needs[0]) else leader_for(needs[0], arena)
	return best_leader(arena)


## Somebody who can still become a missing species, else whoever has the best types for the arena. Among equals who has led least.
func best_leader(id: StringName) -> int:
	if not _leaders.has(id):
		_leaders[id] = _find_leader(ArenaTable.find(id))
	return _leaders[id]


## What a Pokémon with these types deals against what it takes on the grounds of an arena: 1 is even.
func matchup(types: Array[PokeType.Kind], arena: ArenaTable.Arena) -> float:
	var deals: float = 0.0
	var takes: float = 0.0
	for ground: PokeType.Kind in arena.types:
		var best: float = 0.0
		for type: PokeType.Kind in types:
			best = maxf(best, PokeType.effectiveness(type, [ground]))
		deals += arena.shares[ground] * best
		takes += arena.shares[ground] * PokeType.effectiveness(ground, types)
	return deals / maxf(_rules.least_harm, takes)


## Legends that wait in every arena of their type: wanted, wounded, or almost everybody else is there.
func certain_legends() -> Array[int]:
	return _legends


## Legends that want something first and are wanted themselves, or almost everybody else is there.
func quiet_legends() -> Array[int]:
	var is_late: bool = _collection.missing_for_next().size() <= _rules.legends_certain_from
	return _collection.missing().filter(func(number: int) -> bool: return (is_late or number == _wanted) and _collection.way_to(number) == FamilyBook.Way.LEGEND and not _collection.is_called(number))


func _find_leader(arena: ArenaTable.Arena) -> int:
	var able: Dictionary[int, bool] = {}
	for step: EvolutionThing in _collection.steps(FamilyBook.Way.LEVEL) + _collection.steps(FamilyBook.Way.FRIENDSHIP) + _collection.bag():
		able[step.from] = true
	var matchups: Dictionary[Array, float] = {} # many have the same types
	var best: int = _rules.first_choices[0]
	var best_worth: Vector2 = -Vector2.INF
	for number: int in _collection.owned():
		if not able.is_empty() and not able.has(number):
			continue
		var types: Array[PokeType.Kind] = SpeciesBook.record(number).types
		if not matchups.has(types):
			matchups[types] = matchup(types, arena)
		var worth: Vector2 = Vector2(matchups[types], -_collection.rounds_led(number))
		if worth >= best_worth: # who came later is preferred
			best = number
			best_worth = worth
	return best


## Open arenas where a species lives, the best first.
func _homes(number: int) -> Array[ArenaTable.Arena]:
	var grounds: Array[PokeType.Kind] = FamilyBook.of(_collection.generation).grounds_of(number)
	var worth: Dictionary[StringName, float] = {}
	var arenas: Array[ArenaTable.Arena] = _shuffled(ArenaTable.homes_of(number, _collection.generation), "home %d" % number)
	for arena: ArenaTable.Arena in arenas:
		worth[arena.id] = arena.share_of(grounds)
	return _sorted(arenas, worth)


## Open arenas where this Pokémon has good types, the best first.
func _good_arenas_for(leader: int) -> Array[ArenaTable.Arena]:
	var worth: Dictionary[StringName, float] = {}
	var arenas: Array[ArenaTable.Arena] = _shuffled(ArenaTable.open_in(_collection.generation), "with %d" % leader)
	for arena: ArenaTable.Arena in arenas:
		worth[arena.id] = matchup(SpeciesBook.record(leader).types, arena)
	return _sorted(arenas, worth)


## Open arenas for a change of scene, those first where an egg is missing on the main ground.
func _surprises() -> Array[ArenaTable.Arena]:
	var types: Dictionary[PokeType.Kind, bool] = {}
	for number: int in _eggs:
		for type: PokeType.Kind in SpeciesBook.record(number).types:
			types[type] = true
	var worth: Dictionary[StringName, float] = {}
	var arenas: Array[ArenaTable.Arena] = _shuffled(ArenaTable.open_in(_collection.generation), "surprise %d" % _stage)
	for arena: ArenaTable.Arena in arenas:
		worth[arena.id] = 1.0 if types.has(arena.types[0]) else 0.0
	return _sorted(arenas, worth)


func _shuffled(arenas: Array[ArenaTable.Arena], what: String) -> Array[ArenaTable.Arena]:
	var copy: Array[ArenaTable.Arena] = arenas.duplicate()
	Luck.shuffle(copy, Luck.of(_luck, what, _round))
	return copy


## The best first, equals stay in their order. Those that were played last come after all others.
func _sorted(arenas: Array[ArenaTable.Arena], worth: Dictionary[StringName, float]) -> Array[ArenaTable.Arena]:
	var order: Dictionary[StringName, Vector3] = {}
	for i: int in arenas.size():
		order[arenas[i].id] = Vector3(1.0 if arenas[i].id in _last_arenas else 0.0, -worth[arenas[i].id], i)
	arenas.sort_custom(func(a: ArenaTable.Arena, b: ArenaTable.Arena) -> bool: return order[a.id] < order[b.id])
	return arenas


## Eggs that are worth hunting here, two at most: the target, then the wanted one, then the nearest.
func _hunted_in(arena: ArenaTable.Arena, target: int) -> Array[int]:
	var here: Array[int] = _eggs.filter(func(number: int) -> bool: return arena in ArenaTable.homes_of(number, _collection.generation))
	for number: int in [_wanted, target]:
		if number in here:
			here.erase(number)
			here.push_front(number)
	return here.slice(0, 2)


func _room_on(type: PokeType.Kind, arena: ArenaTable.Arena) -> int:
	match arena.types.find(type):
		0:
			return _rules.families_main
		1:
			return _rules.families_beside
	return _rules.families_guest


## Everybody who can live on a ground: the hunted ones, other missing ones, those whose egg is paid, the rest. Each group in any order.
func _inhabitants(type: PokeType.Kind, arena: ArenaTable.Arena, hunted: Array[int], rng: RandomNumberGenerator) -> PackedInt32Array:
	var living: Array = Array(_families_on(type, arena))
	Luck.shuffle(living, rng)
	var groups: Array[PackedInt32Array] = [[], [], [], []]
	for number: int in hunted:
		if number in living:
			groups[0].append(number)
	for number: int in living:
		if not number in hunted:
			groups[3 if _collection.owns(number) else 2 if _collection.is_ready(number) else 1].append(number)
	return groups[0] + groups[1] + groups[2] + groups[3]


## As many of them as there is room for. Regional forms do not take the places of the usual ones, only whoever is hunted keeps its place.
func _settled(living: PackedInt32Array, type: PokeType.Kind, arena: ArenaTable.Arena, hunted: Array[int]) -> PackedInt32Array:
	var here: PackedInt32Array = []
	var later: PackedInt32Array = []
	var regional: int = 0
	for number: int in living:
		if number in hunted or not SpeciesBook.is_regional(number):
			here.append(number)
		elif type == arena.types[0] and regional < _rules.regional_main:
			regional += 1
			here.append(number)
		else:
			later.append(number)
	return _with_usual((here + later).slice(0, _room_on(type, arena)))


## Where a regional form lives, the usual one is there as well, whatever the ground is.
func _with_usual(families: PackedInt32Array) -> PackedInt32Array:
	var all: PackedInt32Array = families.duplicate()
	for number: int in families:
		if SpeciesBook.is_regional(number):
			var usual: int = FamilyBook.of(_collection.generation).first_stage(SpeciesBook.record(number).national)
			if not usual in all:
				all.append(usual)
	return all


## If nobody has the type yet, those from the other grounds of the arena come, first from the main ground.
func _families_on(type: PokeType.Kind, arena: ArenaTable.Arena) -> PackedInt32Array:
	var book: FamilyBook = FamilyBook.of(_collection.generation)
	for other: PokeType.Kind in ([type] as Array[PokeType.Kind]) + arena.types:
		if not book.of_type(other).is_empty():
			return book.of_type(other)
	return book.eggs


func _find_certain_legends() -> Array[int]:
	var is_late: bool = _collection.missing_for_next().size() <= _rules.legends_certain_from
	var order: PackedVector3Array = []
	for number: int in _collection.legends():
		if is_late or number == _wanted or _collection.health(number) < 1.0:
			order.append(Vector3(0.0 if number == _wanted else 1.0, _collection.fights_left(number), number))
	order.sort()
	var found: Array[int] = []
	for place: Vector3 in order:
		found.append(roundi(place.z))
	return found


## The legend that is the boss of an arena now, 0 if none shows up. By chance they come evenly spread over the generation,
## measured by the marks and fights that are still to come.
func _legend_in(arena: ArenaTable.Arena) -> int:
	var belongs: Callable = func(number: int) -> bool: return arena in ArenaTable.homes_of(number, _collection.generation)
	var certain: Array[int] = _legends.filter(belongs)
	if not certain.is_empty():
		return certain[0]
	var all: Array[int] = _collection.legends()
	var others: Array[int] = all.filter(belongs)
	if _stage + 1 < UltraWorld.FROM_STAGE:
		others = others.filter(func(number: int) -> bool: return not SpeciesBook.record(number).is_ultra_beast)
	if others.is_empty() or _collection.owned().size() < _rules.legends_from:
		return 0
	var fights: int = 0
	for number: int in all:
		fights += _collection.fights_left(number)
	var marks: int = 0
	for number: int in _collection.missing():
		if _collection.way_to(number) in [FamilyBook.Way.EGG, FamilyBook.Way.THING]:
			marks += 1
	var rng: RandomNumberGenerator = Luck.of(_luck, "legend %d %s" % [_stage, arena.id], _round)
	return others[rng.randi_range(0, others.size() - 1)] if rng.randf() * maxi(1, marks) < _rules.legend_pace * fights else 0


## From the main ground or the one beside it, as often as these two are met.
func _strong_one_in(arena: ArenaTable.Arena, rng: RandomNumberGenerator) -> int:
	var near: Array[PokeType.Kind] = arena.types.slice(0, 2)
	var weights: PackedFloat32Array = []
	for type: PokeType.Kind in near:
		weights.append(arena.shares[type])
	var strong: PackedInt32Array = FamilyBook.of(_collection.generation).strongest_of(near[rng.rand_weighted(weights)])
	var is_regional: bool = rng.randf() < _rules.regional_bosses
	var wanted: Array = Array(strong).filter(func(number: int) -> bool: return SpeciesBook.is_regional(number) == is_regional)
	if wanted.is_empty():
		wanted = Array(strong)
	wanted = RoundMode.with_mega(wanted, _stage, rng)
	return wanted[rng.randi_range(0, wanted.size() - 1)]


func _plan_evolutions(setup: RoundSetup) -> void:
	var rng: RandomNumberGenerator = Luck.of(_luck, "branch", _round)
	var waiting: Array[int] = [setup.leader]
	while not waiting.is_empty():
		var current: int = waiting.pop_front()
		if setup.evolves_into.has(current):
			continue
		var next: EvolutionThing = _next_form(current, rng)
		if next == null:
			continue
		var is_prepared: bool = next in _collection.bag()
		if is_prepared and setup.prepared == null:
			setup.prepared = next
		setup.evolves_into[current] = next.into
		setup.evolves_at[current] = _level_for(next)
		waiting.append(next.into)
		for other: EvolutionThing in _ways_of(current):
			if other.into != next.into:
				setup.branches[other.into] = _level_for(other)
				waiting.append(other.into)


func _level_for(thing: EvolutionThing) -> int:
	var level: int = thing.evolution().level
	return _rules.thing_level if level == 0 else mini(level, _rules.thing_level) if _collection.is_in_bag(thing.into) else level


## Every way that is open to somebody. By level, by friendship, by a thing from the bag, and what the player got once can be had again
## without a thing.
func _ways_of(number: int) -> Array[EvolutionThing]:
	var open: Array[EvolutionThing] = []
	var is_friend: bool = _rules.rounds_to_evolve(_collection.rounds_led(number)) == 0
	for evolution: EvolutionRecord in SpeciesBook.record(number).evolutions_with(_collection.generation):
		var is_natural: bool = not evolution.regional and (evolution.level > 0 or is_friend and evolution.kind == EvolutionRecord.Kind.FRIENDSHIP)
		if is_natural or _collection.is_in_bag(evolution.into) or _collection.owns(evolution.into):
			open.append(EvolutionThing.new(number, evolution.into))
	return open


## What is offered first: something from the bag, then somebody who is missing, then chance. Null if it stays as it is.
func _next_form(number: int, rng: RandomNumberGenerator) -> EvolutionThing:
	for thing: EvolutionThing in _collection.bag():
		if thing.from == number:
			return thing
	var missing: Array[EvolutionThing] = []
	var all: Array[EvolutionThing] = []
	var is_friend: bool = _rules.rounds_to_evolve(_collection.rounds_led(number)) == 0
	for evolution: EvolutionRecord in SpeciesBook.record(number).evolutions_with(_collection.generation):
		if (evolution.level > 0 or is_friend and evolution.kind == EvolutionRecord.Kind.FRIENDSHIP) and not evolution.regional:
			all.append(EvolutionThing.new(number, evolution.into))
			if not _collection.owns(evolution.into):
				missing.append(all.back())
	if all.is_empty(): # only what it needed a thing for, and has been before
		all = _ways_of(number)
	var choice: Array[EvolutionThing] = all if missing.is_empty() else missing
	return choice[rng.randi_range(0, choice.size() - 1)] if not choice.is_empty() else null


## By chance alone, others in every round.
func _helpers(leader: int) -> Array[int]:
	var team: Array[int] = _collection.owned().filter(func(number: int) -> bool: return number != leader)
	Luck.shuffle(team, Luck.of(_luck, "helpers", _round))
	return team.slice(0, _rules.helpers)


## A surprise if there is no species it could be about, or no arena for it that is not on offer yet.
func _offer(kind: ArenaOffer.Kind, number: int, before: Array[ArenaOffer]) -> ArenaOffer:
	var is_free: Callable = func(arena: ArenaTable.Arena) -> bool: return not before.any(func(other: ArenaOffer) -> bool: return other.arena == arena.id)
	var offer: ArenaOffer = ArenaOffer.new()
	offer.kind = kind
	var arenas: Array[ArenaTable.Arena] = []
	if number > 0:
		arenas = arenas_for(number).filter(is_free)
	if not arenas.is_empty():
		offer.number = number
	else:
		arenas = _surprises().filter(is_free)
	offer.arena = arenas[0].id
	offer.title = arenas[0].title
	offer.types = arenas[0].types
	offer.stage = stage_for(offer.arena)
	offer.leader = leader_for(offer.number, offer.arena)
	offer.sentence = Goal.sentence_for(_collection, number) if offer.number > 0 else _what_is_special(offer)
	return offer


func _what_is_special(offer: ArenaOffer) -> String:
	if offer.stage.boss_is_legend:
		return Say.text("Boss: %s.") % SpeciesBook.record(offer.stage.boss).title
	var eggs: Dictionary[int, bool] = {}
	for type: PokeType.Kind in offer.types:
		for first: int in offer.stage.families[type]:
			if first in _eggs:
				eggs[first] = true
	if eggs.is_empty():
		return Say.text("Länger nicht gespielt.")
	return Say.text("Neu dort: %s.") % LocalText.many(eggs.size(), Say.text("Familie"), Say.text("Familien"))
