extends TestCase
## The nest between two rounds: what waits there, choosing a card, the hatching on both screens, and what can be done
## afterwards. Works on the open page as the stick, a finger and the buttons do.

const _FRAME: float = 1.0 / 60.0

var _parts: Array[NestVisit.Part] = []
var _rounds: Array[RoundSetup] = []
var _flows: Array[MenuFlow] = [] # a page only knows its flow, it does not hold it


func test_without_a_mark_the_nearest_eggs_are_there() -> void:
	var page: NestPage = _open(_profile([4], { 16: 700, 19: 400, 129: 100, 60: 5 }, { "levels": 72 }))
	equal(page.visit.part, NestVisit.Part.EGGS, "no mark waits")
	equal(page.rows(), [[&"egg_0"], [&"egg_1"], [&"egg_2"], [&"back"]], "three eggs and the way back")
	equal(page.flow.marked(), &"egg_0", "the nearest one is marked")
	var eggs: Array[Goal] = page.visit.eggs
	for i: int in 2:
		check(eggs[i].share >= eggs[i + 1].share or eggs[i].rounds <= eggs[i + 1].rounds, "nearest first")
	check("Noch" in page.look(&"egg_0").facts[0] and page.look(&"egg_0").share > 0.0, "how many enemies are left, and a bar")
	page.flow.choose()
	var next: DeparturePage = page.flow.page() as DeparturePage
	equal([next.arena, next.leader, next.target], [eggs[0].arena, eggs[0].leader, eggs[0].number], "a round for this egg")
	page.flow.back()
	page.flow.back()
	check(page.flow.page() is MainPage, "back to the nest and to the main menu")


func test_paid_eggs_wait_for_a_mark() -> void:
	var page: NestPage = _open(_profile([4], { 16: 9999, 19: 9999, 21: 9999, 129: 100 }, { "levels": 40 }))
	equal(page.visit.ready, [16, 19, 21] as Array[int], "all of them come first")
	equal([page.list.entries.slice(0, 4), page.tabs()], [[&"ready_0", &"ready_1", &"ready_2", &"egg_0"], [&"tab_ready", &"tab_near"]], "a grid like that of the collection")
	equal([page.face(&"ready_0").light, page.face(&"egg_0").light], [SpeciesGrid.Light.FULL, SpeciesGrid.Light.DIM], "who is not paid yet is dim")
	page.flow.close_all()
	page = _open(_profile([4], { 16: 9999, 129: 100 }, { "levels": 40 }))
	var look: EntryLook = page.look(&"ready_0")
	equal([look.title, look.facts, look.share], ["TAUBSI", ["Ei bereit, Marke fehlt"] as Array[String], 1.0], "what it needs")
	equal(page.kind(&"ready_0"), EggPicture.kind(16), "in the light of its type")
	page.flow.choose()
	check(page.flow.page() is DeparturePage, "a round fills the mark")
	page.flow.close_all()
	var all_paid: Dictionary[int, int] = {}
	for number: int in SpeciesBook.numbers_up_to(1):
		all_paid[number] = 9999
	equal(_open(_profile([4], all_paid, {})).visit.ready.size() > 50, true, "nobody is left out")


func test_nobody_there_yet() -> void:
	var page: NestPage = _open(Profile.new())
	equal([page.rows(), page.flow.marked()], [[[&"note"], [&"back"]], &"back"], "a word about eggs, and the way back")
	check(page.upper_key(&"back") != "", "and still the nest is to be seen")
	page.flow.choose()
	check(page.flow.page() is MainPage, "which works")


