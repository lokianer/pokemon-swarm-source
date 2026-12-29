extends TestCase
## Other ways to play a round, its grades, gym leaders, friendship, and Team Rocket.

const _TICK: float = 1.0 / 60.0

var _screen: SubViewport
var _field: Battlefield
var _news: Array[String] = []


func test_endless_goes_on_without_a_rest() -> void:
	_begin(RoundMode.Kind.ENDLESS)
	for i: int in 3:
		_field.waves.time = 239.95
		_steps(0.3)
		var boss: Boss = _field.swarm.boss
		check(boss != null and boss.species.number == _field.stage.boss, "boss %d comes" % (i + 1))
		_field.swarm.hurt(boss, 9999999, Vector2.ZERO)
		_steps(0.5)
		equal([_field.state, _field.waves.stage, _field.swarm.boss], [Battlefield.State.RUNNING, i + 1, null], "and it goes on at once")
	var arena: StringName = _field.stage.arena
	var again: Battlefield = _again()
	equal([again.setup.mode, again.stage.boss, again.stage.arena, again.waves.stage], [RoundMode.Kind.ENDLESS, _field.stage.boss, arena, 3], "also after a break")
	equal(again.world.arena.id, _field.world.arena.id, "in the same place")
	equal(_field.so_far().stages, 3, "three bosses")
	_end()


func test_five_bosses_against_the_clock() -> void:
	_begin(RoundMode.Kind.BOSSES)
	_steps(12.0)
	equal(_field.progress.level, 30, "it begins with levels")
	check(_field.attacks.slots.size() + _field.sheet.items.size() + _field.helpers.present.size() > 4, "and with cards")
	for i: int in 5:
		for wait: int in 30:
			if _field.swarm.boss == null:
				_steps(1.0)
		check(_field.swarm.boss != null, "boss %d" % (i + 1))
		if _field.swarm.boss:
			_field.swarm.hurt(_field.swarm.boss, 9999999, Vector2.ZERO)
	_steps(20.0)
	var result: RoundResult = _field.so_far()
	equal([_field.state, result.stages, result.won, result.mode], [Battlefield.State.ENDED, 5, true, RoundMode.Kind.BOSSES], "then it is over")
	_end()


func test_nobody_gets_hurt_in_the_safari() -> void:
	_begin(RoundMode.Kind.SAFARI)
	_field.swarm.most = 60
	_field.waves.time = 200.0
	_steps(50.0)
	equal(_field.player.hp, _field.player.max_hp, "unhurt")
	check(_field.swarm.boss == null and _field.stage.boss == 0, "no boss")
	check(_field.waves.time < 30.0 and _field.so_far().defeated > 0, "it begins anew")
	_end()


func test_what_the_modes_bring() -> void:
	var rules: GrowthRules = GrowthRules.values()
	var result: RoundResult = RoundResult.new()
	result.level = 60
	result.stages = 2
	equal(rules.levels_of(result), Vector2i(85, 25), "a journey as before")
	result.grade = 3
	equal(rules.levels_of(result), Vector2i(170, 50), "twice as many for the hardest grade")
	result.grade = 0
	result.mode = RoundMode.Kind.SAFARI
	equal(rules.levels_of(result), Vector2i(30, 0), "half of them in the safari")


func test_grades_open_one_after_the_other() -> void:
	var profile: Profile = Profiles.fresh()
	profile.choose_first(4)
	equal([profile.open_grades(), profile.setup_for(4, &"", 0, RoundMode.Kind.JOURNEY, 3).grade], [1, 0], "only the usual one")
	for grade: int in 3:
		var result: RoundResult = Profiles.result_of(profile, profile.arenas()[0], 4, 1, RandomNumberGenerator.new())
		result.grade = grade
		profile.finish_round(result)
		equal(profile.open_grades(), mini(4, grade + 2), "after a win in grade %d" % grade)
	equal(Profile.new(profile.to_table()).open_grades(), 4, "it is saved")
	var usual: Battlefield = _begin(RoundMode.Kind.JOURNEY)
	var order: WaveDirector.Order = WaveDirector.Order.new()
	usual.measure_out(order)
	var before: Vector2 = Vector2(order.strength, order.touch)
	usual.setup.grade = 2
	usual.measure_out(order)
	near(order.strength / before.x, 1.8, "tougher", 0.01)
	near(order.touch / before.y, 1.5, "and it hurts more", 0.01)
	_end()


