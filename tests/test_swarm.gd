extends TestCase
## The crowd: finds its way, keeps apart and stays out of the trees.

const _TICK: float = 1.0 / 60.0
const _EVERYTHING: int = WorldGenerator.SOLID | WorldGenerator.WET

var _screen: SubViewport
var _field: Battlefield


func test_near_finds_everybody_within_reach() -> void:
	_begin(101)
	_let_come(120)
	_steps(150)
	var rng: RandomNumberGenerator = RandomNumberGenerator.new()
	rng.seed = 7
	var before: Dictionary[Enemy, Vector2] = {}
	for enemy: Enemy in _field.swarm.enemies:
		before[enemy] = enemy.middle()
	var wrong: int = 0
	var found_any: int = 0
	for i: int in 200:
		var point: Vector2 = _field.player.position + Vector2(rng.randf_range(-230, 230), rng.randf_range(-130, 130))
		var reach: float = rng.randf_range(4.0, 60.0)
		var found: Array[Enemy] = _field.swarm.near(point, reach)
		found_any += found.size()
		for enemy: Enemy in before:
			var inside: bool = before[enemy].distance_to(point) <= reach + enemy.species.radius
			if inside != (enemy in found):
				wrong += 1
	equal(wrong, 0, "enemies missed or found by mistake")
	check(found_any > 200, "the places were not empty: %d" % found_any)
	_end()


func test_in_line_finds_everybody_a_beam_touches() -> void:
	_begin(101)
	_let_come(140)
	_steps(150)
	_field.swarm.step(0.0, _field.player, _field.view()) # who fell behind and was put elsewhere in the last step is listed anew
	var rng: RandomNumberGenerator = RandomNumberGenerator.new()
	rng.seed = 11
	var before: Dictionary[Enemy, Vector2] = {}
	for enemy: Enemy in _field.swarm.enemies:
		before[enemy] = enemy.middle()
	var wrong: int = 0
	var found_any: int = 0
	for i: int in 400:
		var from: Vector2 = _field.player.middle() + Vector2(rng.randf_range(-60, 60), rng.randf_range(-40, 40))
		var to: Vector2 = from + Vector2.from_angle(rng.randf() * TAU) * rng.randf_range(0.0, 260.0)
		var half_width: float = rng.randf_range(1.0, 24.0)
		var found: Array[Enemy] = _field.swarm.in_line(from, to, half_width)
		found_any += found.size()
		for enemy: Enemy in before:
			var gap: float = Geometry2D.get_closest_point_to_segment(before[enemy], from, to).distance_to(before[enemy])
			if (gap <= half_width + enemy.species.radius) != (enemy in found):
				wrong += 1
	equal(wrong, 0, "enemies missed or found by mistake")
	check(found_any > 200, "the beams hit somebody: %d" % found_any)
	_end()


func test_in_line_finds_everybody_once() -> void:
	_begin(101)
	_let_come(140)
	_steps(200)
	for angle: float in [0.0, 0.4, PI * 0.5, 2.5, -1.2]:
		var from: Vector2 = _field.player.middle()
		var found: Array[Enemy] = _field.swarm.in_line(from, from + Vector2.from_angle(angle) * 200.0, 12.0)
		var once: Dictionary[Enemy, bool] = {}
		for enemy: Enemy in found:
			once[enemy] = true
		equal(once.size(), found.size(), "nobody twice at %.1f" % angle)
	_end()


func test_densest_finds_the_thickest_crowd() -> void:
	_begin(101)
	var middle: Vector2 = _field.player.position
	_put(3, middle + Vector2(-90, 10), 14.0)
	_put(12, middle + Vector2(80, -40), 18.0)
	_put(30, middle + Vector2(-600, 0), 18.0) # more, but too far away
	_field.swarm.step(0.0, _field.player, _field.view())
	var found: Vector2 = _field.swarm.densest(middle, 200.0)
	check(found.distance_to(middle + Vector2(80, -49)) < 14.0, "the twelve on the right, not %s" % (found - middle))
	found = _field.swarm.densest(middle + Vector2(-90, 0), 60.0)
	check(found.distance_to(middle + Vector2(-90, 1)) < 14.0, "only the three on the left are close enough, not %s" % (found - middle))
	equal(_field.swarm.densest(middle + Vector2(0, 400), 50.0), middle + Vector2(0, 400), "nobody there: the place itself")
	_end()


