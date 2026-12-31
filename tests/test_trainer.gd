extends TestCase
## The trainer of the player: dressing up for coins, titles, and where both can be seen.

const HEAD: TrainerBook.Part = TrainerBook.Part.HEAD


func test_buying() -> void:
	var profile: Profile = Profiles.evenings()
	profile.purse.restore({ "coins": 150 })
	check(profile.dress(HEAD, &"cap_red"), "enough coins")
	equal([profile.trainer.worn(HEAD), profile.purse.coins], [&"cap_red", 50], "it is worn and paid")
	check(not profile.dress(HEAD, &"crown"), "too dear")
	equal([profile.trainer.worn(HEAD), profile.purse.coins, profile.trainer.owns(HEAD, &"crown")], [&"cap_red", 50, false], "nothing has changed")
	check(profile.dress(HEAD, TrainerBook.NONE) and profile.dress(HEAD, &"cap_red"), "off and on again")
	equal(profile.purse.coins, 50, "bought once")
	check(not profile.dress(TrainerBook.Part.FIGURE, &"rs_brendan"), "one with a name is never for nothing")
	check(profile.dress(TrainerBook.Part.FIGURE, &"rocker") and profile.dress(TrainerBook.Part.HAIR, &"blue"), "figures and colours")
	equal(profile.purse.coins, 50, "the first figure and colours cost nothing")
	check(not profile.dress(TrainerBook.Part.FIGURE, &"boy") and profile.trainer.worn(TrainerBook.Part.FIGURE) == &"rocker", "every other figure does")
	profile.purse.add(500)
	check(profile.dress(TrainerBook.Part.FIGURE, &"boy") and profile.dress(TrainerBook.Part.FIGURE, &"rocker"), "and both are there then")
	equal([profile.purse.coins, profile.trainer.count_things()], [50, 1], "paid once")
	check(not profile.dress(HEAD, &"scarf_red") and not profile.dress(HEAD, &"nonsense"), "only what belongs there")


func test_saving() -> void:
	var profile: Profile = Profiles.evenings()
	profile.purse.add(5000)
	profile.dress(HEAD, &"crown")
	profile.dress(HEAD, &"beanie")
	profile.dress(TrainerBook.Part.SKIN, &"dark")
	var again: TrainerLook = Profile.new(JSON.parse_string(JSON.stringify(profile.to_table())) as Dictionary).trainer
	equal(again.key(), profile.trainer.key(), "it looks the same")
	check(again.owns(HEAD, &"crown") and not again.owns(HEAD, &"top_hat"), "and still owns what was bought")
	var broken: TrainerLook = TrainerLook.new()
	broken.restore({ "bought": [3, "from_the_future"], "head": "crown", "face": 7, "figure": "nobody" })
	equal(broken.key(), TrainerLook.new().key(), "nonsense and things that were not paid are left out")
	check("from_the_future" in (broken.to_table()["bought"] as Array), "a newer version keeps its things")


func test_every_picture() -> void:
	for part: TrainerBook.Part in TrainerBook.Part.values():
		for id: StringName in TrainerBook.ids(part):
			if id == TrainerBook.usual(part):
				continue
			var plain: TrainerLook = TrainerLook.new() if part == TrainerBook.Part.FIGURE else TrainerLook.new().trying(TrainerBook.Part.FIGURE, &"rs_may")
			var views: Array = [0, 1, 2] # some things are only to be seen from behind
			check(TrainerPicture.paint(plain.trying(part, id), views).get_data() != TrainerPicture.paint(plain, views).get_data(), "%s can be seen" % id)
	for figure: StringName in TrainerBook.FIGURES:
		var picture: HeroPicture = TrainerPicture.hero(TrainerLook.new().trying(TrainerBook.Part.FIGURE, figure))
		equal(picture.get_size(), Vector2(128, 64), "%s: like a Pokémon" % figure)
		check(picture.body.end.y <= 64.0 and picture.body.size.y > 30.0, "%s stands" % figure)


## The head of a hairstyle fits on every body, and takes its skin.
func test_hairstyles() -> void:
	for figure: StringName in TrainerBook.FIGURES:
		var plain: TrainerLook = TrainerLook.new().trying(TrainerBook.Part.FIGURE, figure)
		var bald: Image = TrainerPicture.paint(plain.trying(TrainerBook.Part.STYLE, &"style_bald"), range(TrainerPicture.FRAMES))
		for frame: int in TrainerPicture.FRAMES:
			var used: Rect2i = bald.get_region(Rect2i(frame * 32, 0, 32, 32)).get_used_rect()
			check(used.size.y in range(18, 22) and used.size.x <= 18, "%s, frame %d: %s" % [figure, frame, used])
			for y: int in range(used.position.y, used.end.y):
				check(range(32).any(func(x: int) -> bool: return bald.get_pixel(frame * 32 + x, y).a8 > 0), "%s: no gap in line %d" % [figure, y])


