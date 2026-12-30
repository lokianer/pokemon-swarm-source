extends TestCase
## The menus: where every key leads, that nobody gets stuck, that everything can be read and touched on every screen, and that
## a round begins, rests and ends as it should.

const _DIRECTIONS: Array[Vector2i] = [Vector2i.LEFT, Vector2i.RIGHT, Vector2i.UP, Vector2i.DOWN]


# --- Where everything leads

func _at(steps: Array[StringName], profile: Profile = Profiles.evenings()) -> MenuFlow:
	var flow: MenuFlow = MenuFlow.new(profile)
	flow.field = _field()
	for entry: StringName in steps:
		flow.choose_entry(entry)
	return flow


func _name(page: MenuPage) -> String:
	return (page.get_script() as Script).get_global_name()


var _fields: Array[Battlefield] = []


## Somebody in the middle of a round. It goes with the test.
func _field() -> Battlefield:
	if _fields.is_empty():
		var field: Battlefield = (load("res://src/battlefield/battlefield.tscn") as PackedScene).instantiate()
		tree.root.add_child(field)
		field.begin(Setups.round_of(101))
		field.set_physics_process(false)
		for item: StatUpgrade in field.round_data.upgrades.slice(0, 5):
			field.sheet.add(item)
		for attack: AttackData in AttackBook.learnable(field.sheet.species.record(), 60):
			if field.attacks.slots.size() < 4:
				field.attacks.learn(attack)
		for number: int in [25, 16]:
			field.helpers.add(number, field.player, 20)
		_fields.append(field)
	return _fields[0]


func _notification(what: int) -> void:
	if what == NOTIFICATION_PREDELETE:
		for field: Battlefield in _fields:
			field.queue_free()


func test_the_title_leads_on() -> void:
	for action: StringName in [&"choose", &"start"]:
		var flow: MenuFlow = MenuFlow.new(Profiles.evenings())
		equal(_name(flow.page()), "TitlePage", "it begins with the title")
		flow.call(action)
		equal(_name(flow.page()), "MainPage", "%s opens the main menu" % action)
		equal(flow.marked(), &"go", "the next goal is marked")
	equal(_name(_at([&"start"], Profiles.fresh()).page()), "FirstPage", "who has nobody yet chooses first")


func test_a_new_generation_asks_for_a_starter() -> void:
	var data: Dictionary = Profiles.evenings().to_table()
	(data["collection"] as Dictionary)["pokemon"] = range(1, 152).map(func(number: int) -> Dictionary: return { "number": number, "origin": "egg" })
	var profile: Profile = Profile.new(data)
	var flow: MenuFlow = _at([&"start"], profile)
	equal([_name(flow.page()), flow.marked()], ["StarterPage", &"152"], "before the main menu")
	for room: MenuRoom in _rooms():
		flow.room = room
		flow.refresh()
		var view: EntriesLower = flow.page().lower(flow.marked()) as EntriesLower
		_check_words(view, "StarterPage at %s" % room.lower)
		_check_surfaces(view, "StarterPage at %s" % room.lower)
	flow.back()
	equal(_name(flow.page()), "TitlePage", "back goes to the title")
	flow.choose()
	equal(_name(flow.page()), "StarterPage", "and it asks again")
	flow.choose_entry(&"158")
	equal([_name(flow.page()), profile.is_owned(158)], ["MainPage", true], "then the main menu")
	flow.open(DexPage.new())
	flow.back()
	equal(_name(flow.page()), "MainPage", "only once")


func test_a_round_that_was_interrupted_is_shown_once() -> void:
	var profile: Profile = Profiles.evenings()
	profile.recovered = RoundReward.new()
	var flow: MenuFlow = _at([&"start"], profile)
	equal(_name(flow.page()), "ResultPage", "after the title")
	flow.page().step(1.0)
	flow.choose()
	flow.page().step(1.0)
	flow.choose_entry(&"menu")
	equal(_name(flow.page()), "MainPage", "and then the main menu")
	flow.back()
	flow.choose()
	equal(_name(flow.page()), "MainPage", "not a second time")


func test_moving_through_the_main_menu() -> void:
	var flow: MenuFlow = _at([&"start"])
	var way: Array[StringName] = []
	flow.moved.connect(func(entry: StringName) -> void: way.append(entry))
	for direction: Vector2i in [Vector2i.DOWN, Vector2i.DOWN, Vector2i.RIGHT, Vector2i.DOWN, Vector2i.DOWN, Vector2i.DOWN, Vector2i.UP]:
		flow.move(direction)
	equal(way, [&"arenas", &"pokemon", &"dex", &"more", &"leave", &"go", &"leave"] as Array[StringName], "the side is kept across wide entries")
	flow.mark(&"leave")
	flow.move(Vector2i.DOWN)
	equal(flow.marked(), &"go", "the end leads to the beginning")
	flow.mark(&"more")
	way.clear()
	flow.mark(&"more")
	equal(way, [] as Array[StringName], "nothing is told when the mark stays where it is")


## Every page there is: a class in a file that ends with _page.gd.
func _pages() -> Array[Script]:
	var found: Array[Script] = []
	var folders: Array[String] = ["res://src/menu"]
	while not folders.is_empty():
		var folder: String = folders.pop_back()
		for inner: String in DirAccess.get_directories_at(folder):
			folders.append(folder + "/" + inner)
		for file: String in DirAccess.get_files_at(folder):
			if file.ends_with("_page.gd") and not file in ["menu_page.gd", "starter_page.gd"]: # that one needs a new generation and has its own test
				found.append(load(folder + "/" + file) as Script)
	return found


## A page of its own on top of the main menu. All of them can be made without anything.
func _opened(script: Script, profile: Profile, room: MenuRoom = MenuRoom.new()) -> MenuFlow:
	var flow: MenuFlow = _at([&"start"], profile)
	flow.room = room
	flow.field = _field()
	flow.open((script as GDScript).new() as MenuPage)
	return flow