func test_moving_the_mark() -> void:
	var page: NestPage = _open(_profile([4], { 16: 9999, 19: 9999, 21: 9999 }, { "open_marks": 1 }))
	var seen: Array[StringName] = []
	page.flow.moved.connect(func(entry: StringName) -> void: seen.append(entry))
	for direction: Vector2i in [Vector2i.RIGHT, Vector2i.RIGHT, Vector2i.DOWN, Vector2i.DOWN, Vector2i.LEFT]:
		page.flow.move(direction)
	equal(seen, [&"card_1", &"card_2", &"back", &"card_2", &"card_1"] as Array[StringName], "side by side, and down to the way back and round the corner")
	equal(page.upper_key(&"back"), "", "the way back leaves the picture above")
	check(page.upper_key(&"card_0") != page.upper_key(&"card_1"), "every card has its own")


## More than a few become a list, and every single one can be taken.
func test_every_paid_egg_can_be_chosen() -> void:
	var paid: Dictionary[int, int] = {}
	for number: int in SpeciesBook.numbers_up_to(1):
		paid[number] = 9999
	var page: NestPage = _open(_profile([4], paid, { "open_marks": 2 }))
	var count: int = page.visit.cards().size()
	check(count > 50, "%d cards" % count)
	equal([page.rows().size(), page.list.entries.size(), page.heights().size()], [page.rows().size(), count, page.rows().size()], "a grid with all of them")
	check(page.list.columns > 5, "side by side")
	var last: StringName = page.list.entries[-1]
	var number: int = page.visit.cards()[-1].number
	page.flow.press(last)
	equal([page.flow.marked(), page.visit.part], [last, NestVisit.Part.CARDS], "the first tap shows it")
	page.flow.press(last)
	equal(page.visit.result.number, number, "the second one takes it")
	_wait_for(page, NestVisit.Part.REWARD)
	_pass(page, NestVisit.CALM + 0.05)
	equal(page.rows(), [[&"depart"], [&"next"], [&"back"]], "no list any more")
	page.flow.mark(&"next")
	page.flow.choose()
	check(page.list.entries.size() > 50 and page.flow.marked() == &"card_0", "the next mark begins at the top")
	check(not page.visit.cards().any(func(card: NestCard) -> bool: return card.number == number and card.kind == NestCard.Kind.EGG and not card.is_second), "without the one that has hatched")


func test_an_egg_hatches() -> void:
	var profile: Profile = _with_cards(1)
	var page: NestPage = _open(profile)
	var visit: NestVisit = page.visit
	equal([visit.part, page.all_rows().size()], [NestVisit.Part.CARDS, mini(1, page.tabs().size()) + page.list.rows().size() + 1], "tabs, cards and the way back")
	var number: int = visit.cards()[0].number
	check(not profile.is_owned(number), "it is missing")
	page.flow.choose_entry(&"card_0")
	check(profile.is_owned(number), "it belongs to the player at once, whatever happens to the app now")
	equal([visit.part, page.rows(), page.flow.marked()], [NestVisit.Part.EGG, [], &""], "the egg lies there, nothing to choose")
	equal([visit.result.number, visit.is_golden()], [number, false], "whose egg it is")
	var key: String = page.upper_key(&"")
	_wait_for(page, NestVisit.Part.CRACK_3)
	equal(page.upper_key(&""), key, "it cracks in the same picture")
	check(_wait_for(page, NestVisit.Part.REWARD) < 1.0, "the last part is short")
	check(page.upper_key(&"") != key, "and then it bursts")
	equal(_parts, [NestVisit.Part.EGG, NestVisit.Part.CRACK_1, NestVisit.Part.CRACK_2, NestVisit.Part.CRACK_3, NestVisit.Part.REWARD] as Array[NestVisit.Part], "it cracks three times")
	equal([visit.leader(), page.rows(), page.flow.marked()], [number, [[&"depart"], [&"back"]], &"depart"], "it can lead at once")
	page.flow.choose()
	equal(_rounds.size(), 0, "whoever is still tapping does not start a round")
	_pass(page, NestVisit.CALM + 0.05)
	page.flow.choose()
	equal(_rounds[0].leader, number, "off we go")
	check(page.flow.page() is RoundPage, "into the round")


