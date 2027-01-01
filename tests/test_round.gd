extends TestCase
## The way of a round: waves, boss, rest, the next arena, home. Everybody appears where it should and nothing gets lost.

const _TICK: float = 1.0 / 60.0

var _screen: SubViewport
var _field: Battlefield
var _states: Array[Battlefield.State] = []
var _rests: Array[RoundResult] = []
var _ends: Array[RoundResult] = []
var _is_unhurt: bool = false # nothing can harm the leader


func test_a_beaten_boss_leads_to_a_rest() -> void:
	_begin()
	_to_boss()
	var boss: Boss = _field.swarm.boss
	equal(boss.species.number, _field.stage.boss, "the boss of the stage")
	_field.swarm.hurt(boss, boss.hp, Vector2.ZERO)
	equal(_field.state, Battlefield.State.ENDING, "the last blow")
	check(_rests.is_empty(), "not yet")
	_steps(4.0)
	equal(_field.state, Battlefield.State.RESTING, "rest")
	equal(_rests.size(), 1, "the signal comes once")
	check(_ends.is_empty(), "the round goes on")
	equal([_rests[0].stages, _rests[0].bosses, _rests[0].won], [1, [boss.species.number], true], "what was done")
	check(_field.swarm.enemies.is_empty(), "nobody disturbs the rest")
	_end()


func test_the_rest_gives_back_half_of_the_health() -> void:
	_begin()
	_to_boss()
	_field.player.hurt(roundi(_field.player.max_hp * 0.8))
	var before: int = _field.player.hp
	_beat_boss()
	near(_field.player.hp, before + _field.player.max_hp * 0.5, "health after the rest", 1.0 + (_field.progress.level - 5) * 2.0)
	_end()


## However far away it lies: the rest waits until it is here.
func test_everything_flies_to_the_leader_before_the_rest() -> void:
	_begin()
	_to_boss()
	var at: Vector2 = _field.player.position
	for kind: Pickups.Kind in [Pickups.Kind.EXPERIENCE, Pickups.Kind.BERRY, Pickups.Kind.CHARM] as Array[Pickups.Kind]:
		_field.pickups.leave(at + Vector2(2500, 300 * kind), kind, 1)
	var got: Array[Pickups.Kind] = []
	_field.pickups.collected.connect(func(kind: Pickups.Kind, _value: int) -> void: got.append(kind))
	_field.swarm.hurt(_field.swarm.boss, 99999, Vector2.ZERO)
	_steps(_field.round_data.ending_time + 0.1)
	equal(_field.state, Battlefield.State.ENDING, "something is still on its way")
	_steps(3.0)
	equal(_field.state, Battlefield.State.RESTING, "then the rest comes")
	check(_field.pickups.drops.is_empty(), "nothing is left on the ground")
	for kind: Pickups.Kind in [Pickups.Kind.EXPERIENCE, Pickups.Kind.BERRY, Pickups.Kind.CHARM] as Array[Pickups.Kind]:
		check(kind in got, "%s was collected" % Pickups.Kind.keys()[kind])
	_end()


## Whoever beats the boss right before a new level gets the level and its card first.
func test_everything_is_handed_out_before_the_rest() -> void:
	_begin()
	_to_boss()
	var level: int = _field.progress.level
	_field.progress.add(_field.round_data.points_for(level) + _field.round_data.points_for(level + 1) - 1)
	var cards: Array[int] = [0]
	_field.cards_offered.connect(func(_cards: Array[Card]) -> void: cards[0] += 1)
	_beat_boss()
	check(_field.progress.level >= level + 2, "level %d after %d" % [_field.progress.level, level])
	check(cards[0] >= 1, "a card was offered")
	equal(_field.state, Battlefield.State.RESTING, "then the rest comes")
	check(not _field.progress.can_rise(), "nothing is left over")
	equal(_rests[0].level, _field.progress.level, "the result knows the new level")
	_end()