func test_every_entry_can_be_marked_with_the_keys() -> void:
	for script: Script in _pages():
		var flow: MenuFlow = _opened(script, Profiles.evenings())
		var all: Dictionary[StringName, bool] = {}
		for row: Array in flow.page().all_rows():
			for entry: StringName in row:
				all[entry] = false
		var rows: int = flow.page().all_rows().size()
		for i: int in rows + 1: # down through all rows, and each of them from side to side
			var list: MenuList = flow.page().list
			var is_grid: bool = list != null and list.columns > 1 and list.has(flow.marked())
			for k: int in list.entries.size() if is_grid else 0: # to its beginning, and then through the whole of it
				flow.move(Vector2i.LEFT)
			for k: int in list.entries.size() + 1 if is_grid else 9:
				if all.has(flow.marked()):
					all[flow.marked()] = true
				if (is_grid or k < 8) and flow.marked() != &"" and not flow.page().turn(flow.marked(), 0):
					flow.move(Vector2i.RIGHT)
			flow.move(Vector2i.DOWN)
		equal(all.keys().filter(func(entry: StringName) -> bool: return not all[entry]), [], "never marked on %s" % script.get_global_name())


## Opens everything that can be opened, and from everywhere the way back ends at the main menu or in the round.
func test_there_is_no_dead_end() -> void:
	var seen: Dictionary[String, bool] = {}
	var ways: Array[Array] = [[&"start"], [&"start", &"go"]]
	while not ways.is_empty():
		var way: Array = ways.pop_back()
		var flow: MenuFlow = _walk(way)
		var name: String = _name(flow.page()) + (" in a round" if flow.is_in_round() else "")
		if seen.has(name):
			continue
		seen[name] = true
		if flow.page() is RoundPage:
			ways.append(way + [&"START"])
			continue
		var rows: Array[Array] = flow.page().all_rows()
		for row: Array in rows if flow.page().list == null or rows.size() < 14 else rows.slice(0, 2) + rows.slice(-1):
			for entry: StringName in row:
				ways.append(way + [entry])
		for i: int in 8:
			if not (flow.page() is MainPage or flow.page() is RoundPage):
				flow.back()
		check(flow.page() is MainPage or flow.page() is RoundPage or flow.page() is TitlePage, "the way back from %s ends on %s" % [name, _name(flow.page())])
	for name: String in ["ArenasPage", "AllArenasPage", "DeparturePage", "PokemonPage", "SpeciesPage", "DexPage", "MorePage", "TrainerPage", "TrainerPartPage", "TitlesPage", "BagPage", "LotteryPage", "NestPage", "StatisticsPage", "SettingsPage", "StartPage in a round", "ValuesPage in a round", "AttacksPage in a round", "GiveUpPage in a round", "DexPage in a round", "SettingsPage in a round"]:
		check(seen.has(name), "%s can be reached, only %s" % [name, seen.keys()])
	Say.is_english = false # it has pressed the language as well


func _walk(way: Array) -> MenuFlow:
	var flow: MenuFlow = MenuFlow.new(Profiles.with_a_mark() if &"nest" in way else Profiles.evenings())
	for step: StringName in way:
		if step == &"START":
			flow.field = _field()
			flow.start()
		else:
			flow.choose_entry(step)
	return flow


func test_back_closes_one_page_and_keeps_the_mark() -> void:
	for entry: StringName in [&"arenas", &"pokemon", &"dex", &"nest", &"more", &"settings"]:
		var flow: MenuFlow = _at([&"start", entry])
		check(not flow.page() is MainPage, "%s opens a page" % entry)
		var told: Array[int] = [0]
		flow.went_back.connect(func() -> void: told[0] += 1)
		flow.back()
		equal(_name(flow.page()), "MainPage", "back from %s" % entry)
		equal(flow.marked(), entry, "%s is still marked" % entry)
		equal(told[0], 1, "it is told once")
		flow.choose()
		flow.choose_entry(MenuPage.BACK)
		equal(flow.marked(), entry, "the entry for going back does the same")
	var title: MenuFlow = MenuFlow.new(Profiles.evenings())
	title.back()
	equal(_name(title.page()), "TitlePage", "nothing lies below the title")


func test_the_head_says_where_the_player_is() -> void:
	equal(_at([&"start"]).trail(), PackedStringArray(["HAUPTMENÜ"]), "the main menu")
	equal(_at([&"start", &"dex"]).trail(), PackedStringArray(["POKÉDEX"]), "a page on it")
	equal(_at([&"start", &"dex", &"25"]).trail(), PackedStringArray(["POKÉDEX", "PIKACHU"]), "a page on that one")
	var flow: MenuFlow = _at([])
	flow.show_round()
	flow.start()
	flow.choose_entry(&"values")
	equal(flow.trail(), PackedStringArray(["PAUSE", "WERTE"]), "in a round")
	for script: Script in _pages():
		if not script.get_global_name() in [&"TitlePage", &"RoundPage"]:
			for room: MenuRoom in _rooms():
				var page: MenuPage = _opened(script, Profiles.evenings(), room).page()
				check(not page.title().ends_with("PAGE") and page.title() != "", "%s has a title" % script.get_global_name())
				check(_head_width(page.title(), room.lower.x) <= EntriesLower.room_for_head(room.lower.x), "%s fits at %s" % [page.title(), room.lower])
	for arena: ArenaData in ArenaBook.all():
		check(_head_width(arena.title.to_upper(), 230.0) <= EntriesLower.room_for_head(230.0), "%s fits" % arena.title)


func _head_width(text: String, wide: float) -> float:
	return Lettering.width(EntriesLower.head_font(text, wide), text)


func test_the_start_menu_opens_and_closes() -> void:
	var flow: MenuFlow = _at([&"start", &"go"])
	flow.field = _field()
	equal(_name(flow.page()), "RoundPage", "a round has no menu")
	equal(flow.marked(), &"", "and nothing is marked")
	flow.start()
	equal(_name(flow.page()), "StartPage", "Start opens the start menu")
	flow.start()
	equal(_name(flow.page()), "RoundPage", "Start closes it")
	flow.back()
	equal(_name(flow.page()), "StartPage", "the back button of a phone opens it, too")
	flow.back()
	equal(_name(flow.page()), "RoundPage", "and closes it")
	for entry: StringName in [&"values", &"attacks", &"dex", &"settings", &"give_up"]:
		flow.start()
		flow.choose_entry(entry)
		check(not flow.page() is StartPage and not flow.page() is RoundPage, "%s opens a page" % entry)
		flow.back()
		equal(_name(flow.page()), "StartPage", "%s goes back to the start menu, not to the main menu" % entry)
		flow.choose_entry(entry)
		flow.start()
		equal(_name(flow.page()), "RoundPage", "Start leads from %s straight back into the round" % entry)
		flow.start()
		equal(flow.marked(), &"resume", "the start menu always begins with going on")
		flow.start()