func test_how_long_it_takes() -> void:
	for more: Dictionary in [{}, { "opened": 1, "shiny_chance": 1.0 }] as Array[Dictionary]:
		var page: NestPage = _open(_with_cards(1, more))
		page.flow.choose()
		var seconds: float = _wait_for(page, NestVisit.Part.REWARD)
		check(seconds > 2.0 and seconds <= 6.0, "long enough to enjoy it, short enough for every time: %.1f s" % seconds)


func test_a_tap_makes_it_quicker() -> void:
	var page: NestPage = _open(_with_cards(1))
	page.flow.choose()
	page.flow.choose()
	equal(page.visit.part, NestVisit.Part.EGG, "the tap that chose the card does not count twice")
	var taps: int = 0
	while page.rows().is_empty() and taps < 20:
		_pass(page, 0.15)
		page.flow.choose() # a button where there is nothing to choose is a tap, just like a finger
		taps += 1
	equal([page.visit.part, taps], [NestVisit.Part.REWARD, 4], "four taps, half a second")


func test_a_golden_mark_keeps_its_secret() -> void:
	var page: NestPage = _open(_with_cards(1, { "opened": 1, "shiny_chance": 1.0 }))
	check(page.visit.is_golden(), "everybody can see that it is golden")
	page.flow.choose()
	equal(page.kind(&""), PokeType.Kind.ELECTRIC, "the light is gold")
	_wait_for(page, NestVisit.Part.SHAPE)
	equal([page.rows(), page.kind(&"")], [[], PokeType.Kind.ELECTRIC], "a shape of light, and nothing says whose colours it will have")
	_wait_for(page, NestVisit.Part.REWARD)
	check(page.visit.result.shiny, "this one is shiny")
	equal(_poster(page).kicker, "SCHILLERND", "and now it is said")


func test_golden_but_not_shiny() -> void:
	var page: NestPage = _open(_with_cards(1, { "opened": 1, "shiny_chance": 0.0 }))
	page.flow.choose()
	_wait_for(page, NestVisit.Part.REWARD)
	equal([page.visit.result.shiny, _poster(page).kicker], [false, "GESCHLÜPFT"], "not this time")
	check("Chance" in " ".join(_poster(page).lines), "but the chance grows")


func test_a_golden_mark_that_waits() -> void:
	var page: NestPage = _open(_with_cards(1, { "opened": 1 }))
	var egg: StringName = _card(page.visit, NestCard.Kind.EGG)
	equal(page.kind(egg), PokeType.Kind.ELECTRIC, "its eggs lie in golden light")
	page.flow.mark(egg)
	var words: Poster = _poster(page)
	equal([words.kicker, words.values[0].title], ["GOLDENE MARKE", "Shiny-Chance"], "it says so, and how likely a shiny is")
	var lines: Array[String] = page.poster(_card(page.visit, NestCard.Kind.THING)).lines
	check(" ".join(lines).contains("Shiny-Chance: "), "things say it, too: %s" % [lines])
	page.flow.close_all()


func test_a_second_egg_keeps_its_secret() -> void:
	var page: NestPage = _open(_profile([4, 50], { 50: 99999 }, { "open_marks": 1 }))
	var at: int = page.visit.cards().find_custom(func(card: NestCard) -> bool: return card.is_second)
	check(at >= 0, "among the cards")
	var egg: StringName = StringName("card_%d" % at)
	page.flow.mark(egg)
	equal([page.visit.cards()[at].title().begins_with("Weiteres Ei"), page.kind(egg)], [true, PokeType.Kind.ELECTRIC], "it says what it is, in golden light")
	page.flow.choose_entry(egg)
	_wait_for(page, NestVisit.Part.SHAPE)
	equal(_poster(page).kicker, "SHINY-JAGD", "nobody knows yet")
	_wait_for(page, NestVisit.Part.REWARD)
	equal([page.visit.result.number, _poster(page).kicker], [50, "SCHILLERND" if page.profile.is_shiny(50) else "GESCHLÜPFT"], "now everybody does")
	page.flow.close_all()


