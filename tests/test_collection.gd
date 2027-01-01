extends TestCase
## The collection in the menus: big pictures of everybody, the grid of all species, the page of one, choosing the leader.
## Nothing here knows a name or a number: whoever is needed is looked up in the data by what is special about them.


func test_everybody_has_a_big_picture() -> void:
	var same: PackedStringArray = []
	for number: int in range(1, SpeciesBook.count() + 1):
		var images: Array[Image] = []
		for shiny: bool in [false, true]:
			var picture: HeroPicture = HeroBook.picture(number, shiny)
			equal(picture.get_size(), Vector2(128, 64), "size of number %d" % number)
			var image: Image = picture.get_image()
			equal(Rect2(image.get_region(Rect2i(0, 0, 64, 64)).get_used_rect()), picture.body, "body of number %d" % number)
			check(image.get_region(Rect2i(64, 0, 64, 64)).get_used_rect().has_area(), "second frame of number %d" % number)
			images.append(image)
		if images[0].get_data() == images[1].get_data():
			same.append(SpeciesBook.record(number).title)
	check(same.size() < 6, "nearly everybody has shiny colours of its own, except %s" % ", ".join(same))


func test_a_number_without_a_picture_shows_a_question_mark() -> void:
	var unknown: Image = HeroBook.picture(0).get_image()
	for number: int in [-3, 0, SpeciesBook.count() + 1, 99999]:
		equal(HeroBook.picture(number).get_image().get_data(), unknown.get_data(), "number %d" % number)
	check(HeroBook.picture(0).body.has_area(), "it is not empty")


func test_big_pictures_stay_for_a_while() -> void:
	var first: HeroPicture = HeroBook.picture(1)
	check(HeroBook.picture(1) == first, "asked for twice, unpacked once")
	check(HeroBook.picture(1, true) != first, "the shiny one is another picture")
	for number: int in range(2, 40):
		HeroBook.picture(number)
	check(HeroBook.picture(1) == first, "the ones used last are still there")
	for number: int in range(2, 107):
		HeroBook.picture(number)
	check(HeroBook.picture(1) != first, "but not everybody at the same time")


func test_a_big_picture_does_not_make_the_menu_wait() -> void:
	HeroBook.picture(1)
	var started: int = Time.get_ticks_usec()
	for number: int in range(2, 102):
		HeroBook.picture(number)
	var each: float = (Time.get_ticks_usec() - started) / 100000.0
	check(each < 3.0, "one takes %.2f ms" % each)
	print("        a big picture takes %.2f ms" % each)


# --- The grid of all species

const _TICK: float = 1.0 / 60.0


## The flow of the menus with one page on the main menu, as if both screens showed it.
func _opened(page: MenuPage, profile: Profile, room: MenuRoom = MenuRoom.new()) -> MenuFlow:
	var flow: MenuFlow = MenuFlow.new(profile)
	flow.start()
	flow.room = room
	flow.open(page)
	profile.changed.connect(flow.refresh)
	page.lower(page.marked) # gives the list its place
	page.upper(page.marked)
	return flow


func _wait(page: MenuPage, seconds: float) -> void:
	for i: int in ceili(seconds / _TICK):
		page.step(_TICK)
		page.list.step(_TICK)


func _entry(number: int) -> StringName:
	return StringName(str(number))


## The numbers of a generation.
func _generation(which: int) -> Array:
	return range(_start_of(which), SpeciesBook.last_of(which) + 1)


func _start_of(generation: int) -> int:
	return SpeciesBook.last_of(generation - 1) + 1 if generation > 1 else 1


func test_every_open_generation_has_a_tab_and_the_next_one_says_what_opens_it() -> void:
	var page: DexPage = DexPage.new()
	var flow: MenuFlow = _opened(page, Profiles.evenings())
	equal(page.tabs(), [&"gen_1", &"gen_2", &"gen_10"] as Array[StringName], "one is open, the next one can be seen, and the regional forms")
	equal([page.is_closed(&"gen_1"), page.is_closed(&"gen_2"), page.is_closed(&"gen_10")], [false, true, false], "but it is closed")
	var last: int = SpeciesBook.last_of(1)
	equal(page.list.entries.size(), SpeciesBook.numbers_up_to(1).size(), "only the open one and its regional forms are in the grid")
	var there: int = page.profile.owned_in(1)
	var closed: Poster = page.poster(&"gen_2")
	var words: String = " ".join(closed.lines)
	check("Nr. %d" % last in words and "%d fehlen" % (last - there) in words, "it tells what opens it: %s" % words)
	check(closed.is_secret and closed.unknown.size() == closed.flock.size(), "and shows nothing but shapes")
	near(closed.share, float(there) / last, "with a bar")
	var before: StringName = page.marked
	flow.choose_entry(&"gen_2")
	check(flow.page() == page and page.marked == &"gen_2" and before != &"", "choosing it leads nowhere, but does no harm")
	page = DexPage.new()
	flow = _opened(page, Profiles.everything())
	equal(page.tabs().size(), SpeciesBook.GENERATIONS + 1, "at the end all of them are there")
	check(not page.tabs().any(page.is_closed), "and none is closed")


