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
	check(healed > 20 and healed <= 45, "%d in ten seconds, 40 are allowed" % healed)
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
	near(test.field.player.hp, 10.0 + 10.0 * 0.0009 * test.field.player.max_hp, "after ten seconds", 1.1)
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