func test_giving_up_needs_a_second_step() -> void:
	var flow: MenuFlow = _at([&"start", &"go"])
	flow.field = _field()
	var given_up: Array[int] = [0]
	flow.give_up_wanted.connect(func() -> void: given_up[0] += 1)
	flow.start()
	flow.choose_entry(&"give_up")
	equal(given_up[0], 0, "not yet")
	equal(flow.marked(), &"keep_on", "the harmless answer is marked")
	flow.choose()
	equal(_name(flow.page()), "RoundPage", "which goes on")
	flow.start()
	flow.choose_entry(&"give_up")
	flow.choose_entry(&"give_up_now")
	equal(given_up[0], 1, "now")


func test_the_side_of_the_marked_entry_counts() -> void:
	var flow: MenuFlow = _at([&"start"])
	flow.mark(&"dex")
	flow.choose()
	flow.back()
	flow.move(Vector2i.DOWN)
	equal(flow.marked(), &"more", "below the one that is marked again")
	flow.mark(&"pokemon")
	flow.move(Vector2i.DOWN)
	equal(flow.marked(), &"nest", "a finger changes the side as well")


func test_the_signals_for_sound() -> void:
	var flow: MenuFlow = MenuFlow.new(Profiles.evenings())
	var heard: Array[String] = []
	flow.moved.connect(func(entry: StringName) -> void: heard.append("moved " + entry))
	flow.chosen.connect(func(entry: StringName) -> void: heard.append("chosen " + entry))
	flow.went_back.connect(func() -> void: heard.append("back"))
	flow.round_wanted.connect(func(setup: RoundSetup) -> void: heard.append("round" if setup.leader > 0 else "nobody"))
	flow.leave_wanted.connect(func() -> void: heard.append("leave"))
	flow.choose()
	flow.move(Vector2i.UP)
	flow.move(Vector2i.RIGHT)
	flow.choose()
	flow.mark(&"nest")
	flow.choose()
	flow.back()
	flow.choose_entry(&"go")
	equal(heard, ["chosen start", "moved settings", "moved leave", "chosen leave", "leave", "moved nest", "chosen nest", "back", "moved go", "chosen go", "round"] as Array[String], "one for each step")


# --- What can be read and touched

func _room(upper: Vector2, lower: Vector2, joined: bool) -> MenuRoom:
	var room: MenuRoom = MenuRoom.new()
	room.upper = upper
	room.lower = lower
	room.is_joined = joined
	room.lower_at = Vector2(0, upper.y) if joined else Vector2(upper.x, 0) if lower.y == upper.y and lower.x < 300.0 else Vector2(85, 286)
	return room


## Two screens, then one upright and one wide display, each at its smallest and its largest.
func _rooms() -> Array[MenuRoom]:
	return [
		_room(Vector2(480, 270), Vector2(310, 270), false),
		_room(Vector2(270, 324), Vector2(270, 276), true), _room(Vector2(270, 250), Vector2(270, 230), true),
		_room(Vector2(324, 270), Vector2(276, 270), false), _room(Vector2(292, 270), Vector2(248, 270), false),
	]


func test_every_page_fits_on_every_screen() -> void:
	for profile: Profile in [Profiles.with_a_mark(), Profiles.everything(), Profiles.newcomer(), Profiles.fresh()]:
		for script: Script in _pages():
			if profile.needs_first_choice() and not script.get_global_name() in [&"FirstPage", &"TitlePage"]:
				continue
			for room: MenuRoom in _rooms():
				var flow: MenuFlow = _opened(script, profile, room)
				var page: MenuPage = flow.page()
				var where: String = "%s at %s" % [script.get_global_name(), room.lower]
				var view: EntriesLower = page.lower(page.marked) as EntriesLower
				if view == null:
					continue
				_check_words(view, where)
				_check_surfaces(view, where)
				if page is ResultPage: # and how it looks in the end
					page.step(1.0)
					page.tap()
					view = page.lower(page.marked) as EntriesLower
					_check_words(view, where)
					_check_surfaces(view, where)


## Shiny or not, own, seen or the goal: "3 von 14" and all the others stay where they are.
func test_no_entry_of_a_species_loses_its_fact() -> void:
	var profile: Profile = Profiles.everything()
	for shiny: bool in [false, true]:
		for state: DexEntry.State in [DexEntry.State.OWNED, DexEntry.State.SEEN, DexEntry.State.UNKNOWN]:
			for room: MenuRoom in _rooms():
				for has_goal: bool in [false, true]:
					var page: SpeciesPage = SpeciesPage.new(122)
					page.profile = profile
					page.room = room
					page.read()
					page._known.shiny = shiny
					page._known.state = state
					page._goal = profile.goals()[0] if has_goal and state != DexEntry.State.OWNED else null
					profile.pinned = 122 if page._goal else 0
					var view: EntriesLower = EntriesLower.new(page, page.rows()[0][0] as StringName)
					var where: String = "%s, state %d, shiny %s, goal %s" % [room.lower, state, shiny, has_goal]
					for cell: EntriesLower.Cell in view.cells:
						check(cell.facts.size() > 0 or cell.look.facts.is_empty() and cell.look.text == "", "%s: %s says nothing" % [where, cell.entry])
					_check_words(view, where)
					_check_surfaces(view, where)


func test_the_guide_opens_no_browser_here() -> void:
	WebPage.last = ""
	SettingsPage.new().choose(&"guide")
	equal(WebPage.last, SettingsPage.guide_page(), "the page of the guide")
	equal(DisplayServer.get_name(), "headless", "no window, so nothing opens")


func test_the_main_menu_has_room_for_a_new_version() -> void:
	UpdateCheck.newer = "10.10.10"
	for is_english: bool in [false, true]:
		Say.is_english = is_english
		for profile: Profile in [Profiles.with_a_mark(), Profiles.everything(), Profiles.newcomer()]:
			for room: MenuRoom in _rooms():
				var page: MenuPage = _opened(MainPage, profile, room).page()
				var view: EntriesLower = page.lower(&"update") as EntriesLower
				_check_words(view, "main menu at %s" % room.lower)
				_check_surfaces(view, "main menu at %s" % room.lower)
	Say.is_english = false
	UpdateCheck.newer = ""