func test_a_tab_leads_to_its_generation() -> void:
	var page: DexPage = DexPage.new()
	var flow: MenuFlow = _opened(page, Profiles.everything())
	flow.mark(&"gen_4")
	_wait(page, 2.0)
	equal(page.tab_in_view(), &"gen_4", "the grid is there")
	var first: StringName = _entry(_start_of(4))
	var area: Rect2 = page.list.area_of(first)
	check(page.list.entry_at(Slant.to_screen(area.get_center().x, area.get_center().y)) == first, "with its first one among those that can be seen")
	flow.move(Vector2i.DOWN)
	check(first in page.list.rows()[floori(float(int(page.marked) - 1) / page.list.columns)], "down leads into it, to %s" % page.marked)
	flow.choose_entry(&"gen_7")
	equal(page.marked, _entry(_start_of(7)), "who takes a tab goes right to its first one")
	flow.move(Vector2i.UP)
	check(int(page.marked) < _start_of(7) and int(page.marked) >= _start_of(7) - 2 * page.list.columns, "above it is the generation before, %s" % page.marked)


## Up, down, left and right lead to the one that lies there.
func test_the_mark_goes_where_the_stick_points() -> void:
	var page: DexPage = DexPage.new()
	var flow: MenuFlow = _opened(page, Profiles.everything())
	var wide: int = page.list.columns
	flow.mark(_entry(6))
	flow.move(Vector2i.DOWN)
	equal(page.marked, _entry(6 + wide), "right below it")
	flow.move(Vector2i.UP)
	flow.move(Vector2i.UP)
	equal(page.marked, &"gen_1", "above the grid is the tab of what can be seen, whatever the column")
	flow.move(Vector2i.UP)
	equal(page.marked, MenuPage.BACK, "and round the corner the way back")
	flow.mark(_entry(wide))
	flow.move(Vector2i.RIGHT)
	equal(page.marked, _entry(wide + 1), "behind the end of a row comes the next one")
	flow.move(Vector2i.LEFT)
	equal(page.marked, _entry(wide), "and back")
	flow.mark(_entry(1))
	flow.move(Vector2i.LEFT)
	equal(page.marked, _entry(1), "there is nobody before the first")
	var rows: Array[Array] = page.list.rows()
	check(rows[-1].size() < wide, "the last row is shorter")
	flow.mark(rows[-2][-1] as StringName)
	flow.move(Vector2i.DOWN)
	equal(page.marked, rows[-1][-1], "the last one")
	flow.move(Vector2i.UP)
	equal(page.marked, rows[-2][-1], "back in the same column")
	flow.mark(&"gen_4")
	_wait(page, 2.0)
	flow.move(Vector2i.DOWN)
	equal(page.marked, _entry(_start_of(4)), "from a tab to its first one")


func test_a_thumb_is_never_still() -> void:
	equal(Menus.aim(Vector2(0.5, 0.0), Vector2i.ZERO), Vector2i.ZERO, "not far enough")
	equal(Menus.aim(Vector2(0.6, 0.1), Vector2i.ZERO), Vector2i.RIGHT, "a push")
	equal(Menus.aim(Vector2(0.5, 0.1), Vector2i.RIGHT), Vector2i.RIGHT, "it is still held")
	equal(Menus.aim(Vector2(0.6, 0.7), Vector2i.RIGHT), Vector2i.RIGHT, "a little askew")
	equal(Menus.aim(Vector2(0.3, 0.8), Vector2i.RIGHT), Vector2i.DOWN, "clearly another direction")
	equal(Menus.aim(Vector2(-0.8, 0.0), Vector2i.RIGHT), Vector2i.LEFT, "the other way")
	equal(Menus.aim(Vector2(0.2, 0.0), Vector2i.RIGHT), Vector2i.ZERO, "let go")


## Whoever is marked can be seen completely as soon as the page is there, on every screen.
func test_the_mark_is_in_view_from_the_beginning() -> void:
	var profile: Profile = Profiles.evenings()
	var lower_sizes: Array[Vector2] = [Vector2(310, 270), Vector2(270, 276), Vector2(270, 230), Vector2(276, 270), Vector2(248, 270)]
	for size: Vector2 in lower_sizes:
		for number: int in range(1, SpeciesBook.last_of(1) + 1, 13):
			var room: MenuRoom = MenuRoom.new()
			room.lower = size
			var page: DexPage = DexPage.new()
			page.marked = _entry(number)
			_opened(page, profile, room)
			var area: Rect2 = page.list.area_of(page.marked)
			for y: float in [area.position.y + 1.0, area.end.y - 1.0]:
				equal(page.list.entry_at(Slant.to_screen(area.get_center().x, y)), page.marked, "number %d at %s" % [number, size])


func test_the_tab_follows_the_thumb() -> void:
	var page: DexPage = DexPage.new()
	var flow: MenuFlow = _opened(page, Profiles.everything())
	var view: GridLower = page.lower(page.marked)
	var middle: Vector2 = Vector2(150, 130)
	equal(page.look(DexPage.COUNT).facts, ["Generation 1"] as Array[String], "at the beginning")
	view.touched(middle)
	for i: int in 60:
		view.dragged(middle, Vector2(0, -14))
	view.lifted()
	page.list.hold()
	page.list.let_go()
	view.step(_TICK)
	equal(page.look(DexPage.COUNT).facts, ["Generation 2"] as Array[String], "after a while")
	equal(view.cell(DexPage.COUNT).facts, ["Generation 2"] as Array[String], "and it stands there")
	equal(flow.marked(), _entry(1), "although the mark is still where it was")


