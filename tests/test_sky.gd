extends TestCase
## Night and weather, and the rival who comes along.

const _TICK: float = 1.0 / 60.0

var _test: AttackField
var _news: Array[String] = []


func test_every_climate_gets_what_it_can() -> void:
	var data: RoundData = load("res://data/round.tres")
	var nights: int = 0
	var rains: int = 0
	var open: int = 0
	for arena: ArenaData in ArenaBook.all():
		for world: int in 40:
			var sky: ArenaSky = ArenaSky.over(arena, data, world, world % 5)
			equal(ArenaSky.over(arena, data, world, world % 5).text(), sky.text(), "the same number gives the same sky")
			match arena.climate:
				ArenaData.Climate.INSIDE:
					check(sky.text() == "", "%s has a roof" % arena.id)
				ArenaData.Climate.DRY:
					check(sky.weather != WeatherData.Kind.RAIN, "%s stays dry" % arena.id)
				ArenaData.Climate.NIGHT:
					check(sky.is_night, "%s is always dark" % arena.id)
				_:
					open += 1
					nights += int(sky.is_night)
					rains += int(sky.weather == WeatherData.Kind.RAIN)
	check(absf(float(nights) / open - data.night_chance) < 0.1, "nights: %d of %d" % [nights, open])
	check(rains > open * 0.15 and rains < open * 0.35, "rain: %d of %d" % [rains, open])


func test_which_weather_comes_where() -> void:
	var data: RoundData = load("res://data/round.tres")
	var where: Dictionary[WeatherData.Kind, Dictionary] = {}
	for arena: ArenaData in ArenaBook.all():
		for world: int in 60:
			var sky: ArenaSky = ArenaSky.over(arena, data, world, 0)
			where.get_or_add(sky.weather, {})[arena.id] = true
			check(sky.weather != WeatherData.Kind.SUN or not sky.is_night, "no sun at night")
			check(sky.weather == WeatherData.Kind.PLAIN or PokeType.title(WeatherData.STRONGER[sky.weather]) in sky.text(), "it says who gets stronger")
	equal(where.size(), WeatherData.Kind.size(), "all of them come")
	equal(where[WeatherData.Kind.HAIL].keys(), [&"frozen_lake", &"snow_field", &"mountain_pass"], "hail where it is cold")
	equal(where[WeatherData.Kind.SANDSTORM].keys(), [&"safari_meadow", &"canyon", &"desert", &"quarry"], "sandstorms where it is dry")
	check(ArenaSky.over(ArenaBook.find(&"desert"), data, 3, 0).coming_over(ArenaBook.find(&"desert")) == null, "the desert keeps its own")


func test_every_weather_has_its_type() -> void:
	var sheet: StatSheet = StatSheet.new(SpeciesData.leader(7), 20)
	sheet.sky_power = 1.3
	for pair: Array in [[WeatherData.Kind.SUN, PokeType.Kind.FIRE], [WeatherData.Kind.SANDSTORM, PokeType.Kind.ROCK], [WeatherData.Kind.HAIL, PokeType.Kind.ICE]]:
		sheet.sky = pair[0]
		for type: PokeType.Kind in PokeType.Kind.values():
			near(sheet.weather(type), 1.3 if type == pair[1] else 1.0, "%s for %s" % pair, 0.001)
	var item: StatUpgrade = (load("res://data/round.tres") as RoundData).upgrades[0]
	near(sheet.with(item).weather(PokeType.Kind.ICE), 1.3, "a preview has the same sky", 0.001)


func test_rain_makes_water_stronger() -> void:
	var sheet: StatSheet = StatSheet.new(SpeciesData.leader(7), 20)
	var water: AttackData = AttackBook.for_move(SpeciesBook.move("water_gun"))
	var fire: AttackData = AttackBook.for_move(SpeciesBook.move("ember"))
	var before: Array[float] = [sheet.damage_of(water, 1), sheet.force_of(water, 1), sheet.damage_of(fire, 1)]
	sheet.sky = WeatherData.Kind.RAIN
	sheet.sky_power = 1.3
	near(sheet.damage_of(water, 1), before[0] * 1.3, "a hit", 0.01)
	near(sheet.force_of(water, 1), before[1] * 1.3, "a second", 0.01)
	near(sheet.damage_of(fire, 1), before[2], "nothing else", 0.01)


func test_more_ghosts_at_night() -> void:
	_test = AttackField.new(tree)
	var wildlife: Wildlife = _test.field.swarm.wildlife
	var grass: Dictionary[PokeType.Kind, float] = {PokeType.Kind.GRASS: 1.0}
	var counts: Array[int] = []
	for share: float in [0.0, 0.25]:
		wildlife.ghosts = share
		var ghosts: int = 0
		for i: int in 800:
			ghosts += int(wildlife.family_on(grass) in wildlife.stage.families[PokeType.Kind.GHOST])
		counts.append(ghosts)
	check(counts[1] - counts[0] > 120, "by day %d, at night %d" % counts)
	_test.close()


