extends TestCase
## TMs: who can learn what, what happens when one is picked up, and the names of fused attacks and of swarms.

var _screen: SubViewport


func test_the_lists() -> void:
	for i: int in MachineBook.moves().size():
		check((MachineBook.at(i) == null) == (not SpeciesBook.has_move(MachineBook.moves()[i])), "only attacks this game has")
	check("flamethrower" in MachineBook.of(SpeciesBook.record(4)) and not "surf" in MachineBook.of(SpeciesBook.record(4)), "Glumanda learns fire, not water")
	equal(MachineBook.of(SpeciesBook.record(132)).size(), MachineBook.moves().filter(SpeciesBook.has_move).size(), "Ditto learns all of them")
	equal(MachineBook.of(SpeciesBook.record(129)), ["hydro_pump"] as Array[String], "Karpador only water")
	for number: int in range(SpeciesBook.last_of(SpeciesBook.GENERATIONS) + 1, SpeciesBook.count() + 1):
		check(not MachineBook.of(SpeciesBook.record(number)).is_empty(), "%s has a list of its own" % SpeciesBook.record(number).key)
	for type: PokeType.Kind in PokeType.Kind.values():
		check(MachineBook.picture(type) != null, "a picture for each type")


func test_a_free_place_is_used() -> void:
	var field: Battlefield = _new_field(4)
	_pick_up(field, "flamethrower")
	equal(_kinds(field), [Card.Kind.MACHINE, Card.Kind.DECLINE], "the question")
	field.hand.choose(0)
	equal(field.state, Battlefield.State.RUNNING, "it goes on")
	equal([field.attacks.slots.size(), field.attacks.slots[1].attack.key, field.attacks.slots[1].level], [2, "flamethrower", 1], "learned")
	check("flamethrower" in field.so_far().learned[4], "and noted")
	_screen.free()


func test_another_attack_goes() -> void:
	var field: Battlefield = _new_field(4)
	_fill(field)
	_pick_up(field, "flamethrower")
	field.hand.choose(0)
	equal(_kinds(field), [Card.Kind.FORGET, Card.Kind.FORGET, Card.Kind.FORGET, Card.Kind.FORGET], "which one")
	equal(field.hand.cards[2].attack.key, field.attacks.slots[2].attack.key, "in their order")
	check(not field.hand.can_change(), "neither drawn again nor locked")
	field.hand.choose(2)
	equal([field.attacks.slots.size(), field.attacks.slots[2].attack.key, field.attacks.slots[2].level], [4, "flamethrower", 1], "it begins at the first rank")
	equal(field.attacks.slots[1].level, 3, "the others stay")
	equal(field.state, Battlefield.State.RUNNING, "it goes on")
	_screen.free()


## The same with a new attack from the cards of a level: the player says which one goes.
func test_a_fifth_attack_asks_as_well() -> void:
	var field: Battlefield = _new_field(4)
	_fill(field)
	var cards: Array[Card] = [Card.for_item(field.round_data.upgrades[0], 1), Card.for_attack(AttackBook.for_key("flamethrower"), 1)]
	field.sheet.level = 60
	field.progress.level = 60
	field.hand._show(cards)
	field.hand.choose(1)
	equal(_kinds(field), [Card.Kind.FORGET, Card.Kind.FORGET, Card.Kind.FORGET, Card.Kind.FORGET], "which one")
	equal(field.attacks.slots.size(), 4, "nothing is lost yet")
	var run: Dictionary = JSON.parse_string(JSON.stringify(field.remember()))
	field.hand.choose(3)
	equal([field.attacks.slots.size(), field.attacks.slots[3].attack.key, field.attacks.slots[3].level], [4, "flamethrower", 1], "it begins at the first rank")
	check("flamethrower" in field.so_far().learned[4], "and noted")
	equal(field.state, Battlefield.State.RUNNING, "it goes on")
	_screen.free()
	field = _new_field(4)
	check(field.resume(run), "a round that was put aside at the question")
	equal(field.hand.cards.map(func(card: Card) -> String: return card.subject()), cards.map(func(card: Card) -> String: return card.subject()), "shows the cards before it again")
	_screen.free()