## Nobody is unpacked whom the mark only passes.
func test_the_big_picture_waits_until_the_mark_rests() -> void:
	var page: DexPage = DexPage.new()
	var flow: MenuFlow = _opened(page, Profiles.evenings())
	var shown: Array[String] = []
	var look: Callable = func() -> void:
		var key: String = page.upper_key(page.marked)
		if shown.is_empty() or shown[-1] != key:
			page.upper(page.marked)
			shown.append(key)
	flow.moved.connect(func(_to: StringName) -> void: look.call())
	flow.picture_changed.connect(look)
	_wait(page, 1.0)
	flow.mark(_entry(1))
	equal(shown, ["DexPage 1"] as Array[String], "a single step is answered at once")
	for i: int in 12:
		_wait(page, 0.13)
		flow.move(Vector2i.RIGHT if i % 2 == 0 else Vector2i.DOWN)
	equal(shown.size(), 1, "while the stick is held, the picture stays")
	_wait(page, 0.5)
	equal(shown, ["DexPage 1", "DexPage %s" % page.marked] as Array[String], "then it follows, once")


func test_what_the_grid_tells() -> void:
	var profile: Profile = Profiles.evenings()
	var wanted: int = 1
	while profile.entry(wanted).state != DexEntry.State.UNKNOWN:
		wanted += 1
	profile.pinned = wanted
	var page: DexPage = DexPage.new()
	var flow: MenuFlow = _opened(page, profile)
	equal(flow.marked(), _entry(wanted), "it begins with the one that is wanted")
	var lights: Dictionary[DexEntry.State, SpeciesGrid.Light] = {
		DexEntry.State.UNKNOWN: SpeciesGrid.Light.SHAPE, DexEntry.State.SEEN: SpeciesGrid.Light.DIM, DexEntry.State.COUNTING: SpeciesGrid.Light.DIM,
		DexEntry.State.EGG_READY: SpeciesGrid.Light.DIM, DexEntry.State.OWNED: SpeciesGrid.Light.FULL,
	}
	var met: Dictionary[DexEntry.State, bool] = {}
	for number: int in _generation(1):
		var known: DexEntry = profile.entry(number)
		var face: SpeciesGrid.Face = page.face(_entry(number))
		met[known.state] = true
		equal([face.light, face.is_shiny, face.is_lit], [lights[known.state], profile.is_shiny(number), known.state == DexEntry.State.EGG_READY], known.record().title)
		check((face.word == str(number)) == (known.state == DexEntry.State.UNKNOWN), "only shapes need a number, %d" % number)
	check(met.size() >= 4, "after some evenings there are all kinds, %s" % [met.keys()])
	check(page.face(_entry(wanted)).is_pinned, "the wanted one has a sign")
	profile.pinned = 0
	flow = _opened(DexPage.new(), profile)
	equal(flow.marked(), _entry(profile.owned()[-1]), "else it begins with the newest")


func test_the_upper_screen_tells_how_to_get_somebody() -> void:
	var profile: Profile = Profiles.evenings()
	var page: DexPage = DexPage.new()
	page.profile = profile
	for number: int in _generation(1):
		var known: DexEntry = profile.entry(number)
		var view: SpeciesUpper = page.portrait(_entry(number))
		equal(view.poster.headline == "???", known.state == DexEntry.State.UNKNOWN, "%s has its name" % known.record().title)
		equal(view.poster.is_secret, known.state == DexEntry.State.UNKNOWN, "or is a shape")
		if known.state != DexEntry.State.OWNED:
			check(known.how in (view.sentences if known.state == DexEntry.State.UNKNOWN else (view as DetailUpper).words), "how it joins")
		else:
			check((view as DetailUpper).words.any(func(one: String) -> bool: return one.begins_with(known.origin_text())), "where it comes from")


## Every name can be written in capitals. What the large typeface does not have may only be a sign at the end.
func test_the_large_typeface_has_every_name() -> void:
	for number: int in range(1, SpeciesBook.count() + 1):
		var title: String = SpeciesUpper.capitals(SpeciesBook.record(number).title)
		for i: int in title.length():
			check(Lettering.HUGE.has_char(title.unicode_at(i)), "%s in %s" % [title[i], title])
		var sign_at_end: String = SpeciesUpper.sign_of(SpeciesBook.record(number).title)
		check(sign_at_end == "" or Lettering.TEXT.has_char(sign_at_end.unicode_at(0)), "the small one has %s" % sign_at_end)


func test_the_shoulder_buttons_turn_the_tabs() -> void:
	var page: DexPage = DexPage.new()
	var flow: MenuFlow = _opened(page, Profiles.everything())
	for button: JoyButton in [JOY_BUTTON_RIGHT_SHOULDER, JOY_BUTTON_RIGHT_SHOULDER, JOY_BUTTON_LEFT_SHOULDER, JOY_BUTTON_LEFT_SHOULDER, JOY_BUTTON_LEFT_SHOULDER]:
		for down: bool in [true, false]:
			var event: InputEventJoypadButton = InputEventJoypadButton.new()
			event.button_index = button
			event.pressed = down
			Input.parse_input_event(event)
			Input.flush_buffered_events()
			_wait(page, 0.8)
		if button == JOY_BUTTON_RIGHT_SHOULDER:
			check(page.marked in [_entry(_start_of(2)), _entry(_start_of(3))], "one generation on, %s" % page.marked)
	equal(flow.marked(), _entry(1), "and back, but not over the end")


