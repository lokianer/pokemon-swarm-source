extends TestCase
## What the items do.

var _data: RoundData = load("res://data/round.tres")


func test_every_item_is_complete() -> void:
	var titles: Dictionary[String, bool] = {}
	var types: Dictionary[PokeType.Kind, bool] = {}
	for item: StatUpgrade in _data.upgrades:
		check(item.title != "" and item.text != "" and item.icon != null and item.amount != 0.0, item.resource_path)
		titles[item.title] = true
		if item.stat == StatUpgrade.Stat.TYPE:
			types[item.type] = true
	equal(titles.size(), _data.upgrades.size(), "every name once")
	equal(types.size(), 18, "one for every type")
	check(_data.upgrades.size() >= 35, "%d items" % _data.upgrades.size())


func test_what_makes_an_attack_stronger() -> void:
	var ember: AttackData = AttackBook.for_move(SpeciesBook.move("ember"))
	var scratch: AttackData = AttackBook.for_move(SpeciesBook.move("scratch"))
	var sheet: StatSheet = StatSheet.new(SpeciesData.leader(4), 5)
	near(sheet.boost(ember, 1.0), 1.0, "without anything")
	sheet.add(_item("Holzkohle"))
	near(sheet.boost(ember, 1.0), 1.0 + _item("Holzkohle").amount, "Holzkohle for Glut")
	near(sheet.boost(scratch, 1.0), 1.0, "but not for Kratzer")
	sheet.add(_item("Muskelband"))
	near(sheet.boost(scratch, 1.0), 1.0 + _item("Muskelband").amount, "Muskelband for what touches")
	sheet.add(_item("Expertengurt"))
	near(sheet.boost(ember, 2.0), 1.0 + _item("Holzkohle").amount + _item("Expertengurt").amount, "Expertengurt when it is very effective")
	near(sheet.boost(ember, 1.0), 1.0 + _item("Holzkohle").amount, "and only then")


func test_two_sides_of_an_item() -> void:
	var sheet: StatSheet = StatSheet.new(SpeciesData.leader(4), 5)
	var attack: float = sheet.attack()
	var health: int = sheet.max_hp()
	sheet.add(_item("Leben-Orb"))
	check(sheet.attack() > attack * 1.15, "more attack")
	check(sheet.max_hp() < health, "less health")


func test_evolith_helps_only_who_can_still_evolve() -> void:
	var sheet: StatSheet = StatSheet.new(SpeciesData.leader(4), 5)
	var defense: float = sheet.defense()
	sheet.add(_item("Evolith"))
	near(sheet.defense(), defense, "nothing without another stage")
	sheet.is_young = true
	check(sheet.defense() > defense * 1.15, "but with one")


func test_volltreffer_and_flinkklaue() -> void:
	var usual: int = _damage_with("")
	check(_damage_with("Scope-Linse") > usual * 1.15, "Scope-Linse")
	check(_damage_with("Flinkklaue") > usual * 1.1, "Flinkklaue")


func test_seegesang_heals_with_every_hit() -> void:
	var test: AttackField = AttackField.new(tree)
	test.learn("ember", 3)
	for i: int in 3:
		test.field.sheet.add(_item("Seegesang"))
	test.field.player.hp = 20
	test.add(30)
	test.gather(200)
	test.field.player.max_hp = 1000
	test.run(1800)
	check(test.field.player.hp > 21, "%d of 20" % test.field.player.hp)
	test.close()


## Damage in the thousands heals no more than a little.
func test_damage_heals_only_so_much() -> void:
	var test: AttackField = AttackField.new(tree)
	test.learn("ember", 5)
	for i: int in 3:
		test.field.sheet.add(_item("Seegesang"))
	test.field.sheet.power = 500.0
	test.field.player.max_hp = 1000
	test.field.player.hp = 20
	test.add(60, 100000.0)
	test.gather(200)
	test.run(600)
	var healed: int = test.field.player.hp - 20
	check(healed > 20 and healed <= 220, "%d in ten seconds, 200 are allowed" % healed)
	test.close()