func _check_words(view: EntriesLower, where: String) -> void:
	for cell: EntriesLower.Cell in view.cells:
		var lines: Array[String] = [cell.look.title]
		lines.append_array(cell.facts)
		if view.size.y > 240.0:
			var wanted: String = cell.look.text.replace(" ", "") if cell.look.text else "".join(cell.look.facts.slice(0, 1)).replace(" ", "")
			check("".join(cell.facts).replace(" ", "").begins_with(wanted), "%s: \"%s\" on %s can be read" % [where, wanted, cell.entry])
		for i: int in lines.size():
			var font: FontFile = cell.font if i == 0 else Lettering.TEXT
			var at: Vector2 = cell.title_at if i == 0 else cell.title_at + Vector2(1.0, cell.first_fact + (i - 1) * EntriesLower.LINE)
			var wide: float = Lettering.width(font, lines[i])
			for corner: Vector2 in [Vector2(0, 1), Vector2(0, -Lettering.CAPITAL[font]), Vector2(wide, 1.0 - wide * Slant.RISE), Vector2(wide, -Lettering.CAPITAL[font] - wide * Slant.RISE)]:
				var place: Vector2 = at + corner
				if lines[i] != "" and not (Geometry2D.is_point_in_polygon(place, cell.outline) and Rect2(Vector2.ZERO, view.size).grow(-3.0).has_point(place)):
					check(false, "%s: \"%s\" reaches %s" % [where, lines[i], place])
					break
			checks += 1


func _check_surfaces(view: EntriesLower, where: String) -> void:
	var outlines: Dictionary[StringName, PackedVector2Array] = view.outlines()
	for entry: StringName in outlines:
		var seen: float = 0.0
		for part: PackedVector2Array in Geometry2D.intersect_polygons(outlines[entry], [Vector2.ZERO, Vector2(view.size.x, 0), view.size, Vector2(0, view.size.y)] as PackedVector2Array):
			var left: float = INF
			var right: float = -INF
			var area: float = 0.0
			for i: int in part.size():
				var next: Vector2 = part[(i + 1) % part.size()]
				area += (part[i].x * next.y - next.x * part[i].y) * 0.5
				left = minf(left, part[i].x)
				right = maxf(right, part[i].x)
			seen = absf(area) / (right - left)
		check(seen >= (28.0 if view.page is MainPage else 24.0), "%s: %s is only %.0f pixels high" % [where, entry, seen])
	for i: int in view.cells.size():
		for k: int in i:
			check(not view.cells[i].area.intersects(view.cells[k].area), "%s: %s lies on %s" % [where, view.cells[i].entry, view.cells[k].entry])


func test_a_list_of_everybody() -> void:
	var flow: MenuFlow = _at([&"start", &"dex"], Profiles.everything())
	var list: MenuList = flow.page().list
	equal(list.entries.size(), 1082, "all of them are there")
	var view: EntriesLower = flow.page().lower(flow.marked()) as EntriesLower
	var rows: Vector2i = list.seen_rows()
	check((rows.y - rows.x + 1) * list.columns < 90, "only those that can be seen are drawn, not %d rows" % (rows.y - rows.x + 1))
	for i: int in 60:
		flow.move(Vector2i.DOWN)
	for i: int in 60:
		list.step(1.0 / 60.0)
	var area: Rect2 = list.area_of(flow.marked())
	check(area.position.y >= view.list_edges().x and area.end.y <= view.list_edges().y, "the list follows the mark, it is at %s" % area)
	equal(list.entry_at(Slant.to_screen(area.get_center().x, area.get_center().y)), flow.marked(), "and is found by a finger there")
	flow.move(Vector2i.UP)
	equal(list.entries.find(flow.marked()), 59 * list.columns, "one row back")


func test_a_finger_pulls_the_list() -> void:
	var list: MenuList = MenuList.new()
	var all: Array[StringName] = []
	for i: int in 40:
		all.append(StringName(str(i)))
	list.fill(all, 1, 40.0)
	list.fit(310.0, 0.0, 200.0)
	list.hold()
	check(not list.pull(-4.0), "a finger that trembles taps")
	check(list.pull(-5.0), "one that moves pulls")
	for i: int in 10:
		list.pull(-12.0)
	near(list.offset, 120.0, "the list goes with it", 1.0)
	list.let_go()
	for i: int in 200:
		list.step(1.0 / 60.0)
	check(list.offset > 160.0, "and goes on for a while, to %s" % list.offset)
	list.hold()
	for i: int in 40:
		list.pull(80.0)
	list.let_go()
	for i: int in 200:
		list.step(1.0 / 60.0)
	near(list.offset, 0.0, "at the end it comes back", 0.6)


# --- The whole app

## As if it had just been started.
func _started(profile: Profile = Profiles.evenings()) -> Main:
	var main: Main = (load("res://src/main/main.tscn") as PackedScene).instantiate()
	main.profile = profile
	tree.root.add_child(main)
	while not main.menus.lower.view is TitleLower:
		await tree.process_frame
	return main


func _through(main: Main) -> void:
	while main.menus.upper.is_cutting() or main.menus.lower.is_cutting():
		await tree.process_frame


## A finger that lies on the middle of an entry of the lower screen, or is lifted from it.
func _touch(main: Main, entry: StringName, down: bool) -> void:
	var view: PageView = main.menus.lower.view
	var middle: Vector2 = Vector2.ZERO
	if view.outlines().has(entry):
		for corner: Vector2 in view.outlines()[entry]:
			middle += corner.clamp(Vector2.ZERO, main.menus.lower.size) * 0.25
	else:
		var area: Rect2 = main.menus.flow.page().list.area_of(entry)
		middle = Slant.to_screen(area.get_center().x, area.get_center().y)
	await _finger(main, middle, down)


func _finger(main: Main, at: Vector2, down: bool) -> void:
	var touch: InputEventScreenTouch = InputEventScreenTouch.new()
	touch.pressed = down
	touch.position = at * main.arrangement.panel.pixel_scale()
	main.arrangement.panel.viewport.push_input(touch)
	await tree.process_frame


func _tap(main: Main, entry: StringName) -> void:
	await _touch(main, entry, true)
	await _touch(main, entry, false)


func test_a_finger_leads_through_all_pages() -> void:
	var main: Main = await _started()
	var flow: MenuFlow = main.menus.flow
	await _tap(main, &"start")
	equal(_name(flow.page()), "MainPage", "the whole lower screen starts the game")
	await _touch(main, &"nest", true)
	equal(flow.marked(), &"nest", "a finger marks at once")
	equal(_name(flow.page()), "MainPage", "but does not choose yet")
	await _touch(main, &"nest", false)
	equal(_name(flow.page()), "NestPage", "lifting it does")
	await _tap(main, MenuPage.BACK)
	for entry: StringName in [&"arenas", &"dex", &"more", &"settings"]:
		await _tap(main, entry)
		check(not flow.page() is MainPage, "%s opens" % entry)
		await _tap(main, MenuPage.BACK)
		equal(_name(flow.page()), "MainPage", "and closes")
	await _tap(main, &"pokemon")
	var second: StringName = flow.page().list.entries[1]
	await _tap(main, second)
	equal([_name(flow.page()), flow.marked()], ["PokemonPage", second], "in a list the first tap only marks")
	await _tap(main, second)
	equal(_name(flow.page()), "SpeciesPage", "the second one opens")
	main.queue_free()