## When only new attacks are left the player can keep the old ones, and is not asked about these again.
func test_nobody_has_to_learn() -> void:
	var field: Battlefield = _new_field(4)
	_fill(field)
	var before: Array = field.attacks.slots.duplicate()
	field.hand._show([Card.for_attack(AttackBook.for_key("flamethrower"), 1), Card.for_attack(AttackBook.for_key("inferno"), 1)] as Array[Card])
	equal(_kinds(field), [Card.Kind.NEW_ATTACK, Card.Kind.NEW_ATTACK, Card.Kind.DECLINE], "one more choice")
	field.hand.lock(2)
	equal(field.hand.cards.size(), 3, "which cannot be locked")
	field.hand.choose(2)
	equal([field.attacks.slots, field.state], [before, Battlefield.State.RUNNING], "nothing has changed")
	check("flamethrower" in field.hand.locked and "inferno" in field.hand.locked, "no more of them")
	_screen.free()


## Whoever sees what it costs can still take another card, and the TM asks again as well.
func test_the_player_can_think_again() -> void:
	var field: Battlefield = _new_field(4)
	_fill(field)
	field.sheet.level = 60
	field.progress.level = 60
	field.hand._show([Card.for_item(field.round_data.upgrades[0], 1), Card.for_attack(AttackBook.for_key("flamethrower"), 1)] as Array[Card])
	var before: Array = _subjects(field)
	field.hand.choose(1)
	check(field.hand.step_back(), "back")
	equal([_subjects(field), field.hand.can_change()], [before, true], "to the same cards")
	field.hand.choose(1)
	field.hand.step_back()
	field.hand.choose(0)
	equal([field.sheet.items.size(), field.attacks.slots.size(), field.state], [1, 4, Battlefield.State.RUNNING], "and another one is taken")
	check(not field.attacks.slots.any(func(slot: AttackSlot) -> bool: return slot.attack.key == "flamethrower"), "nothing was learned")
	_pick_up(field, "flamethrower")
	check(not field.hand.step_back(), "a question with a no has no other way")
	field.hand.choose(0)
	field.hand.step_back()
	equal(_kinds(field), [Card.Kind.MACHINE, Card.Kind.DECLINE], "the TM asks from its beginning")
	field.hand.choose(1)
	equal([field.state, field.hand.step_back()], [Battlefield.State.RUNNING, false], "and it goes on")
	_screen.free()


func test_no_card_at_all() -> void:
	var field: Battlefield = _new_field(4)
	field.hand._show([Card.for_item(field.round_data.upgrades[0], 1), Card.for_item(field.round_data.upgrades[1], 1)] as Array[Card])
	var before: Array = _subjects(field)
	field.hand.step_back()
	equal(_kinds(field), [Card.Kind.BACK, Card.Kind.SKIP], "it asks first")
	var run: Dictionary = JSON.parse_string(JSON.stringify(field.remember()))
	field.hand.redraw()
	field.hand.lock(0)
	equal([field.hand.redraws, field.hand.locks], [field.round_data.redraws, field.round_data.locks], "nothing to draw or to lock here")
	field.hand.choose(0)
	equal(_subjects(field), before, "the same cards")
	field.hand.step_back()
	field.hand.step_back()
	equal(_subjects(field), before, "also with the button")
	field.hand.step_back()
	field.hand.choose(1)
	equal([field.state, field.sheet.items.size(), field.attacks.slots.size()], [Battlefield.State.RUNNING, 0, 1], "it goes on without one")
	equal(field.hand.locked, [] as Array[String], "and they can come again")
	_screen.free()
	field = _new_field(4)
	check(field.resume(run), "a round that was put aside at the question")
	equal(_subjects(field), before, "shows the cards again")
	_screen.free()


