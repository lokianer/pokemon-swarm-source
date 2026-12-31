extends TestCase
## Two bosses at once, fused attacks, fossils, shiny ones that were beaten, nicknames, and the history of a round.

const _TICK: float = 1.0 / 60.0

var _screen: SubViewport
var _field: Battlefield


func test_two_bosses_share_a_bar() -> void:
	_begin()
	_field.stage.partner = 9
	_to_boss()
	var pair: Array[Boss] = _field.swarm.bosses()
	equal(pair.size(), 2, "both come")
	near(float(pair[0].max_hp) / pair[1].max_hp, 1.0, "equally strong", 0.05)
	var shown: Array[float] = []
	_field.boss_health_changed.connect(shown.append)
	_field.swarm.hurt(pair[0], 99999999, Vector2.ZERO)
	_steps(0.1)
	near(shown[-1], 0.5, "half of the bar is left", 0.05)
	equal([_field.state, _field.swarm.boss, _field.swarm.bosses().size()], [Battlefield.State.RUNNING, pair[1], 1], "the other one goes on")
	var again: Battlefield = _again()
	equal([again.swarm.bosses().size(), again.swarm.boss.species.number, again.swarm.boss.hp], [1, 9, pair[1].hp], "also after a break")
	near(again.fight.health(), 0.5, "with the same bar", 0.05)
	_field.swarm.hurt(pair[1], 99999999, Vector2.ZERO)
	_steps(4.0)
	equal([_field.state, _field.so_far().stages], [Battlefield.State.RESTING, 1], "both are beaten")
	_end()


func test_both_bosses_come_back_after_a_break() -> void:
	_begin()
	_field.stage.partner = 9
	_to_boss()
	_field.swarm.hurt(_field.swarm.partner, 50, Vector2.ZERO)
	var again: Battlefield = _again()
	equal(again.swarm.bosses().map(func(boss: Boss) -> Array: return [boss.species.number, boss.hp, boss.position]), _field.swarm.bosses().map(func(boss: Boss) -> Array: return [boss.species.number, boss.hp, boss.position]), "as they were")
	_end()


func test_who_comes_in_pairs() -> void:
	var pairs: int = 0
	for world_seed: int in 12:
		_begin(Setups.round_of(world_seed + 1))
		equal(_field.stage.partner, 0, "never in the first stage")
		_field.waves.stage = 2
		var partner: int = _field.fight.partner()
		equal(_field.fight.partner(), partner, "the world decides")
		if partner > 0:
			pairs += 1
			check(partner != _field.stage.boss and SpeciesBook.since(partner) == 1, "somebody else from here")
		_field.stage.boss_is_legend = true
		equal(_field.fight.partner(), 0, "a legend comes alone")
		_end()
	check(pairs >= 3 and pairs <= 11, "%d of 12" % pairs)


func test_two_attacks_become_one() -> void:
	_begin()
	var ember: AttackData = AttackBook.for_move(SpeciesBook.move("ember"))
	var spark: AttackData = AttackBook.for_move(SpeciesBook.move("thunder_shock"))
	_field.attacks.slots.clear()
	for attack: AttackData in [ember, spark]:
		_field.attacks.learn(attack, attack.levels.size())
	var slots: Array[AttackSlot] = _field.attacks.slots
	var card: Card = Card.for_fusion(slots[0], slots[1])
	_field.log_book.damaged(ember, 100)
	_field.attacks.fuse(card.slot, card.other, card.attack)
	equal(_field.attacks.slots.size(), 1, "a place is free")
	var fused: AttackSlot = _field.attacks.slots[0]
	equal([fused.level, fused.attack.levels.size()], [1, 5], "it begins at level 1")
	var before: float = _field.sheet.force_of(ember, ember.levels.size())
	near(_field.sheet.force_of(fused.attack, 1) / before, 1.6, "and is stronger than either of them at once")
	for i: int in 4:
		check(not fused.is_complete(), "level %d is not the last one" % fused.level)
		_field.attacks.learn(fused.attack)
	check(fused.is_complete(), "it can be made stronger four times")
	near(_field.sheet.force_of(fused.attack, 5) / before, 2.8, "and is much stronger then")
	near(fused.attack.levels[4].power / fused.attack.levels[0].power, 2.8 / 1.6, "the hits grow like the number on the card")
	equal(fused.attack.type_against([PokeType.Kind.WATER]), PokeType.Kind.ELECTRIC, "electric against water")
	equal(fused.attack.type_against([PokeType.Kind.GRASS]), PokeType.Kind.FIRE, "fire against grass")
	_field.log_book.damaged(fused.attack, 100)
	near(_field.so_far().damage_of(fused.attack), 200.0, "what was done before counts too")
	near(_field.so_far().damage_by_move["thunder_shock"], 50.0, "half for each move")
	var again: Battlefield = _again()
	equal(again.attacks.slots.map(func(slot: AttackSlot) -> Array: return [slot.attack.key, slot.level]), [[fused.attack.key, fused.level]], "also after a break")
	equal(AttackBook.for_key("ember+nothing"), null, "an unknown move")
	_end()


