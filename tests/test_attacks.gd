extends TestCase
## The attacks on the battlefield.

var _field: AttackField


func test_clear_takes_everything_out_of_the_air() -> void:
	_field = AttackField.new(tree)
	_field.learn("ember")
	_field.add(20)
	check(_until_something_flies(), "a shot is on its way")
	_field.attacks.clear()
	equal(_field.attacks.on_the_way(), 0, "left after clear()")
	check(_until_something_flies(), "it goes on afterwards")
	_field.close()


## Orbiting things do 1.2 or 1.5 points of damage per hit at the start. Rounded each time, both would be the same or one twice
## as much as the other.
func test_rounding_loses_nothing() -> void:
	for exact: float in [1.2, 1.5, 1.76, 7.9]:
		var slot: AttackSlot = AttackSlot.new(AttackBook.for_move(SpeciesBook.move("ember")))
		var sum: int = 0
		for i: int in 200:
			sum += slot.whole(exact)
		near(sum, exact * 200.0, "200 hits of %.2f" % exact, 1.0)
	var weak: AttackSlot = AttackSlot.new(AttackBook.for_move(SpeciesBook.move("ember")))
	for i: int in 20:
		equal(weak.whole(0.3), 1, "never less than one")
	equal(weak.whole(3.0), 3, "and nobody pays for that later")
	_field = AttackField.new(tree)
	for key: String in ["ember", "scratch", "tackle"]:
		_field.attacks.slots.clear()
		var learned: AttackSlot = _field.learn(key)
		_field.add(1, 100000.0)
		_field.step()
		var enemy: Enemy = _field.swarm.enemies.back()
		_field.reset()
		for i: int in 200:
			_field.attacks.strike(enemy, learned, Vector2.ZERO)
		var category: MoveRecord.Category = learned.attack.category()
		var defense: float = enemy.species.special_defense if category == MoveRecord.Category.SPECIAL else enemy.species.defense
		var exact: float = DamageRules.exact(learned.values().power * enemy.softness(), learned.attack.type, _field.field.sheet.attack(category), _field.field.sheet.record.types, defense, enemy.species.types)
		near(_field.damage, exact * 200.0, "200 hits of %s" % key, 1.0)
	_field.close()


## Forty hits in one place would bury everything under numbers. They add up instead, and nothing gets lost.
func test_numbers_close_together_add_up() -> void:
	var numbers: DamageNumbers = DamageNumbers.new()
	tree.root.add_child(numbers)
	var hit: DamageRules.Hit = DamageRules.Hit.new()
	hit.amount = 18
	for i: int in 40:
		numbers.show_hit(Vector2(i % 8, floori(i / 8.0)) * 3.0, hit)
	check(numbers.count() <= 4, "few numbers for one crowd: %d" % numbers.count())
	equal(numbers.total(), 40 * 18, "sum of what is shown")
	for i: int in 400:
		numbers.show_hit(Vector2(i % 20, floori(i / 20.0)) * 40.0, hit)
	check(numbers.count() <= 24, "never more than the eye can take: %d" % numbers.count())
	numbers.free()


func _until_something_flies() -> bool:
	for i: int in 600:
		_field.step()
		if _field.attacks.on_the_way() > 0:
			return true
	return false