func test_no() -> void:
	var field: Battlefield = _new_field(4)
	_fill(field)
	var before: Array = field.attacks.slots.duplicate()
	_pick_up(field, "flamethrower")
	field.hand.choose(1)
	equal(field.attacks.slots, before, "nothing has changed")
	equal([field.state, field.hand.machine], [Battlefield.State.RUNNING, null], "it goes on")
	_screen.free()


func test_a_saved_round_keeps_the_question() -> void:
	var field: Battlefield = _new_field(4)
	_fill(field)
	field.pickups.leave(field.player.position + Vector2(90, 0), Pickups.Kind.MACHINE, MachineBook.moves().find("dig"))
	field.finds.collect(Pickups.Kind.MACHINE, MachineBook.moves().find("flamethrower"))
	field.finds.ask_about_machine()
	field.hand.choose(0)
	var run: Dictionary = JSON.parse_string(JSON.stringify(field.remember()))
	_screen.free()
	field = _new_field(4)
	check(field.resume(run), "it goes on")
	equal(_kinds(field), [Card.Kind.MACHINE, Card.Kind.DECLINE], "with the question from its beginning")
	equal(field.hand.cards[0].attack.key, "flamethrower", "about the same attack")
	check(field.pickups.drops.any(func(drop: Pickups.Drop) -> bool: return drop.kind == Pickups.Kind.MACHINE and MachineBook.moves()[drop.value] == "dig"), "the other one still lies there")
	_screen.free()


## A TM for somebody else, or for an attack that is known by now, becomes another one.
func test_it_always_fits() -> void:
	var field: Battlefield = _new_field(4)
	for key: String in ["surf", field.attacks.slots[0].attack.key]:
		if key in MachineBook.moves():
			field.finds.collect(Pickups.Kind.MACHINE, MachineBook.moves().find(key))
			check(field.finds.machine != key and field.finds.machine in MachineBook.of(field.sheet.record), "%s instead of %s" % [field.finds.machine, key])
	for i: int in 50:
		var key: String = MachineBook.pick(field.sheet, field.attacks.slots, field.dice)
		check(key in MachineBook.of(field.sheet.record) and not field.attacks.slots.any(func(slot: AttackSlot) -> bool: return key in slot.attack.keys()), "%s is new" % key)
	field.sheet.species = SpeciesData.leader(202)
	equal(MachineBook.pick(field.sheet, field.attacks.slots, field.dice), "", "Woingenau learns nothing")
	_screen.free()


## One or two in the three stages of a journey.
func test_they_are_rare() -> void:
	var data: RoundData = load("res://data/round.tres")
	var beaten: float = 0.0
	for minute: int in 17:
		beaten += data.enemies_per_second(minute) * 60.0
	var found: float = beaten * data.machine_chance
	check(found > 0.8 and found < 2.5, "%.1f in 17 minutes" % found)


func test_the_cards_fit() -> void:
	for is_english: bool in [false, true]:
		Say.is_english = is_english
		for size: Vector2 in [Vector2(310, 270), Vector2(270, 276), Vector2(230, 270)]:
			var plan: PanelPlan = PanelPlan.new(size)
			plan.divide(4)
			check(plan.rows.size() == 4 and plan.rows[3].end.y <= size.y, "four rows on %s" % size)
			var sheet: StatSheet = StatSheet.new(SpeciesData.leader(4), 60)
			for key: String in MachineBook.of(SpeciesBook.record(132)):
				var offered: AttackData = AttackBook.for_move(SpeciesBook.move(key))
				var three: PanelPlan = PanelPlan.new(size)
				var slot: AttackSlot = AttackSlot.new(AttackBook.for_move(SpeciesBook.move("dynamic_punch")))
				slot.level = 5
				for card: Card in [Card.for_machine(offered), Card.for_declining(offered), Card.for_forgetting(AttackSlot.new(offered), slot.attack), Card.for_forgetting(slot, offered), Card.for_going_back(), Card.for_skipping()]:
					card.sheet = sheet
					card.slots = [slot, slot, slot, slot]
					var words: CardWords = CardWords.new(card, plan if card.kind == Card.Kind.FORGET else three)
					check(words.fits() and not words.has_gaps(), "%s on %s: %s %s" % [words.title, size, words.tag, words.lines])
	Say.is_english = false


