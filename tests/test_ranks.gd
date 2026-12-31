extends TestCase
## Ranks of attacks and what they bring, and the stars of the Prestige.

const _READY: Array[int] = [90000, 90, 9, 5, 9, 9]


func _profile(damage: Dictionary[String, float]) -> Profile:
	var profile: Profile = Profile.new({ "luck": 7 })
	profile.choose_first(4)
	profile.numbers.damage_by_move = damage
	return profile


func test_ranks() -> void:
	var found: Array[int] = []
	for damage: float in [0.0, 999_999.0, 1_000_000.0, 5_000_000.0, 9_999_999.0, 10_000_000.0, 1e12]:
		found.append(MoveMastery.rank_of(damage))
	equal(found, [0, 0, 1, 2, 2, 3, 3] as Array[int], "bronze, silver, gold")
	equal([MoveMastery.goal_after(0.0), MoveMastery.goal_after(1e6), MoveMastery.goal_after(1e7)], [1e6, 5e6, 0.0], "what comes next")


func test_a_round_knows_what_was_earned() -> void:
	var profile: Profile = _profile({ "ember": 1e7, "scratch": 5e6, "tackle": 1e6, "gone": 1e9 })
	var setup: RoundSetup = profile.setup_for(4, &"")
	equal(Array(setup.second_colours).filter(SpeciesBook.has_move), ["ember", "scratch"], "from silver on")
	equal(setup.perks.get("ember"), MoveMastery.Perk.LARGER, "gold")
	check(not setup.perks.has("scratch") and not setup.perks.has("tackle"), "only gold")
	profile.switch_move_colour("ember")
	profile.switch_move_perk("ember")
	var again: Profile = Profile.new(JSON.parse_string(JSON.stringify(profile.to_table())) as Dictionary)
	setup = again.setup_for(4, &"")
	equal(["ember" in setup.second_colours, setup.perks.get("ember")], [false, MoveMastery.Perk.SOONER], "chosen and saved")
	var kept: RoundSetup = RoundMemory.setup_from(JSON.parse_string(JSON.stringify(RoundMemory.of_setup(setup))) as Dictionary, setup.stage)
	equal([Array(kept.second_colours), kept.perks], [["scratch"], { "ember": MoveMastery.Perk.SOONER } as Dictionary[String, int]], "kept with a round")


func test_the_bonus_works() -> void:
	var field: AttackField = AttackField.new(tree)
	var slot: AttackSlot = field.learn("ember")
	field.add(5)
	field.step()
	var size: float = slot.values().size
	var pause: float = field.field.sheet.pause_of(slot.attack, 1)
	field.field.sheet.perks = { "ember": MoveMastery.Perk.LARGER }
	field.step()
	near(slot.values().size, size * 1.05, "larger")
	field.field.sheet.perks = { "ember": MoveMastery.Perk.SOONER }
	field.step()
	near(slot.values().size, size, "as before")
	near(field.field.sheet.pause_of(slot.attack, 1), pause * 0.95, "sooner")
	slot.wait = 0.0
	field.add(5)
	field.step()
	near(slot.wait, slot.values().cooldown * 0.95, "and really so", 0.02)
	field.close()


func test_every_attack_has_a_second_colour() -> void:
	for key: String in SpeciesBook.move_keys():
		var attack: AttackData = AttackBook.for_move(SpeciesBook.move(key))
		if attack.move == null:
			continue
		var usual: TypeLook = TypeLook.of_attack(attack)
		var second: TypeLook = TypeLook.second_of(attack)
		if second.fly.count() != usual.fly.count() or second.fly.texture.region != usual.fly.texture.region or second.fly.texture.atlas == usual.fly.texture.atlas or second.main == usual.main:
			check(false, "%s in its second colour" % key)
			return
	check(true, "all of them")