func test_ueberreste_heal_all_the_time() -> void:
	var test: AttackField = AttackField.new(tree)
	for i: int in 3:
		test.field.sheet.add(_item("Überreste"))
	test.field.set_move(Vector2.RIGHT)
	test.field.player.hp = 10
	test.field.player.protect(100.0)
	for i: int in 600:
		test.field._physics_process(AttackField.TICK)
	near(test.field.player.hp, 10.0 + 10.0 * 0.0015 * test.field.player.max_hp, "after ten seconds", 1.1)
	test.close()


func test_beulenhelm_hurts_who_touches() -> void:
	var test: AttackField = AttackField.new(tree)
	test.field.set_move(Vector2.RIGHT)
	test.field._physics_process(AttackField.TICK)
	test.field.sheet.add(_item("Beulenhelm"))
	test.add(1, 500.0)
	var enemy: Enemy = test.swarm.enemies[-1]
	enemy.position = test.field.player.position
	var before: int = enemy.hp
	test.swarm.touched.emit(enemy)
	check(enemy.hp < before, "it hurts itself")
	test.close()


func test_fokusgurt_and_gluecks_ei() -> void:
	var test: AttackField = AttackField.new(tree)
	var before: int = test.field.second_winds
	test.field.take_item(_item("Fokusgurt"))
	equal(test.field.second_winds, before + 1, "gets up once more")
	var points: Array[int] = []
	for i: int in 2:
		var other: AttackField = AttackField.new(tree)
		if i == 1:
			other.field.take_item(_item("Glücks-Ei"))
		for i_point: int in 25:
			other.field.finds.collect(Pickups.Kind.EXPERIENCE, 1)
		points.append(other.field.progress.level * 1000 + other.field.progress.points)
		other.close()
	check(points[1] > points[0], "learns faster: %s" % [points])
	test.close()


func test_choice_items_and_little_health() -> void:
	var ember: AttackData = AttackBook.for_move(SpeciesBook.move("ember"))
	var scratch: AttackData = AttackBook.for_move(SpeciesBook.move("scratch"))
	var sheet: StatSheet = StatSheet.new(SpeciesData.leader(4), 5)
	sheet.add(_item("Wahlbrille"))
	near(sheet.boost(ember, 1.0), 1.6, "special ones are stronger")
	near(sheet.boost(scratch, 1.0), 0.6, "physical ones weaker")
	sheet = StatSheet.new(SpeciesData.leader(4), 5)
	sheet.add(_item("Lydzibeere"))
	near(sheet.boost(ember, 1.0), 1.0, "nothing with full health")
	sheet.health = 0.29
	near(sheet.boost(ember, 1.0), 1.4, "more with little")


func test_items_that_change_an_attack() -> void:
	var slot: AttackSlot = AttackSlot.new(AttackBook.for_key("fire_spin"))
	var usual: AttackLevel = slot.values()
	slot.change(0.2, 0.5, 1)
	near(slot.values().size, usual.size * 1.2, "larger")
	near(slot.values().time, usual.time * 1.5, "longer on the ground")
	equal(slot.values().count, usual.count + int(usual.count > 1), "one more only if there are several")
	near(slot.attack.levels[0].size, usual.size, "the attack itself stays as it is")
	slot.level = 5
	slot.change(0.2, 0.0, 1)
	near(slot.values().power, slot.attack.levels[4].power, "follows the level")
	slot.change(0.0, 0.0, 0)
	equal(slot.values(), slot.attack.levels[4], "as before without items")
	var test: AttackField = AttackField.new(tree)
	var learned: AttackSlot = test.learn("ember")
	test.field.take_item(_item("Großlinse"))
	test.step()
	near(learned.values().size, learned.attack.levels[0].size * 1.15, "in the fight")
	near(learned.large(), 1.15, "its pictures are larger too")
	test.close()


