extends TestCase
## The director: whoever has it easy gets tougher enemies, whoever has it hard gets weaker ones. And the second wind.

const _TICK: float = 1.0 / 60.0

var _data: RoundData = load("res://data/round.tres")
var _screen: SubViewport
var _field: Battlefield


func test_steps() -> void:
	for step: Array in [[0.0, 1.1], [0.09, 1.1], [0.11, 1.0], [0.34, 1.0], [0.36, 0.9], [0.69, 0.9], [0.71, 0.8], [3.0, 0.8]]:
		var director: Director = Director.new(1.0, _data)
		director.after_wave(step[0] as float)
		near(director.factor, step[1] as float, "factor after losing %d %%" % roundi((step[0] as float) * 100.0))


func test_limits() -> void:
	var director: Director = Director.new(1.0, _data)
	for i: int in 30:
		director.after_wave(0.0)
	near(director.factor, 2.0, "not above")
	for i: int in 30:
		director.after_wave(1.0)
	near(director.factor, 0.5, "not below")
	near(Director.new(0.0, _data).factor, 0.8, "a round without a memory")
	near(Director.new(7.0, _data).factor, 2.0, "a broken memory")


func test_it_acts_on_health_and_touch() -> void:
	var director: Director = Director.new(2.0, _data)
	near(director.toughness(), pow(2.0, 0.7), "health")
	near(director.touch(), sqrt(2.0), "touch")


func test_enemies_follow_the_director() -> void:
	for start: float in [0.5, 2.0]:
		_begin(start)
		var order: WaveDirector.Order = WaveDirector.Order.new()
		order.species = SpeciesData.of(10)
		_field.measure_out(order)
		near(order.strength, pow(start, 0.7), "health at the start with %.1f" % start, 0.01)
		near(order.touch, 0.02 * sqrt(start), "touch at the start with %.1f" % start, 0.001)
		_field.waves.time = 239.95
		_steps(0.2)
		near(_field.swarm.boss.max_hp, 1200.0 * pow(start, 0.7), "health of the boss", 150.0)
		_end()


## After every wave, by what the leader has lost in it. Healing does not count against it.
func test_every_wave_counts() -> void:
	_begin(1.0)
	_steps(40.1)
	near(_field.so_far().director, 1.1, "nothing lost in the first wave")
	_field.player.hurt(roundi(_field.player.max_hp * 0.3))
	_field.player.heal(1000)
	_field.player.hurt(roundi(_field.player.max_hp * 0.3))
	_steps(40.0)
	near(_field.so_far().director, 0.99, "60 % lost in the second wave")
	_steps(40.0)
	near(_field.so_far().director, 1.089, "nothing lost in the third wave")
	_field.waves.time = 239.9
	_steps(0.2)
	near(_field.so_far().director, 1.3177, "two more until the boss is there")
	_field.player.hurt(roundi(_field.player.max_hp * 0.9))
	_field.player.heal(1000)
	_field.swarm.hurt(_field.swarm.boss, 99999, Vector2.ZERO)
	_steps(4.0)
	near(_field.so_far().director, 1.3177, "the boss does not count")
	_end()


## Whoever falls gets it easier the next time.
func test_a_fall_counts_like_a_bad_wave() -> void:
	_begin(1.0)
	_steps(1.0)
	for i: int in 2:
		_field.player.hurt(99999)
		_steps(4.0)
	equal(_field.state, Battlefield.State.ENDED, "over")
	near(_field.so_far().director, 0.8, "director")
	_end()


func test_the_second_wind() -> void:
	_begin(1.0)
	_field.swarm.most = 60
	var order: WaveDirector.Order = WaveDirector.Order.new()
	order.species = SpeciesData.of(143)
	order.touch = 0.0
	order.strength = 100.0
	order.count = 30
	_field.swarm.spawn(order, _field.player, _field.view())
	_steps(12.0)
	var close: int = _around(60.0)
	check(close >= 8, "%d are close" % close)
	var used: Array[int] = [0]
	_field.second_wind_used.connect(func() -> void: used[0] += 1)
	_field.player.hurt(99999)
	_steps(0.6)
	equal(_field.state, Battlefield.State.RUNNING, "it goes on")
	equal(used[0], 1, "everybody is told")
	check(_field.player.hp >= roundi(_field.player.max_hp * 0.4), "with 40 %% of the health: %d of %d" % [_field.player.hp, _field.player.max_hp])
	# somebody with a tree or a wall behind cannot be pushed away, that depends on the world
	check(_around(60.0) <= 3, "hardly anybody of 30 is close any more, but %d are" % _around(60.0))
	check(_field.player.is_safe(), "nobody can hurt it for a moment")
	_field.player.hurt(99999)
	_steps(4.0)
	equal(_field.state, Battlefield.State.ENDED, "only once in a round")
	equal(used[0], 1, "only once in a round")
	_end()


func _around(reach: float) -> int:
	var count: int = 0
	for enemy: Enemy in _field.swarm.enemies:
		count += 1 if enemy.position.distance_to(_field.player.position) < reach else 0
	return count


func _begin(start: float) -> void:
	_screen = SubViewport.new()
	_screen.size = ScreenPlan.FIELD
	tree.root.add_child(_screen)
	_field = (load("res://src/battlefield/battlefield.tscn") as PackedScene).instantiate()
	_screen.add_child(_field)
	_field.set_physics_process(false)
	var setup: RoundSetup = Setups.round_of(101)
	setup.director = start
	_field.begin(setup)
	_field.swarm.most = 0
	_field.swarm.most_on_top = 0
	_field.set_move(Vector2.RIGHT)
	_field.set_move(Vector2.ZERO)


func _end() -> void:
	tree.root.remove_child(_screen)
	_screen.free()


func _steps(seconds: float) -> void:
	for i: int in roundi(seconds / _TICK):
		if _field.state == Battlefield.State.CHOOSING:
			_field.hand.choose(0)
		_field._physics_process(_TICK)