func test_a_new_rank_is_told() -> void:
	var profile: Profile = _profile({ "ember": 999_000.0, "scratch": 100.0 })
	var result: RoundResult = RoundResult.new()
	result.leader_stages = [4]
	result.defeated = 1
	result.level = 10
	result.damage_by_move = { "ember": 2000.0, "scratch": 50.0 }
	equal(profile.finish_round(result).ranks, { "ember": MoveMastery.Rank.BRONZE } as Dictionary[String, int], "bronze")
	equal(profile.finish_round(result).ranks.size(), 0, "only once")


func test_prestige() -> void:
	var profile: Profile = _profile({})
	var entry: DexEntry = profile.entry(4)
	check(not profile.take_star(4), "nothing done yet")
	entry.deeds = Deeds.from_list(_READY)
	entry.rounds = 5
	entry.note_level(99)
	check(profile.is_mastered(4) and not profile.take_star(4), "the level is missing")
	entry.note_level(100)
	check(profile.take_star(4), "now")
	equal([entry.stars, profile.is_mastered(4), entry.rounds, entry.best_level], [1, false, 5, 100], "a star for the frame, and nothing else is lost")
	equal(Mastery.finished(entry).size(), 0, "the tasks begin anew")
	equal(Mastery.goal(Mastery.Task.ROUNDS, 1), 6, "and are harder")
	equal(profile.setup_for(4, &"").stars, 1, "for the round")
	entry.deeds = Deeds.from_list(_READY)
	entry.rounds = 13
	check(profile.is_mastered(4) and not profile.take_star(4), "level 100 once more")
	var again: Profile = Profile.new(JSON.parse_string(JSON.stringify(profile.to_table())) as Dictionary)
	equal([again.entry(4).stars, again.entry(4).level_since_star(), again.is_mastered(4)], [1, 0, true], "saved")
	entry.stars = Prestige.MOST - 2
	equal(Mastery.goal(Mastery.Task.ROUNDS, entry.stars), 9, "but not without end")
	for i: int in 4:
		entry.deeds = Deeds.from_list(_READY)
		entry.rounds += 40
		entry.note_level(100)
		profile.take_star(4)
	equal(entry.stars, Prestige.MOST, "no more than that")
	check(TitleBook.is_earned(&"most_stars", profile) and TitleBook.is_earned(&"prestige", profile) and TitleBook.is_earned(&"stars", profile), "titles for it")


func test_stars_make_stronger() -> void:
	var fields: Array[Vector2] = []
	for stars: int in [0, 9, 10, 100]:
		var setup: RoundSetup = Setups.round_of(3)
		setup.stars = stars
		var field: Battlefield = (load("res://src/battlefield/battlefield.tscn") as PackedScene).instantiate()
		tree.root.add_child(field)
		field.begin(setup)
		fields.append(Vector2(field.sheet.sturdy, field.sheet.trained))
		equal(field.player.is_radiant, stars >= 10, "it glitters from ten on")
		field.free()
	near(fields[3].x - fields[0].x, 1.0, "health")
	near(fields[3].y - fields[0].y, 1.0, "attack")


func test_the_pages() -> void:
	var profile: Profile = _profile({ "ember": 1e7, "scratch": 3.0 })
	var flow: MenuFlow = MenuFlow.new(profile)
	flow.open_main()
	for entry: StringName in [&"more", &"moves", &"ember", &"colour", &"perk"]:
		flow.choose_entry(entry)
	equal([profile.mastery.has_second_colour("ember"), profile.mastery.perk_of("ember")], [false, MoveMastery.Perk.SOONER], "both can be chosen")
	flow.back()
	flow.choose_entry(&"scratch")
	flow.choose_entry(&"colour")
	check(profile.mastery.has_second_colour("scratch"), "not yet for this one")
	flow.close_all()
	var entry: DexEntry = profile.entry(4)
	entry.deeds = Deeds.from_list(_READY)
	entry.rounds = 5
	entry.note_level(100)
	flow.open_main()
	flow.open(SpeciesPage.new(4))
	flow.choose_entry(&"mastery")
	equal(entry.stars, 0, "it asks first")
	flow.choose_entry(&"take")
	equal(entry.stars, 1, "then it takes it")
	flow.close_all()