func test_a_fossil_is_an_egg() -> void:
	var collection: Collection = Collection.new()
	var result: RoundResult = RoundResult.new()
	result.fossils = [140]
	check(not collection.is_ready(140), "not yet")
	collection.book(result)
	check(collection.is_ready(140), "the egg is paid")
	collection = _copy_of(collection)
	check(collection.is_ready(140), "also after a restart")
	collection.add(140, false, DexEntry.Origin.EGG)
	check(not collection.is_ready(140) and collection.owns(140), "used up")
	for number: int in FossilBook.all():
		check(FossilBook.picture(number) != null and SpeciesBook.record(number).first_stage(9).number == number, "fossil %d" % number)


func test_a_fossil_on_the_ground() -> void:
	_begin()
	_field.setup.fossils = [140]
	_field.pickups.leave(_field.player.position, Pickups.Kind.FOSSIL, 140)
	_steps(0.5)
	equal([_field.so_far().fossils, _field.setup.fossils], [[140] as Array[int], [] as Array[int]], "picked up, and none is left to find")
	equal(_again().so_far().fossils, [140] as Array[int], "also after a break")
	_end()


func test_a_beaten_shiny_one() -> void:
	var collection: Collection = Collection.new()
	collection.add(16, false, DexEntry.Origin.EGG)
	var result: RoundResult = RoundResult.new()
	result.shinies = [17, 19]
	var reward: RoundReward = collection.book(result)
	equal([reward.new_shinies, reward.bright_eggs], [[] as Array[int], [16, 19] as Array[int]], "nobody turns shiny at once, but the next eggs are better")
	collection = _copy_of(collection)
	near(collection.egg_chance(16), 0.1, "saved, for somebody who is there")
	near(collection.egg_chance(19), 0.1, "and for somebody who is missing")
	equal(collection.egg_chance(21), 0.0, "nobody else")
	equal(collection.book(result).bright_eggs, [] as Array[int], "a second one does not add to it")


## The highest chance is really that: also in a golden mark, and only for one egg.
func test_the_egg_after_a_beaten_shiny_one() -> void:
	for opened: int in [0, 1]:
		var shinies: int = 0
		for luck: int in 600:
			var collection: Collection = Collection.new()
			collection.add(4, false, DexEntry.Origin.EGG)
			collection.count(19, 9999)
			collection.brighten_egg(19)
			var nest: Nest = Nest.new(collection, luck)
			nest.restore({ "open_marks": 1, "opened": opened })
			var at: int = nest.choices().find_custom(func(card: NestCard) -> bool: return card.number == 19)
			near(nest.chance_of(nest.choices()[at]), 0.1, "what the page says")
			var result: NestResult = nest.take(at)
			equal([result.number, result.shiny, result.is_exciting()], [19, collection.is_shiny(19), true], "what is said is true")
			shinies += 1 if result.shiny else 0
			near(collection.egg_chance(19), 0.02, "used up")
		check(shinies > 35 and shinies < 90, "one in ten: %d of 600" % shinies)


