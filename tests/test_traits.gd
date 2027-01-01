extends TestCase
## Natures and abilities: everybody has an ability, natures come with friendship, and both change the values as they say.


func test_every_family_has_one_ability() -> void:
	var without: Array[String] = []
	for number: int in range(1, SpeciesBook.count() + 1):
		var record: SpeciesRecord = SpeciesBook.record(number)
		var ability: AbilityBook.Ability = AbilityBook.of(number)
		if ability == null or ability.text() == "" or "%s" in ability.text() or "%d" in ability.text():
			without.append(record.title)
		elif ability != AbilityBook.of(record.first_stage().number):
			without.append(record.title + " is not like its family")
	equal(without, [] as Array[String], "nobody is left out")
	equal([25, 26, 4, 94, 133].map(func(number: int) -> String: return AbilityBook.of(number).title), ["Statik", "Statik", "Großbrand", "Schwebe", "Anpassung"], "as in the games")


func test_abilities_change_the_values() -> void:
	var ember: AttackData = AttackBook.for_move(SpeciesBook.move("ember"))
	var fire: StatSheet = _sheet(4)
	near(fire.boost(ember, 1.0), 1.0, "not while it is healthy", 0.001)
	fire.health = 0.3
	near(fire.boost(ember, 1.0), 1.3, "below a third", 0.001)
	near(fire.with(load("res://data/items/iron.tres") as StatUpgrade).boost(ember, 1.0), 1.3, "a copy knows it too", 0.001)
	var ghost: StatSheet = _sheet(92)
	equal([ghost.harm_from(PokeType.Kind.GROUND), ghost.harm_from(PokeType.Kind.FIRE)], [0.5, 1.0], "ground does less")
	var none: StatSheet = StatSheet.new(SpeciesData.leader(4), 5)
	equal([none.boost(ember, 1.0), none.harm_from(PokeType.Kind.FIRE), none.extras(), none.berries(), none.against_bosses()], [1.0, 1.0, 1.0, 1.0, 1.0], "nothing without one")
	var angry: StatSheet = _sheet(4)
	angry.ability = AbilityBook.Ability.new("moxie", AbilityBook._DATA["moxie"] as Array)
	angry.defeated = 99999
	near(angry.boost(ember, 1.0), 1.15, "it does not grow for ever", 0.001)


func test_a_nature_moves_two_values() -> void:
	var usual: StatSheet = StatSheet.new(SpeciesData.leader(4), 5)
	for key: String in NatureBook._DATA:
		var sheet: StatSheet = StatSheet.new(SpeciesData.leader(4), 5)
		sheet.nature = NatureBook.find(key)
		check(sheet.nature.better != sheet.nature.worse, key)
		var product: float = 1.0
		for share: float in [sheet.attack() / usual.attack(), sheet.attack(StatSheet.SPECIAL) / usual.attack(StatSheet.SPECIAL), sheet.defense() / usual.defense(), sheet.defense(StatSheet.SPECIAL) / usual.defense(StatSheet.SPECIAL), sheet.speed() / usual.speed()]:
			product *= share
		near(product, 0.99, "%s: one up, one down" % key, 0.001)
	var brave: NatureBook.Nature = NatureBook.find("brave")
	equal([brave.title, brave.text()], ["Mutig", "Angriff +10 %, Tempo -10 %"], "in words")


func test_natures_come_with_friendship() -> void:
	var profile: Profile = _with_rounds(0)
	equal([profile.natures(4).size(), profile.entry(4).nature, profile.setup_for(4, &"").nature], [0, "", ""], "neutral at the beginning")
	profile.choose_nature(4, "brave")
	equal(profile.entry(4).nature, "", "it does not have that one")
	var few: PackedStringArray = _with_rounds(3).natures(4)
	profile = _with_rounds(15)
	var all: PackedStringArray = profile.natures(4)
	equal([few.size(), all.size(), all.slice(0, 8)], [8, 20, few], "four for each heart, in the end all of them, and the first ones stay")
	profile.choose_nature(4, all[3])
	equal(profile.setup_for(4, &"").nature, all[3], "chosen")
	var again: Profile = Profile.new(JSON.parse_string(JSON.stringify(profile.to_table())) as Dictionary)
	equal([again.entry(4).nature, again.natures(4)], [all[3], all], "saved")
	var setup: RoundSetup = RoundMemory.setup_from(JSON.parse_string(JSON.stringify(RoundMemory.of_setup(again.setup_for(4, &"")))) as Dictionary, again.setup_for(4, &"").stage)
	equal(setup.nature, all[3], "also in a round that was put aside")
	again.choose_nature(4, "")
	equal(again.setup_for(4, &"").nature, "", "and back to neutral")


func test_the_page_shows_all_of_them() -> void:
	var profile: Profile = _with_rounds(3)
	var flow: MenuFlow = MenuFlow.new(profile)
	profile.changed.connect(flow.refresh)
	flow.open(SpeciesPage.new(4))
	flow.choose_entry(&"nature")
	var page: NaturePage = flow.page() as NaturePage
	equal(page.list.entries.size(), 21, "twenty and neutral")
	var all: PackedStringArray = profile.all_natures(4)
	flow.choose_entry(StringName(all[7]))
	equal(profile.entry(4).nature, all[7], "the second heart brought it")
	flow.choose_entry(StringName(all[8]))
	equal([profile.entry(4).nature, page.look(StringName(all[8])).is_pale], [all[7], true], "the next one takes a third heart")
	flow.choose_entry(NaturePage.NEUTRAL)
	equal(profile.entry(4).nature, "", "and back to neutral")


func _sheet(number: int) -> StatSheet:
	var sheet: StatSheet = StatSheet.new(SpeciesData.leader(number), 5)
	sheet.ability = AbilityBook.of(number)
	return sheet


func _with_rounds(rounds: int) -> Profile:
	return Profile.new({ "luck": 7, "collection": { "pokemon": [{ "number": 4, "origin": "first", "rounds": rounds }] } })