## Presses and lets go, like a real key or button of a gamepad.
func _press(event: InputEvent) -> void:
	for down: bool in [true, false]:
		var copy: InputEvent = event.duplicate()
		copy.set(&"pressed", down)
		Input.parse_input_event(copy)
		await tree.process_frame
		await tree.process_frame


func _key(code: Key) -> InputEventKey:
	var event: InputEventKey = InputEventKey.new()
	event.keycode = code
	event.physical_keycode = code
	return event


func _button(index: JoyButton) -> InputEventJoypadButton:
	var event: InputEventJoypadButton = InputEventJoypadButton.new()
	event.button_index = index
	return event


func test_gamepad_and_keyboard_can_do_everything() -> void:
	var sets: Array[Dictionary] = [
		{"start": _button(JOY_BUTTON_START), "down": _button(JOY_BUTTON_DPAD_DOWN), "right": _button(JOY_BUTTON_DPAD_RIGHT), "up": _button(JOY_BUTTON_DPAD_UP), "choose": _button(JOY_BUTTON_A), "back": _button(JOY_BUTTON_B)},
		{"start": _key(KEY_P), "down": _key(KEY_DOWN), "right": _key(KEY_RIGHT), "up": _key(KEY_UP), "choose": _key(KEY_ENTER), "back": _key(KEY_ESCAPE)},
	]
	for keys: Dictionary in sets:
		var main: Main = await _started()
		var flow: MenuFlow = main.menus.flow
		await _press(keys["start"])
		equal(_name(flow.page()), "MainPage", "start leaves the title")
		await _press(keys["down"])
		await _press(keys["down"])
		await _press(keys["right"])
		equal(flow.marked(), &"dex", "down, down and right")
		await _press(keys["choose"])
		equal(_name(flow.page()), "DexPage", "choose")
		await _press(keys["back"])
		equal(_name(flow.page()), "MainPage", "back")
		await _press(keys["up"])
		await _press(keys["up"])
		await _press(keys["choose"])
		equal(_name(flow.page()), "RoundPage", "into the round for the next goal")
		await _press(keys["start"])
		equal(_name(flow.page()), "StartPage", "start opens the start menu")
		await _press(keys["start"])
		equal(_name(flow.page()), "RoundPage", "and closes it")
		await _press(keys["back"])
		equal(_name(flow.page()), "StartPage", "back in a round opens it as well")
		await _press(keys["back"])
		equal(_name(flow.page()), "RoundPage", "and once more leads back into the round")
		main.queue_free()
		await tree.process_frame


func test_the_cut_is_short_and_can_be_interrupted() -> void:
	var main: Main = await _started()
	check(CutScreen.CUT_TIME <= 0.35, "a change of the page takes at most 0.35 seconds")
	main.menus.flow.start()
	for entry: StringName in [&"dex", &"nest", &"more", &"settings", &"leave", &"go", &"more"]:
		main.menus.flow.mark(entry)
		check(main.menus.lower.is_cutting(), "the next cut starts")
		equal((main.menus.lower.view as EntriesLower).marked, entry, "without waiting for the last one")
		await tree.process_frame
	var waited: float = 0.0
	while main.menus.upper.is_cutting() and waited < 1.0:
		await tree.process_frame
		waited += main.get_process_delta_time()
	near(waited, 0.0, "seconds until the last one is through", 0.4)
	main.queue_free()


## A page with a picture that moves on its own on both screens.
class LivingPage:
	extends MenuPage
	var above: Control = keep(Control.new())
	var below: Control = keep(Control.new())
	var taps: int = 0

	func rows() -> Array[Array]:
		return [[&"one", &"two"], [BACK]]

	func poster(entry: StringName) -> Poster:
		var show: Poster = super(entry)
		show.living = above
		return show

	func lower(entry: StringName) -> PageView:
		var view: PageView = super(entry)
		view.living = below
		return view

	func tap() -> void:
		taps += 1


func test_a_living_picture_goes_on_when_the_mark_moves() -> void:
	var main: Main = await _started()
	var page: LivingPage = LivingPage.new()
	var left: Array[int] = [0]
	main.menus.flow.start()
	main.menus.flow.open(page)
	for picture: Control in [page.above, page.below]:
		check(picture.is_inside_tree(), "it is there")
		picture.tree_exited.connect(func() -> void: left[0] += 1)
	for entry: StringName in [&"two", &"one", &"two"]:
		main.menus.flow.mark(entry)
		await frames(2)
	equal(left[0], 0, "it never leaves the tree while it can be seen")
	check(page.above.can_process() and page.below.can_process(), "and it moves")
	main.menus.flow.open(DexPage.new())
	await _through(main)
	check(not page.above.can_process() and not page.below.can_process(), "it stands still when another page covers it")
	main.menus.flow.back()
	check(page.above.can_process(), "and goes on afterwards")
	await _finger(main, Vector2(-20, -20), true)
	var gone: WeakRef = weakref(page.above)
	page = null
	main.menus.flow.back()
	await _through(main)
	await tree.process_frame
	check(gone.get_ref() == null, "it goes with its page")
	main.queue_free()


func test_the_round_stands_still_behind_the_start_menu() -> void:
	var main: Main = await _started()
	var flow: MenuFlow = main.menus.flow
	flow.start()
	flow.choose_entry(&"go")
	main.steering = Vector2.RIGHT
	await frames(6)
	equal(main.field.state, Battlefield.State.RUNNING, "the round runs")
	flow.start()
	await frames(2)
	var clock: float = main.field.clock
	await frames(10)
	equal(main.field.state, Battlefield.State.PAUSED, "it stands still")
	near(main.field.clock, clock, "and so does its clock")
	for entry: StringName in [&"values", &"attacks", &"dex", &"settings"]:
		flow.choose_entry(entry)
		await frames(2)
		flow.back()
	flow.start()
	await _through(main)
	equal(main.field.state, Battlefield.State.RUNNING, "it goes on when nothing covers it any more")
	main.field.toggle_pause()
	equal(_name(flow.page()), "StartPage", "whoever stops the round opens the start menu")
	main.queue_free()


