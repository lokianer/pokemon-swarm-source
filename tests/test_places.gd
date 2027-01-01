extends TestCase
## The special places: where they stand, what they give, and that a saved round knows them.

const _TICK: float = 1.0 / 60.0

var _screen: SubViewport
var _field: Battlefield


func test_every_arena_has_enough_of_them() -> void:
	for arena: ArenaData in ArenaBook.all():
		check(PlaceBook.kinds_in(arena.id).size() >= PlaceBook.COUNT + 1, "%s has too few" % arena.id)
	var seen: Dictionary[PlaceBook.Kind, bool] = {}
	for arena: ArenaData in ArenaBook.all():
		for kind: PlaceBook.Kind in PlaceBook.kinds_in(arena.id):
			seen[kind] = true
	equal(seen.size(), PlaceBook.Kind.size(), "each is somewhere")
	for stage: int in 40:
		var luck: RandomNumberGenerator = RandomNumberGenerator.new()
		luck.seed = stage
		var kinds: Array[PlaceBook.Kind] = PlaceBook.choose(&"graveyard", stage, luck)
		equal(kinds.size(), PlaceBook.COUNT, "so many")
		check(kinds[0] != kinds[1] and kinds[1] != kinds[2] and kinds[0] != kinds[2], "no two alike")
		check(stage % 2 == 1 or PlaceBook.Kind.CENTER in kinds, "a center in every second stage")


func test_they_stand_far_apart_and_can_be_reached() -> void:
	for arena: StringName in [&"village_green", &"graveyard", &"coast", &"ice_cave", &"rooftops", &"lake_bridges"] as Array[StringName]:
		for world_seed: int in [3, 17]:
			_begin(Setups.round_of(world_seed, 4, arena))
			var all: Array[Places.Place] = _field.places.places
			equal(all.size(), PlaceBook.COUNT, "%s %d" % [arena, world_seed])
			for one: Places.Place in all:
				check(one.foot().length() >= 700.0 and one.foot().length() <= 1900.0, "%s: %s from the middle" % [arena, one.foot().length()])
				check(all.all(func(other: Places.Place) -> bool: return other == one or other.foot().distance_to(one.foot()) >= 800.0), "%s: far apart" % arena)
				_field.player.position = one.door()
				_field.world.keep_around(_field.view(), true)
				check(not _field.world.is_blocked(one.door(), WorldGenerator.SOLID | WorldGenerator.WET), "%s: the door of %s is free" % [arena, PlaceBook.title(one.kind)])
				var block: Rect2i = PlaceBook.blocks(one.kind)[0]
				check(_field.world.is_blocked(one.foot() + (Vector2(block.position) + Vector2(0.5, 0.5)) * World.CELL, WorldGenerator.SOLID), "%s: nobody walks through %s" % [arena, PlaceBook.title(one.kind)])
			_end()


func test_not_in_every_round() -> void:
	var setup: RoundSetup = Setups.round_of(5)
	setup.mode = RoundMode.Kind.SAFARI
	_begin(setup)
	equal(_field.places.places.size(), 0, "nobody fights in the safari")
	_end()


func test_the_center_heals_for_a_while() -> void:
	var place: Places.Place = _at(PlaceBook.Kind.CENTER)
	_field.player.hp = 1
	_steps(0.1)
	_send_away()
	_steps(4.9)
	near(float(_field.player.hp) / _field.player.max_hp, 0.15, "a good part in five seconds", 0.05)
	check(place.is_used, "once")
	_steps(26.0)
	equal(_field.places.mending, minf(_field.places.mending, 0.0), "it ends")
	_field.player.hp = 1
	_steps(3.0)
	check(_field.player.hp < _field.player.max_hp * 0.05, "and does not begin again")
	_end()


func test_the_market_gives_one_machine() -> void:
	var setup: RoundSetup = Setups.round_of(101)
	setup.coins = 120
	var place: Places.Place = _at(PlaceBook.Kind.MARKET, setup)
	_steps(0.1)
	equal(_kinds(), [Card.Kind.MACHINE, Card.Kind.MACHINE, Card.Kind.MACHINE, Card.Kind.REROLL, Card.Kind.LEAVE], "three to choose from")
	var before: Array = _titles()
	var again: Battlefield = _again()
	equal(again.hand.cards.map(func(card: Card) -> String: return card.title()), before, "the same after a break")
	check(not _field.hand.can_change(), "neither drawn again nor locked")
	_field.hand.choose(3)
	check(_titles() != before, "others for coins")
	equal([_field.places.coins(), _field.so_far().spent], [70, 50], "that is what it costs")
	_field.hand.choose(3)
	equal(_kinds().size(), 4, "not enough coins for another time")
	var key: String = _field.hand.cards[0].attack.key
	_field.hand.choose(0)
	check(_field.attacks.slots.any(func(slot: AttackSlot) -> bool: return slot.attack.key == key), "learned")
	check(_kinds().slice(0, 3).all(func(kind: Card.Kind) -> bool: return kind == Card.Kind.ITEM), "then the items")
	check(_field.hand.cards[0].item.price > 0, "that nobody else has")
	equal(_again().hand.cards.map(func(card: Card) -> String: return card.title()), _titles(), "the same shelf after a break")
	_field.hand.choose(0)
	equal([_field.state, _field.places.coins()], [Battlefield.State.CHOOSING, 20], "too few coins")
	_field.setup.coins = 1000
	var item: StatUpgrade = _field.hand.cards[0].item
	_field.hand.choose(0)
	equal(_field.places.coins(), 900 - item.price, "paid")
	check(place.is_used, "one of each for each market")
	_steps(0.2)
	equal(_field.state, Battlefield.State.RUNNING, "it does not ask again")
	_end()


