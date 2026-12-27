extends TestCase
## The Elite Four: who can go there, five fights without a rest, and the hall of fame. And what a touch does to an enemy.

const _TICK: float = 1.0 / 60.0

var _screen: SubViewport
var _field: Battlefield
var _news: Array[String] = []


func test_five_of_each_generation() -> void:
	for generation: int in range(1, SpeciesBook.GENERATIONS + 1):
		var members: Array[LeagueBook.Member] = LeagueBook.of(generation)
		equal([members.size(), members.filter(func(member: LeagueBook.Member) -> bool: return member.is_champion)], [5, [members[4]]], "the champion is the last one")
		for member: LeagueBook.Member in members:
			var record: SpeciesRecord = SpeciesBook.record(member.species)
			check(record.since <= generation, "%s is known in time" % record.title)
			check(member.type in record.types, "%s fits %s" % [record.title, member.title])


func test_all_badges_open_it() -> void:
	equal(_with_badges(7).open_leagues(), [] as Array[int], "one is missing")
	var profile: Profile = _with_badges(8)
	equal(profile.open_leagues(), [1] as Array[int], "all there")
	var setup: RoundSetup = profile.league_setup(1, 4)
	equal([setup.mode, setup.league, setup.stage.boss, setup.leader], [RoundMode.Kind.LEAGUE, 1, 131, 4], "Lorelei is the first one")


func test_a_win_stands_in_the_hall() -> void:
	var profile: Profile = _with_badges(8)
	_begin(profile.league_setup(1, 4))
	var met: Array[int] = []
	var clock: float = 0.0
	while _field.state != Battlefield.State.ENDED and clock < 60.0:
		_steps(0.2)
		clock += 0.2
		if _field.swarm.boss and _field.swarm.boss.alive:
			met.append(_field.stage.boss)
			equal(_field.so_far().won, false, "not before all of them have fallen")
			if met.size() == 2:
				_go_on_after_a_break()
			_field.swarm.hurt(_field.swarm.boss, 9999999, Vector2.ZERO)
	equal(met, [131, 68, 94, 149, 9] as Array[int], "one after the other")
	check("Champ Blau: Turtok!" in _news, "the champion is announced: %s" % [_news])
	var result: RoundResult = RoundMemory.result_from(JSON.parse_string(JSON.stringify(RoundMemory.of_result(_field.so_far()))) as Dictionary)
	equal([result.won, result.league, result.stages], [true, 1, 5], "won")
	var reward: RoundReward = profile.finish_round(result)
	equal([reward.hall.generation, reward.hall.leader, reward.hall.seconds], [1, result.leader_stages[-1], result.seconds], "the win")
	var again: Profile = Profile.new(JSON.parse_string(JSON.stringify(profile.to_table())) as Dictionary)
	equal([again.numbers.hall.size(), again.numbers.hall[0].level], [1, result.level], "saved")
	_end()


func test_a_defeat_does_not_count() -> void:
	for mode: RoundMode.Kind in [RoundMode.Kind.LEAGUE, RoundMode.Kind.BOSSES] as Array[RoundMode.Kind]:
		var profile: Profile = _with_badges(8)
		var setup: RoundSetup = profile.league_setup(1, 4) if mode == RoundMode.Kind.LEAGUE else profile.setup_for(4, &"", 0, mode)
		_begin(setup)
		_field.second_winds = 0
		for i: int in 60:
			_steps(0.2)
			if _field.swarm.boss and _field.swarm.boss.alive:
				break
		_field.swarm.hurt(_field.swarm.boss, 9999999, Vector2.ZERO)
		_steps(0.2)
		for i: int in 60 * 8:
			if _field.state == Battlefield.State.CHOOSING:
				_field.hand.choose(0)
			if _field.state == Battlefield.State.RUNNING and _field.player.hp > 0:
				_field.hurt_player(_hit(9999999))
			if _field.state != Battlefield.State.ENDED:
				_field._physics_process(_TICK)
		var result: RoundResult = _field.so_far()
		equal([_field.state, result.won, result.stages], [Battlefield.State.ENDED, false, 1], "one boss is not enough")
		profile.finish_round(result)
		equal([profile.numbers.hall.size(), profile.numbers.best_runs(RoundMode.Kind.BOSSES).size()], [0, 0], "nothing is written down")
		_end()


func test_a_touch_paralyzes() -> void:
	_begin(Setups.round_of(101, 25))
	equal(_field.sheet.ability.key, "static", "Pikachu")
	_field.sheet.ability.amount = 1.0
	_touch()
	check(_field.swarm.enemies[0].slowed > 0.0, "it is slower now")
	_end()
	AbilityBook._of_family.clear() # the amount was changed
	_begin(Setups.round_of(101, 4))
	_touch()
	equal(_field.swarm.enemies[0].slowed, 0.0, "not with another ability")
	_end()


## Damage over time that comes from no attack.
func test_a_touch_burns() -> void:
	_begin(Setups.round_of(101, 77))
	_field.sheet.ability = AbilityBook.Ability.new("flame_body", AbilityBook._DATA["flame_body"] as Array)
	_field.sheet.ability.amount = 1.0
	_touch()
	var enemy: Enemy = _field.swarm.enemies[0]
	var before: int = enemy.hp
	for i: int in 90:
		_field.attacks.ailments.step(_TICK)
	check(enemy.hp < before, "it burns")
	equal(_field.so_far().damage_by_move, {} as Dictionary[String, float], "no attack gets the credit")
	_end()


func _hit(amount: int) -> DamageRules.Hit:
	var hit: DamageRules.Hit = DamageRules.Hit.new()
	hit.amount = amount
	return hit


func _touch() -> void:
	_field.swarm.most = 5
	var order: WaveDirector.Order = WaveDirector.Order.new()
	order.strength = 1000.0
	_field.swarm.spawn(order, _field.player, _field.view())
	_field._on_enemy_touched(_field.swarm.enemies[0])


func _with_badges(count: int) -> Profile:
	var badges: Array[int] = []
	for i: int in count:
		badges.append(11 + i)
	return Profile.new({ "luck": 7, "collection": { "pokemon": [{ "number": 4, "origin": "first" }], "badges": badges } })


func _begin(setup: RoundSetup) -> void:
	_news = []
	_screen = SubViewport.new()
	_screen.size = ScreenPlan.FIELD
	tree.root.add_child(_screen)
	_field = _make()
	_field.begin(setup)
	_get_going()


func _go_on_after_a_break() -> void:
	var data: Dictionary = JSON.parse_string(JSON.stringify(_field.remember()))
	var before: Battlefield = _field
	_field = _make()
	check(_field.resume(data), "it can go on")
	_get_going()
	_screen.remove_child(before)
	before.free()


func _get_going() -> void:
	_field.swarm.most = 0
	_field.swarm.most_on_top = 0
	_field.set_move(Vector2.RIGHT)
	_field.set_move(Vector2.ZERO)


func _make() -> Battlefield:
	var field: Battlefield = (load("res://src/battlefield/battlefield.tscn") as PackedScene).instantiate()
	_screen.add_child(field)
	field.set_physics_process(false)
	field.message.connect(_news.append)
	return field


func _steps(seconds: float) -> void:
	for i: int in maxi(1, roundi(seconds / _TICK)):
		if _field.state == Battlefield.State.CHOOSING:
			_field.hand.choose(0)
		_field.player.hp = _field.player.max_hp
		_field._physics_process(_TICK)


func _end() -> void:
	tree.root.remove_child(_screen)
	_screen.free()
