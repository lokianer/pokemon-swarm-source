extends TestCase
## The finale: when it can be chosen, the three parts of its fight, a break in the middle, and what a win leaves behind.

const _TICK: float = 1.0 / 60.0

var _screen: SubViewport
var _field: Battlefield
var _news: Array[String] = []


func test_it_waits_after_the_ninth_boss() -> void:
	var profile: Profile = Profiles.evenings()
	equal(profile.finale(null), null, "not before a round")
	equal(profile.finale(_so_far(8)), null, "too early")
	var stage: StageSetup = profile.finale(_so_far(9))
	equal([stage.is_finale, stage.boss, stage.gym, stage.partner, stage.boss_health], [true, 150, 0, 0, 1.0], "Mewtu waits there")
	check(profile.finale(_so_far(12)) != null, "and later again")
	var other: RoundResult = _so_far(9)
	other.mode = RoundMode.Kind.ENDLESS
	equal(profile.finale(other), null, "only in a journey")
	check(RoundMemory.stage_from(_through_json(RoundMemory.of_stage(stage))).is_finale, "a saved one is still the finale")


func test_the_rest_offers_it() -> void:
	for stages: int in [8, 9]:
		var page: ArenasPage = ArenasPage.new(_so_far(stages))
		page.profile = Profiles.evenings()
		page.read()
		equal(page.rows()[-1], [&"finale", MenuPage.BACK] if stages == 9 else [MenuPage.BACK], "after %d stages" % stages)


func test_the_fight_has_three_parts() -> void:
	_to_finale()
	equal([_field.swarm.boss.species.number, _field.swarm.enemies.size()], [150, 1], "Mewtu alone, without waves")
	check("Finale: Mewtu!" in _news, "announced: %s" % [_news])
	_steps(5.0)
	equal(_field.swarm.enemies.size(), 1, "nobody else comes")
	_hurt_to(0.59)
	equal(_field.swarm.called.map(func(one: Boss) -> int: return one.species.number), [3, 9], "it calls two others")
	equal(_field.swarm.boss.species.form, null, "and stays as it is")
	near(_field.fight.health(), 0.59, "the bar shows only Mewtu", 0.01)
	_field.swarm.hurt(_field.swarm.called[0], 99999999, Vector2.ZERO)
	_steps(0.1)
	equal([_field.state, _field.swarm.bosses().size()], [Battlefield.State.RUNNING, 2], "the fight goes on")
	_hurt_to(0.4)
	equal(_field.swarm.boss.species.form, null, "angry, but not yet in another form")
	_hurt_to(0.24)
	check(_field.swarm.boss.species.form != null and _field.swarm.boss.species.form.key.begins_with("mewtwo_mega"), "its mega form")
	equal(_field.swarm.called.size(), 1, "it calls only once")
	_win()
	equal([_field.state, _field.swarm.enemies.size()], [Battlefield.State.ENDED, 0], "the round is over, and the helpers are gone")
	_end()


func test_it_goes_on_after_a_break() -> void:
	_to_finale()
	_hurt_to(0.55)
	_field.swarm.hurt(_field.swarm.called[0], 99999999, Vector2.ZERO)
	_steps(0.1)
	_field.swarm.hurt(_field.swarm.called[0], 50, Vector2.ZERO)
	var run: Dictionary = _through_json(_field.remember())
	var before: Array = _field.swarm.bosses().map(func(one: Boss) -> Array: return [one.species.number, one.hp, one.position])
	_end()
	_begin()
	check(_field.resume(run), "it can go on")
	equal(_field.swarm.bosses().map(func(one: Boss) -> Array: return [one.species.number, one.hp, one.position]), before, "as they were")
	_field.set_move(Vector2.RIGHT)
	_field.set_move(Vector2.ZERO)
	_steps(1.0)
	equal([_field.swarm.boss.species.number, _field.swarm.called.size(), _field.swarm.enemies.size()], [150, 1, 2], "nobody is called again")
	_win()
	equal(_field.so_far().finale_boss, 150, "and it can be won")
	_end()


