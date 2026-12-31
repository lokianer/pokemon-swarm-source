extends TestCase
## The giants with a pack, the rift to another world, and the egg that has to be guarded.

const _TICK: float = 1.0 / 60.0

var _screen: SubViewport
var _field: Battlefield
var _news: Array[String] = []


func test_an_alpha_rests_until_somebody_comes() -> void:
	var alphas: Alphas = _with_alpha()
	check(alphas.den.distance_to(Battlefield.START) >= 499.0, "it is far from the start")
	equal(alphas.marks().size(), 1, "it is on the map")
	check(alphas.alpha == null, "nobody is there as long as it is far away")
	_put(alphas.den + Vector2(0, 110))
	_steps(0.5)
	check(alphas.alpha != null and alphas.alpha.is_resting, "it rests")
	equal(alphas.pack.size(), _field.round_data.alpha_pack, "with its pack")
	check(alphas.alpha.species.picture_scale == 2 and alphas.alpha.max_hp > 5 * alphas.pack[0].max_hp, "it is a giant")
	var at: Vector2 = alphas.alpha.position
	var hp: int = _field.player.hp
	_steps(1.0, false)
	equal([alphas.alpha.position, _field.player.hp], [at, hp], "nobody moves")
	check(not alphas.alpha in [_field.swarm.nearest(at, 200.0)], "nobody aims at it")
	_put(alphas.den + Vector2(0, 50))
	_steps(0.5)
	check(not alphas.alpha.is_resting and alphas.pack.is_empty(), "now all of them come")
	check(alphas.alpha.position != at, "it walks")
	_field.swarm.hurt(alphas.alpha, 9999999, Vector2.ZERO)
	equal([alphas.family, alphas.marks().size(), _field.log_book.copy().alphas], [0, 0, 1], "it is beaten")
	equal(_field.pickups.drops.filter(func(drop: Pickups.Drop) -> bool: return drop.kind == Pickups.Kind.BALL).size(), 1, "and leaves a ball")
	_end()


func test_an_alpha_gives_up_and_keeps_its_wounds() -> void:
	var alphas: Alphas = _with_alpha()
	_put(alphas.den + Vector2(0, 110))
	_steps(0.2)
	_field.swarm.hurt(alphas.alpha, roundi(alphas.alpha.max_hp * 0.5), Vector2.ZERO)
	check(not alphas.alpha.is_resting, "a hit wakes it")
	_put(alphas.den + Vector2(900, 0))
	_steps(0.2)
	check(alphas.alpha == null and alphas.family > 0, "who runs away is rid of it")
	near(alphas.health, 0.5, "with its wounds", 0.05)
	var again: Battlefield = _again()
	equal([again.alphas.family, again.alphas.den], [alphas.family, alphas.den], "also after a break")
	near(again.alphas.health, alphas.health, "just as hurt", 0.02)
	_put(alphas.den + Vector2(0, 110))
	_steps(0.2)
	near(float(alphas.alpha.hp) / alphas.alpha.max_hp, 0.5, "it is there again", 0.1)
	equal(alphas.pack.size(), 0, "without its pack")
	check(not _field.swarm.to_list().any(func(one: Array) -> bool: return one[1] == alphas.alpha.level and one[2] == alphas.alpha.strength), "it is not kept with the others")
	_end()


func test_where_there_is_no_alpha() -> void:
	for mode: RoundMode.Kind in [RoundMode.Kind.BOSSES, RoundMode.Kind.SAFARI, RoundMode.Kind.LEAGUE, RoundMode.Kind.DEFENSE]:
		var data: RoundData = load("res://data/round.tres")
		var chances: Array[float] = [data.alpha_chance, data.rift_chance]
		data.alpha_chance = 1.0
		data.rift_chance = 1.0
		_begin(mode)
		equal([_field.alphas.family, _field.rift.opens_at], [0, INF], "nothing of that in mode %d" % mode)
		data.alpha_chance = chances[0]
		data.rift_chance = chances[1]
		_end()