func test_items_that_wait_for_a_hit() -> void:
	var test: AttackField = AttackField.new(tree)
	var field: Battlefield = test.field
	field.set_move(Vector2.RIGHT)
	field._physics_process(AttackField.TICK)
	var hit: DamageRules.Hit = DamageRules.Hit.new()
	hit.amount = 4
	hit.effectiveness = 1.0
	field.take_item(_item("Luftballon"))
	var full: int = field.player.hp
	field.hurt_player(hit)
	equal(field.player.hp, full, "the balloon takes it")
	check(field.player.is_safe(), "and a moment is won")
	field.hurt_player(hit)
	equal(field.player.hp, full - 4, "the next one hurts")
	field.held.step(30.0)
	field.hurt_player(hit, true)
	equal(field.player.hp, full - 8, "a small one goes past it")
	field.hurt_player(hit)
	equal(field.player.hp, full - 8, "there is a new one after a while")
	field.take_item(_item("Offensivweste"))
	field.hurt_player(hit)
	equal(field.player.hp, full - 11, "less from afar")
	field.hurt_player(hit, false, true)
	equal(field.player.hp, full - 15, "but not from a touch")
	test.close()


func test_items_that_throw_back() -> void:
	for title: String in ["Rauchball", "Rote Karte"]:
		var test: AttackField = AttackField.new(tree)
		var field: Battlefield = test.field
		field.set_move(Vector2.RIGHT)
		field._physics_process(AttackField.TICK)
		field.take_item(_item(title))
		test.add(1, 500.0)
		var enemy: Enemy = test.swarm.enemies[-1]
		enemy.position = field.player.position + Vector2(8, 0)
		test.swarm.touched.emit(enemy)
		check(enemy.push.x > 100.0, "%s: %s" % [title, enemy.push])
		enemy.push = Vector2.ZERO
		field.player._safe = 0.0
		test.swarm.touched.emit(enemy)
		equal(enemy.push, Vector2.ZERO, title + " has to wait")
		test.close()


func test_what_heals_and_what_hurts_by_itself() -> void:
	var test: AttackField = AttackField.new(tree)
	var field: Battlefield = test.field
	field.take_item(_item("Tsitrubeere"))
	field.player.hp = 1
	field.held.step(0.1)
	equal(field.player.hp, 1 + ceili(field.player.max_hp * 0.25), "an emergency")
	field.player.hp = 1
	field.held.step(0.1)
	equal(field.player.hp, 1, "only once")
	field.held.arrive()
	field.held.step(0.1)
	check(field.player.hp > 1, "and again in the next arena")
	field.take_item(_item("Heiß-Orb"))
	field.player.hp = field.player.max_hp
	for i: int in 60:
		field.held.step(1.0)
	near(field.player.hp, field.player.max_hp * 0.85, "a minute of the orb", 1.1)
	for i: int in 900:
		field.held.step(1.0)
	check(field.player.hp >= 1, "nobody dies of it")
	test.close()
	var poisonous: StatSheet = StatSheet.of(SpeciesBook.record(23), 5)
	poisonous.add(_item("Giftschleim"))
	check(poisonous.healing() > 0.0 and poisonous.wounds() == 0.0, "Rettan likes it")
	var other: StatSheet = StatSheet.of(SpeciesBook.record(4), 5)
	other.add(_item("Giftschleim"))
	check(other.healing() == 0.0 and other.wounds() > 0.0, "Glumanda does not")


func test_items_for_others() -> void:
	var test: AttackField = AttackField.new(tree)
	var field: Battlefield = test.field
	field.helpers.add(25, field.player, 5)
	var slot: AttackSlot = field.attacks.guests[0]
	var before: float = slot.sheet.force_of(slot.attack, 1)
	var left: int = field._treasures.hidden.size()
	field.take_item(_item("EP-Teiler"))
	field.take_item(_item("Münzamulett"))
	near(slot.sheet.force_of(slot.attack, 1), before * 1.25, "the helper is stronger", before * 0.02)
	field.helpers.add(1, field.player, 5)
	near(field.attacks.guests[1].sheet.power, 1.25, "and so is the next one")
	equal(field._treasures.hidden.size(), left + 2, "two more treasures")
	test.close()