func test_everybody_can_be_sorted_by_value() -> void:
	var profile: Profile = Profiles.evenings()
	var page: DexPage = DexPage.new()
	var flow: MenuFlow = _opened(page, profile)
	var by_number: Array[StringName] = page.list.entries
	_sort(flow, &"order_values")
	equal(page.marked, DexPage.SORT, "the mark stays on the button")
	equal(page.tabs().size(), 7, "the sum and six values")
	for i: int in page.tabs().size():
		flow.mark(page.tabs()[i])
		page.step(_TICK)
		equal(page.tab_in_view(), page.tabs()[i], "marking a value is enough")
		equal(page.list.entries.size(), by_number.size(), "nobody is missing")
		var last: int = 9999
		for entry: StringName in page.list.entries:
			var record: SpeciesRecord = SpeciesBook.record(int(entry))
			if profile.entry(int(entry)).state == DexEntry.State.UNKNOWN:
				last = -1
				equal(page.face(entry).word, str(record.national), "a shape does not tell its value")
				continue
			var worth: int = record.total() if i == 0 else ValuesUpper.values_of(record)[i - 1]
			check(worth <= last, "%s comes behind those with more" % record.title)
			equal(page.face(entry).word, str(worth), "the value of %s" % record.title)
			last = worth
	flow.choose_entry(page.tabs()[2])
	equal(page.marked, page.list.entries[0], "taking a value leads to the best one")
	_sort(flow, &"order_size")
	equal(page.tabs().size(), 2, "height and weight")
	for tab: StringName in page.tabs():
		flow.mark(tab)
		page.step(_TICK)
		var largest: float = INF
		for entry: StringName in page.list.entries:
			if profile.entry(int(entry)).state == DexEntry.State.UNKNOWN:
				break
			var size: float = DexText.height_of(int(entry)) if tab == page.tabs()[0] else DexText.weight_of(int(entry))
			check(size <= largest, "%s comes behind the larger ones" % entry)
			largest = size
	_sort(flow, &"order_number")
	equal(page.list.entries, by_number, "and back to the numbers")
	equal(page.tab_in_view(), &"gen_1", "with the generations")


func test_sorting_everybody_does_not_make_the_menu_wait() -> void:
	var page: DexPage = DexPage.new()
	var flow: MenuFlow = _opened(page, Profiles.everything())
	var started: int = Time.get_ticks_usec()
	_sort(flow, &"order_values")
	var took: float = (Time.get_ticks_usec() - started) / 1000.0
	print("        sorting everybody takes %.1f ms" % took)
	check(took < 250.0, "it takes %.1f ms" % took)


func test_the_filter_leaves_a_type_and_those_that_are_missing() -> void:
	var profile: Profile = Profiles.evenings()
	var page: DexPage = DexPage.new()
	var flow: MenuFlow = _opened(page, profile)
	var everybody: int = page.list.entries.size()
	flow.choose_entry(DexPage.SORT)
	flow.choose_entry(&"type_%d" % PokeType.Kind.FIRE)
	flow.choose_entry(FilterPage.MISSING)
	flow.back()
	check(flow.page() == page and not page.list.entries.is_empty() and page.list.entries.size() < everybody, "fewer are left")
	for order: StringName in FilterPage._ORDERS:
		_sort(flow, order)
		for entry: StringName in page.list.entries:
			check(PokeType.Kind.FIRE in SpeciesBook.record(int(entry)).types and not profile.is_owned(int(entry)), "%s suits" % entry)
		for tab: StringName in page.tabs():
			flow.mark(tab)
			page.step(_TICK)
			check(page.list.has(page.first_behind(tab)), "a tab leads to somebody who is there")
			page.look(DexPage.COUNT)
			page.upper(tab)
	page.filter.clear()
	flow.refresh()
	equal(page.list.entries.size(), everybody, "and everybody is back")


func test_a_filter_never_leaves_an_empty_page() -> void:
	var profile: Profile = Profiles.everything()
	var filter: DexFilter = DexFilter.new()
	var page: FilterPage = FilterPage.new(filter)
	var flow: MenuFlow = _opened(page, profile)
	if profile.owned().size() == SpeciesBook.count():
		flow.choose_entry(FilterPage.MISSING)
		check(filter.is_open(), "nobody is missing")
	var dex: DexPage = DexPage.new()
	dex.filter.type = PokeType.Kind.ICE
	dex.filter.is_missing = true
	for number: int in range(1, SpeciesBook.count() + 1):
		profile.entry(number).state = DexEntry.State.OWNED
	_opened(dex, profile)
	check(dex.filter.is_open() and not dex.list.entries.is_empty(), "the last missing one has come, so the filter goes")


## Through the page of the filter and back.
func _sort(flow: MenuFlow, order: StringName) -> void:
	flow.choose_entry(DexPage.SORT)
	flow.choose_entry(order)
	flow.back()


# --- The page of one species


## The first number whose state is this one.
func _somebody(profile: Profile, state: DexEntry.State) -> int:
	for number: int in _generation(1):
		if profile.entry(number).state == state:
			return number
	check(false, "there is nobody with the state %d" % state)
	return 0


func _all_entries(page: MenuPage) -> Array[StringName]:
	var all: Array[StringName] = []
	for row: Array in page.rows():
		all.append_array(row)
	return all