func test_through_the_rift_and_back() -> void:
	_begin(RoundMode.Kind.JOURNEY)
	_steps(2.0)
	_field.swarm.restore([[19, 5, 1.0, 0.1, 9, 120.0, 90.0]])
	var others: int = _field.swarm.to_list().size()
	var land: StringName = _field.world.arena.id
	var time: float = _field.waves.time
	_field.rift.open()
	check(_field.rift.is_open and _field.rift.marks().size() == 1, "it is open")
	_steps(1.0)
	_put(_field.rift.position)
	var at: Vector2 = _field.player.position
	_steps(0.05)
	equal(_field.state, Battlefield.State.TRAVELLING, "through it")
	_steps(_field.round_data.travel_time + 0.2)
	check(_field.rift.is_inside, "into the other world")
	equal(_field.world.arena.id, &"ultra", "which is another one")
	time = _field.waves.time
	_field.swarm.most = 60
	_steps(12.0)
	near(_field.waves.time, time, "the waves wait")
	check(_field.swarm.enemies.size() > 4, "somebody comes")
	check(_field.swarm.enemies.all(func(one: Enemy) -> bool: return one.species.number in UltraWorld.BEASTS), "only ultra beasts")
	check(_field.rift.giant != null, "and the giant")
	var kept: Dictionary = JSON.parse_string(JSON.stringify(_field.remember()))
	var again: Battlefield = _make()
	check(again.resume(kept), "a break in there")
	equal([again.world.arena.id, again.rift.is_inside, again.rift.is_open], [land, false, false], "goes on from before it")
	_field.swarm.hurt(_field.rift.giant, 9999999, Vector2.ZERO)
	check(_field.rift.has_won, "the giant is beaten")
	_steps(_field.rift.left + _field.round_data.travel_time + 0.3)
	equal([_field.world.arena.id, _field.rift.is_inside, _field.state], [land, false, Battlefield.State.RUNNING], "back again")
	check(_field.player.position.distance_to(at) < 60.0, "in the same place")
	check(_field.swarm.to_list().size() >= others, "the others have waited")
	check(_field.pickups.drops.any(func(drop: Pickups.Drop) -> bool: return drop.kind == Pickups.Kind.BALL) or _field.state == Battlefield.State.CHOOSING, "with a ball")
	_end()


func test_no_rift_before_the_fifth_stage() -> void:
	var data: RoundData = load("res://data/round.tres")
	var chance: float = data.rift_chance
	data.rift_chance = 1.0
	_begin(RoundMode.Kind.JOURNEY)
	for stage: int in 7:
		_field.rift.plan(stage, true)
		equal(_field.rift.opens_at < INF, stage >= 4, "stage %d" % (stage + 1))
	data.rift_chance = chance
	_end()


func test_a_rift_closes() -> void:
	_begin(RoundMode.Kind.JOURNEY)
	_field.rift.opens_at = _field.waves.time + 0.5
	_steps(1.0)
	check(_field.rift.is_open, "it opens in its time")
	var again: Battlefield = _again()
	check(again.rift.is_open and again.rift.position.distance_to(_field.rift.position) < 0.1, "it stays open over a break")
	_put(_field.rift.position + Vector2(0, 200))
	_steps(_field.round_data.rift_open)
	check(not _field.rift.is_open and _field.rift.opens_at == INF, "and closes")
	_end()


func test_every_ultra_world() -> void:
	for i: int in UltraWorld.count():
		var world: UltraWorld = UltraWorld.at(i)
		check(world.arena.chunks != null and world.arena.title != "", "world %d" % i)
		check(world.giant in UltraWorld.BEASTS, "its giant")
		check(ArenaBook.find(&"ultra") == null, "nobody can choose it")
	for number: int in UltraWorld.BEASTS:
		check(SpeciesBook.record(number) != null, "beast %d" % number)