## At the highest level a full bar still brings cards, until there is nothing left to choose, and always a point for one of the values.
func test_cards_go_on_at_the_highest_level() -> void:
	_begin()
	_is_unhurt = true
	_field.progress.level = _field.round_data.highest_level
	_field.sheet.level = _field.progress.level
	var health: int = _field.sheet.max_hp()
	var hands: Array[int] = [0]
	_field.cards_offered.connect(func(_cards: Array[Card]) -> void: hands[0] += 1)
	for i: int in 400:
		if CardDeck.is_complete(_field.hand.situation()):
			break
		_field.progress.points = _field.progress.needed()
		_steps(_TICK * 2.0)
	check(hands[0] > 20, "%d hands" % hands[0])
	check(CardDeck.is_complete(_field.hand.situation()), "everything is complete")
	equal([_field.progress.level, _field.sheet.level], [100, 100], "the strength of level 100")
	var points: int = _field.sheet.all_points()
	check(points > 20, "%d points" % points)
	equal([_field.progress.beyond, _field.so_far().level], [points, 100 + points], "one for every level beyond")
	check(_field.sheet.max_hp() >= health, "nothing is lost")
	var before: int = hands[0]
	_field.progress.points = _field.progress.needed()
	_steps(_TICK * 2.0)
	equal([hands[0], _field.state], [before, Battlefield.State.RUNNING], "then nothing interrupts the round")
	equal(_field.sheet.all_points(), points + 1, "but the points go on")
	var sheet: StatSheet = _field.sheet
	var held: Dictionary[StatSheet.Point, int] = sheet.points
	var with_points: Array[float] = [sheet.max_hp(), sheet.attack(), sheet.defense(), sheet.speed()]
	sheet.points = {}
	var gains: Array[int] = [roundi(with_points[0] - sheet.max_hp()), roundi(with_points[1] - sheet.attack()), roundi(with_points[2] - sheet.defense()), roundi(with_points[3] - sheet.speed())]
	sheet.points = held
	equal(gains, StatSheet.Point.values().map(sheet.point), "each is worth exactly one")
	for i: int in 300:
		sheet.add_point(_field.dice)
	equal(sheet.point(StatSheet.Point.SPEED), StatSheet.MOST_SPEED, "nobody becomes too fast to steer")
	var again: StatSheet = StatSheet.new(sheet.species, 100)
	again.restore_points(JSON.parse_string(JSON.stringify(StatSheet.Point.values().map(sheet.point))) as Array)
	equal(again.all_points(), sheet.all_points(), "a save file keeps them")
	_end()


func test_on_to_the_next_arena() -> void:
	_begin()
	_to_boss()
	_field.pickups.leave(_field.player.position + Vector2(100, 0), Pickups.Kind.BERRY, 0)
	_beat_boss()
	var before: Array = [_field.progress.level, _field.sheet.species, _field.attacks.slots.duplicate(), _field.player.hp, _field.sheet.items.duplicate()]
	var world: PackedByteArray = _field.world.chunk_flags(Vector2i(1, 1))
	_field.pickups.leave(_field.player.position + Vector2(100, 0), Pickups.Kind.BERRY, 0)
	_field.go_on(Setups.stage_of(7, &"fire_1"))
	check(_field.state != Battlefield.State.READY, "the way there takes a moment")
	_steps(2.0)
	equal(_field.state, Battlefield.State.READY, "waits for the first step")
	equal(_field.stage.arena, &"fire_1", "arena")
	check(_field.world.chunk_flags(Vector2i(1, 1)) != world, "another world")
	check(_field.swarm.enemies.is_empty() and _field.swarm.boss == null, "nobody is there")
	check(_field.pickups.drops.is_empty(), "nothing lies on the ground")
	equal([_field.progress.level, _field.sheet.species, _field.attacks.slots, _field.player.hp, _field.sheet.items], before, "the Pokémon is as it was")
	_walk()
	_steps(5.0)
	equal(_field.waves.stage, 1, "second stage")
	near(_field.waves.minutes(), 4.0 + 5.0 / 60.0, "the clock of the waves goes on", 0.01)
	equal(_field.so_far().arenas, [&"normal_1", &"fire_1"] as Array[StringName], "arenas")
	_end()


## One stage after the other, without a last one.
func test_there_is_no_last_stage() -> void:
	_begin()
	for i: int in 5:
		_to_boss()
		_beat_boss()
		_field.go_on(Setups.stage_of(i, &"water_1"))
		_steps(2.0)
		_walk()
	equal(_field.waves.stage, 5, "stage")
	equal(_field.so_far().stages, 5, "beaten bosses")
	_end()


func test_home_is_a_success() -> void:
	_begin()
	_to_boss()
	_beat_boss()
	_field.go_home()
	equal(_field.state, Battlefield.State.ENDED, "over")
	equal(_ends.size(), 1, "the signal comes once")
	check(_ends[0].won, "a full success")
	_field.go_home()
	equal(_ends.size(), 1, "only once")
	_end()


func test_who_falls_keeps_what_was_done() -> void:
	_begin()
	_steps(3.0)
	_fall()
	equal([_ends.size(), _ends[0].won, _ends[0].stages], [1, false, 0], "fell in the first stage")
	_end()
	_begin()
	_to_boss()
	_beat_boss()
	_field.go_on(Setups.stage_of(3))
	_steps(2.0)
	_walk()
	_steps(1.0)
	_fall()
	equal([_ends.size(), _ends[0].won, _ends[0].stages], [1, true, 1], "fell in the second stage")
	check(_rests.size() == 1, "no rest for the fallen")
	_end()


