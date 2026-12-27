extends TestCase
## Pokémon from the collection that walk along.

var _test: AttackField


func test_a_helper_stays_close_and_fights() -> void:
	_begin()
	_test.field.helpers.add(25, _test.field.player, 12)
	equal(_test.field.helpers.present.size(), 1, "it is there")
	equal(_test.field.attacks.slots.size(), 0, "the leader has learned nothing")
	_test.add(30)
	_test.gather(240)
	_test.reset()
	for i: int in 600:
		_test.field.player.move = Vector2.RIGHT if i < 300 else Vector2.DOWN
		_test.field.player.step(AttackField.TICK, _test.field.sheet.speed(), _test.field.world)
		_test.field.helpers.step(AttackField.TICK, _test.field.player, 12)
		_test.step()
	var helper: Helper = _test.field.helpers.present[0]
	check(helper.position.distance_to(_test.field.player.position) < 60.0, "it follows")
	check(_test.damage > 0, "it hits by itself")
	_test.close()


func test_a_helper_is_half_as_strong() -> void:
	var amounts: PackedFloat32Array = []
	for is_helper: bool in [false, true]:
		_begin()
		_test.add(1, 5000.0)
		_test.step()
		var enemy: Enemy = _test.swarm.enemies[0]
		var slot: AttackSlot = AttackSlot.new(AttackBook.for_move(SpeciesBook.move("scratch")))
		if is_helper:
			slot.sheet = _test.field.sheet
			slot.share = _test.field.round_data.helper_share
		var before: int = enemy.hp
		for i: int in 100:
			_test.field.attacks.strike(enemy, slot, Vector2.RIGHT)
		amounts.append(before - enemy.hp)
		_test.close()
	near(amounts[1] / amounts[0], 0.5, "half of it", 0.03)


func test_at_most_three_and_nobody_twice() -> void:
	_begin()
	var helpers: Helpers = _test.field.helpers
	helpers.setup(_test.field.attacks, [25, 7, 133, 16] as Array[int], 0.5)
	equal(helpers.waiting, [25, 7, 133, 16], "they wait")
	for number: int in [25, 7]:
		helpers.add(number, _test.field.player, 10)
	equal(helpers.waiting, [133, 16], "who came does not wait any more")
	equal(_test.field.attacks.guests.size(), 2, "two attacks more")
	helpers.setup(_test.field.attacks, [] as Array[int], 0.5)
	equal(helpers.present.size() + _test.field.attacks.guests.size(), 0, "a new round begins alone")
	_test.close()


## Who has hatched shiny also walks along shiny, and the card already shows it.
func test_shiny_helpers() -> void:
	_begin()
	var helpers: Helpers = _test.field.helpers
	helpers.setup(_test.field.attacks, [25, 7] as Array[int], 0.5, [7] as Array[int])
	for number: int in [25, 7]:
		helpers.add(number, _test.field.player, 10)
	equal(helpers.present.map(func(helper: Helper) -> bool: return helper.species.shiny), [false, true], "only Schiggy")
	var at: CardDeck.Situation = CardDeck.Situation.new(_test.field.round_data, _test.field.sheet)
	at.waiting = [7]
	at.shiny = [7]
	var seen: int = 0
	for luck: int in 60:
		var rng: RandomNumberGenerator = RandomNumberGenerator.new()
		rng.seed = luck
		for card: Card in CardDeck.draw(at, rng):
			if card.helper:
				seen += 1
				check(card.helper.shiny, "the card shows it")
	check(seen > 0, "it came")
	_test.close()


func _begin() -> void:
	_test = AttackField.new(tree)
	_test.field.attacks.slots.clear()
