extends TestCase
## What the lower screen hears from the battlefield: who lives under the feet, how far the eggs are, when the boss comes.

const _TICK: float = 1.0 / 60.0

var _screen: SubViewport
var _field: Battlefield
var _heard: Array[Array] = [] # name of the signal, then its values
var _is_unhurt: bool = true


func test_families_under_the_feet() -> void:
	_begin()
	var first: Array = _all("families_changed")
	equal(first.size(), 1, "told once at the start")
	var numbers: Array[int] = first[0][1]
	check(numbers.size() >= 1 and numbers.size() <= 3, "one to three: %s" % [numbers])
	var types: Dictionary[PokeType.Kind, float] = _field.world.spawn_types(_field.player.position)
	for number: int in numbers:
		check(types.keys().any(func(type: PokeType.Kind) -> bool: return number in _field.stage.families[type]), "%d lives here" % number)
	_steps(5.0)
	equal(_all("families_changed").size(), 1, "not again while it stands still")
	_end()


func test_the_target_comes_first() -> void:
	var setup: RoundSetup = Setups.round_of(101)
	for type: PokeType.Kind in setup.stage.families:
		setup.stage.families[type] = [10, 16, 19, 21]
	setup.stage.target = 19
	_begin(setup)
	equal(_all("families_changed")[0][1], [19, 10, 16] as Array[int], "families")
	_end()


## Running over a strip of another ground says nothing.
func test_a_ground_counts_after_half_a_second() -> void:
	_begin()
	var other: Vector2 = Vector2.ZERO
	var here: Array[int] = _field.swarm.wildlife.families_on(_field.world.spawn_types(_field.player.position))
	_field.world.keep_around(Rect2(-900, -900, 1800, 1800), true)
	for i: int in 4000:
		var at: Vector2 = Vector2(i % 80 - 40, floori(i / 80.0) - 25) * 16.0
		if not _field.world.is_blocked(at, 3) and _field.swarm.wildlife.families_on(_field.world.spawn_types(at)) != here:
			other = at
			break
	check(other != Vector2.ZERO, "there is another ground")
	var home: Vector2 = _field.player.position
	_field.player.position = other
	_steps(0.3)
	_field.player.position = home
	_steps(1.0)
	equal(_all("families_changed").size(), 1, "0.3 seconds are too short")
	_field.player.position = other
	_steps(0.7)
	equal(_all("families_changed").size(), 2, "0.7 seconds are enough")
	_end()


## Every stage of a family counts for its egg. What was defeated before the stage counts too.
func test_families_are_counted() -> void:
	var setup: RoundSetup = Setups.round_of(101)
	setup.stage.prices = {16: 25, 19: 30}
	setup.stage.defeated = {16: 7, 19: 0}
	_begin(setup)
	_defeat(16)
	_steps(1.0)
	_defeat(17)
	_steps(1.0)
	_defeat(10) # its egg is there already
	_steps(1.0)
	var told: Array = _all("family_counted")
	equal(told, [["family_counted", 16, 8, 25], ["family_counted", 16, 9, 25]], "told")
	for i: int in 30:
		_defeat(20)
		_steps(_TICK)
	_steps(1.0)
	told = _all("family_counted").slice(2)
	equal(told.back(), ["family_counted", 19, 30, 30], "the last one is right")
	check(told.size() <= 5, "30 in half a second are told in %d steps" % told.size())
	_end()


func test_first_stages_are_those_of_the_collection() -> void:
	for generation: int in [1, 2, 4, 9]:
		var book: FamilyBook = FamilyBook.of(generation)
		var wrong: int = 0
		for number: int in SpeciesBook.numbers_up_to(generation):
			wrong += 0 if book.first_stage(number) == SpeciesBook.record(number).first_stage(generation).number else 1
		equal(wrong, 0, "different families with generation %d" % generation)


func test_the_boss_is_expected() -> void:
	_begin()
	equal(_all("boss_expected"), [["boss_expected", 240]], "at the start")
	_steps(3.05)
	equal(_all("boss_expected").map(func(one: Array) -> int: return one[1]), [240, 239, 238, 237], "once per second")
	_field.waves.time = 238.5
	_steps(3.0)
	equal(_all("boss_expected").slice(-3).map(func(one: Array) -> int: return one[1]), [2, 1, 0], "until it is there")
	equal(_all("boss_appeared"), [["boss_appeared", _field.stage.boss, false]], "appeared")
	near(_all("boss_health_changed")[0][1] as float, 1.0, "its health")
	_field.swarm.hurt(_field.swarm.boss, roundi(_field.swarm.boss.max_hp * 0.4), Vector2.ZERO)
	_steps(0.1)
	near(_all("boss_health_changed").back()[1] as float, 0.6, "hurt", 0.05)
	_field.swarm.hurt(_field.swarm.boss, 99999, Vector2.ZERO)
	_steps(3.0)
	equal(_all("boss_gone"), [["boss_gone", true]], "gone")
	_end()


