extends TestCase
## The page of the player's numbers: everything on it comes from the profile, and an empty profile is no dead end.

const _PROFILES: Array[String] = ["newcomer", "evenings", "everything", "with_a_mark"]
const _ENTRIES: Array[StringName] = [&"sums", &"hall", &"foes", &"rounds", &"records", &"moves", &"types", &"own", &"finds", &"badges", &"runs"]
const _ROOMS: Array[Vector2] = [Vector2(480, 270), Vector2(270, 324), Vector2(270, 250), Vector2(324, 270), Vector2(292, 270)]


var _flow: MenuFlow # the pages only know it, they do not keep it


func _opened(profile: Profile) -> StatisticsPage:
	_flow = MenuFlow.new(profile)
	_flow.start()
	var page: StatisticsPage = StatisticsPage.new()
	_flow.open(page)
	return page


## A profile without a single round.
func _blank() -> Profile:
	return Profile.new()


## Draws all of a view on a canvas, as the screens do. Whatever goes wrong there ends up in the log of the tests.
func _draw(view: PageView, size: Vector2) -> void:
	view.size = size
	var canvas: Node2D = Node2D.new()
	canvas.draw.connect(func() -> void:
		view.draw_surfaces(canvas)
		view.draw_words(canvas))
	(Engine.get_main_loop() as SceneTree).root.add_child(canvas)
	for age: float in [0.0, 0.3, 3.0]:
		view.age = age
		canvas.queue_redraw()
		canvas.notification(CanvasItem.NOTIFICATION_DRAW)
	canvas.free()


func test_everything_has_its_entry() -> void:
	var page: StatisticsPage = _opened(Profiles.evenings())
	var all: Array[StringName] = []
	for row: Array in page.rows():
		all.append_array(row)
	equal(all, _ENTRIES + [MenuPage.BACK] as Array[StringName], "eleven kinds of numbers and the way back")
	for entry: StringName in _ENTRIES:
		check(entry == &"hall" or page.look(entry).facts[0] != "", "%s says its most important number" % entry)
		check(page.upper(entry) is SectionUpper, "%s has its own picture" % entry)


## Nobody loses in the statistics.
func test_nothing_sad_is_shown() -> void:
	var words: Array[String] = []
	for which: String in _PROFILES:
		var page: StatisticsPage = _opened(Callable(Profiles, which).call() as Profile)
		for entry: StringName in _ENTRIES:
			var view: SectionUpper = page.upper(entry) as SectionUpper
			words.append_array([view.poster.kicker, view.poster.headline] + page.look(entry).facts)
			for fact: SectionUpper.Fact in view.get("facts") if view.get("facts") != null else []:
				words.append(fact.word)
	for sad: String in ["verloren", "niederlage", "quote", "durchschnitt", "schnitt", "%", "tage"]:
		check(not words.any(func(word: String) -> bool: return sad in word.to_lower()), "no word about %s" % sad)


func test_both_screens_have_the_same_light() -> void:
	for which: String in _PROFILES:
		var page: StatisticsPage = _opened(Callable(Profiles, which).call() as Profile)
		for entry: StringName in _ENTRIES:
			equal(page.upper(entry).kind, page.kind(entry), "%s with %s" % [entry, which])


func test_the_sums() -> void:
	var numbers: PlayerNumbers = Profiles.evenings().numbers
	var view: SumsUpper = SumsUpper.new(Profiles.evenings())
	equal(view.poster.headline, LocalText.count(numbers.defeated), "the largest number is the largest")
	equal(view.facts.map(func(fact: SectionUpper.Fact) -> int: return fact.value), [numbers.rounds, numbers.seconds, numbers.bosses, numbers.levels, Profiles.evenings().purse.coins, Profiles.evenings().trainer_id().to_int()], "and the others")
	equal([SumsUpper.hours(0), SumsUpper.hours(59), SumsUpper.hours(3661), SumsUpper.hours(360000)], ["0:00", "0:00", "1:01", "100:00"], "hours and minutes")


func test_the_types_are_in_order() -> void:
	var numbers: PlayerNumbers = Profiles.evenings().numbers
	var order: Array[PokeType.Kind] = TypesUpper.sorted(numbers)
	equal(order.size(), PokeType.Kind.size(), "every type once")
	for i: int in range(1, order.size()):
		check(numbers.defeated_by_type.get(order[i], 0) <= numbers.defeated_by_type.get(order[i - 1], 0), "the most first")


func test_who_stands_in_the_team() -> void:
	var profile: Profile = Profiles.evenings()
	var best: Array[int] = TeamUpper.strongest(profile)
	equal(best.size(), 3, "three of them")
	for number: int in profile.owned():
		if not number in best:
			check(profile.entry(number).defeated_as_leader <= profile.entry(best[-1]).defeated_as_leader, "nobody else did more than the third one")
	var page: StatisticsPage = _opened(profile)
	_flow.choose_entry(&"own")
	check(_flow.page() is PokemonPage, "from there it goes to all of them")
	_flow.back()
	check(_flow.page() == page and page.marked == &"own", "and back")


func test_taking_an_entry_plays_its_picture_again() -> void:
	var page: StatisticsPage = _opened(Profiles.evenings())
	var changes: Array[bool] = []
	_flow.picture_changed.connect(func() -> void: changes.append(true))
	for entry: StringName in _ENTRIES:
		if entry != &"own":
			_flow.choose_entry(entry)
			check(_flow.page() == page, "%s stays here" % entry)
	equal(changes.size(), _ENTRIES.size() - 1, "each time once")


## Also before the first round, when there is nobody and nothing.
func test_every_picture_can_be_drawn_everywhere() -> void:
	var profiles: Array[Profile] = [_blank()]
	for which: String in _PROFILES:
		profiles.append(Callable(Profiles, which).call() as Profile)
	for profile: Profile in profiles:
		var page: StatisticsPage = _opened(profile)
		for entry: StringName in _ENTRIES:
			check(page.look(entry).title != "", "%s with %d rounds" % [entry, profile.numbers.rounds])
			for size: Vector2 in _ROOMS:
				_draw(page.upper(entry), size)


## The page opens without a jerk, although some of it looks at everybody.
func test_it_is_quick() -> void:
	var profile: Profile = Profiles.everything()
	var before: int = Time.get_ticks_usec()
	var page: StatisticsPage = _opened(profile)
	for entry: StringName in _ENTRIES:
		page.look(entry)
	var first: float = (Time.get_ticks_usec() - before) / 1000.0
	before = Time.get_ticks_usec()
	for entry: StringName in _ENTRIES:
		page.look(entry)
	var again: float = (Time.get_ticks_usec() - before) / 1000.0
	print("        the statistics open in %.1f ms, looking again takes %.1f ms" % [first, again])
	check(first < 400.0 and again < 20.0, "with everybody it takes %.1f ms and %.1f ms" % [first, again])