func test_an_own_one_can_lead() -> void:
	var profile: Profile = Profiles.evenings()
	var number: int = profile.owned()[0]
	var page: SpeciesPage = SpeciesPage.new(number)
	var flow: MenuFlow = _opened(page, profile)
	equal(flow.marked(), &"lead", "this is what one wants most")
	check(not &"pin" in _all_entries(page), "nobody has to look for it any more")
	flow.choose()
	var next: ArenasPage = flow.page() as ArenasPage
	check(next != null, "it goes to the arenas")
	equal(next.leader, number, "with it as leader")
	flow.back()
	check(flow.page() == page and page.marked == &"lead", "and back")


func test_a_missing_one_becomes_the_next_goal() -> void:
	var profile: Profile = Profiles.evenings()
	var number: int = _somebody(profile, DexEntry.State.COUNTING)
	var page: SpeciesPage = SpeciesPage.new(number)
	var flow: MenuFlow = _opened(page, profile)
	equal(flow.marked(), &"pin", "first of all it can be pinned")
	check(not &"lead" in _all_entries(page), "but it cannot lead")
	flow.choose()
	equal(profile.pinned, number, "pinned")
	check(&"hunt" in _all_entries(page) and &"pin" in _all_entries(page), "now one can set out for it, or let it go")
	flow.choose_entry(&"hunt")
	var departure: DeparturePage = flow.page() as DeparturePage
	check(departure != null, "it is just one step to the round")
	equal(profile.goals().filter(func(goal: Goal) -> bool: return goal.is_pinned)[0].number, number, "that leads to it")
	flow.back()
	flow.choose_entry(&"pin")
	equal(profile.pinned, 0, "let go")
	check(not &"hunt" in _all_entries(page), "and everything is as before")


## Values and attacks are only for those the player has met.
func test_a_stranger_stays_a_stranger() -> void:
	var profile: Profile = Profiles.evenings()
	var number: int = _somebody(profile, DexEntry.State.UNKNOWN)
	var page: SpeciesPage = SpeciesPage.new(number)
	_opened(page, profile)
	equal(_all_entries(page), [&"pin", &"family", &"past", MenuPage.BACK] as Array[StringName], "no values and no attacks")
	var title: String = SpeciesBook.record(number).title
	for entry: StringName in _all_entries(page):
		var view: SpeciesUpper = page.upper(entry)
		check(view.poster.is_secret and view.poster.headline == "???", "a shape without a name at %s" % entry)
		check(not title in " ".join(page.look(entry).facts), "nor does %s tell it" % entry)
	for one: FamilyUpper.Member in FamilyUpper.of(profile, number):
		equal(one.title() == "???", profile.entry(one.number).state == DexEntry.State.UNKNOWN, "number %d of its family" % one.number)


## The heart is on its page. Whoever has it stands in front in every order, also when somebody is chosen for an arena.
func test_favorites_stand_in_front() -> void:
	var profile: Profile = Profiles.evenings()
	var number: int = profile.owned()[3]
	var page: SpeciesPage = SpeciesPage.new(number)
	var flow: MenuFlow = _opened(page, profile)
	equal(page.look(&"heart").facts, ["Keins"] as Array[String], "nobody has one at first")
	flow.choose_entry(&"heart")
	check(profile.entry(number).is_favorite and page.look(&"heart").glows, "now it is a favorite")
	for arena: StringName in [&"", profile.offers()[0].arena] as Array[StringName]:
		var all: PokemonPage = PokemonPage.new(arena)
		_opened(all, profile)
		for tab: StringName in all.tabs():
			all.turn_to(tab)
			equal([all.list.entries[0], all.list.entries.size()], [_entry(number), profile.owned().size()], "in front at %s" % tab)
		check(all.face(_entry(number)).is_favorite, "with a heart")
	check(Profile.new(JSON.parse_string(JSON.stringify(profile.to_table())) as Dictionary).entry(number).is_favorite, "it is saved")
	flow.choose_entry(&"heart")
	check(not profile.entry(number).is_favorite, "and taken away again")


## Every kind has a text in both languages, and its cry can be heard as often as one likes.
func test_the_entries_of_the_pokedex() -> void:
	for is_english: bool in [false, true]:
		Say.is_english = is_english
		for number: int in range(1, SpeciesBook.count() + 1):
			var text: String = DexText.of(number)
			check(text.length() > 10, "number %d says something" % number)
			for i: int in text.length():
				if text[i] != " " and not Lettering.TEXT.has_char(text.unicode_at(i)):
					check(false, "number %d: the typeface has no %s" % [number, text[i]])
	Say.is_english = false
	var page: SpeciesPage = SpeciesPage.new(25)
	var flow: MenuFlow = _opened(page, Profiles.everything())
	var heard: Array[int] = []
	flow.cry_wanted.connect(func(number: int) -> void: heard.append(number))
	flow.choose_entry(&"entry")
	flow.choose_entry(&"entry")
	equal(heard, [25, 25] as Array[int], "twice")
	var view: SpeciesUpper = page.upper(&"entry") as SpeciesUpper
	equal(view.sentences, ["0,4 m groß, 6,0 kg schwer.", DexText.of(25)] as Array[String], "its size and the text are above")
	equal(view.poster.kicker, "MAUS-POKÉMON", "what it is")