func test_only_what_is_of_use() -> void:
	var sheet: StatSheet = StatSheet.new(SpeciesData.leader(4), 5)
	var at: CardDeck.Situation = CardDeck.Situation.new(_data, sheet)
	at.slots.append(AttackSlot.new(AttackBook.for_key("scratch")))
	at.has_treasures = false
	for title: String in ["Schneeball", "Scharfklaue", "Griffklaue", "EP-Teiler", "Münzamulett", "Giftschleim", "Wahlbrille"]:
		check(not CardDeck._is_of_use(_item(title), at), title + " is of no use")
	at.slots.append(AttackSlot.new(AttackBook.for_key("ice_beam")))
	at.slots.append(AttackSlot.new(AttackBook.for_key("fire_spin")))
	at.has_treasures = true
	sheet.add(_item("Scope-Linse"))
	for title: String in ["Schneeball", "Scharfklaue", "Griffklaue", "Münzamulett", "Wahlbrille"]:
		check(CardDeck._is_of_use(_item(title), at), title + " helps")


func test_more_damage_to_who_is_frozen() -> void:
	var test: AttackField = AttackField.new(tree)
	var slot: AttackSlot = test.learn("ember")
	test.add(1, 5000.0)
	var enemy: Enemy = test.swarm.enemies[-1]
	test.step()
	for i: int in 2:
		test.field.take_item(_item("Schneeball"))
	var done: Array[int] = []
	for is_cold: bool in [false, true]:
		if is_cold:
			test.attacks.ailments.afflict(MoveExtra.Kind.FREEZE, enemy, 1, null)
		var before: int = enemy.hp
		for i: int in 50:
			test.attacks.strike(enemy, slot, Vector2.ZERO)
		done.append(before - enemy.hp)
	near(float(done[1]) / done[0], 1.6, "two levels", 0.05)
	enemy.pace(100.0)
	check(not enemy.is_frozen(), "it thaws")
	test.close()


func test_the_ground_and_a_saved_round() -> void:
	var test: AttackField = AttackField.new(tree)
	var field: Battlefield = test.field
	field.take_item(_item("Luftballon"))
	check(field.held.catches() and not field.held.catches(), "used up")
	field.held._is_eaten = true
	var table: Dictionary = JSON.parse_string(JSON.stringify(field.held.to_table()))
	field.held = HeldItems.new(field)
	field.held.restore(table)
	check(field.held._is_eaten and not field.held.catches(), "remembered")
	for is_shod: bool in [false, true]:
		if is_shod:
			field.take_item(_item("Plateauschuhe"))
		var trace: BossTraces.Trace = BossTraces.Trace.new()
		trace.type = PokeType.Kind.FIRE
		trace.look = TypeLook.of(trace.type)
		trace.hit = DamageRules.Hit.new()
		trace.hit.amount = 2
		trace.at = field.player.position
		trace.time = BossRules.values().trace_warning
		field.traces.traces.assign([trace])
		field.traces._pause = 0.0
		field.player._safe = 0.0
		var before: int = field.player.hp
		field.traces.step(0.01)
		equal(field.player.hp, before if is_shod else before - 2, "shoes: %s" % is_shod)
	test.close()


func _damage_with(title: String) -> int:
	var test: AttackField = AttackField.new(tree)
	test.learn("ember", 1)
	if title != "":
		for i: int in _item(title).most_levels:
			test.field.sheet.add(_item(title))
	test.add(40)
	test.gather(300)
	test.reset()
	test.run(1500)
	var damage: int = roundi(test.damage)
	test.close()
	return damage


func _item(title: String) -> StatUpgrade:
	for item: StatUpgrade in _data.upgrades:
		if item.title == title:
			return item
	check(false, "there is no " + title)
	return null