func test_a_full_leader_can_go_back_to_the_market() -> void:
	var place: Places.Place = _at(PlaceBook.Kind.MARKET)
	for attack: AttackData in AttackBook.learnable(_field.sheet.record, 100):
		if _field.attacks.slots.size() < AttackBook.rules().slots:
			_field.attacks.learn(attack)
	_steps(0.1)
	var before: Array = _titles()
	_field.hand.choose(1)
	equal(_field.hand.cards[0].kind, Card.Kind.FORGET, "one has to go")
	check(_field.hand.step_back(), "or not")
	equal(_titles(), before, "the same machines")
	_field.hand.choose(1)
	_field.hand.choose(0)
	_field.hand.choose(_field.hand.cards.size() - 1)
	check(place.is_won and not place.is_used and _field.state == Battlefield.State.RUNNING, "swapped, and the shelf can wait")
	_field.places._inside = null
	_steps(0.1)
	equal(_kinds()[0], Card.Kind.ITEM, "only the items are left")
	_end()


func test_who_takes_nothing_can_come_back() -> void:
	var place: Places.Place = _at(PlaceBook.Kind.BERRIES)
	_steps(0.1)
	_field.hand.choose(3)
	check(not place.is_used and _field.state == Battlefield.State.RUNNING, "nothing is taken")
	_steps(0.5)
	equal(_field.state, Battlefield.State.RUNNING, "it does not ask who stands there")
	_field.player.position = place.door() + Vector2(0, 60)
	_steps(0.1)
	_field.player.position = place.door()
	_steps(0.1)
	equal(_field.state, Battlefield.State.CHOOSING, "but who comes again")
	_end()


func test_berries() -> void:
	for i: int in 3:
		_at(PlaceBook.Kind.BERRIES)
		_field.player.hp = 5
		var values: Array[float] = [_field.sheet.speed(), _field.sheet.attack(StatSheet.PHYSICAL)]
		_steps(0.1)
		_send_away()
		_field.hand.choose(i)
		var after: Array[float] = [_field.sheet.speed() / values[0], _field.sheet.attack(StatSheet.PHYSICAL) / values[1]]
		equal(_field.player.hp == _field.player.max_hp, i == 0, "only the first one heals")
		near(after[0], Card.BOOST if i == 1 else 1.0, "faster", 0.05)
		near(after[1], Card.BOOST if i == 2 else 1.0, "stronger", 0.05)
		var again: Battlefield = _again()
		near(again.sheet.speed(), _field.sheet.speed(), "also after a break")
		_steps(20.5)
		near(_field.sheet.speed(), values[0], "as before")
		_end()


func test_the_shrine_wants_health() -> void:
	var place: Places.Place = _at(PlaceBook.Kind.SHRINE)
	var cost: int = ceili(_field.player.max_hp * 0.25)
	_field.player.hp = cost
	_steps(0.1)
	equal([_field.state, place.is_used], [Battlefield.State.RUNNING, false], "nobody dies of it")
	_field.player.hp = _field.player.max_hp
	_field.player.position += Vector2(0, 60)
	_steps(0.1)
	_field.player.position = place.door()
	_field.player.hp = _field.player.max_hp
	_steps(0.1)
	var card: Card = _field.hand.cards[0]
	check(card.text().contains(str(cost)), "it says the price: %s" % card.text())
	_field.hand.choose(0)
	equal(_field.sheet.level_of(card.item), 2, "two levels at once")
	check(_field.player.hp < _field.player.max_hp and _field.player.hp > 0, "paid")
	_end()