func test_nicknames() -> void:
	equal([DexEntry.clean_name("  blitz 7! x"), DexEntry.clean_name("ABCDEFGHIJKLMNOP"), DexEntry.clean_name("   ")], ["BLITZ  X", "ABCDEFGHIJ", ""], "only what can be written")
	var profile: Profile = Profiles.evenings()
	var number: int = profile.owned()[0]
	profile.rename(number, "Funki")
	equal([profile.entry(number).title(), profile.setup_for(number, profile.arenas()[0]).nickname], ["FUNKI", "FUNKI"], "in the menu and in the round")
	var again: Profile = Profile.new(_through_json(profile.to_table()))
	equal(again.entry(number).nickname, "FUNKI", "saved")
	again.rename(number, "")
	equal(again.entry(number).title(), SpeciesBook.record(number).title, "the usual name again")


func test_the_history_of_a_round() -> void:
	var log_: RoundLog = RoundLog.new(Setups.round_of(1))
	var ember: AttackData = AttackBook.for_move(SpeciesBook.move("ember"))
	for second: int in range(1, 121):
		if second == 60:
			log_.took_card(ember)
		log_.damaged(ember, 10 if second < 60 else 40)
		log_.pass_second(second)
	var result: RoundResult = log_.copy()
	equal(result.history.size(), 12, "an entry for every ten seconds")
	near(result.pace_at(10), 40.0, "damage per second")
	equal(result.best_card(), 0, "the card that helped")
	var again: RoundResult = RoundMemory.result_from(_through_json(RoundMemory.of_result(result)))
	equal([again.history, again.cards], [result.history, result.cards], "saved")


func test_balls_lie_in_the_world() -> void:
	_begin()
	var balls: Treasures = _field._treasures
	equal(balls.hidden.size(), _field.round_data.treasures, "all of them from the beginning")
	for at: Vector2 in balls.hidden:
		check(at.length() >= _field.round_data.treasure_near - 1.0 and at.length() <= _field.round_data.treasure_far + 1.0, "%s: a walk, but not a journey" % at)
	balls.step(Rect2(), _field.world, _field.pickups)
	var known: Array[Vector2] = balls.hidden.duplicate()
	var last: Vector2 = balls.hidden[-1]
	_field.world.keep_around(Rect2(last - Vector2(240, 135), Vector2(480, 270)), true)
	balls.step(Rect2(last - Vector2(240, 135), Vector2(480, 270)), _field.world, _field.pickups)
	check(_field.pickups.balls().size() >= 1 and balls.hidden.size() + _field.pickups.balls().size() == known.size(), "whoever comes close sees it")
	check(not _field.world.is_blocked(_field.pickups.balls()[0], WorldGenerator.SOLID | WorldGenerator.WET), "on free ground")
	_field.pickups.pull_all()
	check(_field.pickups.drops.all(func(drop: Pickups.Drop) -> bool: return drop.speed == 0.0), "they do not come by themselves")
	var again: Battlefield = _again()
	equal([again._treasures.hidden, again.pickups.balls()], [balls.hidden, _field.pickups.balls()], "nobody finds one twice by putting the round aside")
	_end()


## The land of 1.1.8 had no lakes: whoever was there then may be in one now.
func test_nobody_begins_in_a_lake() -> void:
	_begin()
	var lake: Vector2 = Vector2.INF
	for i: int in 90000:
		var at: Vector2 = Vector2(i % 300 - 150, floori(i / 300.0) - 150) * 32.0
		if _field.world.generator.is_lake(at) and _field.world.generator.is_lake(at + Vector2(128, 128)):
			lake = at + Vector2(64, 64)
			break
	if lake == Vector2.INF:
		check(false, "this world should have a lake")
	else:
		check(not _field.world.generator.is_lake(_field.world.shore_near(lake)), "out of the lake")
		_field._treasures.hidden = [lake]
		_field._treasures._is_on_land = false
		_field._treasures.step(Rect2(), _field.world, _field.pickups)
		check(not _field.world.generator.is_lake(_field._treasures.hidden[0]), "and no ball in it")
		var run: Dictionary = _field.remember()
		run["at"] = [lake.x, lake.y]
		run.erase("land")
		var again: Battlefield = _again(run)
		check(not again.world.is_blocked(again.player.position, WorldGenerator.SOLID | WorldGenerator.WET), "an old round goes on beside it")
	_end()