func test_a_round_ends_with_its_result() -> void:
	var main: Main = await _started()
	var flow: MenuFlow = main.menus.flow
	var rounds: int = main.profile.numbers.rounds
	flow.start()
	flow.choose_entry(&"go")
	main.steering = Vector2.RIGHT
	await frames(6)
	main.field.log_book.defeated(10)
	flow.start()
	flow.choose_entry(&"give_up")
	flow.choose_entry(&"give_up_now")
	equal(_name(flow.page()), "ResultPage", "what it has brought is shown")
	equal(main.profile.numbers.rounds, rounds + 1, "and booked")
	await _through(main)
	check(not main.field.visible and not main.field.can_process(), "nothing of the old round is drawn or computed any more")
	flow.page().step(1.0)
	flow.choose()
	flow.page().step(1.0)
	flow.choose_entry(&"menu")
	equal(_name(flow.page()), "MainPage", "then comes the main menu")
	flow.choose_entry(&"go")
	await frames(3)
	equal([main.field.visible, main.field.state], [true, Battlefield.State.RUNNING], "and another round can begin")
	main.queue_free()


## The upper screen shows the very world the round then begins in, and it goes on when the leader steps in front of it.
func test_the_world_of_an_arena_is_the_one_that_is_played() -> void:
	var profile: Profile = Profiles.evenings()
	var flow: MenuFlow = _opened(ArenasPage, profile, MenuRoom.new())
	var page: ArenasPage = flow.page()
	var picture: ArenaPicture = page.upper(&"0").living
	check(picture != null, "the world of the first offer")
	check(page.upper(&"0").living == picture and page.upper(&"1").living != picture, "every arena has its own, and it stays")
	check(page.upper(&"all").living == null, "there is none for all together")
	flow.choose_entry(&"0")
	var departure: DeparturePage = flow.page()
	check(departure.upper(&"go").living == picture, "it goes on behind the leader")
	var played: Array[RoundSetup] = []
	flow.round_wanted.connect(func(setup: RoundSetup) -> void: played.append(setup))
	flow.choose_entry(&"go")
	equal([played.size(), played[0].world_seed, played[0].stage.arena], [1, page._seed, page.offers[0].arena], "and that is where the round begins")


func test_the_worlds_of_a_list_open_when_the_mark_rests() -> void:
	var flow: MenuFlow = _opened(AllArenasPage, Profiles.evenings(), MenuRoom.new())
	var page: AllArenasPage = flow.page()
	var pictures: Array[int] = [0]
	flow.picture_changed.connect(func() -> void: pictures[0] += 1)
	for i: int in 5:
		page.step(0.1)
		check(page.upper(flow.marked()).living == null, "only the light while the mark runs through the list")
		flow.move(Vector2i.DOWN)
	equal(pictures[0], 0, "and nothing is built")
	for i: int in 6:
		page.step(0.1)
	equal(pictures[0], 1, "then it opens once")
	check(page.upper(flow.marked()).living != null, "with the world")
	for i: int in 4:
		flow.move(Vector2i.UP)
		page.step(0.1)
		page.step(1.0)
		page.upper(flow.marked())
	equal(page._worlds.size(), 3, "only the last ones are kept")


func test_settings_work_at_once() -> void:
	var main: Main = await _started()
	main.new_round(Setups.round_of(101))
	main.menus.press_start()
	var flow: MenuFlow = main.menus.flow
	flow.choose_entry(&"settings")
	var page: SettingsPage = flow.page()
	flow.mark(&"light")
	flow.move(Vector2i.LEFT)
	flow.move(Vector2i.LEFT)
	near(main.profile.settings.light, 0.8, "two steps darker")
	near(main.menus.light, 0.8, "and so are both screens")
	for i: int in 20:
		flow.move(Vector2i.LEFT)
	near(main.profile.settings.light, GameSettings.WEAKEST_LIGHT, "never quite black")
	flow.choose_entry(&"damage_numbers")
	check(not main.field.numbers.visible, "a switch, and the numbers in the round are gone")
	flow.choose()
	check(main.field.numbers.visible, "and back again")
	flow.mark(&"stick_size")
	flow.move(Vector2i.RIGHT)
	near(main.panel._stick.large, 1.1, "a larger stick")
	flow.mark(&"music")
	flow.move(Vector2i.RIGHT)
	flow.move(Vector2i.RIGHT)
	near(main.profile.settings.music, 1.0, "as loud as it gets")
	flow.choose()
	near(main.profile.settings.music, 0.0, "the button goes round")
	equal((page.upper(&"music") as PosterUpper).poster.headline, "0 %", "and it is told above")
	main.queue_free()


func test_a_finger_pulls_a_slider() -> void:
	var flow: MenuFlow = _opened(SettingsPage, Profiles.evenings(), MenuRoom.new())
	var page: SettingsPage = flow.page()
	var view: EntriesLower = page.lower(flow.marked())
	var bar: Rect2 = page._bar(page.list.area_at(1))
	var middle: Vector2 = Slant.to_screen(bar.position.x + bar.size.x * 0.5, bar.get_center().y)
	view.touched(middle)
	check(view.dragged(middle + Vector2(12, 0), Vector2(12, 0)), "sideways it pulls")
	view.dragged(middle, Vector2(-12, 0))
	near(page.profile.settings.effects, 0.5, "to the middle")
	equal(flow.marked(), &"effects", "and the entry is marked")
	view.lifted()
	var before: float = page.list.offset
	view.touched(middle)
	for i: int in 6:
		view.dragged(middle, Vector2(1, -8))
	near(page.profile.settings.effects, 0.5, "up and down only the list moves")
	check(page.list.offset > before, "it does")
	view.lifted()
	var its_name: Rect2 = page.list.area_at(1)
	var on_name: Vector2 = Slant.to_screen(its_name.position.x + 20.0, its_name.position.y + 10.0)
	view.touched(on_name)
	check(view.pressed(on_name), "a tap on the name")
	near(page.profile.settings.effects, 0.5, "changes nothing")