func test_home_from_the_pause_is_no_victory() -> void:
	_begin()
	_steps(3.0)
	_field.go_home()
	equal(_field.state, Battlefield.State.RUNNING, "not in the middle of a fight")
	_field.toggle_pause()
	_field.go_home()
	equal(_field.state, Battlefield.State.ENDED, "over")
	check(not _ends[0].won, "but not won")
	_end()


## Everything the Profile wants to know, at any time.
func test_so_far() -> void:
	_begin()
	_field.attacks.slots.clear() # nobody falls but those that shall
	_field.swarm.most = 60
	_steps(3.0)
	for i: int in 5:
		var order: WaveDirector.Order = WaveDirector.Order.new()
		order.species = SpeciesData.of(16 if i < 3 else 19)
		_field.swarm.spawn(order, _field.player, _field.view())
		_field.swarm.hurt(_field.swarm.enemies.back() as Enemy, 9999, Vector2.ZERO)
	var early: RoundResult = _field.so_far()
	equal([early.defeated_by_species.get(16), early.defeated_by_species.get(19), early.defeated], [3, 2, 5], "defeated")
	equal([early.leader_stages, early.arenas, early.world_seed, early.won, early.stages], [[4], [&"normal_1"], 101, false, 0], "beginning")
	near(early.director, _field.setup.director, "director", 0.5)
	_field.swarm.most = 0
	_to_boss()
	var boss: Boss = _field.swarm.boss
	_is_unhurt = true
	_steps(6.0)
	_field.swarm.hurt(boss, roundi(boss.max_hp * 0.25), Vector2.ZERO)
	near(_field.so_far().boss_damage[boss.species.number], 0.25, "a quarter of the health of the boss", 0.02)
	equal([early.defeated, early.boss_damage.size()], [5, 0], "an older result does not change any more")
	_steps(4.0)
	_beat_boss()
	var result: RoundResult = _field.so_far()
	near(result.boss_damage[boss.species.number], 1.0, "all of its health")
	near(result.fastest_boss, 10, "seconds for the boss", 1.0)
	equal(result.bosses, [boss.species.number] as Array[int], "bosses")
	equal(result.seconds, floori(_field.clock), "seconds")
	check(result.species.number in result.leader_stages, "species at the end")
	check(result.damage_by_move.is_empty() or result.damage_by_move.has("scratch"), "damage by the key of the attack: %s" % result.damage_by_move)
	_end()


## Damage counts for the attack that did it, but never more than there was health.
func test_damage_by_move() -> void:
	_begin()
	_field.swarm.most = 40
	_steps(12.0)
	var damage: Dictionary[String, float] = _field.so_far().damage_by_move
	check(damage.get("scratch", 0.0) > 0.0, "scratch did something: %s" % damage)
	_end()


## A legend has the health of several bosses. One fight takes that of one, then it flees with its wounds.
func test_a_legend_flees_after_one_fight() -> void:
	var setup: RoundSetup = Setups.round_of(101)
	setup.stage.boss = 144
	setup.stage.boss_is_legend = true
	setup.stage.boss_fights = 2
	_begin(setup)
	_to_boss()
	var boss: Boss = _field.swarm.boss
	near(boss.max_hp, _field.round_data.boss_health_at(0) * 2.0 * _toughness(), "health of two bosses", 3.0)
	_field.swarm.hurt(boss, roundi(boss.max_hp * 0.4), Vector2.ZERO)
	_steps(0.1)
	equal(_field.state, Battlefield.State.RUNNING, "still there")
	_field.swarm.hurt(boss, roundi(boss.max_hp * 0.12), Vector2.ZERO)
	_steps(4.0)
	equal(_field.state, Battlefield.State.RESTING, "then comes the rest")
	var result: RoundResult = _rests[0]
	near(result.boss_damage[144], 0.52, "the wound", 0.02)
	equal([result.bosses, result.stages, result.fastest_boss], [[], 1, 0], "the stage counts, but it was not beaten")
	_end()


func test_a_weakened_legend_is_beaten() -> void:
	var setup: RoundSetup = Setups.round_of(101)
	setup.stage.boss = 144
	setup.stage.boss_is_legend = true
	setup.stage.boss_fights = 2
	setup.stage.boss_health = 0.4
	_begin(setup)
	_to_boss()
	var boss: Boss = _field.swarm.boss
	near(float(boss.hp) / boss.max_hp, 0.4, "it comes with its wounds", 0.01)
	_field.swarm.hurt(boss, roundi(boss.max_hp * 0.3), Vector2.ZERO)
	_steps(0.1)
	equal(_field.state, Battlefield.State.RUNNING, "it does not flee any more")
	_field.swarm.hurt(boss, boss.hp, Vector2.ZERO)
	_steps(4.0)
	equal(_rests[0].bosses, [144] as Array[int], "beaten")
	near(_rests[0].boss_damage[144], 0.4, "what it lost in this round", 0.01)
	_end()