func test_the_rival_comes_every_few_stages() -> void:
	var visit: RivalVisit = RivalVisit.new()
	var data: RoundData = load("res://data/round.tres")
	var home: StageSetup = Setups.round_of(1).stage
	for world: int in 12:
		var stages: int = 0
		for stage: int in 9:
			visit.plan(data, world, stage, home, 1, [PokeType.Kind.FIRE], true)
			if visit.is_planned():
				stages += 1
				equal(visit.families.size(), data.rival_team, "a whole team")
				equal(visit.families[0], 7, "Schiggy against fire")
		equal(stages, 3, "in one of three stages")
	visit.plan(data, 1, 0, home, 1, [PokeType.Kind.FIRE], false)
	check(not visit.is_planned(), "not in every mode")


func test_beating_the_rival() -> void:
	var visit: RivalVisit = _visit(2)
	equal([visit.team.size(), visit.team[0].level], [3, 30], "as many as the own team, on the level of the leader")
	check("Dein Rivale fordert dich heraus!" in _news, "everybody hears it")
	equal(_test.field.swarm.to_list().size(), 0, "the team is not kept for later")
	var fallen: Array[Enemy] = visit.team.duplicate()
	for i: int in fallen.size():
		equal(_test.field.pickups.has(Pickups.Kind.CHEST), false, "no chest before the last one")
		_test.field.swarm.hurt(fallen[i], 99999999, Vector2.ZERO)
	check("Rivale besiegt! Siege bis zum Ei: 4" in _news, "won")
	equal(_test.field.so_far().rivals, [7] as Array[int], "it is written down with its partner")
	check(_test.field.pickups.has(Pickups.Kind.CHEST), "the last one leaves a chest")
	for i: int in 60 * 8:
		_test.field.visits.step_rival(_TICK, _test.field.view())
	check(visit.trainers.is_empty(), "and the rival goes")
	_test.close()


func test_the_rival_does_not_wait_for_ever() -> void:
	var visit: RivalVisit = _visit(0)
	equal(visit.team.size(), 1, "alone against one")
	for i: int in ceili(_test.field.round_data.rival_time * 60.0) + 2:
		_test.field.visits.step_rival(_TICK, _test.field.view())
	check("Dein Rivale geht." in _news and visit.team.is_empty(), "time is over")
	check(not _test.field.pickups.has(Pickups.Kind.CHEST), "nothing for that")
	equal(_test.field.swarm.enemies.size(), 0, "the team is gone too")
	_test.close()


func test_the_rival_remembers() -> void:
	var visit: RivalVisit = _visit(1, 2)
	equal(visit.team.size(), 4, "two against its two, and one more for each time")
	_test.close()
	visit = _visit(3, 9)
	equal(visit.team.size(), _test.field.round_data.rival_team, "but never more than a whole team")
	for enemy: Enemy in visit.team.duplicate() as Array[Enemy]:
		_test.field.swarm.hurt(enemy, 99999999, Vector2.ZERO)
	check("Rivale besiegt! Du bekommst ein Ei." in _news, "the tenth win brings an egg too")
	_test.close()


func test_five_wins_bring_an_egg() -> void:
	var profile: Profile = Profile.new({"luck": 7})
	profile.choose_first(4)
	for i: int in 5:
		equal(profile.setup_for(4, &"").rival_wins, i, "the next round knows it")
		check(not 7 in profile._collection.ready_eggs(), "not yet")
		profile.finish_round(_win_over(7))
	check(7 in profile._collection.ready_eggs(), "the egg of Schiggy is paid")
	var again: Profile = Profile.new(JSON.parse_string(JSON.stringify(profile.to_table())) as Dictionary)
	equal([again.setup_for(4, &"").rival_wins, 7 in again._collection.ready_eggs()], [5, true], "saved")
	for i: int in 5:
		again.finish_round(_win_over(4))
	check(1 in again._collection.ready_eggs(), "Glumanda is there already, so it is Bisasam")
	var reward: RoundReward
	for i: int in 5:
		reward = again.finish_round(_win_over(4))
	equal([reward.new_shinies, reward.bright_eggs], [[] as Array[int], [4] as Array[int]], "nobody is left to come, so the next egg of one is better")


func _win_over(partner: int) -> RoundResult:
	var result: RoundResult = RoundResult.new()
	result.defeated = 10
	result.leader_stages = [4]
	result.rivals = [partner]
	return RoundMemory.result_from(JSON.parse_string(JSON.stringify(RoundMemory.of_result(result))) as Dictionary)


func _visit(helpers: int, wins: int = 0) -> RivalVisit:
	_test = AttackField.new(tree)
	_news = []
	var field: Battlefield = _test.field
	field.message.connect(_news.append)
	for i: int in helpers:
		field.helpers.add(16 + i, field.player, 30)
	field.progress.level = 30
	field.swarm.clear()
	var visit: RivalVisit = field.visits.rival
	visit.wins = wins
	var stage: int = 0
	while not visit.is_planned():
		visit.plan(field.round_data, 5, stage, field.stage, 1, [PokeType.Kind.FIRE], true)
		stage += 1
	field.waves.time = visit._begins
	field.visits.step_rival(_TICK, field.view())
	return visit