func test_a_ball_offers_three_items() -> void:
	_begin()
	_field.pickups.leave(_field.player.position, Pickups.Kind.BALL, 0)
	_until_cards()
	equal([_field.state, _field.hand.cards.size()], [Battlefield.State.CHOOSING, 4], "three and the way out")
	var hand: Array[String] = []
	for card: Card in _field.hand.cards.slice(0, 3):
		check(card.kind == Card.Kind.ITEM and not card.item.is_cursed and not card.subject() in hand, "%s: useful and only once" % card.title())
		hand.append(card.subject())
	check(not _field.hand.can_change() and not _field.hand.step_back(), "no other ones")
	var again: Battlefield = _again()
	equal(again.hand.cards.slice(0, 3).map(func(card: Card) -> String: return card.subject()), hand, "the same after a break")
	equal([again.hand.cards.size(), again.hand.can_change()], [4, false], "and still out of a ball")
	_field.hand.choose(3)
	equal([_field.state, _field.sheet.items.size()], [Battlefield.State.RUNNING, 0], "nobody has to take one")
	_field.pickups.leave(_field.player.position, Pickups.Kind.BALL, 0)
	_until_cards()
	var wanted: StatUpgrade = _field.hand.cards[1].item
	_field.hand.choose(1)
	equal([_field.state, _field.sheet.level_of(wanted), _field.sheet.items.size()], [Battlefield.State.RUNNING, 1, 1], "or this one")
	_end()


func test_a_chest_of_an_old_round_is_a_ball() -> void:
	_begin()
	_field.pickups.restore([[8, 0, 10, 20], [77, 0, 1, 1]])
	equal([_field.pickups.drops.size(), _field.pickups.balls().size()], [1, 1], "and what nobody knows is left out")
	_end()


func test_the_map() -> void:
	_begin()
	var map: MiniMap = _field.hud.map
	map.mode = MiniMap.Mode.SMALL
	map.size = Vector2(84, 60)
	map.look_around()
	check(map.knows(Vector2i.ZERO) and not map.knows(Vector2i(40, 0)), "what has been seen")
	equal(map.balls.size(), _field.round_data.treasures, "every ball")
	equal(map.place_for(map.middle), Vector2(42, 30), "the leader in the middle")
	equal(map.place_for(map.middle + Vector2(160, 0)), Vector2(52, 30), "ten cells beside it")
	equal(map.place_for(map.middle - Vector2(9000, 0)).x, 5.0, "far away: at the edge")
	_end()


func test_a_rare_one_leaves_a_ball() -> void:
	_begin()
	_field.attacks.slots.clear()
	_field.visits.rare_from = 5.0
	_field.waves.time = 5.0
	_steps(0.1)
	var rare: Enemy = _field.swarm.rare()
	check(rare != null and rare.species.shiny, "it is shiny")
	check(rare._glow != null and rare._glow.visible and rare._picture.material == Walker._SHINY, "everybody can see that")
	rare.flash()
	rare.fade_flash(1.0)
	check(rare._picture.material == Walker._SHINY, "also after a hit")
	var usual: Enemy = _field.swarm._let_in(SpeciesData.of(19), _field.player.position, WaveDirector.Order.new())
	check(usual._glow == null and usual._picture.material == null, "the others do not shine")
	usual.appear(SpeciesData.of(19, true), usual.position, WaveDirector.Order.new())
	usual.appear(SpeciesData.of(19), usual.position, WaveDirector.Order.new())
	check(not usual._glow.visible and usual._picture.material == null, "nor whoever takes the place of a shiny one")
	check(rare.max_hp > rare.species.max_hp * 5, "and strong: %d" % rare.max_hp)
	_field.swarm.hurt(rare, 3, Vector2.ZERO)
	var again: Enemy = _again().swarm.rare()
	equal([again.species.number, again.species.shiny, again.hp], [rare.species.number, true, rare.hp], "also after a break")
	_field.swarm._replace(rare, _field.player, _field.view())
	check(rare.is_rare and rare.hp < rare.max_hp, "it follows with its wounds")
	_field.swarm.hurt(rare, 9999999, Vector2.ZERO)
	check(_field.pickups.has(Pickups.Kind.BALL), "the ball")
	equal(_field.so_far().shinies.size(), 1, "it counts as a shiny one")
	_end()