func test_a_win_brings_a_crown() -> void:
	_to_finale()
	_field.log_book.damaged(_field.attacks.slots[0].attack, 500)
	_steps(3.0)
	_win()
	var result: RoundResult = RoundMemory.result_from(_through_json(RoundMemory.of_result(_field.so_far())))
	equal([result.won, result.stages, result.finale_boss], [true, 10, 150], "the tenth stage is done")
	check(not 150 in result.bosses and not result.boss_damage.has(150), "but nobody is caught")
	check(result.finale_seconds >= 3 and result.finale_seconds < 60, "%d seconds" % result.finale_seconds)
	var profile: Profile = Profiles.newcomer()
	profile.choose_first(4)
	var health: float = profile.entry(150).health
	var reward: RoundReward = profile.finish_round(result)
	equal([reward.crowned, reward.hall.boss, reward.hall.leader, reward.hall.seconds], [4, 150, 4, result.finale_seconds], "the reward")
	equal(Array(reward.hall.moves), [_field.attacks.slots[0].attack.key], "with its attack")
	check(not profile.is_owned(150), "Mewtu stays wild")
	equal(profile.entry(150).health, health, "and is not hurt")
	var again: Profile = Profile.new(_through_json(profile.to_table()))
	equal([again.entry(4).has_crown, again.entry(7).has_crown, again.numbers.hall[0].boss, again.numbers.hall[0].moves], [true, false, 150, reward.hall.moves], "saved")
	equal(TitleBook.count(&"champion", again), 0, "the title is only for the Elite Four")
	equal(again.finish_round(result).crowned, 0, "one crown is enough")
	_end()


func test_a_defeat_costs_nothing_more() -> void:
	_to_finale()
	_field.second_winds = 0
	_hurt_to(0.3)
	for i: int in 60 * 8:
		if _field.state == Battlefield.State.RUNNING and _field.player.hp > 0:
			_field.player.hurt_to(0)
		if _field.state != Battlefield.State.ENDED:
			_field._physics_process(_TICK)
	var result: RoundResult = _field.so_far()
	equal([_field.state, result.won, result.stages, result.finale_boss], [Battlefield.State.ENDED, true, 9, 0], "nine stages count")
	check(not result.boss_damage.has(150), "Mewtu is as it was")
	_end()


func _so_far(stages: int) -> RoundResult:
	var result: RoundResult = RoundResult.new()
	result.stages = stages
	result.leader_stages = [4]
	return result


func _through_json(data: Dictionary) -> Dictionary:
	return JSON.parse_string(JSON.stringify(data)) as Dictionary


func _begin() -> void:
	_screen = SubViewport.new()
	_screen.size = ScreenPlan.FIELD
	tree.root.add_child(_screen)
	_field = (load("res://src/battlefield/battlefield.tscn") as PackedScene).instantiate()
	_screen.add_child(_field)
	_field.set_physics_process(false)
	_news = []
	_field.message.connect(_news.append)


## Nine stages are done, and the boss of the tenth one is there and has been seen.
func _to_finale() -> void:
	_begin()
	_field.begin(Setups.round_of(101))
	_field.log_book._notes.stages = 9
	_field.log_book.defeated(10)
	_field.waves.stage = 8
	_field.enter(Battlefield.State.RESTING)
	_field.go_on(Profiles.evenings().finale(_field.so_far()))
	_steps(_field.round_data.travel_time + 0.1)
	equal([_field.state, _field.waves.stage], [Battlefield.State.READY, 9], "there")
	_field.set_move(Vector2.RIGHT)
	_field.set_move(Vector2.ZERO)
	_steps(_field.round_data.rush_pause - 0.2)
	equal(_field.swarm.boss, null, "a moment to look around")
	_steps(0.4)
	_field.swarm.boss.is_met = true


func _hurt_to(share: float) -> void:
	var boss: Boss = _field.swarm.boss
	_field.swarm.hurt(boss, boss.hp - roundi(boss.max_hp * share), Vector2.ZERO)
	_steps(0.05)


func _win() -> void:
	_field.swarm.hurt(_field.swarm.boss, 99999999, Vector2.ZERO)
	_steps(6.0)


## The leader neither attacks nor falls.
func _steps(seconds: float) -> void:
	for i: int in maxi(1, roundi(seconds / _TICK)):
		if _field.state == Battlefield.State.CHOOSING:
			_field.hand.choose(0)
		_field.player.hp = _field.player.max_hp
		for slot: AttackSlot in _field.attacks.slots:
			slot.wait = 99.0
		_field._physics_process(_TICK)


func _end() -> void:
	_screen.free()
