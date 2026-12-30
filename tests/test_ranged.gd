extends TestCase
## Wild Pokémon that attack from afar or rush: who does it, how many at once, and that everything can be seen before it hurts.

const _TICK: float = 1.0 / 60.0

var _screen: SubViewport
var _field: Battlefield


func test_everybody_in_the_book_is_a_first_stage_of_a_single_kind() -> void:
	var seen: Dictionary[int, bool] = {}
	for kind: RangedBook.Kind in [RangedBook.Kind.SHOOTER, RangedBook.Kind.THROWER, RangedBook.Kind.CLOUD, RangedBook.Kind.CHARGER] as Array[RangedBook.Kind]:
		for number: int in RangedBook.families(kind):
			check(not seen.has(number), "%d is there once" % number)
			seen[number] = true
			var record: SpeciesRecord = SpeciesBook.record(number)
			check(record.evolves_from == 0 and record.hatches and not record.is_legendary, "%s is a first stage" % record.title)
	equal(RangedBook.kind_of(76), RangedBook.Kind.THROWER, "Geowaz throws like Kleinstein")
	equal(RangedBook.type_of(110), PokeType.Kind.POISON, "Smogmog too")
	equal(RangedBook.kind_of(112), RangedBook.Kind.CHARGER, "Rizeros rushes like Rihorn")
	equal(RangedBook.kind_of(129), RangedBook.Kind.NONE, "Karpador does not")
	for generation: int in range(1, 10):
		check(seen.keys().any(func(number: int) -> bool: return SpeciesBook.generation_of(number) == generation), "generation %d has some" % generation)


func test_a_shooter_stops_warns_and_hits() -> void:
	_begin()
	var shooter: Enemy = _put(116, Vector2(110, 0))
	var hp: int = _field.player.hp
	_steps(0.5)
	check(shooter.aiming > 0.0, "it aims")
	equal(_field.player.hp, hp, "nothing has happened yet")
	_steps(0.7)
	equal(_field.fire.shots.size(), 1, "a shot is on its way")
	check(_field.fire.threatens(_field.player.position) or _field.fire.shots[0].at.distance_to(_field.player.middle()) > 50.0, "bots see it")
	_steps(1.2)
	check(_field.player.hp < hp, "it hits who stands still")
	check(shooter.position.distance_to(_field.player.position) > 85.0, "it stays away: %.0f" % shooter.position.distance_to(_field.player.position))
	_end()


func test_who_is_beaten_while_aiming_does_not_shoot() -> void:
	_begin()
	var shooter: Enemy = _put(116, Vector2(110, 0))
	_steps(0.5)
	_field.swarm.hurt(shooter, 999999, Vector2.ZERO)
	_steps(1.5)
	equal(_field.fire.shots.size(), 0, "nothing comes")
	_end()


func test_a_throw_shows_where_it_lands() -> void:
	_begin()
	_put(74, Vector2(140, 0))
	var hp: int = _field.player.hp
	_steps(1.0)
	equal(_field.fire.shots.size(), 1, "a stone is in the air")
	check(_field.fire.threatens(_field.player.position), "the place is marked")
	_field.player.position += Vector2(0, 40)
	_steps(0.9)
	equal(_field.player.hp, hp, "who walks away is not hit")
	_end()


func test_a_cloud_stays_for_a_moment() -> void:
	_begin()
	_field.swarm.hurt(_put(109, Vector2(4, 0)), 999999, Vector2.ZERO)
	var hp: int = _field.player.hp
	equal(_field.fire.shots.size(), 1, "it is there")
	_only_fire(0.6)
	equal(_field.player.hp, hp, "at first it only shows")
	_only_fire(0.3)
	check(_field.player.hp < hp, "then it hurts")
	_only_fire(2.0)
	equal(_field.fire.shots.size(), 0, "and it goes")
	_end()