func test_cards_can_be_drawn_again_and_locked() -> void:
	_begin()
	_offer()
	var before: Array = _subjects(_field)
	_field.hand.redraw()
	check(_subjects(_field) != before, "other cards")
	equal(_field.hand.redraws, _field.round_data.redraws - 1, "one less")
	before = _subjects(_field)
	_field.hand.lock(1)
	var after: Array = _subjects(_field)
	equal([after[0], after[2]], [before[0], before[2]], "the others stay")
	check(after[1] != before[1], "that one is gone")
	var again: Battlefield = _again()
	equal(_subjects(again), after, "the same cards after a break")
	equal([again.hand.redraws, again.hand.locks, again.hand.locked], [_field.hand.redraws, _field.hand.locks, _field.hand.locked], "and what is left")
	for i: int in 60:
		_field.hand.redraws = 1
		_field.hand.redraw()
		check(not before[1] in _subjects(_field), "it never comes again")
	_field.hand.redraws = 0
	before = _subjects(_field)
	_field.hand.redraw()
	equal(_subjects(_field), before, "not without end")
	_field.hand.choose(0)
	equal(_field.state, Battlefield.State.RUNNING, "and it goes on")
	_end()


func test_cursed_items_have_a_price() -> void:
	var sheet: StatSheet = StatSheet.new(SpeciesData.leader(4), 40)
	var health: int = sheet.max_hp()
	var orb: StatUpgrade = load("res://data/items/toxic_orb.tres")
	var attack: float = sheet.attack(MoveRecord.Category.SPECIAL)
	sheet.add(orb)
	near(sheet.max_hp(), health * 0.5, "half of the health", 1.0)
	near(sheet.attack(MoveRecord.Category.SPECIAL), attack * 2.0, "twice the damage", 1.0)
	equal(Card.for_item(orb, 1).tag(), "VERFLUCHT", "the card says so")


func _offer() -> void:
	while not _field.round_data.gives_card(_field.progress.level):
		_field.progress.level += 1
	_field.sheet.level = _field.progress.level
	_field.hand.offer()


func _subjects(field: Battlefield) -> Array:
	return field.hand.cards.map(func(card: Card) -> String: return card.subject())


func _copy_of(collection: Collection) -> Collection:
	var copy: Collection = Collection.new()
	copy.restore(_through_json(collection.to_table()))
	return copy


func _through_json(data: Dictionary) -> Dictionary:
	return JSON.parse_string(JSON.stringify(data)) as Dictionary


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
	check(field.resume(_through_json(run)), "it can go on")
	return field


func _to_boss() -> void:
	_field.attacks.slots.clear()
	_field.waves.time = 239.95
	_steps(0.3)


func _steps(seconds: float) -> void:
	for i: int in maxi(1, roundi(seconds / _TICK)):
		if _field.state == Battlefield.State.CHOOSING:
			_field.hand.choose(0)
		_field.player.hp = _field.player.max_hp
		_field._physics_process(_TICK)


func _until_cards() -> void:
	for i: int in 60:
		if _field.state == Battlefield.State.RUNNING:
			_field._physics_process(_TICK)


func _end() -> void:
	tree.root.remove_child(_screen)
	_screen.free()