func test_everybody_has_a_size_and_a_kind() -> void:
	for is_english: bool in [false, true]:
		Say.is_english = is_english
		for number: int in range(1, SpeciesBook.count() + 1):
			var title: String = SpeciesUpper.capitals(DexText.kind_of(number))
			check(title.ends_with("POKÉMON"), "number %d is a kind of Pokémon" % number)
			for i: int in title.length():
				if title[i] != " " and not (Lettering.MEDIUM.has_char(title.unicode_at(i)) and Lettering.SMALL.has_char(title.unicode_at(i))):
					check(false, "number %d: the typeface has no %s" % [number, title[i]])
	Say.is_english = false
	for number: int in range(1, SpeciesBook.count() + 1):
		check(DexText.height_of(number) > 0.0 and DexText.weight_of(number) > 0.0, "number %d has a size" % number)
	var alola: int = range(1026, SpeciesBook.count() + 1).filter(func(number: int) -> bool: return SpeciesBook.record(number).key == "exeggutor_alola")[0]
	equal([DexText.height_of(103), DexText.height_of(alola)], [2.0, 10.9], "a regional form has its own")


func test_whom_one_hears() -> void:
	var profile: Profile = Profiles.evenings()
	for state: DexEntry.State in [DexEntry.State.UNKNOWN, DexEntry.State.COUNTING, DexEntry.State.OWNED]:
		var number: int = _somebody(profile, state)
		var page: SpeciesPage = SpeciesPage.new(number)
		page.profile = profile
		equal(page.voice(), number if state != DexEntry.State.UNKNOWN else 0, "number %d" % number)


func test_the_colours_of_a_shiny_one() -> void:
	var profile: Profile = Profiles.evenings()
	var shiny: int = profile.owned().filter(profile.is_shiny)[0]
	var page: SpeciesPage = SpeciesPage.new(shiny)
	var flow: MenuFlow = _opened(page, profile)
	check((page.upper(&"lead") as SpeciesUpper).is_shiny, "at first its best colours")
	var turned: Array[bool] = []
	flow.turned_over.connect(func() -> void: turned.append(true))
	var before: String = page.upper_key(&"shine")
	flow.choose_entry(&"shine")
	equal(turned.size(), 1, "both screens show it")
	check(not (page.upper(&"lead") as SpeciesUpper).is_shiny and page.upper_key(&"shine") != before, "the usual ones for a while")
	flow.choose_entry(&"shine")
	check((page.upper(&"lead") as SpeciesUpper).is_shiny, "and back")
	var plain: int = profile.owned().filter(func(number: int) -> bool: return not profile.is_shiny(number))[0]
	page = SpeciesPage.new(plain)
	_opened(page, profile)
	check(not &"shine" in _all_entries(page), "nothing to switch without a shiny one")


func test_all_attacks_can_be_seen() -> void:
	var longest: int = 1
	for number: int in range(1, SpeciesBook.count() + 1):
		if number != 132 and AttackBook.possible(SpeciesBook.record(number)).size() > AttackBook.possible(SpeciesBook.record(longest)).size():
			longest = number
	var profile: Profile = Profiles.everything()
	var page: SpeciesPage = SpeciesPage.new(longest)
	var flow: MenuFlow = _opened(page, profile)
	var record: SpeciesRecord = SpeciesBook.record(longest)
	flow.mark(&"moves")
	var parts: Dictionary[int, bool] = {}
	for i: int in MovesUpper.parts(page._known, page.room.upper.y):
		parts[(page.upper(&"moves") as MovesUpper).part] = true
		flow.choose()
	equal(parts.size(), ceili(AttackBook.possible(record).size() / 5.0), "%s has %d of them, five at a time" % [record.title, AttackBook.possible(record).size()])
	equal((page.upper(&"moves") as MovesUpper).part, 0, "then it begins again")


## Every species of the first five generations looked different before, and the page leads through all pictures.
func test_earlier_pictures() -> void:
	var page: SpeciesPage = SpeciesPage.new(6)
	var flow: MenuFlow = _opened(page, Profiles.everything())
	flow.mark(&"retro")
	var looks: Array[RetroBook.Look] = RetroBook.of(6)
	var seen: Dictionary[String, bool] = {}
	for look: RetroBook.Look in looks:
		seen[(page.upper(&"retro") as RetroUpper).sentences[0]] = true
		flow.choose()
	check(looks.size() > 8 and seen.size() == looks.size(), "%d pictures, each from another game" % looks.size())
	equal((page.upper(&"retro") as RetroUpper).part, 0, "then it begins again")
	for number: int in range(1, 494):
		check(RetroBook.of(number).size() > 1, "number %d has some" % number)
		var last: HeroPicture = RetroBook.of(number)[-1].picture()
		check(last.get_width() > 8 and last.get_width() <= 96 and last.get_height() <= 96, "number %d can be drawn" % number)
	_opened(SpeciesPage.new(906), Profiles.everything())
	check(RetroBook.of(906).is_empty() and not _all_entries(flow.page() as SpeciesPage).is_empty(), "the later ones have none")


## The big pictures move for a moment when they arrive. Those of older games have only one frame and have to stay visible.
func test_pictures_of_older_games_do_not_vanish() -> void:
	var sheet: Sheet = (load("res://src/menu/look/sheet.tscn") as PackedScene).instantiate()
	(Engine.get_main_loop() as SceneTree).root.add_child(sheet)
	var profile: Profile = Profiles.everything()
	for view: PageView in [DetailUpper.new(profile, 98, false), RetroUpper.new(profile, 98, 2)] as Array[PageView]:
		sheet.show_view(view, Herd.new())
		view.age = 0.3
		sheet._refresh()
		var hero: ShaderMaterial = (sheet.get_node("Hero") as ColorRect).material
		equal((hero.get_shader_parameter("cell") as Vector2).x, 0.0 if view is RetroUpper else 1.0, "the frame of %s" % (view.get_script() as Script).get_global_name())
	sheet.free()