func test_fused_attacks_have_names() -> void:
	var seen: Dictionary[String, bool] = {}
	for first: PokeType.Kind in PokeType.Kind.values():
		for second: PokeType.Kind in PokeType.Kind.values():
			equal(FusionBook.title(first, second), FusionBook.title(second, first), "whichever comes first")
			for font: FontFile in [Lettering.MEDIUM, Lettering.SMALL, Lettering.FINE, Lettering.TEXT]:
				check(not Lettering.has_gaps(font, FusionBook.title(first, second)) and not Lettering.has_gaps(font, FusionBook.title(first, second).to_upper()), "%s can be written" % FusionBook.title(first, second))
			seen[FusionBook.title(first, second)] = true
	equal(seen.size(), 171, "one for each pair")
	var fused: AttackData = AttackBook.for_key("ember+water_gun")
	equal(fused.title, "Dampfkessel", "in the round")
	for key: String in SpeciesBook.move_keys():
		check(not seen.has(SpeciesBook.move(key).title), "%s is an attack of the games" % SpeciesBook.move(key).title)


## The effect of the show comes on top of those of the two attacks, however rarely they have one.
func test_shows_have_an_effect_of_their_own() -> void:
	for pair: String in FusionShow.all():
		var show: FusionShow = FusionShow.all()[pair]
		check(show.extra.chance >= 0.1 and show.extra.chance <= 0.6, "%s: how often" % pair)
		check(FormBench.fused(pair).text.ends_with(Say.text(MoveExtra.TEXTS[show.extra.kind])), "%s says so" % pair)
	var bench: FormBench = FormBench.new(tree.root, 25, 60)
	bench.gather(190)
	var plain: AttackData = AttackBook.fuse(AttackBook.for_key("surf"), AttackBook.for_key("aqua_tail"))
	check(plain.parts.all(func(part: AttackData) -> bool: return part.move.extras.is_empty()), "neither of the two does more")
	bench.learn(plain, 5)
	var slowed: int = 0
	for i: int in 200:
		bench.step()
		for enemy: Enemy in bench.field.swarm.enemies:
			slowed += 1 if enemy.alive and enemy.slowed > 0.0 else 0
	check(slowed > 0, "two attacks without an effect slow somebody down")
	bench.free_all()


## Their pictures are spread over several sheets, each one small enough for a phone, and come back after they were forgotten.
func test_pictures_of_the_shows() -> void:
	for file: String in ResourceLoader.list_directory("res://assets/effects/fusions"):
		if file.ends_with(".png"):
			var sheet: Texture2D = load("res://assets/effects/fusions/" + file)
			check(maxi(sheet.get_width(), sheet.get_height()) <= 4096, "%s is small enough" % file)
	for pair: String in FusionShow.all():
		EffectBook.prepare_fusion(pair)
	var before: EffectPicture = EffectBook.fusion("cut")
	EffectBook.forget_fusions()
	check(EffectBook.fusion("cut") != before, "it was forgotten")
	equal(EffectBook.fusion("cut").count(), before.count(), "and is the same again")


## Each of them has values, pictures, an icon and a motion, hits somebody and is over at some time.
## In four tests, so that they can run at the same time.
func test_shows_of_fused_attacks() -> void:
	_check_shows(0)


func test_shows_of_fused_attacks_2() -> void:
	_check_shows(1)


func test_shows_of_fused_attacks_3() -> void:
	_check_shows(2)


func test_shows_of_fused_attacks_4() -> void:
	_check_shows(3)