func test_an_evolution_thing() -> void:
	var page: NestPage = _open(_with_cards(1))
	page.flow.choose_entry(_card(page.visit, NestCard.Kind.THING))
	page.flow.choose() # for Raichu, not for the one from Alola
	equal([page.visit.part, page.visit.result.number], [NestVisit.Part.REWARD, 0], "nothing hatches, the thing is there at once")
	equal(page.visit.leader(), page.visit.result.thing.from, "whoever needs it can lead the next round")
	equal(page.poster(&"depart").kicker, "IM BEUTEL", "where it lies now")


## Pikachu can become Raichu or the one from Alola: it stands there once, and then the player says which.
func test_several_things_for_one() -> void:
	var owned: Array[int] = []
	owned.assign(Array(SpeciesBook.numbers_up_to(6)))
	owned.erase(26)
	owned.erase(1028)
	var page: NestPage = _open(_profile(owned, {}, { "open_marks": 1 }))
	var ways: Array[NestCard] = page.visit.cards().filter(func(card: NestCard) -> bool: return card.number == 25)
	equal(ways.map(func(card: NestCard) -> int: return card.into), [26, 1028], "both are missing")
	var pikachu: Array[StringName] = page.list.entries.filter(func(entry: StringName) -> bool: return page.face(entry).record.number == 25)
	equal(pikachu.size(), 1, "one Pikachu")
	equal(page.face(pikachu[0]).word, "x2", "how many there are, before anything is taken")
	var words: String = " ".join(page.poster(pikachu[0]).lines)
	check(words.contains("Donnerstein") and words.contains("Alola-Andenken"), "and which: %s" % words)
	var count: int = page.list.entries.size()
	page.flow.choose_entry(pikachu[0])
	equal([page.visit.part, page.visit.result, page.title()], [NestVisit.Part.CARDS, null, "PIKACHU"], "nothing is taken yet")
	equal(page.list.entries.map(func(entry: StringName) -> int: return page.face(entry).record.number), [26, 1028], "whom it can become")
	page.flow.back()
	equal([page.flow.page(), page.list.entries.size(), page.flow.marked()], [page, count, pikachu[0]], "back to all of them")
	page.flow.choose()
	page.flow.choose_entry(page.list.entries[1])
	equal([page.visit.result.thing.into, page.profile.bag().size()], [1028, 1], "the one from Alola")
	equal(page.title(), "NEST", "the question is over")
	equal(page.profile.setup_for(25, &"").evolves_into[25], 1028, "and that is who it becomes")


func test_a_shiny_egg_on_top_of_a_thing() -> void:
	var page: NestPage = _open(_with_cards(1, { "opened": 1, "shiny_chance": 1.0 }))
	page.flow.choose_entry(_card(page.visit, NestCard.Kind.THING))
	page.flow.choose() # for Raichu, not for the one from Alola
	equal([page.visit.part, page.poster(&"").kicker], [NestVisit.Part.GIFT, "IM BEUTEL"], "first the thing")
	var seconds: float = _wait_for(page, NestVisit.Part.EGG) + _wait_for(page, NestVisit.Part.REWARD)
	check(page.visit.result.shiny and page.visit.leader() == page.visit.result.number, "then a shiny one hatches")
	check(seconds <= 6.0, "both together are not longer than one hatching may be: %.2f s" % seconds)


func test_the_trail_of_a_legend() -> void:
	var page: NestPage = _open(_profile(_everybody_but([144, 150, 151]), {}, { "open_marks": 1, "shiny_chance": 0.0 }))
	equal(page.visit.cards()[0].kind, NestCard.Kind.LEGEND, "only legends are missing")
	page.flow.choose()
	var words: Poster = page.poster(&"back")
	equal([page.visit.part, words.is_secret, words.values.size()], [NestVisit.Part.REWARD, true, 1], "a shape, and how much strength it has left")
	equal(page.rows(), [[&"back"]], "it cannot lead yet")