func test_the_best_runs() -> void:
	var profile: Profile = Profiles.evenings()
	var records: Array = profile.numbers.records().map(func(record: PlayerRecord) -> int: return record.value)
	var places: Array[int] = []
	for seconds: int in [300, 500, 100, 400, 200, 50]:
		var result: RoundResult = RoundResult.new()
		result.mode = RoundMode.Kind.ENDLESS
		result.seconds = seconds
		result.defeated = 10
		result.leader_stages = [4]
		places.append(profile.finish_round(result).place)
	equal(places, [1, 1, 3, 2, 4, 0] as Array[int], "the longest first, five of them")
	var race: RoundResult = RoundResult.new()
	race.mode = RoundMode.Kind.BOSSES
	race.seconds = 90
	race.defeated = 10
	race.leader_stages = [4]
	equal(profile.finish_round(race).place, 0, "who falls has no time")
	race.won = true
	equal(profile.finish_round(race).place, 1, "the first one")
	race.seconds = 80
	equal(profile.finish_round(race).place, 1, "faster is better")
	equal(profile.numbers.records().map(func(record: PlayerRecord) -> int: return record.value), records, "the usual records are for journeys")
	var again: Profile = Profile.new(JSON.parse_string(JSON.stringify(profile.to_table())) as Dictionary)
	equal(again.numbers.best_runs(RoundMode.Kind.ENDLESS).map(func(run: BestRun) -> int: return run.seconds), [500, 400, 300, 200, 100], "saved")


func test_eight_leaders_in_every_generation() -> void:
	for generation: int in range(1, SpeciesBook.GENERATIONS + 1):
		equal(GymBook.of(generation).size(), 8, "generation %d" % generation)
	for gym: GymBook.Gym in GymBook.all():
		var record: SpeciesRecord = SpeciesBook.record(gym.species)
		check(gym.type in record.types, "%s fits %s" % [record.title, gym.title])
		check(record.since <= gym.generation, "%s is known in time" % record.title)
		check(ArenaTable.open_in(SpeciesBook.GENERATIONS).any(func(arena: ArenaTable.Arena) -> bool: return arena.types[0] == gym.type), "%s has an arena" % gym.title)
		equal(GymBook.find(gym.id), gym, "found by its number")


func test_a_badge_is_won_once() -> void:
	var profile: Profile = Profiles.evenings()
	var arena: StringName = &""
	for id: StringName in profile.arenas():
		if profile.stage_for(id).gym > 0 and arena == &"":
			arena = id
	check(arena != &"", "somebody waits")
	var stage: StageSetup = profile.stage_for(arena)
	equal(stage.boss, GymBook.find(stage.gym).species, "with the own Pokémon")
	_begin(RoundMode.Kind.JOURNEY, profile.setup_for(profile.owned()[0], arena))
	_field.waves.time = 239.95
	_steps(0.3)
	_field.swarm.hurt(_field.swarm.boss, 9999999, Vector2.ZERO)
	equal(_field.so_far().badges, [stage.gym] as Array[int], "beaten")
	var result: RoundResult = RoundMemory.result_from(JSON.parse_string(JSON.stringify(RoundMemory.of_result(_field.so_far()))) as Dictionary)
	result.defeated = maxi(1, result.defeated)
	equal(profile.finish_round(result).badges, [stage.gym] as Array[int], "the badge")
	check(profile.stage_for(arena).gym != stage.gym, "somebody else waits now")
	equal(profile.finish_round(result).badges, [] as Array[int], "never twice")
	var again: Profile = Profile.new(JSON.parse_string(JSON.stringify(profile.to_table())) as Dictionary)
	equal(again.badges(), [stage.gym] as Array[int], "saved")
	equal(again.setup_for(4, arena).badges, 1, "it helps in every round")
	_end()


func test_badges_and_hearts_make_stronger() -> void:
	_begin(RoundMode.Kind.JOURNEY)
	var before: Vector2 = Vector2(_field.sheet.attack(), _field.sheet.max_hp())
	_end()
	var setup: RoundSetup = Setups.round_of(101)
	setup.badges = 8
	setup.hearts = 5
	_begin(RoundMode.Kind.JOURNEY, setup)
	near(_field.sheet.attack() / before.x, 1.08, "attack", 0.01)
	near(_field.sheet.max_hp() / before.y, 1.1, "health", 0.02)
	_end()