func test_densest_does_not_find_the_dead() -> void:
	_begin(101)
	var middle: Vector2 = _field.player.position
	_put(12, middle + Vector2(80, 0), 18.0)
	_put(4, middle + Vector2(-80, 0), 14.0)
	_field.swarm.step(0.0, _field.player, _field.view())
	for enemy: Enemy in _field.swarm.enemies.duplicate():
		if enemy.position.x > middle.x:
			_field.swarm.hurt(enemy, 99999, Vector2.ZERO)
	check(_field.swarm.densest(middle, 200.0).x < middle.x - 60.0, "the four that are left")
	_end()


func test_the_dead_are_not_found() -> void:
	_begin(101)
	_let_come(60)
	_steps(150)
	var swarm: Swarm = _field.swarm
	for i: int in 20:
		swarm.hurt(swarm.enemies[0], 99999, Vector2.ZERO)
	equal(swarm.enemies.size(), 40, "alive")
	var found: Array[Enemy] = swarm.near(_field.player.position, 400.0)
	equal(found.size(), 40, "found")
	for enemy: Enemy in found:
		check(enemy.alive, "a defeated enemy was found")
	_end()


func test_the_crowd_keeps_apart() -> void:
	_begin(101)
	_let_come(140)
	_steps(400)
	var close: int = 0
	var pairs: int = 0
	var enemies: Array[Enemy] = _field.swarm.enemies
	for i: int in enemies.size():
		for j: int in range(i + 1, enemies.size()):
			var gap: float = enemies[i].position.distance_to(enemies[j].position)
			if gap < enemies[i].species.radius + enemies[j].species.radius:
				pairs += 1
				if gap < 4.0:
					close += 1
	check(close <= pairs * 0.03, "%d of %d touching pairs stand in one another" % [close, pairs])
	_end()


func test_nobody_stands_in_a_tree() -> void:
	for world_seed: int in [101, 104]:
		_begin(world_seed)
		_let_come(120)
		var stuck: int = 0
		for part: int in 6:
			_field.player.position += Vector2(24, 10)
			_steps(40)
			for enemy: Enemy in _field.swarm.enemies:
				if _field.world.is_blocked(enemy.position, enemy.species.blocked_by):
					stuck += 1
		check(stuck <= 8, "world %d: %d times somebody stood in a tree or in the water" % [world_seed, stuck])
		_end()


## Enemies, bosses and the teams of trainers appear on free ground, on maps with a lot of water or lava.
func test_everybody_appears_on_free_ground() -> void:
	for arena: StringName in [&"volcano", &"coast", &"sea_cave"]:
		_begin(101, arena)
		var home: Vector2 = _field.player.position
		var wet: int = 0
		for i: int in 40:
			if i % 5 == 0:
				_go(home + Vector2.from_angle(i * 0.14) * (250 + 30 * i))
			var order: WaveDirector.Order = _order(6)
			_field.swarm.spawn(order, _field.player, _field.view())
			_field.swarm.spawn_rare(SpeciesData.of(19), order, _field.player, _field.view())
			for side: float in [-70.0, 0.0, 70.0]:
				_field.swarm.spawn_for_trainer(SpeciesData.of(58), order, _field.swarm.place_outside(_field.player, _field.view()) + Vector2(side, 0))
			for enemy: Enemy in _field.swarm.enemies:
				if _field.world.is_blocked(enemy.position, enemy.species.blocked_by):
					wet += 1
			_field.swarm.clear()
		equal(wet, 0, "%s: in the water or in a tree" % arena)
		_end()


## Whoever stands in the water all the same comes out again, and people walk around it.
func test_nobody_stays_in_the_water() -> void:
	_begin(101, &"coast")
	_go(_field.player.position + Vector2.from_angle(2.8) * 850)
	var wet: Vector2 = Vector2.INF
	for i: int in 4000:
		var at: Vector2 = _field.player.position + Vector2(i % 80 - 40, floori(i / 80.0) - 25) * 5.0
		if wet == Vector2.INF and _field.world.is_blocked(at, WorldGenerator.WET) and at.distance_to(_field.player.position) > 40.0:
			wet = at
	check(wet != Vector2.INF, "there is water")
	var enemy: Enemy = _field.swarm.spawn_for_trainer(SpeciesData.of(58), _order(1), _field.player.position)
	enemy.position = wet
	_steps(240)
	check(not _field.world.is_blocked(enemy.position, _EVERYTHING), "it has come out")
	var detour: Detour = Detour.new()
	var goal: Vector2 = _field.player.position
	var place: Vector2 = _field.swarm.place_outside(_field.player, _field.view())
	var inside: int = 0
	for i: int in 900:
		if place.distance_to(goal) > 4.0:
			place = detour.step(_field.world, place, (goal - place).normalized() * 1.2, _TICK)
			inside += int(_field.world.is_blocked(place, _EVERYTHING))
	check(place.distance_to(goal) <= 4.0 and inside < 120, "the way is found, %d steps in the water" % inside)
	_end()