func test_ghosts_before_a_cursed_item() -> void:
	var place: Places.Place = _at(PlaceBook.Kind.GRAVES)
	_field.attacks.slots.clear() # nobody gets a level
	_field.player.protect(60.0)
	_steps(0.5)
	equal(_field.swarm.horde, _field.places.ghost, "nobody but ghosts")
	check(PokeType.Kind.GHOST in SpeciesBook.record(_field.places.ghost).types, "a ghost")
	var again: Battlefield = _again()
	near(again.places.haunting, _field.places.haunting, "they stay after a break", 0.1)
	_steps(30.0)
	check(_field.hand.cards[0].item.is_cursed, "what they leave")
	_field.hand.choose(0)
	_steps(0.1)
	check(place.is_used and _field.swarm.horde != _field.places.ghost, "all is quiet")
	_end()


func test_guards_of_the_laboratory_and_the_dojo() -> void:
	for kind: PlaceBook.Kind in [PlaceBook.Kind.LAB, PlaceBook.Kind.DOJO] as Array[PlaceBook.Kind]:
		var place: Places.Place = _at(kind)
		_steps(0.1)
		var guards: Array[Enemy] = _field.places._guards.duplicate()
		equal(guards.size(), 6 if kind == PlaceBook.Kind.LAB else 1, "they are here")
		equal(_field.state, Battlefield.State.RUNNING, "first the fight")
		for enemy: Enemy in guards:
			_field.swarm.hurt(enemy, 99999999, Vector2.ZERO)
		_steps(0.1)
		equal(_kinds()[0], Card.Kind.MACHINE if kind == PlaceBook.Kind.LAB else Card.Kind.STRONGER_ATTACK, "then what they had")
		_field.hand.choose(0)
		check(place.is_used, "once")
		_end()


func test_the_nursery() -> void:
	_at(PlaceBook.Kind.NURSERY)
	_field.helpers.waiting = [1, 7]
	_steps(0.1)
	equal(_kinds(), [Card.Kind.NEW_HELPER, Card.Kind.NEW_HELPER, Card.Kind.LEAVE], "without a helper somebody comes along")
	_field.hand.choose(0)
	equal(_field.helpers.present.size(), 1, "there it is")
	var other: Places.Place = _place_of(PlaceBook.Kind.NURSERY)
	other.is_used = false
	_field.places._inside = null
	_steps(0.1)
	equal(_kinds(), [Card.Kind.STRONGER_HELPER, Card.Kind.LEAVE], "with one it gets stronger")
	_field.hand.choose(0)
	equal(_field.helpers.present[0].slot.level, 2, "one level")
	_end()


func test_the_radio_tower_shows_the_map() -> void:
	_at(PlaceBook.Kind.RADIO)
	_steps(0.1)
	check(_field.places.is_all_known and _field.hud.map.knows_all, "all of it")
	check(_field.swarm.rare() != null, "and somebody rare comes")
	_end()


func test_a_saved_round_knows_them() -> void:
	_begin()
	_field.places.places[1].is_used = true
	var again: Battlefield = _again()
	var told: Callable = func(place: Places.Place) -> Array: return [place.kind, place.piece, place.is_used]
	equal(again.places.places.map(told), _field.places.places.map(told), "as they were")
	var old: Dictionary = _field.remember()
	old.erase("places")
	equal(_again(old).places.places.size(), 0, "one from before has none")
	_end()


func test_the_next_stage_brings_others() -> void:
	_begin()
	_field.places.go_on(1, _field.player.position + Vector2(4000, 0), true)
	equal(_field.places.places.size(), PlaceBook.COUNT * 2, "the old ones stay")
	_end()


func test_coins_are_paid_at_the_end() -> void:
	var purse: Purse = Purse.new()
	purse.add(80)
	purse.pay(mini(50, purse.coins))
	equal(purse.coins, 30, "fifty less")
	var result: RoundResult = RoundResult.new()
	result.spent = 50
	equal(RoundMemory.result_from(JSON.parse_string(JSON.stringify(RoundMemory.of_result(result))) as Dictionary).spent, 50, "a saved round knows it")


func test_items_of_the_market_are_nowhere_else() -> void:
	_begin()
	var at: CardDeck.Situation = _field.hand.situation()
	var luck: RandomNumberGenerator = RandomNumberGenerator.new()
	for i: int in 300:
		luck.seed = i
		for card: Card in CardDeck.draw(at, luck) + CardDeck.found_items(at, luck, 3) + CardDeck.better_items(at, luck, 3):
			check(card.item == null or card.item.price == 0, "%s is only sold" % card.title())
	check(Lottery._possible().all(func(item: StatUpgrade) -> bool: return item.price == 0), "nor is it won")
	equal(CardDeck.sold_items(at, luck, 99).size(), 6, "all of them")
	var daily: RoundSetup = Setups.round_of(101)
	daily.mode = RoundMode.Kind.DAILY
	_end()
	_at(PlaceBook.Kind.MARKET, daily)
	_steps(0.1)
	_field.hand.choose(_field.hand.cards.size() - 1)
	equal(_field.state, Battlefield.State.RUNNING, "nothing costs coins in the round of the day")
	_end()