func test_a_rush_shows_its_lane_and_hits_who_stays() -> void:
	_begin()
	var charger: Enemy = _put(128, Vector2(90, 0))
	var hp: int = _field.player.hp
	_steps(0.5)
	check(charger.aiming > 0.0, "it shows where it is going to run")
	check(_field.fire.threatens(_field.player.position), "bots see the lane")
	equal(_field.fire.running(), 1, "it counts like everybody else")
	var from: Vector2 = charger.position
	_steps(0.6)
	check(charger.rushing > 0.0 and charger.position.distance_to(from) > 25.0, "it runs: %.0f" % charger.position.distance_to(from))
	_steps(0.4)
	check(charger.position.distance_to(_field.player.position) < 30.0, "it has arrived")
	equal(charger.rushing, 0.0, "and stops")
	equal(_field.player.hp > 0 and _field.player.hp < hp, true, "it hurts")
	_end()


func test_a_rush_misses_who_leaves_the_lane() -> void:
	_begin()
	var charger: Enemy = _put(128, Vector2(90, 0))
	var hp: int = _field.player.hp
	_steps(0.5)
	var way: Vector2 = charger.rush
	_field.player.position += Vector2(0, 40)
	_steps(0.95)
	equal(charger.rush, way, "it does not turn")
	check(charger.position.x < _field.player.position.x - 10.0, "it has run past")
	equal(_field.player.hp, hp, "nobody is hit")
	_end()


func test_never_more_than_five_and_not_too_early() -> void:
	_begin()
	for i: int in 30:
		_put([116, 74, 128][i % 3] as int, Vector2.from_angle(i) * 100.0)
	var most: int = 0
	for i: int in 60 * 8:
		_only_fire(_TICK)
		most = maxi(most, _field.fire.running())
	equal(most, 5, "at the same time")
	equal(_field.fire.gunners.size(), 5, "the others walk")
	_field.setup.is_first = true
	_only_fire(0.5)
	equal(_field.fire.gunners.size(), 0, "nobody in the very first round")
	_field.setup.is_first = false
	_field.waves.time = 60.0
	check(not _field.fire.is_open(), "nobody in the first two minutes")
	_end()


func test_only_the_first_round_of_all_is_the_first() -> void:
	var profile: Profile = Profile.new({ "luck": 7, "collection": { "pokemon": [{ "number": 4, "origin": "starter" }] } })
	check(profile.setup_for(4, &"").is_first, "nothing was played yet")
	var result: RoundResult = RoundResult.new()
	result.leader_stages = [4]
	result.defeated = 10
	profile.finish_round(result)
	check(not profile.setup_for(4, &"").is_first, "the second one")


func _begin() -> void:
	_screen = SubViewport.new()
	_screen.size = ScreenPlan.FIELD
	tree.root.add_child(_screen)
	_field = (load("res://src/battlefield/battlefield.tscn") as PackedScene).instantiate()
	_screen.add_child(_field)
	_field.set_physics_process(false)
	_field.begin(Setups.round_of(101))
	_field.waves.time = 125.0
	_field.enter(Battlefield.State.RUNNING)


func _put(who: int, away: Vector2) -> Enemy:
	var order: WaveDirector.Order = WaveDirector.Order.new()
	order.species = SpeciesData.of(who)
	order.count = 1
	order.strength = 1000.0
	order.touch = 0.05
	_field.swarm.spawn(order, _field.player, _field.view())
	var enemy: Enemy = _field.swarm.enemies.back()
	enemy.position = _field.player.position + away
	return enemy


## The crowd and what it sends, without anything else.
func _steps(seconds: float) -> void:
	for i: int in roundi(seconds * 60.0):
		_field.player.step(_TICK, 0.0, _field.world)
		_field.swarm.step(_TICK, _field.player, _field.view())
		_field.fire.step(_TICK, _field.view())


func _only_fire(seconds: float) -> void:
	for i: int in maxi(1, roundi(seconds * 60.0)):
		_field.player.step(_TICK, 0.0, _field.world)
		_field.fire.step(_TICK, _field.view())


func _end() -> void:
	_screen.free()