func test_guarding_the_egg() -> void:
	_begin(RoundMode.Kind.DEFENSE)
	var egg: GuardedEgg = _field.egg
	check(egg != null and egg.position.distance_to(_field.player.position) < 80.0, "it lies beside the leader")
	_put(egg.position + Vector2(200, 0))
	_field.swarm.restore([[19, 5, 1.0, 0.1, 9999, egg.position.x - 60.0, egg.position.y]])
	var rat: Enemy = _field.swarm.enemies[-1]
	rat.wound(9999)
	_steps(3.0)
	check(egg.left < 1.0, "somebody has reached it")
	check(rat.position.distance_to(egg.position) < 40.0, "and stays there")
	var left: float = egg.left
	var again: Battlefield = _again()
	near(again.egg.left, left, "also after a break")
	equal(again.egg.position, egg.position, "in the same place")
	_put(egg.position + Vector2(400, 0))
	_steps(0.1)
	check(_field.player.position.distance_to(egg.position) < GuardedEgg.REACH + 40.0, "the leader stays close")
	_field.swarm.clear()
	_steps(0.6)
	egg.heal(1.0)
	egg.hurt(0.4)
	egg.hurt(0.4)
	near(egg.left, 0.6, "one hit at a time", 0.02)
	_steps(0.6)
	egg.hurt(1.0)
	_steps(0.1)
	equal(_field.state, Battlefield.State.ENDING, "without it")
	_steps(_field.round_data.ending_time + 0.2)
	equal(_field.state, Battlefield.State.ENDED, "the round is over")
	check(_field.player.hp > 0, "even though the leader stands")
	_end()


func test_waves_and_bosses_at_the_egg() -> void:
	_begin(RoundMode.Kind.DEFENSE)
	var egg: GuardedEgg = _field.egg
	egg.hurt(0.5)
	_field.waves.time = 239.95
	_steps(0.3)
	check(_field.swarm.boss != null, "a boss comes")
	check(_field.swarm.boss.goal.distance_to(egg.position) < 1.0 or _field.swarm.boss.position.distance_to(_field.player.position) < 120.0, "to the egg")
	var before: float = egg.left
	_field.swarm.hurt(_field.swarm.boss, 9999999, Vector2.ZERO)
	_steps(0.3)
	check(egg.left > before + 0.2, "a boss less makes it better")
	equal([_field.state, _field.waves.stage], [Battlefield.State.RUNNING, 1], "and it goes on")
	equal(_field.balls().size(), _field.pickups.drops.filter(func(drop: Pickups.Drop) -> bool: return drop.kind == Pickups.Kind.BALL).size(), "no balls far away")
	_end()


func _with_alpha() -> Alphas:
	var data: RoundData = load("res://data/round.tres")
	var chance: float = data.alpha_chance
	data.alpha_chance = 1.0
	_begin(RoundMode.Kind.JOURNEY)
	data.alpha_chance = chance
	_field.rift.opens_at = INF
	return _field.alphas


func _put(at: Vector2) -> void:
	_field.player.position = at
	_field.player.reset_physics_interpolation()


func _begin(mode: RoundMode.Kind) -> void:
	var setup: RoundSetup = Setups.round_of(101)
	setup.league = 1 if mode == RoundMode.Kind.LEAGUE else 0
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


func _make() -> Battlefield:
	var field: Battlefield = (load("res://src/battlefield/battlefield.tscn") as PackedScene).instantiate()
	_screen.add_child(field)
	field.set_physics_process(false)
	return field


func _again() -> Battlefield:
	var field: Battlefield = _make()
	check(field.resume(JSON.parse_string(JSON.stringify(_field.remember())) as Dictionary), "it can go on")
	return field


## The attacks of the leader are off, so that only the test decides who gets hurt.
func _steps(seconds: float, is_healed: bool = true) -> void:
	for i: int in maxi(1, roundi(seconds / _TICK)):
		if _field.state == Battlefield.State.CHOOSING:
			_field.hand.choose(0)
		_field.attacks.slots.map(func(slot: AttackSlot) -> void: slot.wait = 99.0)
		if is_healed and _field.player.hp > 0:
			_field.player.hp = _field.player.max_hp
		_field._physics_process(_TICK)


func _end() -> void:
	tree.root.remove_child(_screen)
	_screen.free()