func test_everybody_arrives() -> void:
	_begin(101)
	_let_come(60)
	_steps(900)
	var far: int = 0
	for enemy: Enemy in _field.swarm.enemies:
		if enemy.position.distance_to(_field.player.position) > 120.0:
			far += 1
	check(far <= 6, "%d of 60 did not find the way" % far)
	_end()


## From every place with a way to the leader, on foot and swimming, also around corners and out of bays.
func test_every_way_leads_to_the_leader() -> void:
	for arena: StringName in [&"diglett_tunnels", &"hideout", &"night_forest", &"coast"]:
		_begin(101, arena)
		_steps(20)
		for blocked_by: int in [_EVERYTHING, WorldGenerator.SOLID]:
			var field: FlowField = FlowField.new(blocked_by)
			for i: int in 12:
				field.update(_field.player.position, _field.world)
			var lost: int = 0
			var tried: int = 0
			for i: int in 60:
				var at: Vector2 = ((_field.player.position + Vector2.from_angle(i * 2.4) * (60.0 + i * 3.0)) / 16.0).floor() * 16.0 + Vector2(8, 8)
				if _field.world.is_blocked(at, blocked_by) or field.is_cut_off(at):
					continue
				tried += 1
				for step: int in 600:
					field.update(_field.player.position, _field.world)
					var way: Vector2 = field.direction(at)
					at = _field.world.slide(at, (way if way != Vector2.ZERO else (_field.player.position - at).normalized()) * 1.5, Swarm.HALF, blocked_by)
					if at.distance_to(_field.player.position) < 12.0:
						break
				lost += int(at.distance_to(_field.player.position) >= 12.0)
			check(tried > 20 and lost == 0, "%s: %d of %d do not arrive" % [arena, lost, tried])
		_end()


## Two kinds that go straight ahead: one over the trees, one through them.
func test_who_flies_or_haunts_takes_the_straight_way() -> void:
	for who: int in [16, 92]:
		_begin(101)
		_let_come(40, who)
		_steps(420)
		for enemy: Enemy in _field.swarm.enemies:
			check(enemy.position.distance_to(_field.player.position) < 90.0, "%s is still %d pixels away" % [enemy.species.title, enemy.position.distance_to(_field.player.position)])
		_end()


func test_who_flies_is_hit_where_it_is_seen() -> void:
	_begin(101)
	_let_come(1, 16)
	var bird: Enemy = _field.swarm.enemies[0]
	check(bird.middle().y < bird.position.y - bird.species.height, "the middle of Taubsi lies above its shadow")
	_end()


func test_the_ground_decides_who_appears() -> void:
	_begin(101)
	_field.swarm.most = 150
	var order: WaveDirector.Order = WaveDirector.Order.new()
	order.level = 3
	for i: int in 100:
		_field.swarm.spawn(order, _field.player, _field.view())
	var kinds: Dictionary[int, int] = {}
	var strangers: int = 0
	var stage: StageSetup = _field.swarm.wildlife.stage
	for enemy: Enemy in _field.swarm.enemies:
		var family: int = enemy.species.record().first_stage(1).number
		kinds[family] = kinds.get(family, 0) + 1
		var found: bool = false
		for type: PokeType.Kind in _field.world.spawn_types(enemy.position):
			found = found or family in stage.families[type]
		strangers += 0 if found else 1
	check(strangers <= 3, "%d of 100 do not live on the ground where they appeared" % strangers)
	equal(_field.swarm.enemies.size(), 100, "all of them came")
	check(kinds.size() >= 3, "%d families around the player" % kinds.size())
	_end()


func test_a_rush_is_one_family_from_one_side() -> void:
	_begin(101)
	var order: WaveDirector.Order = WaveDirector.Order.new()
	order.rush = true
	order.count = 20
	order.level = 3
	var kind: SpeciesData = _field.swarm.spawn(order, _field.player, _field.view())
	var middle: Vector2 = Vector2.ZERO
	for enemy: Enemy in _field.swarm.enemies:
		equal(enemy.species.number, kind.number, "everybody is the same")
		check(not _field.view().has_point(enemy.position), "nobody appears where the player looks")
		middle += enemy.position / 20.0
	for enemy: Enemy in _field.swarm.enemies:
		check(enemy.position.distance_to(middle) < 120.0, "they come close together, one is %d away" % enemy.position.distance_to(middle))
	_end()