## Real values: what is in a place can be marked and is told above, free places only say what they are for.
func test_the_places_of_a_running_round() -> void:
	var flow: MenuFlow = _at([])
	flow.show_round()
	flow.start()
	flow.choose_entry(&"attacks")
	var page: MenuPage = flow.page()
	var slot: AttackSlot = page.field.attacks.slots[1]
	equal(page.look(&"attack_1").title, slot.attack.title.to_upper(), "the second attack")
	equal((page.upper(&"attack_1") as PosterUpper).poster.headline, slot.attack.title.to_upper(), "is told above")
	equal((page.upper(&"helper_0") as PosterUpper).poster.kicker, "PIKACHU", "a helper is called by its name")
	var places: Callable = func() -> int: return page.rows().reduce(func(sum: int, row: Array) -> int: return sum + row.filter(func(entry: StringName) -> bool: return "helper" in entry).size(), 0)
	equal(places.call(), page.field.round_data.most_helpers, "as many places as there can be helpers")
	while page.field.helpers.present.size() < 3:
		page.field.helpers.add(7, page.field.player, 5)
	equal(places.call(), 3, "a round from an older version keeps its third one")
	flow.back()
	flow.choose_entry(&"values")
	page = flow.page()
	equal(page.field.sheet.items.size(), 5, "all places for items are taken")
	page.field.sheet.items.erase(page.field.sheet.items.keys()[4])
	check(not page.has(&"item_4") and page.has(&"item_3"), "a free one cannot be marked")
	check(page.look(&"note_item_4").is_pale, "and is pale")
	page.field.sheet.add(page.field.round_data.upgrades[4])


## A result page over the main menu, for a round with so many bosses.
func _result(bosses: int) -> MenuFlow:
	var profile: Profile = Profiles.evenings()
	var rng: RandomNumberGenerator = RandomNumberGenerator.new()
	rng.seed = 5
	var result: RoundResult = Profiles.result_of(profile, profile.offers()[0].arena, 0, bosses, rng)
	var flow: MenuFlow = MenuFlow.new(profile)
	flow.open_main(ResultPage.new(profile.finish_round(result), result))
	return flow


func test_a_result_comes_step_by_step() -> void:
	var flow: MenuFlow = _result(2)
	var turned: Array[int] = [0]
	flow.turned_over.connect(func() -> void: turned[0] += 1)
	var page: ResultPage = flow.page()
	var seconds: float = 0.0
	while not page.is_done() and seconds < 60.0:
		equal(flow.marked(), &"", "nothing can be chosen yet")
		check(page.upper(&"") != null and page.lower(&"") != null, "both screens show something")
		page.step(0.1)
		seconds += 0.1
	check(turned[0] >= 2 and turned[0] == page._acts.size() and seconds < 20.0, "%d of %d moments in %.0f seconds" % [turned[0], page._acts.size(), seconds])
	equal(flow.marked(), &"nest", "a mark waits, so the nest comes first")
	flow.choose()
	check(flow.page() is ResultPage, "a tap that was meant for the last moment does nothing yet")
	page.step(1.0)
	flow.choose()
	check(flow.page() is NestPage, "then it does")


func test_a_tap_leads_to_the_end_of_the_result() -> void:
	for action: StringName in [&"choose", &"back"]:
		var flow: MenuFlow = _result(1)
		var page: ResultPage = flow.page()
		flow.call(action)
		check(not page.is_done(), "a finger that was still there from the round is not meant")
		page.step(1.0)
		flow.call(action)
		check(page.is_done() and flow.page() == page, "%s shows everything at once" % action)
		flow.back()
		check(flow.page() is MainPage, "from there back leads to the main menu")


func test_a_round_can_be_kept_as_a_picture() -> void:
	var flow: MenuFlow = _result(2)
	var page: ResultPage = flow.page()
	check(not page.rows().any(func(row: Array) -> bool: return &"picture" in row), "not while something is still told")
	page.step(1.0)
	flow.back()
	check(&"picture" in page.rows()[-1], "but then")
	var path: String = OS.get_cache_dir().path_join("swarm_round_picture_test.png")
	page._picture = Image.create_empty(RoundPicture.SIZE.x, RoundPicture.SIZE.y, false, Image.FORMAT_RGB8)
	page.write_picture(path)
	var again: Image = Image.load_from_file(path)
	equal(again.get_size(), RoundPicture.SIZE * 3, "large enough to look at")
	equal(page.look(&"picture").facts, [Say.text("Gespeichert")], "and it says so")
	DirAccess.remove_absolute(path)
	page.write_picture("res://nowhere/at_all.png")
	equal(page.look(&"picture").facts, [Say.text("Fehlgeschlagen")], "or that it did not work")
	page.result.attacks.clear()
	check(not &"picture" in page.rows()[-1], "nothing without attacks, as after a round that was only found again")


## What the picture shows is the moment at which the round ended.
func test_the_result_knows_what_the_leader_had() -> void:
	var main: Main = await _started()
	_resting(main)
	var result: RoundResult = main.field.so_far()
	equal(result.attacks.size(), main.field.attacks.slots.size(), "all attacks")
	var level: int = result.attacks[0].level
	main.field.attacks.slots[0].level = level + 1
	equal(result.attacks[0].level, level, "and it stays as it was")
	main.queue_free()


## A round that was lost is no reason to be sad.
func test_a_defeat_looks_friendly() -> void:
	var flow: MenuFlow = _result(0)
	var page: ResultPage = flow.page()
	var words: PackedStringArray = []
	while not page.is_done():
		for row: Array in page.rows():
			words.append(page.look(row[0]).title + " " + " ".join(page.look(row[0]).facts))
		var view: PosterUpper = page.upper(&"") as PosterUpper
		if view:
			words.append(" ".join([view.poster.kicker, view.poster.headline] + view.poster.lines))
		page.step(5.0)
	words.append(" ".join([page._sum().headline] + page._sum().lines))
	for bad: String in ["verlor", "niederlage", "besiegt worden", "game over", "schade"]:
		check(not bad in " ".join(words).to_lower().replace("schaden", ""), "\"%s\" does not appear in: %s" % [bad, " ".join(words)])
	check("LEVEL" in " ".join(words), "but what it has brought does")


## A round at the rest after the first boss.
func _resting(main: Main) -> void:
	main.new_round(Setups.round_of(101))
	main.field.log_book.defeated(10)
	main.field.player.move = Vector2.ZERO
	main.field._wait = 0.0
	main.field._leave_fight()