func test_friends_evolve() -> void:
	var owned: Array[Dictionary] = []
	for number: int in range(1, 152):
		owned.append({ "number": number, "origin": "egg", "rounds": 2 if number == 42 else 0 })
	var profile: Profile = Profile.new({ "luck": 7, "collection": { "pokemon": owned } })
	var golbat: EvolutionThing = EvolutionThing.new(42, 169)
	equal(profile.setup_for(42, &"").evolves_into.get(42, 0), 0, "two rounds are not enough")
	check(profile.goals().any(func(goal: Goal) -> bool: return goal.number == 169 or goal.kind == Goal.Kind.EVOLVE), "it can be a goal")
	var result: RoundResult = RoundResult.new()
	result.defeated = 10
	result.level = 20
	result.leader_stages = [42]
	profile.finish_round(result)
	equal([profile.setup_for(42, &"").evolves_into.get(42, 0), profile.entry(42).hearts()], [golbat.into, 2], "after the third one Iksbat comes")
	check(profile.nest.choices().all(func(card: NestCard) -> bool: return card.into != 169), "no bell is needed")


func test_team_rocket_has_a_team() -> void:
	_begin(RoundMode.Kind.JOURNEY)
	var visit: GangVisit = _gang_in(0)
	equal([visit.team.size(), visit.trainers.size(), visit.has_head], [3, 2, false], "two grunts with three Pokémon")
	check("Team Rocket greift an!" in _news, "everybody hears it")
	equal(_field.hud._letters._count, "TEAM ROCKET 3/3", "all of them are there")
	equal(_field.swarm.to_list().size(), 0, "they are not kept for later")
	for enemy: Enemy in visit.team:
		check(enemy.species.record().first_stage(1).number in Gang.all()[0].families, "%s belongs to Team Rocket" % enemy.species.title)
	var arrows: WayArrows = _field.hud._arrows
	equal([arrows.targets.size(), arrows.letter], [3, "R"], "an arrow for each")
	equal(arrows.place_for(_field.player.position), Vector2.INF, "not for who can be seen")
	check(Rect2(Vector2.ZERO, arrows.size).has_point(arrows.place_for(_field.player.position + Vector2(900, 300))), "it stands on the screen")
	var fallen: Array[Enemy] = visit.team.duplicate()
	for i: int in fallen.size():
		check(not _field.pickups.has(Pickups.Kind.BALL), "nothing before the last one")
		_field.swarm.hurt(fallen[i], 9999999, Vector2.ZERO)
		_field.visits.step_gang(_TICK, _field.view())
		equal(_field.hud._letters._count, "TEAM ROCKET %d/3" % (2 - i) if i < 2 else "", "one less")
	check("Team Rocket besiegt!" in _news and _field.pickups.has(Pickups.Kind.BALL), "the last one leaves a ball")
	equal(_field.so_far().rivals.size(), 0, "that is no win over the rival")
	for i: int in 60 * 8:
		_field.visits.step_gang(_TICK, _field.view())
	check(visit.trainers.is_empty(), "and the grunts go")
	_end()


func test_team_rocket_does_not_wait_for_ever() -> void:
	_begin(RoundMode.Kind.JOURNEY)
	var visit: GangVisit = _gang_in(0)
	for i: int in ceili(_field.round_data.gang_time * 60.0) + 2:
		_field.visits.step_gang(_TICK, _field.view())
	check("Team Rocket haut ab." in _news and visit.team.is_empty(), "time is over")
	check(not _field.pickups.has(Pickups.Kind.BALL), "nothing for that")
	equal(_field.hud._letters._count, "", "nobody is counted any more")
	_end()


func test_giovanni_comes_himself() -> void:
	_begin(RoundMode.Kind.JOURNEY)
	var visit: GangVisit = _gang_in(6, 1.0)
	equal([visit.has_head, visit.trainers.size(), visit.team.size()], [true, 1, 6], "alone with a whole team, later in a journey")
	check(visit.team.all(func(enemy: Enemy) -> bool: return enemy.species.record().evolutions_with(1).is_empty()), "all of them in their last stage, whatever the level")
	check("Giovanni greift an!" in _news, "everybody hears it")
	for enemy: Enemy in visit.team.duplicate() as Array[Enemy]:
		_field.swarm.hurt(enemy, 9999999, Vector2.ZERO)
	check("Giovanni besiegt!" in _news and _field.pickups.has(Pickups.Kind.CHEST), "he leaves a chest")
	_end()


