extends TestCase
## Two complete items become one.

var _data: RoundData = load("res://data/round.tres")


func test_every_recipe_is_complete() -> void:
	var titles: Dictionary[String, bool] = {}
	check(_data.fusions.size() >= 20, "%d recipes" % _data.fusions.size())
	for fused: StatUpgrade in _data.fusions:
		check(fused.is_fused() and fused.text != "" and fused.icon != null and fused.amount != 0.0 and fused.most_levels == 1, fused.resource_path)
		check(fused.first in _data.upgrades and fused.second in _data.upgrades and fused.first != fused.second, "%s has two parts that are on cards" % fused.title)
		check(not fused in _data.upgrades, "%s is no ordinary item" % fused.title)
		titles[fused.title] = true
	for item: StatUpgrade in _data.upgrades:
		titles[item.title] = true
	equal(titles.size(), _data.fusions.size() + _data.upgrades.size(), "every name once")


func test_it_counts_both_parts_and_its_own() -> void:
	var fire: StatSheet = _sheet_with(_fused("heat_rock"))
	var ember: AttackData = AttackBook.for_move(SpeciesBook.move("ember"))
	var apart: StatSheet = _parts_of(_fused("heat_rock"))
	near(fire.boost(ember, 1.0), apart.boost(ember, 1.0), "as strong as both")
	near(fire.bonus(StatUpgrade.Stat.WOUND), 0.0, "without the loss of health")
	check(apart.bonus(StatUpgrade.Stat.WOUND) > 0.0, "that the orb alone has")
	near(_sheet_with(_fused("float_stone")).bonus(StatUpgrade.Stat.DEFENSE), 0.0, "no loss of defense")
	near(_sheet_with(_fused("macho_brace")).bonus(StatUpgrade.Stat.SPEED), 0.0, "nobody is slower")
	near(_sheet_with(_fused("adamant_orb")).bonus(StatUpgrade.Stat.MAX_HP), 0.0, "no loss of health")
	for stat: StatUpgrade.Stat in [StatUpgrade.Stat.BALLOON, StatUpgrade.Stat.SMOKE, StatUpgrade.Stat.THROW]:
		var key: String = "utility_umbrella" if stat == StatUpgrade.Stat.BALLOON else "eject_button"
		near(_sheet_with(_fused(key)).bonus(stat), _parts_of(_fused(key)).bonus(stat) * 0.5, "half the pause")


func test_the_card_comes_when_both_are_complete() -> void:
	var fused: StatUpgrade = _fused("soothe_bell")
	var at: CardDeck.Situation = CardDeck.Situation.new(_data, StatSheet.new(SpeciesData.leader(4), 20))
	at.sheet.items[fused.first] = fused.first.most_levels
	at.sheet.items[fused.second] = fused.second.most_levels - 1
	equal(CardDeck._item_fusions(at).size(), 0, "one level is missing")
	at.sheet.items[fused.second] += 1
	var cards: Array[Card] = CardDeck._item_fusions(at)
	equal(cards.size(), 1, "now it is there")
	equal([cards[0].item, cards[0].tag()], [fused, Say.text("VERSCHMELZEN")], "and says what it does")
	at.sheet.fuse(fused)
	equal(at.sheet.items.keys(), [fused], "a place is free")
	check(at.sheet.holds(fused.first) and at.sheet.holds(fused.second), "it still holds both")
	equal(CardDeck._item_fusions(at).size(), 0, "and it comes once")


func test_healing_beyond_the_health_becomes_a_shield() -> void:
	var test: AttackField = AttackField.new(tree)
	var field: Battlefield = test.field
	field.sheet.fuse(_fused("soothe_bell"))
	field.player.set_max_hp(field.sheet.max_hp())
	field.held.step(0.1)
	field.player.heal(field.player.max_hp * 2)
	equal(field.player.hp, field.player.max_hp, "full")
	near(field.player.shield, field.player.most_shield, "and the shield as well")
	field.player.hurt(1, true)
	equal(field.player.hp, field.player.max_hp, "the shield takes it")
	var kept: Dictionary = field.held.to_table()
	near(kept["shield"] as float, field.player.shield, "and it is saved")
	test.close()


func _fused(key: String) -> StatUpgrade:
	return load("res://data/items/fused/%s.tres" % key) as StatUpgrade


func _sheet_with(fused: StatUpgrade) -> StatSheet:
	var sheet: StatSheet = StatSheet.new(SpeciesData.leader(4), 20)
	sheet.fuse(fused)
	return sheet


func _parts_of(fused: StatUpgrade) -> StatSheet:
	var sheet: StatSheet = StatSheet.new(SpeciesData.leader(4), 20)
	sheet.items[fused.first] = fused.first.most_levels
	sheet.items[fused.second] = fused.second.most_levels
	return sheet


func test_a_fused_item_is_a_little_stronger_than_its_parts() -> void:
	for key: String in ["razor_fang", "sticky_barb", "cell_battery", "reaper_cloth", "lucky_punch"]:
		var fused: StatUpgrade = _fused(key)
		var apart: float = _damage_with([fused.first, fused.second] as Array[StatUpgrade])
		var together: float = _damage_with([fused] as Array[StatUpgrade])
		print("        %s: %.0f %% of its parts" % [fused.title, 100.0 * together / apart])
		check(together > apart * 0.9 and together < apart * 2.0, "%s: %.2f" % [fused.title, together / apart])


func _damage_with(items: Array[StatUpgrade]) -> float:
	var test: AttackField = AttackField.new(tree)
	test.learn("ember", 3)
	for item: StatUpgrade in items:
		test.field.sheet.items[item] = item.most_levels
	test.add(40)
	test.gather(300)
	test.reset()
	test.run(900)
	var damage: float = test.damage
	test.close()
	return damage


func test_whoever_is_defeated_takes_others_with_it() -> void:
	var left: Array[int] = []
	for is_cloth: bool in [false, true]:
		var test: AttackField = AttackField.new(tree)
		test.learn("ember", 5)
		if is_cloth:
			test.field.sheet.fuse(_fused("reaper_cloth"))
			check(test.field.sheet.bonus(StatUpgrade.Stat.BLAST) > 0.0, "it bursts")
		else:
			for part: StatUpgrade in [_fused("reaper_cloth").first, _fused("reaper_cloth").second]:
				test.field.sheet.items[part] = part.most_levels
		test.add(40, 2.0)
		test.gather(300)
		test.run(300)
		left.append(test.swarm.enemies.size())
		test.close()
	print("        left of 40: %d, and %d with the cloth" % left)
	check(left[1] < left[0], "fewer are left")


func test_a_round_goes_on_with_it() -> void:
	var test: AttackField = AttackField.new(tree)
	test.learn("ember", 1)
	test.field.sheet.fuse(_fused("soothe_bell"))
	var run: Dictionary = JSON.parse_string(JSON.stringify(test.field.remember()))
	test.close()
	test = AttackField.new(tree)
	check(test.field.resume(run), "it can go on")
	equal(test.field.sheet.items.keys(), [_fused("soothe_bell")], "the same item")
	test.close()