func test_a_rest_leads_home_or_on() -> void:
	var main: Main = await _started()
	var flow: MenuFlow = main.menus.flow
	_resting(main)
	equal(_name(flow.page()), "RestPage", "after the boss")
	equal(flow.marked(), &"on", "at the beginning of an evening the way on is marked")
	flow.choose_entry(&"on")
	equal(_name(flow.page()), "RestPage", "a button that was still meant for the fight does nothing")
	flow.page().step(1.0)
	flow.choose_entry(&"on")
	equal(_name(flow.page()), "ArenasPage", "three arenas are offered")
	flow.choose_entry(&"1")
	equal(main.field.state, Battlefield.State.TRAVELLING, "the round goes on there")
	equal(_name(flow.page()), "RoundPage", "without the menu")
	_resting(main)
	flow.page().step(1.0)
	flow.back()
	equal([_name(flow.page()), flow.marked()], ["RestPage", &"home"], "there is no way back into the fight, but home")
	flow.choose()
	equal(_name(flow.page()), "ResultPage", "and that ends the round")
	equal(RestPage.new(main.field.so_far(), 3).first(), &"home", "after three rounds in a row home is marked")
	check(main.field.so_far().won, "as a success")
	main.queue_free()


# --- Saving

## A file of its own for every run, because tests of another worktree may run at the same time.
static var _path: String = "user://test_menu_%d.json" % OS.get_process_id()


func _clean() -> void:
	for file: String in DirAccess.get_files_at("user://"):
		if file.begins_with(_path.get_file().get_basename()):
			DirAccess.remove_absolute("user://" + file)


func test_the_real_save_is_never_touched() -> void:
	var before: Array = [FileAccess.file_exists(Profile.PATH), FileAccess.get_modified_time(Profile.PATH) if FileAccess.file_exists(Profile.PATH) else 0]
	var main: Main = (load("res://src/main/main.tscn") as PackedScene).instantiate()
	tree.root.add_child(main)
	await frames(3)
	check(main.profile.needs_first_choice(), "without a profile from outside it is an empty one")
	main.new_round(Setups.round_of(101))
	main.steering = Vector2.RIGHT
	await frames(6)
	main.field.log_book.defeated(10)
	main.propagate_notification(Node.NOTIFICATION_WM_CLOSE_REQUEST)
	main.field.toggle_pause()
	main.field.go_home()
	main.profile.save()
	main.free()
	equal([FileAccess.file_exists(Profile.PATH), FileAccess.get_modified_time(Profile.PATH) if FileAccess.file_exists(Profile.PATH) else 0], before, "the save of the player")


func test_a_round_goes_on_even_if_the_app_is_closed() -> void:
	_clean()
	for what: int in [Node.NOTIFICATION_WM_CLOSE_REQUEST, Node.NOTIFICATION_APPLICATION_PAUSED]:
		var profile: Profile = Profile.load_or_new(_path)
		profile.choose_first(4)
		var main: Main = await _started(profile)
		main.new_round(profile.setup_for(4, &"village_green"))
		main.steering = Vector2.RIGHT
		await frames(6)
		main.field.log_book.defeated(16)
		var rounds: int = profile.numbers.rounds
		main.propagate_notification(what)
		if what == Node.NOTIFICATION_APPLICATION_PAUSED:
			equal(main.field.state, Battlefield.State.PAUSED, "the round waits until the player is back")
		main.free()
		profile = null
		var next: Profile = Profile.load_or_new(_path)
		equal([next.has_run(), next.recovered, next.numbers.rounds], [true, null, rounds], "it waits after the next start, and nothing is booked")
	_clean()


func test_a_checkpoint_every_ten_seconds() -> void:
	_clean()
	var profile: Profile = Profile.load_or_new(_path)
	profile.choose_first(4)
	var main: Main = await _started(profile)
	main.new_round(profile.setup_for(4, &"village_green"))
	main.steering = Vector2.RIGHT
	await frames(6)
	main.field.log_book.defeated(16)
	main.field.set_physics_process(false)
	for i: int in 95:
		main._play(0.1)
	check(not FileAccess.file_exists(_path.replace(".json", "_round.json")), "not yet")
	for i: int in 10:
		main._play(0.1)
	main.free() # waits until it is written
	profile = null
	check(Profile.load_or_new(_path).has_run(), "then it is written")
	_clean()


## Somebody has fallen asleep. Whoever moves in between begins anew.
func test_a_round_never_stops_because_nobody_moves() -> void:
	var main: Main = await _started()
	main.new_round(Setups.round_of(101))
	main.steering = Vector2.RIGHT
	await frames(6)
	main.field.set_physics_process(false)
	main.set_process(false)
	main.steering = Vector2.ZERO
	for i: int in 120:
		main._play(1.0)
	equal(main.field.state, Battlefield.State.RUNNING, "it goes on after two minutes without a finger")
	main.notification(Node.NOTIFICATION_APPLICATION_PAUSED)
	equal(main.field.state, Battlefield.State.PAUSED, "but it waits while the app is in the background")
	main.queue_free()


## Whatever stops the round, the start menu opens without a button, and the next tap on "Weiter" leads back.
func test_a_round_that_stops_by_itself_opens_the_start_menu() -> void:
	var main: Main = await _started()
	var flow: MenuFlow = main.menus.flow
	main.new_round(Setups.round_of(101))
	main.steering = Vector2.RIGHT
	await frames(6)
	for i: int in 2: # and it works again after that
		main.steering = Vector2.ZERO
		await frames(2)
		main.field.toggle_pause()
		await frames(3)
		equal(main.field.state, Battlefield.State.PAUSED, "the round waits")
		equal([_name(flow.page()), flow.marked()], ["StartPage", &"resume"], "in the start menu")
		var clock: float = main.field.clock
		await _through(main)
		near(main.field.clock, clock, "nothing happens behind it")
		await _tap(main, &"resume")
		await _through(main)
		check(main.menus.is_in_round(), "a tap on the entry closes it")
		equal(main.field.state, Battlefield.State.RUNNING, "and the round goes on")
		main.steering = Vector2.RIGHT
		await frames(3)
		check(main.field.player.move != Vector2.ZERO, "with the leader under control")
	main.queue_free()


## Only one screen can be wide or upright.
func test_how_the_phone_is_held() -> void:
	SettingsPage.can_turn = true
	var flow: MenuFlow = _at([&"start"])
	flow.open(SettingsPage.new())
	flow.mark(&"upright")
	var seen: Array[String] = []
	for i: int in 4:
		seen.append((flow.page() as SettingsPage).value_text(&"upright"))
		flow.choose()
	equal(seen, ["QUERFORMAT", "HOCHFORMAT", "QUERFORMAT", "HOCHFORMAT"] as Array[String], "it goes round")
	SettingsPage.can_turn = false
	flow.refresh()
	check(not flow.page().has(&"upright"), "not on a device with two screens")