## What was never used in a round stays a shadow, and what was used stays known after the next start.
func test_attacks_are_unlocked_by_rounds() -> void:
	var profile: Profile = Profile.new({ "luck": 1 })
	profile.choose_first(4)
	equal(MovesUpper.count_of(profile.entry(4)).get_slice(" ", 0), "0", "nothing at first")
	var notes: RoundLog = RoundLog.new(profile.setup_for(4, &"volcano"))
	notes.learned("ember")
	notes.defeated(16)
	notes.evolved_into(5)
	notes.learned("slash")
	var result: RoundResult = RoundMemory.result_from(JSON.parse_string(JSON.stringify(RoundMemory.of_result(notes.copy()))) as Dictionary)
	equal(result.learned, { 4: PackedStringArray(["ember"]), 5: PackedStringArray(["ember", "slash"]) } as Dictionary[int, PackedStringArray], "a file keeps it")
	result.level = 20
	profile.finish_round(result)
	var again: Profile = Profile.new(JSON.parse_string(JSON.stringify(profile.to_table())) as Dictionary)
	equal([again.entry(4).moves, again.entry(5).moves], [PackedStringArray(["ember"]), PackedStringArray(["ember", "slash"])], "each stage has its own")
	equal(MovesUpper.count_of(again.entry(4)).get_slice(" ", 0), "1", "one is known")
	for number: int in [4, 129, 132, 1025]:
		var all: Array[LearnedMove] = AttackBook.possible(SpeciesBook.record(number))
		check(all.any(func(learned: LearnedMove) -> bool: return learned.move == AttackBook.first_for(SpeciesBook.record(number)).move), "the first attack of %d is among them" % number)
		check(range(1, 101).all(func(level: int) -> bool: return AttackBook.learnable(SpeciesBook.record(number), level).all(func(attack: AttackData) -> bool: return all.any(func(learned: LearnedMove) -> bool: return learned.move == attack.move))), "and all that %d can be offered" % number)


## Taking the family again and again leads through all of them and never fills the way back.
func test_through_the_family() -> void:
	var profile: Profile = Profiles.evenings()
	var family: Array[int] = []
	for number: int in _generation(1): # the first one with three stages, and that everybody knows already
		var stages: Array[int] = []
		stages.assign(FamilyUpper.of(profile, number).map(func(one: FamilyUpper.Member) -> int: return SpeciesBook.record(one.number).stage))
		if family.is_empty() and stages.size() == 3:
			family.assign(FamilyUpper.of(profile, number).map(func(one: FamilyUpper.Member) -> int: return one.number))
		for i: int in range(1, stages.size()):
			check(stages[i] >= stages[i - 1], "stage by stage in the family of %d" % number)
	var everything: Profile = Profiles.everything()
	var grown: int = _generation(1).filter(func(number: int) -> bool: return FamilyUpper.of(everything, number).size() > FamilyUpper.of(profile, number).size()).size()
	check(grown > 0, "%d families grow with later generations" % grown)
	var flow: MenuFlow = MenuFlow.new(profile)
	flow.start()
	flow.open(SpeciesPage.new(family[0]))
	var met: Array[int] = []
	for i: int in 3:
		flow.choose_entry(&"family")
		met.append((flow.page() as SpeciesPage).number)
		equal(flow.marked(), &"family", "the mark stays")
	equal(met, [family[1], family[2], family[0]] as Array[int], "one after the other")
	flow.back()
	check(not flow.page() is SpeciesPage, "a single step back")


func test_what_the_family_still_needs() -> void:
	var profile: Profile = Profiles.evenings()
	for number: int in _generation(1):
		for one: FamilyUpper.Member in FamilyUpper.of(profile, number):
			var entry: DexEntry = profile.entry(one.number)
			check(one.word != "", "%s says something" % entry.record().title)
			equal(one.is_owned, entry.state == DexEntry.State.OWNED, "%s is there" % entry.record().title)
			if entry.state == DexEntry.State.COUNTING:
				equal(one.word, "Noch %s" % LocalText.count(entry.price - entry.defeated), "what the egg of %s still costs" % entry.record().title)


func test_the_best_value_is_named() -> void:
	for number: int in range(1, SpeciesBook.count() + 1):
		var values: PackedInt32Array = ValuesUpper.values_of(SpeciesBook.record(number))
		var sum: int = 0
		for value: int in values:
			sum += value
		equal(sum, SpeciesBook.record(number).total(), "the values of %d" % number)
		var best: String = ValuesUpper.best_of(SpeciesBook.record(number))
		equal(int(best.get_slice(" ", best.get_slice_count(" ") - 1)), Array(values).max(), "the best one of %d: %s" % [number, best])


# --- The own ones and who leads

func _numbers(page: SpeciesGrid) -> Array[int]:
	var all: Array[int] = []
	for entry: StringName in page.list.entries:
		all.append(int(entry))
	return all


