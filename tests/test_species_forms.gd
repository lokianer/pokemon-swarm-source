extends TestCase
## Mega stones and the other forms that a Pokémon can take during a round.

const _TICK: float = 1.0 / 60.0

var _screens: Array[SubViewport] = []


func test_all_of_them_are_complete() -> void:
	equal(SpeciesForm.all().filter(func(form: SpeciesForm) -> bool: return not form.lasting).size(), 50, "mega and primal forms")
	equal(SpeciesForm.all().size(), 85, "all")
	for form: SpeciesForm in SpeciesForm.all():
		var usual: SpeciesRecord = SpeciesBook.record(form.number)
		check(form.record.number == form.number and form.record.is_form and not usual.is_form, "%s belongs to %s" % [form.key, usual.title])
		check(HeroBook.picture(form.hero) != HeroBook.picture(form.number) and HeroBook.picture(form.hero, true) != null, "%s has a big picture" % form.key)
		for shiny: bool in [false, true]:
			check(SpeciesData.leader_as(form, shiny).sheet.get_width() == form.record.side * 6 and SpeciesData.leader_as(form, shiny).number == form.number, "%s walks" % form.key)
		check(usual.evolutions.is_empty(), "%s does not evolve any further" % usual.title)
		if not form.lasting:
			check(form.record.total() > usual.total(), "%s is stronger" % form.key)
	var mega: SpeciesForm = SpeciesForm.find("charizard_mega_x")
	equal([mega.title, mega.record.types, SpeciesBook.record(6).types], ["Mega-Glurak X", [PokeType.Kind.FIRE, PokeType.Kind.DRAGON], [PokeType.Kind.FIRE, PokeType.Kind.FLYING]], "Glurak")


func test_when_the_card_comes() -> void:
	var data: RoundData = load("res://data/round.tres")
	equal([_offers(data, 492, 30, false, false), _offers(data, 492, 10, false, false), _offers(data, 492, 30, true, false), _offers(data, 492, 30, false, true), _offers(data, 25, 30, false, false)],
		[true, false, false, false, false], "late enough, once, and only who has one")
	check(not _offers(data, 6, 30, false, false), "a mega form never comes as a card")


func test_a_mega_form_needs_its_stone() -> void:
	var field: Battlefield = _field(6)
	field.sheet.level = 10
	check(not field.shape.can_find_stone(), "too early")
	field.sheet.level = 30
	_play(field, 200.0)
	equal(field.sheet.species.form, null, "nothing happens without the stone")
	var found: Dictionary[String, bool] = {}
	for i: int in 30:
		field.pickups.clear()
		field.shape.leave_stone(field.player.position + Vector2(200, 0))
		equal(_stones(field).size(), 1, "one of the two")
		found[_stones(field)[0]] = true
	equal(found.size(), 2, "chance decides which one")
	check(not field.shape.can_find_stone(), "no other one as long as it lies there")
	for i: int in 400:
		field.pickups.leave(field.player.position + Vector2(300, 0), Pickups.Kind.EXPERIENCE, 1)
	equal(_stones(field).size(), 1, "it is not pushed away")
	var again: Battlefield = _resumed(JSON.parse_string(JSON.stringify(field.remember())))
	equal(_stones(again), _stones(field), "a saved round knows it")
	var stone: Pickups.Drop = field.pickups.drops.filter(func(drop: Pickups.Drop) -> bool: return drop.kind == Pickups.Kind.STONE)[0]
	var form: SpeciesForm = SpeciesForm.all()[stone.value]
	field.player.position = stone.at
	for i: int in 30:
		field.pickups.step(_TICK, field.player.position, 40.0, field.view())
	equal(field.sheet.species.form, form, "picked up, and there it is")
	equal([field.sheet.items.size(), field.carried().size()], [0, 1], "it takes no place from the items")
	check(not field.shape.can_find_stone(), "no second one")
	_end()


## Rare, but not a legend.
func test_a_stone_is_rare() -> void:
	var field: Battlefield = _field(6)
	field.sheet.level = 40
	var stones: int = 0
	for i: int in 40000:
		field.finds.leave(field.player.position + Vector2(200, 0))
		stones += _stones(field).size()
		if not _stones(field).is_empty():
			field.pickups.clear()
	check(stones >= 10 and stones <= 42, "%d stones from 40000 enemies" % stones)
	_end()


func test_nobody_else_finds_a_stone() -> void:
	for number: int in [4, 25, 492]:
		var field: Battlefield = _field(number)
		field.sheet.level = 30
		check(not field.shape.can_find_stone(), "none for %s" % SpeciesBook.record(number).title)
	_end()


func test_every_stone_has_a_name_and_a_picture() -> void:
	var titles: Dictionary[String, bool] = {}
	for form: SpeciesForm in SpeciesForm.all():
		equal(form.stone == null, form.lasting, "%s and its stone" % form.key)
		if form.stone:
			check(not titles.has(form.stone.title) and Say.is_known(form.stone.title), form.stone.title)
			titles[form.stone.title] = true
			check(not (form.stone.icon as AtlasTexture).get_image().is_invisible(), "%s can be seen" % form.stone.title)


