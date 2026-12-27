extends TestCase
## Rare finds and the minute in which only one family comes.

var _test: AttackField


func test_the_clock_stops_everybody() -> void:
	_test = AttackField.new(tree)
	var field: Battlefield = _test.field
	_test.add(20)
	_test.run(60)
	field.finds.collect(Pickups.Kind.CLOCK, 0)
	var places: Array = field.swarm.enemies.map(func(enemy: Enemy) -> Vector2: return enemy.position)
	var who: Array[Enemy] = field.swarm.enemies.duplicate()
	for i: int in 60:
		field.swarm.step(AttackField.TICK, field.player, field.view())
	for i: int in who.size():
		equal(who[i].position, places[i], "stands still")
	field.swarm.still = 0.0
	for i: int in 60:
		field.swarm.step(AttackField.TICK, field.player, field.view())
	check(range(who.size()).any(func(i: int) -> bool: return who[i].position != places[i]), "and walks again")
	_test.close()


func test_the_blast_clears_the_field() -> void:
	_test = AttackField.new(tree)
	var field: Battlefield = _test.field
	_test.add(20)
	_test.gather()
	var before: int = field.so_far().defeated
	field.finds.blast(field.view())
	equal(field.swarm.enemies.filter(func(enemy: Enemy) -> bool: return field.view().has_point(enemy.position)).size(), 0, "nobody in sight")
	check(field.so_far().defeated >= before + 10, "and they count")
	check(not field.pickups.drops.is_empty(), "with their experience")
	_test.close()


func test_a_horde_is_one_family() -> void:
	_test = AttackField.new(tree)
	var field: Battlefield = _test.field
	var data: RoundData = field.round_data.duplicate()
	data.horde_chance = 1.0
	field.round_data = data
	var news: Array[String] = []
	field.message.connect(news.append)
	var seconds: int = 0
	var families: Dictionary[int, bool] = {}
	for second: int in 240:
		field.waves.time = second
		field.visits.watch_horde()
		if field.swarm.horde:
			seconds += 1
			families[field.swarm.horde] = true
	equal([seconds, families.size(), news.size()], [60, 1, 1], "a minute, one family, said once")
	check(families.keys()[0] in field.stage.prices or field.stage.prices.is_empty(), "one that is still missing")
	field.waves.time = 0.0
	field.visits.watch_horde()
	equal(field.swarm.horde, 0, "over")
	field.swarm.horde = families.keys()[0]
	field.swarm.clear()
	var order: WaveDirector.Order = WaveDirector.Order.new()
	order.count = 12
	order.ring = true
	field.swarm.spawn(order, field.player, field.view())
	for enemy: Enemy in field.swarm.enemies:
		equal(FamilyBook.of(9).first_stage(enemy.species.number), field.swarm.horde, "everybody")
	_test.close()