func test_the_own_ones_in_three_orders() -> void:
	var profile: Profile = Profiles.evenings()
	var page: PokemonPage = PokemonPage.new()
	var flow: MenuFlow = _opened(page, profile)
	var newest: Array[int] = profile.owned()
	newest.reverse()
	equal(_numbers(page), newest, "at first the newest")
	equal(flow.marked(), _entry(newest[0]), "and it is marked")
	flow.mark(PokemonPage.LEVEL)
	var above: String = (page.upper(PokemonPage.LEVEL) as SpeciesUpper).poster.headline
	page.step(_TICK)
	var levels: Array[int] = []
	for number: int in _numbers(page):
		levels.append(profile.entry(number).best_level)
	for i: int in range(1, levels.size()):
		check(levels[i] <= levels[i - 1], "level %d after %d" % [levels[i], levels[i - 1]])
	equal(above, SpeciesUpper.capitals(SpeciesBook.record(_numbers(page)[0]).title), "the tab shows the first one above")
	flow.choose_entry(PokemonPage.TYPE)
	equal(flow.marked(), page.list.entries[0], "taking a tab leads to its first one")
	var types: Array[int] = []
	for number: int in _numbers(page):
		if types.is_empty() or types[-1] != SpeciesBook.record(number).types[0]:
			types.append(SpeciesBook.record(number).types[0])
	var sorted: Array[int] = types.duplicate()
	sorted.sort()
	equal(types, sorted, "every type once, one after the other")
	var some: StringName = page.list.entries[5]
	flow.choose_entry(some)
	check(flow.page() is SpeciesPage and (flow.page() as SpeciesPage).number == int(some), "taking one opens its page")


func test_who_suits_an_arena() -> void:
	var profile: Profile = Profiles.evenings()
	for arena: StringName in [&"village_green", &"volcano", &"jungle"]:
		var departure: DeparturePage = DeparturePage.new(arena)
		var flow: MenuFlow = _opened(departure, profile)
		flow.choose_entry(&"leader")
		var page: PokemonPage = flow.page() as PokemonPage
		equal(flow.marked(), _entry(profile.best_leader(arena)), "the recommended one comes first")
		equal((page.portrait(flow.marked()) as SpeciesUpper).badge, "EMPFOHLEN", "and says so")
		var lamps: Array[int] = []
		for entry: StringName in page.list.entries.slice(1):
			lamps.append(page.face(entry).fits)
		for i: int in range(1, lamps.size()):
			check(lamps[i] <= lamps[i - 1], "the better ones come first in %s" % arena)
		check(lamps[0] > lamps[-1], "there is a difference in %s" % arena)
		var other: StringName = page.list.entries[7]
		flow.choose_entry(other)
		check(flow.page() == departure, "taking one leads back")
		equal(departure.leader, int(other), "and it leads now")


## The lamps and the sentences say the same: whoever suits an arena is strong there.
func test_what_somebody_is_good_for_in_an_arena() -> void:
	for arena: ArenaTable.Arena in ArenaTable.all():
		var page: PokemonPage = PokemonPage.new(arena.id)
		var flow: MenuFlow = _opened(page, Profiles.everything())
		var good: StringName = page.list.entries[1] # the first one is recommended for other reasons
		var bad: StringName = page.list.entries[-1]
		equal(page.face(good).fits, 3, "three lamps in %s" % arena.id)
		check(page.face(bad).fits < 2, "but not for the last one")
		var words: Array[String] = (page.portrait(good) as DetailUpper).words
		check(words[0].begins_with("Stark gegen ") and words[0].ends_with("."), "it says why: %s" % words[0])
		for type: PokeType.Kind in arena.types:
			var is_strong: bool = SpeciesBook.record(int(good)).types.any(func(own: PokeType.Kind) -> bool: return PokeType.effectiveness(own, [type]) > 1.0)
			equal(PokeType.title(type) in words[0], is_strong, "%s in %s" % [PokeType.title(type), words[0]])
		check(flow.page() == page, "still there")


func test_nobody_chatters_while_the_mark_runs() -> void:
	var page: PokemonPage = PokemonPage.new()
	var flow: MenuFlow = _opened(page, Profiles.evenings())
	var heard: Array[int] = []
	var listen: Callable = func(_to: StringName) -> void:
		if heard.is_empty() or heard[-1] != page.voice():
			heard.append(page.voice())
	flow.moved.connect(listen)
	flow.moved.connect(func(_to: StringName) -> void: page.upper(page.marked))
	_wait(page, 1.0)
	flow.move(Vector2i.RIGHT)
	equal(heard, [int(page.list.entries[1])] as Array[int], "a single step is heard")
	for i: int in 8:
		_wait(page, 0.12)
		flow.move(Vector2i.DOWN if i % 2 == 0 else Vector2i.RIGHT)
	equal(heard.size(), 1, "but not everybody on the way")
	flow.mark(MenuPage.BACK)
	equal(page.voice(), 0, "nor the way back")
	check(not DexPage.new().has_method("voice") or DexPage.new().call("voice") == 0, "the grid of all species is silent")


func test_the_first_few_are_large() -> void:
	var page: PokemonPage = PokemonPage.new()
	_opened(page, Profiles.newcomer())
	check(page.list.entries.size() <= 6 and page.list.columns == 3, "three beside each other")
	page = PokemonPage.new()
	_opened(page, Profiles.evenings())
	equal(page.list.columns, 5, "later there are five")