func test_a_legend_is_told() -> void:
	var setup: RoundSetup = Setups.round_of(101)
	setup.stage.boss = 144
	setup.stage.boss_is_legend = true
	setup.stage.boss_fights = 2
	_begin(setup)
	_field.waves.time = 239.9
	_steps(0.3)
	equal(_all("boss_appeared"), [["boss_appeared", 144, true]], "appeared")
	_field.swarm.hurt(_field.swarm.boss, roundi(_field.swarm.boss.max_hp * 0.55), Vector2.ZERO)
	_steps(3.0)
	equal(_all("boss_gone"), [["boss_gone", false]], "fled")
	_end()


func test_a_stage_without_a_boss_gets_one() -> void:
	var setup: RoundSetup = Setups.round_of(101)
	setup.stage.boss = 0
	_begin(setup)
	check(_field.stage.boss > 0, "everybody can read it from the start")
	_end()


func test_waves_are_told() -> void:
	_begin()
	_steps(80.5)
	equal(_all("wave_started"), [["wave_started", 1, 6], ["wave_started", 2, 6], ["wave_started", 3, 6]], "waves")
	_end()


## A berry waits on the ground until somebody needs it. So there is never a "+0".
func test_berries_wait_until_they_are_needed() -> void:
	_begin()
	_field.pickups.leave(_field.player.position + Vector2(12, 0), Pickups.Kind.BERRY, 0)
	_steps(1.0)
	equal(_field.pickups.drops.size(), 1, "not hungry")
	_is_unhurt = false
	_field.player.hurt(5)
	var hp: int = _field.player.hp
	_steps(1.0)
	check(_field.pickups.drops.is_empty() and _field.player.hp > hp, "eaten")
	_end()


func _defeat(number: int) -> void:
	_field.swarm.most = 500
	var order: WaveDirector.Order = WaveDirector.Order.new()
	order.species = SpeciesData.of(number)
	_field.swarm.spawn(order, _field.player, _field.view())
	_field.swarm.most = 0
	_field.swarm.hurt(_field.swarm.enemies.back() as Enemy, 99999, Vector2.ZERO)


func _all(title: String) -> Array:
	return _heard.filter(func(one: Array) -> bool: return one[0] == title)


func _begin(setup: RoundSetup = Setups.round_of(101)) -> void:
	_heard = []
	_screen = SubViewport.new()
	_screen.size = ScreenPlan.FIELD
	tree.root.add_child(_screen)
	_field = (load("res://src/battlefield/battlefield.tscn") as PackedScene).instantiate()
	_screen.add_child(_field)
	_field.set_physics_process(false)
	_field.families_changed.connect(func(numbers: Array[int]) -> void: _heard.append(["families_changed", numbers]))
	_field.family_counted.connect(func(number: int, defeated: int, price: int) -> void: _heard.append(["family_counted", number, defeated, price]))
	_field.boss_expected.connect(func(seconds: int) -> void: _heard.append(["boss_expected", seconds]))
	_field.boss_appeared.connect(func(number: int, is_legend: bool) -> void: _heard.append(["boss_appeared", number, is_legend]))
	_field.boss_health_changed.connect(func(share: float) -> void: _heard.append(["boss_health_changed", share]))
	_field.boss_gone.connect(func(was_beaten: bool) -> void: _heard.append(["boss_gone", was_beaten]))
	_field.wave_started.connect(func(number: int, count: int) -> void: _heard.append(["wave_started", number, count]))
	_field.begin(setup)
	_field.swarm.most = 0
	_field.swarm.most_on_top = 0
	_field.set_move(Vector2.RIGHT)
	_field.set_move(Vector2.ZERO)


func _end() -> void:
	tree.root.remove_child(_screen)
	_screen.free()


func _steps(seconds: float) -> void:
	for i: int in maxi(1, roundi(seconds / _TICK)):
		if _field.state == Battlefield.State.CHOOSING:
			_field.hand.choose(0)
		if _is_unhurt:
			_field.player.hp = _field.player.max_hp
		_field._physics_process(_TICK)