## Who is left behind makes room for somebody from the ground where the player is now.
func test_who_is_left_behind_is_replaced() -> void:
	_begin(101)
	var order: WaveDirector.Order = WaveDirector.Order.new()
	order.level = 3
	for i: int in 30:
		_field.swarm.spawn(order, _field.player, _field.view())
	_field.player.position += Vector2(4000, 1200)
	_field.world.keep_around(_field.view(), true)
	_steps(2)
	equal(_field.swarm.enemies.size(), 30, "as many as before")
	for enemy: Enemy in _field.swarm.enemies:
		check(_field.view().grow(80.0).has_point(enemy.position), "%s is near again" % enemy.species.title)
	_end()


func test_the_same_seed_gives_the_same_crowd() -> void:
	var places: Array[PackedVector2Array] = []
	for turn: int in 2:
		_begin(103)
		_let_come(100)
		_steps(200)
		var all: PackedVector2Array = []
		for enemy: Enemy in _field.swarm.enemies:
			all.append(enemy.position)
		places.append(all)
		_end()
	check(places[0] == places[1], "two crowds from one seed stand in different places")


## The same hit throws a Taubsi far and a Relaxo hardly at all. A giant and the boss have their own weight.
func test_the_heavy_ones_hold_their_ground() -> void:
	_begin(101)
	var ways: Array[float] = []
	for who: int in [16, 143]: # 1.8 and 460 kg
		_field.swarm.clear()
		_let_come(1, who)
		var enemy: Enemy = _field.swarm.enemies[0]
		enemy.hp = 1000
		_field.swarm.hurt(enemy, 1, Vector2(100, 0))
		ways.append(enemy.push.x)
	near(ways[0], 150.0, "a light one", 0.5)
	near(ways[1], 41.8, "a heavy one", 0.5)
	equal([SpeciesData.alpha(143).thrown, SpeciesData.boss(143).thrown, SpeciesRules.values().thrown(0.0)], [1.0, 1.0, 1.0], "everybody else as before")
	_end()


func _begin(world_seed: int, arena: StringName = &"village_green") -> void:
	_screen = SubViewport.new() # as large as in the game, whatever the window is
	_screen.size = ScreenPlan.FIELD
	tree.root.add_child(_screen)
	_field = (load("res://src/battlefield/battlefield.tscn") as PackedScene).instantiate()
	_screen.add_child(_field)
	_field.set_physics_process(false)
	_field.begin(Setups.round_of(world_seed, 4, arena))


## To free ground close to a point, and waits until the way around is known.
func _go(to: Vector2) -> void:
	_field.player.position = to
	_steps(40)
	_field.player.position = _field.world.free_near(to, _EVERYTHING)
	_steps(20)


func _order(level: int) -> WaveDirector.Order:
	var order: WaveDirector.Order = WaveDirector.Order.new()
	order.count = level
	order.level = level
	return order


func _let_come(count: int, who: int = 10) -> void:
	var order: WaveDirector.Order = WaveDirector.Order.new()
	order.species = SpeciesData.of(who)
	order.count = count - _field.swarm.enemies.size()
	_field.swarm.most = count
	_field.swarm.spawn(order, _field.player, _field.view())


## So many in one place, spread over a few pixels.
func _put(count: int, around: Vector2, room: float) -> void:
	var known: int = _field.swarm.enemies.size()
	_let_come(known + count)
	for i: int in count:
		_field.swarm.enemies[known + i].position = around + Vector2.from_angle(i * 2.4) * room * sqrt(float(i) / count)


func _steps(count: int) -> void:
	for i: int in count:
		_field.world.keep_around(_field.view())
		_field.swarm.step(_TICK, _field.player, _field.view())


func _end() -> void:
	_screen.free()


## The steps of the games: what hits heavy ones harder, and what is stronger the heavier the user is.
func test_weight_in_attacks() -> void:
	for key: String in ["low_kick", "grass_knot", "heavy_slam", "heat_crash"]:
		check(SpeciesBook.move(key).weighs != MoveRecord.Weighs.NOBODY, key + " weighs")
	var kick: MoveRecord = SpeciesBook.move("low_kick")
	var slam: MoveRecord = SpeciesBook.move("heavy_slam")
	check(AttackBook.weight_factor(kick, 50.0, 300.0) > 1.3, "hard on a heavy one")
	check(AttackBook.weight_factor(kick, 50.0, 5.0) < 0.8, "weak on a light one")
	check(AttackBook.weight_factor(slam, 460.0, 20.0) > 1.3, "a heavy user")
	check(AttackBook.weight_factor(slam, 5.0, 20.0) < 0.9, "a light one")
	equal([AttackBook.weight_factor(kick, 50.0, 0.0), AttackBook.weight_factor(SpeciesBook.move("tackle"), 460.0, 5.0)], [1.0, 1.0], "nothing known, and all others")
