extends TestCase
## Burning, freezing and everything else attacks do besides the damage.

var _test: AttackField
var _enemy: Enemy


func test_burning_hurts_for_a_while() -> void:
	_begin()
	var slot: AttackSlot = AttackSlot.new(AttackBook.for_move(SpeciesBook.move("ember")))
	var before: int = _enemy.hp
	_test.field.attacks.ailments.afflict(MoveExtra.Kind.BURN, _enemy, 50, slot)
	_test.run(60)
	var after: int = _enemy.hp
	check(after < before, "it hurts")
	_test.run(300)
	var rules: AttackRules = AttackBook.rules()
	near(before - _enemy.hp, 50.0 * rules.sick_share * rules.sick_ticks, "all of it", rules.sick_ticks)
	after = _enemy.hp
	_test.run(120)
	equal(_enemy.hp, after, "it is over")
	_test.close()


## Triplette: one of its three things, and each of them happens.
func test_one_of_three() -> void:
	_begin()
	var slot: AttackSlot = AttackSlot.new(AttackBook.for_move(SpeciesBook.move("tri_attack")))
	for kind: MoveExtra.Kind in [MoveExtra.Kind.PARALYSIS, MoveExtra.Kind.BURN, MoveExtra.Kind.FREEZE]:
		check(kind in MoveExtra.ANY_OF, MoveExtra.TEXTS[kind])
	_test.run(1)
	_test.add(60)
	for enemy: Enemy in _test.swarm.enemies.duplicate():
		enemy.hp = 100000
		_test.field.attacks.strike(enemy, slot, Vector2.RIGHT)
	var ailing: int = _test.swarm.enemies.filter(func(enemy: Enemy) -> bool: return enemy.is_ailing).size()
	check(ailing > 2 and ailing < 30, "about one in five suffers: %d of %d" % [ailing, _test.swarm.enemies.size()])
	_test.close()


func test_somebody_new_is_healthy() -> void:
	_begin()
	_test.field.attacks.ailments.afflict(MoveExtra.Kind.POISON, _enemy, 50, AttackSlot.new(AttackBook.for_move(SpeciesBook.move("ember"))))
	_test.field.attacks.ailments.afflict(MoveExtra.Kind.FREEZE, _enemy, 50, null)
	_test.swarm.remove(_enemy)
	_test.add(1)
	var other: Enemy = _test.swarm.enemies[-1]
	equal(other, _enemy, "the same object comes back")
	var before: int = other.hp
	check(not other.is_ailing, "and it is not frozen")
	_test.run(200)
	equal(other.hp, before, "and does not suffer from poison")
	_test.close()


func test_who_is_frozen_stands_still_and_does_not_hurt() -> void:
	_begin()
	_enemy.position = _test.field.player.position + Vector2(6, 0)
	var touches: Array[Enemy] = []
	_test.swarm.touched.connect(func(who: Enemy) -> void: touches.append(who))
	_test.field.attacks.ailments.afflict(MoveExtra.Kind.FREEZE, _enemy, 1, null)
	_test.run(30)
	equal(touches.size(), 0, "nothing happens")
	_test.run(roundi(AttackBook.rules().held_for[MoveExtra.Kind.FREEZE] * 60.0) + 30)
	check(touches.size() > 0, "until it is over")
	_test.close()


func test_who_is_paralysed_creeps() -> void:
	_begin()
	var ways: PackedFloat32Array = []
	for is_slow: bool in [false, true]:
		_enemy.position = _test.field.player.position + Vector2(140, 0)
		if is_slow:
			_test.field.attacks.ailments.afflict(MoveExtra.Kind.PARALYSIS, _enemy, 1, null)
		var from: Vector2 = _enemy.position
		_test.run(60)
		ways.append(from.distance_to(_enemy.position))
	check(ways[1] < ways[0] * 0.65 and ways[1] > ways[0] * 0.3, "%.1f instead of %.1f pixels" % [ways[1], ways[0]])
	_test.close()


func test_moves_of_the_games_bring_them() -> void:
	_begin()
	_test.close()
	_test = AttackField.new(tree)
	_test.learn("ember", 3)
	_test.add(40)
	_test.gather(300)
	var burning: int = 0
	for i: int in 900:
		_test.step()
		burning = maxi(burning, _test.field.attacks.ailments.count())
	check(burning > 0, "Glut sets somebody on fire sooner or later")
	_test.close()


func _begin() -> void:
	_test = AttackField.new(tree)
	_test.add(1, 500.0)
	_enemy = _test.swarm.enemies[0]