func test_titles() -> void:
	var profile: Profile = Profiles.fresh()
	for id: StringName in TitleBook.all():
		check(not TitleBook.is_earned(id, profile), "%s is not there from the beginning" % id)
	profile.choose_title(&"shiny")
	equal(profile.title(), "", "it has to be earned")
	profile.numbers.shinies = 10
	profile.choose_title(&"shiny")
	equal([profile.title(), Profile.new({ "trainer": { "title": "shiny" } }).title()], ["Shiny-Jäger", ""], "worn, but not without its reason")
	profile.choose_title(&"")
	equal(profile.title(), "", "and put away")
	equal(TitleBook.text(StringName("type_%d" % PokeType.Kind.DRAGON)), "Drachenmeister", "one for each type")
	check(not TitleBook.has(&"type_99") and not TitleBook.has(&"type_"), "but no more")


## A region has as many Pokémon as its title asks for, and only its own count.
func test_titles_of_the_regions() -> void:
	var there: Array[int] = []
	for generation: int in range(1, SpeciesBook.GENERATIONS + 1):
		there.append(range(1, SpeciesBook.count() + 1).filter(func(number: int) -> bool: return SpeciesBook.generation_of(number) == generation).size())
	equal(range(1, 10).map(func(i: int) -> int: return TitleBook.goal(StringName("region_%d" % i))), there, "all of them")
	var profile: Profile = Profiles.fresh()
	profile.numbers.damage_by_move = { "ember": 60_000_000.0, "tackle": 50_000_000.0 }
	profile.numbers.most_defeated.value = 5000
	equal([TitleBook.count(&"region_1", profile), TitleBook.count(&"region_2", profile)], [profile.owned_in(1), profile.owned_in(2)], "caught ones")
	for id: StringName in [&"damage", &"one_move", &"one_round"]:
		check(TitleBook.is_earned(id, profile), "%s is earned" % id)


## Every type has enough Pokémon for its title.
func test_type_titles_can_be_reached() -> void:
	for type: PokeType.Kind in PokeType.TITLES:
		check(TitleBook.TYPES.has(type), "%s has a title" % PokeType.title(type))
		var there: int = 0
		for number: int in range(1, SpeciesBook.count() + 1):
			there += int(type in SpeciesBook.record(number).types)
		check(there >= TitleBook.TYPE_GOAL * 2, "%s: %d" % [PokeType.title(type), there])


func test_the_page_asks_before_it_buys() -> void:
	var profile: Profile = Profiles.evenings()
	profile.purse.restore({ "coins": 100 })
	var flow: MenuFlow = MenuFlow.new(profile)
	flow.open_main()
	for entry: StringName in [&"more", &"trainer", &"head", &"cap_blue"]:
		flow.choose_entry(entry)
	equal(profile.purse.coins, 100, "pressed once")
	flow.choose()
	equal([profile.purse.coins, profile.trainer.worn(HEAD)], [0, &"cap_blue"], "pressed again")
	flow.choose_entry(&"crown")
	flow.choose()
	equal([profile.purse.coins, profile.trainer.worn(HEAD)], [0, &"cap_blue"], "too dear")
	flow.close_all()


func test_it_can_be_seen() -> void:
	var profile: Profile = Profiles.evenings()
	profile.numbers.shinies = 10
	profile.choose_title(&"shiny")
	var flow: MenuFlow = MenuFlow.new(profile)
	flow.open_main()
	var main: PosterUpper = flow.page().upper(&"go")
	equal([main.poster.trainer, main.poster.trainer_title], [TrainerPicture.hero(profile.trainer), "Shiny-Jäger"], "in the main menu")
	flow.close_all()
	var camp: Camp = Camp.make()
	tree.root.add_child(camp)
	camp.gather([4] as Array[int], profile, Vector2(200, 200))
	check(camp._trainer != null and camp._trainer.is_inside_tree(), "at the fire")
	camp.queue_free()