## Everything that is missing depends on a thing in the bag, so the mark cannot bring anything. It waits, and the page says for what.
func test_a_mark_that_waits_for_a_thing() -> void:
	var page: NestPage = _open(_profile(_everybody_but([6]), {}, { "open_marks": 1 }, [[5, 6]]))
	equal([page.profile.nest.open_marks, page.visit.cards().size()], [1, 0], "a mark without a card")
	equal([page.visit.part, page.rows()], [NestVisit.Part.BAG, [[&"thing_0"], [&"back"]]], "the thing, and no empty places")
	equal(page.look(&"thing_0").facts, ["Glutexo muss anführen"] as Array[String], "what to do")
	var words: Poster = page.poster(&"thing_0")
	equal(words.kicker, "1 MARKE BEREIT", "the mark is not lost")
	check("Glurak" in " ".join(words.lines), "and what for")
	page.flow.choose()
	var next: DeparturePage = page.flow.page() as DeparturePage
	equal([next.leader, next.target], [5, 6], "it leads there")
	check(next.arena != &"", "in an arena")


func test_one_mark_after_the_other() -> void:
	var page: NestPage = _open(_with_cards(2))
	page.flow.choose()
	_wait_for(page, NestVisit.Part.REWARD)
	equal(page.rows(), [[&"depart"], [&"next"], [&"back"]], "another one waits")
	_pass(page, NestVisit.CALM + 0.05)
	page.flow.choose_entry(&"next")
	equal([page.visit.part, page.visit.result, page.flow.marked()], [NestVisit.Part.CARDS, null, &"card_0"], "new cards, the first one is marked")


func test_back() -> void:
	var page: NestPage = _open(_with_cards(1))
	page.flow.choose()
	page.flow.back()
	equal([page.visit.part, page.flow.page()], [NestVisit.Part.REWARD, page], "from the egg to its end, nobody leaves before seeing who it is")
	page.flow.back()
	equal(page.flow.page(), page, "nor by going back twice")
	_pass(page, NestVisit.CALM + 0.05)
	page.flow.back()
	check(page.flow.page() is MainPage, "and from there to the menu")


func test_the_light_grows_until_it_bursts() -> void:
	var page: NestPage = _open(_with_cards(1))
	page.flow.choose()
	var crack: float = 0.0
	var is_growing: bool = true
	while page.visit.is_running():
		is_growing = is_growing and Hatching.crack(page.visit) >= crack and Hatching.glow(page.visit) >= 0.0 and Hatching.glow(page.visit) <= 1.0
		crack = Hatching.crack(page.visit)
		page.step(_FRAME)
	check(is_growing, "the cracks only grow, and there is never more light than all of it")
	equal(crack, 1.0, "at the end the whole shell is broken")
	equal(Hatching.jump(Vector2(0, 300), 0.0), Vector2(0, 300), "it starts in the egg")
	check(Hatching.jump(Vector2(0, 300), Hatching.JUMP_TIME).length() < 0.5, "and lands where it belongs")


func test_who_comes_to_the_fire() -> void:
	var so_far: RoundResult = RoundResult.new()
	so_far.leader_stages = [4, 5]
	var guests: Array[int] = Camp.guests(so_far, [25, 16] as Array[int], _profile([1, 4, 16, 25, 133], {}, {}))
	equal(guests.slice(0, 3), [5, 25, 16] as Array[int], "the leader as it is now, then who has helped")
	equal([guests.size(), guests.has(4)], [5, false], "nobody twice, and not as it was before")
	equal(Camp.guests(RoundResult.new(), [] as Array[int], Profile.new()), [] as Array[int], "nobody there yet")