func test_evolutions_come_from_the_setup() -> void:
	_begin()
	while _field.progress.level < 16:
		_field.progress.add(_field.progress.needed())
		_steps(0.1)
	_steps(4.0)
	equal(_field.sheet.species.number, 5, "Glutexo")
	while _field.progress.level < 36:
		_field.progress.add(_field.progress.needed())
		_steps(0.1)
	_steps(4.0)
	equal(_field.so_far().leader_stages, [4, 5, 6] as Array[int], "everything it has been")
	_end()


func test_nothing_stays_in_the_air() -> void:
	_begin()
	_field.attacks.learn(AttackBook.for_move(SpeciesBook.move("ember")))
	_to_boss()
	_field.swarm.most = 30
	_steps(4.0)
	_field.swarm.hurt(_field.swarm.boss, 99999, Vector2.ZERO)
	_steps(_TICK)
	equal(_field.attacks.on_the_way(), 0, "what stands still in the air")
	_end()


## The shots are still on their way while one of them ends the fight.
func test_the_last_blow_may_come_from_an_attack() -> void:
	_begin()
	for i: int in 5:
		_field.attacks.learn(AttackBook.for_move(SpeciesBook.move("ember")))
	_to_boss()
	_is_unhurt = true
	_field.swarm.boss.hp = 1
	_steps(12.0)
	equal(_field.state, Battlefield.State.RESTING, "rest")
	_end()


## The whole way through two stages with somebody at the stick, twice.
func test_the_same_hands_give_the_same_round() -> void:
	var ends: Array[Array] = []
	for turn: int in 2:
		_begin(Setups.round_of(77, 25))
		_field.swarm.most = 60
		_field.swarm.most_on_top = 20
		for i: int in 600:
			_field.set_move(Vector2.from_angle(i * 0.021))
			_steps(_TICK)
		_field.waves.time = 239.0
		for i: int in 300:
			_field.set_move(Vector2.from_angle(i * 0.033))
			_steps(_TICK)
		_field.swarm.hurt(_field.swarm.boss, 99999, Vector2.ZERO)
		_steps(4.0)
		_field.go_on(Setups.stage_of(5, &"ice_1"))
		_steps(2.0)
		for i: int in 600:
			_field.set_move(Vector2.from_angle(i * 0.027))
			_steps(_TICK)
		var result: RoundResult = _field.so_far()
		ends.append([_field.player.position, _field.player.hp, result.defeated_by_species, result.level, result.damage_by_move, _field.swarm.enemies.size()])
		_end()
	equal(ends[0], ends[1], "both rounds")


func _begin(setup: RoundSetup = Setups.round_of(101, 4, &"normal_1")) -> void:
	_states = []
	_rests = []
	_ends = []
	_screen = SubViewport.new()
	_screen.size = ScreenPlan.FIELD
	tree.root.add_child(_screen)
	_field = (load("res://src/battlefield/battlefield.tscn") as PackedScene).instantiate()
	_screen.add_child(_field)
	_field.set_physics_process(false)
	_field.state_changed.connect(_states.append)
	_field.rest_started.connect(_rests.append)
	_field.round_ended.connect(_ends.append)
	_field.begin(setup)
	_field.swarm.most = 0 # nobody disturbs, unless a test wants them
	_field.swarm.most_on_top = 0
	_walk()


func _end() -> void:
	tree.root.remove_child(_screen)
	_screen.free()


## The first step starts a stage.
func _walk() -> void:
	_field.set_move(Vector2.RIGHT)
	_field.set_move(Vector2.ZERO)


## Always takes the first card.
func _steps(seconds: float) -> void:
	for i: int in maxi(1, roundi(seconds / _TICK)):
		if _field.state == Battlefield.State.CHOOSING:
			_field.hand.choose(0)
		if _is_unhurt:
			_field.player.hp = _field.player.max_hp
		_field._physics_process(_TICK)


func _to_boss() -> void:
	_field.waves.time = 239.95
	_steps(0.2)


func _beat_boss() -> void:
	for boss: Boss in _field.swarm.bosses():
		_field.swarm.hurt(boss, 99999, Vector2.ZERO)
	_steps(4.0)


func _fall() -> void:
	for i: int in 3: # the second wind may help once
		_field.player.hurt(99999)
		_steps(3.0)


## How much tougher everybody is at this moment.
func _toughness() -> float:
	return _field.director.toughness()