func test_the_bag() -> void:
	var profile: Profile = Profiles.evenings()
	profile._collection._bag.assign([EvolutionThing.new(25, 26)])
	profile.lottery.items = ["leftovers"]
	var page: BagPage = BagPage.new()
	page.profile = profile
	page.read()
	equal(page.list.entries, [&"thing_0", &"item_0"] as Array[StringName], "things and items")
	equal([page.look(&"thing_0").title, page.look(&"thing_0").facts], ["DONNERSTEIN", ["Pikachu wird Raichu"]], "what it is for")
	profile._collection._bag.clear()
	profile.lottery.items.clear()
	page.read()
	equal(page.rows()[0], [BagPage.EMPTY], "and nothing at all")


func test_every_thing_has_an_icon() -> void:
	var missing: Array[String] = []
	for number: int in range(1, SpeciesBook.count() + 1):
		for way: EvolutionRecord in SpeciesBook.record(number).evolutions:
			var thing: EvolutionThing = EvolutionThing.new(number, way.into)
			if thing.icon() == null and not thing.title() in missing:
				missing.append(thing.title())
	equal(missing, [] as Array[String], "all can be seen")


## Somebody may not want to see the own figure. What it wears stays.
func test_it_can_be_hidden() -> void:
	var profile: Profile = Profiles.evenings()
	profile.settings.trainer = false
	var flow: MenuFlow = MenuFlow.new(profile)
	flow.open_main()
	var main: PosterUpper = flow.page().upper(&"go") as PosterUpper
	equal([main.poster.trainer, main.poster.trainer_title], [null, ""], "not in the main menu")
	var camp: Camp = Camp.make()
	tree.root.add_child(camp)
	camp._bring_trainer(profile, Vector2.ZERO)
	check(camp._trainer == null, "not at the camp")
	camp.queue_free()
	equal(Profile.new(profile.to_table()).settings.trainer, false, "it is saved")
	flow.close_all()


## What a figure has on its head comes off for something else, legs have a colour of their own, and high hair lifts a crown.
func test_things_go_together() -> void:
	for figure: StringName in TrainerBook.BARE:
		check(TrainerBook.FIGURES.has(figure) and TrainerBook.STYLES.has(TrainerBook.BARE[figure][0]) and TrainerBook.HAIRS.has(TrainerBook.BARE[figure][1]), "%s has hair below" % figure)
	for style: StringName in TrainerBook.HIGH.keys() + TrainerBook.PRESSED.keys() + TrainerBook.PRESSED.values():
		check(TrainerBook.STYLES.has(style), "%s is there" % style)
	var look: TrainerLook = TrainerLook.new()
	look.wear(TrainerBook.Part.FIGURE, &"bug_catcher")
	var before: Image = TrainerPicture.paint(look, [0])
	look.wear(TrainerBook.Part.HEAD, &"crown")
	var after: Image = TrainerPicture.paint(look, [0])
	check(before.get_pixel(8, 18).a > 0.0 and after.get_pixel(8, 18) != before.get_pixel(8, 18), "the straw hat is gone")
	look = TrainerLook.new()
	look.wear(TrainerBook.Part.FIGURE, &"boy")
	before = TrainerPicture.paint(look, [0])
	look.wear(TrainerBook.Part.PANTS, &"red")
	after = TrainerPicture.paint(look, [0])
	check(before.get_region(Rect2i(0, 0, 32, 28)).get_data() == after.get_region(Rect2i(0, 0, 32, 28)).get_data(), "the upper part stays")
	check(before.get_data() != after.get_data(), "the legs are red")
	look.wear(TrainerBook.Part.STYLE, &"style_afro")
	look.wear(TrainerBook.Part.HEAD, &"crown")
	var high: int = TrainerPicture.paint(look, [0]).get_used_rect().position.y
	look.wear(TrainerBook.Part.STYLE, &"style_boy")
	check(high < TrainerPicture.paint(look, [0]).get_used_rect().position.y, "a crown sits higher on an afro")


## Those of the source that only stand walk as well.
func test_everybody_walks() -> void:
	for figure: StringName in TrainerBook.FIGURES:
		var look: TrainerLook = TrainerLook.new()
		look.wear(TrainerBook.Part.FIGURE, figure)
		var sheet: Image = TrainerPicture.paint(look, range(TrainerPicture.FRAMES))
		for frame: int in TrainerPicture.FRAMES:
			check(sheet.get_region(Rect2i(frame * 32, 0, 32, 32)).get_used_rect().size.y > 15, "%s in frame %d" % [figure, frame])
