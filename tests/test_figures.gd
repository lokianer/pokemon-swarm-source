extends TestCase
## The numbers that say how strong something is are the ones that count on the field.


func test_the_damage_that_is_told_is_the_damage_that_is_done() -> void:
	var sheet: StatSheet = StatSheet.new(SpeciesData.leader(6), 40)
	var flame: AttackData = AttackBook.for_move(SpeciesBook.move("flamethrower"))
	var before: float = sheet.damage_of(flame, 1)
	near(before, flame.levels[0].power * sheet.attack(StatSheet.SPECIAL) / SpeciesRules.values().value(70) * AttackBook.rules().own_type, "against somebody usual", 0.01)
	sheet.level = 50
	check(sheet.damage_of(flame, 1) > before, "a higher level does more damage")
	var charcoal: StatUpgrade = load("res://data/items/charcoal.tres")
	near(sheet.with(charcoal).damage_of(flame, 1), sheet.damage_of(flame, 1) * 1.2, "an item counts", 0.01)
	equal(sheet.level_of(charcoal), 0, "and is only tried on")
	equal(Figures.hit(sheet, AttackSlot.new(flame)), "%d pro Treffer, alle %s s" % [roundi(sheet.damage_of(flame, 1)), LocalText.decimal(flame.levels[0].cooldown)], "words")


## Every level of every attack is worth it, and the number says so.
func test_the_number_rises_with_every_level() -> void:
	var sheet: StatSheet = StatSheet.new(SpeciesData.leader(6), 40)
	for key: String in SpeciesBook.move_keys():
		var attack: AttackData = AttackBook.for_move(SpeciesBook.move(key))
		for level: int in range(2, attack.levels.size() + 1):
			near(sheet.force_of(attack, level) / sheet.force_of(attack, level - 1), 1.5, attack.title, 0.001)


func test_cards_say_before_and_after() -> void:
	var sheet: StatSheet = StatSheet.new(SpeciesData.leader(6), 40)
	var card: Card = Card.for_item(load("res://data/items/hp_up.tres") as StatUpgrade, 1)
	card.sheet = sheet
	check(card.text().begins_with("KP %d statt %d." % [sheet.with(card.item).max_hp(), sheet.max_hp()]), card.text())
	card = Card.for_item(load("res://data/items/leftovers.tres") as StatUpgrade, 1)
	card.sheet = sheet
	equal(card.text(), "Heilt %d KP pro Minute." % roundi(sheet.max_hp() * 0.018), "healing")
	var slot: AttackSlot = AttackSlot.new(AttackBook.for_move(SpeciesBook.move("flamethrower")))
	card = Card.for_attack(slot.attack, 2, slot)
	card.sheet = sheet
	var now: float = sheet.force_of(slot.attack, 1)
	check(card.text().begins_with("%d Schaden/s statt %d." % [roundi(now * 1.5), roundi(now)]), card.text())
	card = Card.for_item(load("res://data/items/protein.tres") as StatUpgrade, 1)
	card.sheet = sheet
	card.slots = [slot]
	check(card.text().begins_with("%d Schaden/s statt %d." % [roundi(now * 1.1), roundi(now)]), card.text())


func test_healing_can_be_seen() -> void:
	var test: AttackField = AttackField.new(tree)
	test.field.player.hp = 10
	var told: Array[int] = []
	test.field.player.mended.connect(told.append)
	for i: int in 180:
		test.field.player.mend(0.05)
		test.field.player.step(1.0 / 60.0, 0.0, test.field.world)
	equal(test.field.player.hp, 19, "nine points")
	check(told.size() <= 3 and told.size() >= 2, "at most once a second: %s" % [told])
	test.close()