func test_what_the_new_items_do() -> void:
	_begin()
	var sheet: StatSheet = _field.sheet
	var ember: AttackData = AttackBook.for_move(SpeciesBook.move("ember"))
	var speed: float = sheet.speed()
	for key: String in ["zoom_lens", "soul_dew", "weakness_policy", "quick_powder"]:
		_field.take_item(_item(key))
	near(sheet.against_bosses(), 1.15, "bosses")
	sheet.untouched = 7.0
	near(sheet.boost(ember, 1.0), 1.0, "neither of them")
	sheet.untouched = 11.0
	near(sheet.boost(ember, 1.0), 1.15, "nobody has hit it for a while")
	_field.held.was_hit()
	near(sheet.boost(ember, 1.0), 1.3, "after a hit")
	sheet.health = 0.2
	near(sheet.speed() / speed, 1.25, "it runs")
	sheet.health = 1.0
	var level: int = _field.progress.level
	_field.take_item(_item("rare_candy"))
	_field.attacks.slots.clear()
	_field.attacks.learn(ember)
	_field.take_item(_item("pp_max"))
	equal(_field.attacks.slots[0].level, 2, "all attacks")
	check(_field.progress.can_rise() and not sheet.items.has(_item("rare_candy")), "levels from %d on, and no place is taken" % level)
	var winds: int = _field.second_winds
	_field.take_item(_item("max_revive"))
	equal(_field.second_winds, winds + 2, "gets up twice")
	var every: int = _field.swarm.wildlife.shiny_every(19)
	_field.take_item(_item("shiny_charm"))
	near(float(every) / _field.swarm.wildlife.shiny_every(19), 3.0, "shiny ones", 0.1)
	_end()


func test_the_master_ball_and_the_powder() -> void:
	_begin()
	_field.attacks.slots.clear()
	_field.swarm.most = 40
	_field.player.protect(99.0)
	_steps(8.0)
	check(_field.swarm.enemies.size() > 0, "they come")
	var before: int = _field.log_book.count()
	_field.take_item(_item("master_ball"))
	for i: int in 240: # until somebody is in sight
		_field._physics_process(_TICK)
	_field.held._waits.clear()
	_field._physics_process(_TICK)
	check(_field.log_book.count() > before, "beaten at once")
	_field.take_item(_item("bright_powder"))
	var past: int = 0
	for i: int in 1000:
		past += int(_field.held.dodges())
	check(past > 30 and past < 100, "%d of 1000" % past)
	_end()


func _item(key: String) -> StatUpgrade:
	return load("res://data/items/%s.tres" % key) as StatUpgrade


# --- helpers -----------------------------------------------------------------------------------------------------

## Stands at the door of such a place.
func _at(kind: PlaceBook.Kind, setup: RoundSetup = Setups.round_of(101)) -> Places.Place:
	_begin(setup)
	var place: Places.Place = _field.places.places[0]
	place.kind = kind
	_field.player.position = place.door()
	_field.world.keep_around(_field.view(), true)
	_field.waves.time = 5.0
	return place


## Nobody is there to gain levels from: the cards for a level would stop the time.
func _send_away() -> void:
	for enemy: Enemy in _field.swarm.enemies.duplicate():
		_field.swarm.remove(enemy)


func _place_of(kind: PlaceBook.Kind) -> Places.Place:
	for place: Places.Place in _field.places.places:
		if place.kind == kind:
			return place
	return null


func _kinds() -> Array:
	return _field.hand.cards.map(func(card: Card) -> Card.Kind: return card.kind)


func _titles() -> Array:
	return _field.hand.cards.map(func(card: Card) -> String: return card.title())


func _begin(setup: RoundSetup = Setups.round_of(101)) -> void:
	_screen = SubViewport.new()
	_screen.size = ScreenPlan.FIELD
	tree.root.add_child(_screen)
	_field = _make()
	_field.begin(setup)
	_field.swarm.most = 0
	_field.set_move(Vector2.RIGHT)
	_field.set_move(Vector2.ZERO)


func _make() -> Battlefield:
	var field: Battlefield = (load("res://src/battlefield/battlefield.tscn") as PackedScene).instantiate()
	_screen.add_child(field)
	field.set_physics_process(false)
	return field


func _again(run: Dictionary = _field.remember()) -> Battlefield:
	var field: Battlefield = _make()
	check(field.resume(JSON.parse_string(JSON.stringify(run)) as Dictionary), "it can go on")
	return field


func _steps(seconds: float) -> void:
	for i: int in maxi(1, roundi(seconds / _TICK)):
		if _field.state != Battlefield.State.RUNNING:
			return
		_field._physics_process(_TICK)


func _end() -> void:
	tree.root.remove_child(_screen)
	_screen.free()