func _check_shows(quarter: int) -> void:
	var pairs: Array = FusionShow.all().keys()
	for number: int in range(quarter, pairs.size(), 4):
		var pair: String = pairs[number]
		var show: FusionShow = FusionShow.all()[pair]
		var attack: AttackData = FormBench.fused(pair)
		check(attack.show == show and attack.form == show.form, "%s has its show" % pair)
		equal(FusionBook.pair(attack.parts[0].type, attack.parts[1].type), pair, "the pair is written in the right order")
		equal(FusionShow.of(attack.parts[1].type, attack.parts[0].type), show, "whichever comes first")
		check(attack.icon != null and maxi(attack.icon.get_width(), attack.icon.get_height()) <= 50, "%s has an icon that fits" % pair)
		var bench: FormBench = FormBench.new(tree.root, 25, 60)
		bench.gather(190)
		bench.learn(attack, 5)
		var before: int = _health(bench)
		var most: int = 0
		for i: int in floori(show.cooldown * 60.0) - 3:
			bench.step()
			most = maxi(most, bench.field.attacks.on_the_way())
		check(most == 1, "%s is alone" % pair)
		check(_health(bench) < before, "%s hits" % pair)
		equal(bench.field.attacks.on_the_way(), 0, "%s is over before it comes again" % pair)
		bench.free_all()


func _health(bench: FormBench) -> int:
	var sum: int = 0
	for enemy: Enemy in bench.field.swarm.enemies:
		sum += enemy.hp
	return sum


## Vulpix has no level to evolve at, so at a high wild level only Vulnona comes.
func test_a_swarm_is_called_by_who_comes() -> void:
	var field: Battlefield = _new_field(4)
	equal(field.visits.swarm_text(37, 8, 13), "Schwarm: Vulpix!", "early")
	equal(field.visits.swarm_text(37, 24, 29), "Schwarm: Vulpix und Vulnona!", "in between")
	equal(field.visits.swarm_text(37, 40, 45), "Schwarm: Vulnona!", "late")
	equal(field.visits.swarm_text(133, 50, 55), "Schwarm: Familie von Evoli!", "too many to name")
	for level: int in [5, 20, 28, 40]:
		for family: int in [1, 37, 133, 265, 10]:
			var named: Array[int] = field.swarm.wildlife.members_between(family, level - field.round_data.level_spread, level + field.round_data.level_spread)
			for i: int in 20:
				check(field.swarm.wildlife.one_of(family, level).number in named, "whoever comes is named")
	_screen.free()


func _subjects(field: Battlefield) -> Array:
	return field.hand.cards.map(func(card: Card) -> String: return card.subject())


func _kinds(field: Battlefield) -> Array:
	return field.hand.cards.map(func(card: Card) -> Card.Kind: return card.kind)


func _pick_up(field: Battlefield, key: String) -> void:
	field.pickups.leave(field.player.position, Pickups.Kind.MACHINE, MachineBook.moves().find(key))
	for i: int in 30:
		if field.state == Battlefield.State.RUNNING:
			field._physics_process(1.0 / 60.0)
	equal(field.state, Battlefield.State.CHOOSING, "the round waits")


## Four attacks at rank three.
func _fill(field: Battlefield) -> void:
	field.attacks.slots.clear()
	for key: String in ["ember", "scratch", "metal_claw", "dragon_breath"]:
		field.attacks.learn(AttackBook.for_move(SpeciesBook.move(key)), 3)


func _new_field(leader: int) -> Battlefield:
	_screen = SubViewport.new()
	_screen.size = Vector2i(480, 270)
	tree.root.add_child(_screen)
	var field: Battlefield = (load("res://src/battlefield/battlefield.tscn") as PackedScene).instantiate()
	field.set_physics_process(false)
	_screen.add_child(field)
	var setup: RoundSetup = Setups.round_of(101)
	setup.leader = leader
	field.begin(setup)
	field.set_move(Vector2.RIGHT)
	field.enter(Battlefield.State.RUNNING)
	return field