## Every gang has figures, names and Pokémon of its time.
func test_all_gangs() -> void:
	equal(Gang.all().size(), 10, "two for the third generation")
	for gang: Gang in Gang.all():
		for picture: String in gang.grunts + ([gang.head] as Array[String]):
			var strip: Texture2D = load("res://assets/people/%s.png" % picture)
			check(strip != null and strip.get_size() == Vector2(192, 32), "a figure for %s" % picture)
		check(gang.families.size() >= 6 and gang.head_families.size() >= 6, "%s can bring a whole team" % gang.title())
		for number: int in gang.families + gang.head_families:
			var record: SpeciesRecord = SpeciesBook.record(number)
			check(SpeciesBook.since(number) <= gang.generation, "%s is there with %s" % [record.title, gang.title()])
			equal(record.first_stage(gang.generation).number, number, "%s is a first stage" % record.title)
			check(record.catch_rate > 3, "no legend: %s" % record.title)


## The gang of a generation comes to those who have a starter of it.
func test_a_gang_waits_for_the_starter() -> void:
	var profile: Profile = Profile.new({"luck": 7})
	profile.choose_first(4)
	equal(profile.setup_for(4, &"").starters_from, [1] as Array[int], "Team Rocket from the beginning")
	profile = Profiles.everything()
	var setup: RoundSetup = profile.setup_for(4, &"")
	equal(setup.starters_from, [1, 2, 3, 4, 5, 6, 7, 8, 9] as Array[int], "all of them for who has everybody")
	setup.starters_from = [1, 3]
	var again: RoundSetup = RoundMemory.setup_from(JSON.parse_string(JSON.stringify(RoundMemory.of_setup(setup))) as Dictionary, setup.stage)
	equal(again.starters_from, [1, 3] as Array[int], "a saved round knows it")
	equal(Gang.of_generations([1, 3]).map(func(gang: Gang) -> String: return gang.letter), ["R", "M", "A"], "who can come then")
	_begin(RoundMode.Kind.JOURNEY)
	var visit: GangVisit = _gang_in(0, 0.0, 9)
	equal([visit.title(), _field.hud._letters._count], ["Team Star", "TEAM STAR 3/3"], "another one")
	_end()


## The gang is there, in a stage like this one.
func _gang_in(stage: int, head_chance: float = 0.0, which: int = 1) -> GangVisit:
	var data: RoundData = _field.round_data.duplicate()
	data.gang_chance = 1.0
	data.gang_head_chance = head_chance
	_field.swarm.clear()
	_field.pickups.clear()
	var visit: GangVisit = _field.visits.gang
	visit.plan(data, 1, stage, Gang.of_generations([which]), true)
	_field.waves.time = visit._begins
	_field.visits.step_gang(_TICK, _field.view())
	return visit


func _begin(mode: RoundMode.Kind, setup: RoundSetup = Setups.round_of(101)) -> Battlefield:
	RoundMode.prepare(setup, mode, 0)
	_news = []
	_screen = SubViewport.new()
	_screen.size = ScreenPlan.FIELD
	tree.root.add_child(_screen)
	_field = _make()
	_field.message.connect(_news.append)
	_field.begin(setup)
	_field.swarm.most = 0
	_field.swarm.most_on_top = 0
	_field.set_move(Vector2.RIGHT)
	_field.set_move(Vector2.ZERO)
	return _field


func _make() -> Battlefield:
	var field: Battlefield = (load("res://src/battlefield/battlefield.tscn") as PackedScene).instantiate()
	_screen.add_child(field)
	field.set_physics_process(false)
	return field


func _again() -> Battlefield:
	var field: Battlefield = _make()
	check(field.resume(JSON.parse_string(JSON.stringify(_field.remember())) as Dictionary), "it can go on")
	return field


func _steps(seconds: float) -> void:
	for i: int in maxi(1, roundi(seconds / _TICK)):
		if _field.state == Battlefield.State.CHOOSING:
			_field.hand.choose(0)
		if _field.setup.mode != RoundMode.Kind.SAFARI:
			_field.player.hp = _field.player.max_hp
		_field._physics_process(_TICK)


func _end() -> void:
	tree.root.remove_child(_screen)
	_screen.free()