func test_the_rest_grows_calm() -> void:
	var profile: Profile = _profile([1, 4, 16, 25, 43, 58, 74], {}, {})
	var camp: Camp = Camp.make()
	camp.gather(profile.owned(), profile, Vector2(240, 226))
	tree.root.add_child(camp)
	await frames(2)
	check(camp.calm() < 0.05, "a lively evening at first")
	equal(_sleepers(camp).size(), 1, "one is tired already")
	camp._process(60.0)
	check(camp.calm() > 0.8, "calm after a minute")
	var asleep: Array[CampGuest] = _sleepers(camp)
	check(asleep.size() >= 4, "most of them sleep")
	camp.gather([4] as Array[int], profile, Vector2(200, 226))
	check(camp.calm() > 0.8 and _sleepers(camp).size() == asleep.size(), "another entry does not wake them up")
	camp.stay_at_the_nest([4] as Array[int], profile, Vector2(340, 226))
	equal([camp.calm(), camp.scene], [0.0, Camp.Scene.NEST], "another place begins anew")
	camp.free()


func test_the_warm_up_goes_by_itself() -> void:
	var warm_up: CampWarmUp = CampWarmUp.new()
	tree.root.add_child(warm_up)
	await frames(8)
	check(not is_instance_valid(warm_up), "it frees itself")


func test_the_type_of_an_egg() -> void:
	equal(EggPicture.kind(16), PokeType.Kind.FLYING, "Taubsi is more than normal")
	equal(EggPicture.kind(19), PokeType.Kind.NORMAL, "Rattfratz is not")
	equal(EggPicture.kind(4), PokeType.Kind.FIRE, "the others have their first type")


## The page lies open in the menus.
func _open(profile: Profile) -> NestPage:
	_parts.clear()
	var flow: MenuFlow = MenuFlow.new(profile)
	flow.round_wanted.connect(_rounds.append)
	_flows.append(flow)
	var page: NestPage = NestPage.new()
	flow.open_main(page)
	page.visit.went_on.connect(_parts.append)
	return page


func _poster(page: NestPage) -> Poster:
	return (page.upper(page.flow.marked()) as PosterUpper).poster


func _card(visit: NestVisit, kind: NestCard.Kind) -> StringName:
	for i: int in visit.cards().size():
		if visit.cards()[i].kind == kind:
			return StringName("card_%d" % i)
	check(false, "there is such a card")
	return &""


## Seconds until this part begins.
func _wait_for(page: NestPage, part: NestVisit.Part) -> float:
	var frames_passed: int = 0
	while page.visit.part != part and frames_passed < 1200:
		page.step(_FRAME)
		frames_passed += 1
	equal(page.visit.part, part, "it has come this far")
	return frames_passed * _FRAME


func _sleepers(camp: Camp) -> Array[CampGuest]:
	var found: Array[CampGuest] = []
	for node: Node in camp.find_children("*", "", true, false):
		if node is CampGuest and (node as CampGuest).is_asleep:
			found.append(node as CampGuest)
	return found


func _pass(page: NestPage, seconds: float) -> void:
	for i: int in ceili(seconds / _FRAME):
		page.step(_FRAME)


## Two eggs of the three kinds are paid, and Pikachu wants a stone.
func _with_cards(marks: int, more: Dictionary = {}) -> Profile:
	var nest: Dictionary = { "open_marks": marks }
	nest.merge(more)
	return _profile([4, 25], { 16: 9999, 19: 9999, 147: 9999 }, nest)


func _profile(owned: Array[int], defeated: Dictionary[int, int], nest: Dictionary, bag: Array = []) -> Profile:
	var counted: Dictionary = {}
	for number: int in defeated:
		counted[str(number)] = defeated[number]
	return Profile.new({
		"luck": 7,
		"nest": nest,
		"collection": { "pokemon": owned.map(func(number: int) -> Dictionary: return { "number": number }), "defeated": counted, "bag": bag },
	})


func _everybody_but(missing: Array[int]) -> Array[int]:
	var found: Array[int] = []
	for number: int in SpeciesBook.numbers_up_to(1):
		if not number in missing:
			found.append(number)
	return found