func test_a_mega_form_comes_and_goes() -> void:
	var field: Battlefield = _field(6)
	var usual: float = field.sheet.attack(MoveRecord.Category.PHYSICAL)
	_take(field, "charizard_mega_x")
	equal([field.sheet.species.form.key, field.sheet.species.types[1], field.sheet.species.number], ["charizard_mega_x", PokeType.Kind.DRAGON, 6], "at once")
	check(field.sheet.attack(MoveRecord.Category.PHYSICAL) > usual * 1.25, "much stronger")
	equal(field.so_far().leader_stages, [6] as Array[int], "it is still a Glurak")
	_play(field, field.round_data.mega_time + 0.1)
	equal(field.sheet.species.form, null, "back again")
	near(field.sheet.attack(MoveRecord.Category.PHYSICAL), usual, "as strong as before")
	_play(field, field.round_data.mega_pause + 0.1)
	check(field.sheet.species.form != null, "and once more")
	var saved: Dictionary = JSON.parse_string(JSON.stringify(field.remember()))
	var again: Battlefield = _resumed(saved)
	equal([again.sheet.species.form.key, again.sheet.power, again.sheet.max_hp()], [field.sheet.species.form.key, field.sheet.power, field.sheet.max_hp()], "a saved round knows it")
	near(again.shape.clock, field.shape.clock, "and how long it has lasted")
	_end()


func test_other_forms_stay() -> void:
	var field: Battlefield = _field(492)
	_take(field, "shaymin_sky")
	_play(field, 100.0)
	equal(field.sheet.species.form.key, "shaymin_sky", "until the end")
	check(AttackBook.learnable(field.sheet.record, 30).has(AttackBook.for_move(SpeciesBook.move("air_slash"))), "with the attack that belongs to it")
	_end()


func test_groudon_awakens() -> void:
	var field: Battlefield = _field(6)
	field.stage.boss = 383
	field.stage.boss_is_legend = true
	field.stage.boss_fights = 1
	field.waves.restore({"stage": 0})
	field.fight.start(field.view())
	var boss: Boss = field.swarm.boss
	boss.is_met = true
	field.fight.step(_TICK)
	equal(boss.species.form, null, "not yet")
	boss.wound(roundi(boss.max_hp * 0.4))
	field.fight.step(_TICK)
	equal(boss.species.form.key, "groudon_primal", "now")
	equal(boss.species.number, 383, "still Groudon")
	_end()


func test_bosses_take_their_mega_form() -> void:
	for stage: int in [1, 2] as Array[int]:
		var field: Battlefield = _field(25)
		field.stage.boss = 6
		field.stage.boss_is_legend = false
		field.stage.boss_fights = 1
		field.waves.restore({"stage": stage})
		field.fight.start(field.view())
		var boss: Boss = field.swarm.boss
		var most: int = boss.max_hp
		boss.wound(roundi(most * 0.6))
		field.fight.step(_TICK)
		equal(boss.species.form, null, "not yet")
		boss.wound(roundi(most * 0.45))
		field.fight.step(_TICK)
		equal(boss.species.form != null, stage == 2, "only from the third stage on")
		equal([boss.max_hp, boss.species.number], [most, 6], "still the same one")
		if boss.species.form:
			check(boss.species.form.key.begins_with("charizard_mega"), boss.species.form.key)
			equal(field.fight.to_table(boss)["form"], boss.species.form.key, "a saved round knows it")
		_end()
	var luck: RandomNumberGenerator = RandomNumberGenerator.new()
	luck.seed = 5
	var megas: int = 0
	for i: int in 200:
		megas += int(RoundMode.with_mega([6, 59], 2, luck) == [6])
	check(megas > 70 and megas < 130, "every second time: %d of 200" % megas)
	equal(RoundMode.with_mega([6, 59], 1, luck), [6, 59], "not before")
	equal(RoundMode.with_mega([59], 9, luck), [59], "nobody has one")


func _offers(data: RoundData, number: int, level: int, is_young: bool, has_form: bool) -> bool:
	var at: CardDeck.Situation = CardDeck.Situation.new(data, StatSheet.new(SpeciesData.leader(number), level))
	at.slots.append(AttackSlot.new(AttackBook.first_for(at.sheet.record)))
	at.sheet.is_young = is_young
	at.has_form = has_form
	return not CardDeck._forms(at).is_empty()


func _stones(field: Battlefield) -> Array[String]:
	var found: Array[String] = []
	for drop: Pickups.Drop in field.pickups.drops:
		if drop.kind == Pickups.Kind.STONE:
			found.append(SpeciesForm.all()[drop.value].stone.title)
	return found


func _take(field: Battlefield, key: String) -> void:
	if not SpeciesForm.find(key).lasting:
		field.pickups.collected.emit(Pickups.Kind.STONE, SpeciesForm.all().find(SpeciesForm.find(key)))
		return
	field.state = Battlefield.State.CHOOSING
	field.hand.cards = [Card.for_form(SpeciesForm.find(key))]
	field.hand.choose(0)


## Nobody comes and nobody is hurt, only the time goes by.
func _play(field: Battlefield, seconds: float) -> void:
	for i: int in roundi(seconds / 0.1):
		field.shape.step(0.1)


func _field(number: int) -> Battlefield:
	var field: Battlefield = _new_field()
	var setup: RoundSetup = Setups.round_of(101)
	setup.leader = number
	field.begin(setup)
	field.set_move(Vector2.RIGHT)
	return field


func _resumed(saved: Dictionary) -> Battlefield:
	var field: Battlefield = _new_field()
	check(field.resume(saved), "it goes on")
	return field


func _new_field() -> Battlefield:
	var screen: SubViewport = SubViewport.new()
	screen.size = Vector2i(480, 270)
	tree.root.add_child(screen)
	_screens.append(screen)
	var field: Battlefield = (load("res://src/battlefield/battlefield.tscn") as PackedScene).instantiate()
	field.set_physics_process(false)
	screen.add_child(field)
	return field


func _end() -> void:
	for screen: SubViewport in _screens:
		screen.free()
	_screens.clear()
