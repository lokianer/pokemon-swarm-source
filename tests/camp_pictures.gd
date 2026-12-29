extends SceneTree
## Visits the nest and saves pictures of what is on the screens:
##   godot --path . --fixed-fps 60 --disable-vsync --script res://tests/camp_pictures.gd -- --view=two|tall|short|wide --to=FOLDER [--only=egg,reward] [--species=147]
## Needs real rendering, so not with --headless.

const _SIZES: Dictionary[String, Vector2i] = { "tall": Vector2i(270, 600), "short": Vector2i(270, 480), "wide": Vector2i(540, 270) }
const _FIRST: PackedStringArray = ["cards", "egg", "crack_1", "crack_2", "crack_3", "burst", "jump", "landed", "reward"]

var _main: Control
var _menus: Menus
var _folder: String = ""
var _view: String = ""
var _only: PackedStringArray = []
var _count: int = 0


func _initialize() -> void:
	AudioServer.set_bus_volume_linear(0, 0.01) # somebody may sit beside it
	_run.call_deferred()


func _run() -> void:
	var errors: ErrorLog = ErrorLog.new()
	OS.add_logger(errors)
	_folder = _option("--to")
	DirAccess.make_dir_recursive_absolute(_folder)
	_view = _option("--view") if _option("--view") else "two"
	_only = _option("--only").split(",", false)
	RenderingServer.render_loop_enabled = false # drawn only when a picture is taken
	await _page("eggs", _profile({ "levels": 72 }, { "16": 9999, "129": 500, "60": 45, "147": 900 }), [&"ready_0", &"egg_0", &"egg_1"])
	await _page("golden", _profile({ "levels": 31, "opened": 1 }, { "37": 700, "129": 100, "60": 45, "147": 900 }), [&"egg_0"])
	await _page("offer", _profile({ "open_marks": 3 }), [&"card_0", &"card_1", &"back"])
	await _page("many", _profile({ "open_marks": 2 }, _all_paid()), [&"card_0", &"card_7", &"card_40"])
	await _page("gold", _profile({ "open_marks": 2, "opened": 1 }), [&"card_0", &"card_1"])
	await _page("nobody", Profile.new({}), [&"back"])
	await _page("bag", _profile({ "open_marks": 1 }, {}, range(1, 152).filter(func(number: int) -> bool: return number != 6), [[5, 6]]), [&"thing_0"])
	await _page("legend", _profile({ "open_marks": 2 }, {}, range(1, 152).filter(func(number: int) -> bool: return number != 144)), [&"card_0"])
	await _rest(_profile({ "levels": 40 }))
	await _hatch("", _profile({ "open_marks": 3 }))
	await _hatch("golden_", _profile({ "open_marks": 2, "opened": 1, "shiny_chance": 1.0 }))
	await _hatch("plain_", _profile({ "open_marks": 1, "opened": 1, "shiny_chance": 0.0 }))
	var told: Dictionary[String, bool] = {}
	for line: String in errors.found:
		if not told.has(line) and told.size() < 20:
			print("ENGINE: ", line)
		told[line] = true
	print("done, %d pictures, %d errors" % [_count, errors.found.size()])
	quit(0 if errors.found.is_empty() else 1)


## The nest with one entry marked after the other.
func _page(title: String, profile: Profile, entries: Array[StringName]) -> void:
	if not _only.is_empty() and not Array(_only).any(func(one: String) -> bool: return one.begins_with(title)):
		return
	await _begin(profile)
	_menus.flow.open_main(NestPage.new())
	await _wait(60)
	for entry: StringName in entries:
		_menus.flow.mark(entry)
		await _wait(100)
		await _save("%s_%s" % [title, entry])


## The camp after a boss, at the beginning and when it has become quiet.
func _rest(profile: Profile) -> void:
	if not _only.is_empty() and not Array(_only).any(func(one: String) -> bool: return one.begins_with("rest")):
		return
	await _begin(profile)
	var so_far: RoundResult = RoundResult.new()
	so_far.leader_stages = [1, 2]
	so_far.stages = 2
	so_far.level = 34
	so_far.defeated = 1240
	so_far.seconds = 900
	_menus.flow.open_main(RestPage.new(so_far))
	for seconds: float in [0.7, 5.0, 60.0] as Array[float]:
		await _wait(roundi(seconds * 60.0))
		await _save("rest_%d" % seconds)


## From the cards to whoever comes out of the first egg.
func _hatch(title: String, profile: Profile) -> void:
	if not _only.is_empty() and not Array(_only).any(func(one: String) -> bool: return one.begins_with(title) and (title != "" or one in _FIRST)):
		return
	await _begin(profile)
	var page: NestPage = NestPage.new()
	_menus.flow.open_main(page)
	await _wait(60)
	var visit: NestVisit = page.visit
	for i: int in visit.cards().size():
		if visit.cards()[i].number == int(_option("--species")):
			_menus.flow.mark(StringName("card_%d" % i))
	await _wait(60)
	await _save(title + "cards")
	_menus.flow.choose()
	await _save_at(title + "egg", visit, NestVisit.Part.EGG, 0.55)
	await _save_at(title + "crack_1", visit, NestVisit.Part.CRACK_1, 0.4)
	await _save_at(title + "crack_2", visit, NestVisit.Part.CRACK_2, 0.35)
	await _save_at(title + "crack_3", visit, NestVisit.Part.CRACK_3, 0.42)
	if visit.is_golden():
		await _save_at(title + "burst", visit, NestVisit.Part.SHAPE, 0.08)
		await _save_at(title + "jump", visit, NestVisit.Part.SHAPE, 0.25)
		await _save_at(title + "shape", visit, NestVisit.Part.SHAPE, 1.0)
	else:
		await _save_at(title + "burst", visit, NestVisit.Part.REWARD, 0.08)
		await _save_at(title + "jump", visit, NestVisit.Part.REWARD, 0.25)
	await _save_at(title + "landed", visit, NestVisit.Part.REWARD, 0.6)
	await _save_at(title + "reward", visit, NestVisit.Part.REWARD, 2.2)


func _begin(profile: Profile) -> void:
	if _main:
		_main.queue_free()
		await _wait(3)
	_main = (load("res://src/main/main.tscn") as PackedScene).instantiate()
	_main.set("profile", profile)
	root.add_child(_main)
	_menus = _main.get_node("Menus") as Menus
	await _wait(20)
	var arrangement: ScreenArrangement = _menus.arrangement
	if _view != "two":
		arrangement.show_mode(ScreenArrangement.Mode.ONE_SCREEN)
		root.size = _SIZES[_view]
	else:
		root.size = ScreenPlan.FIELD
		arrangement.panel.get_window().size = ScreenPlan.PANEL
	await _wait(10)


## Two eggs are paid, and Pikachu wants a stone.
func _profile(nest: Dictionary, defeated: Dictionary = {}, owned: Array = [4, 25, 1, 10, 41, 74, 63, 43, 58, 96], bag: Array = []) -> Profile:
	var paid: Dictionary = { "16": 9999, "19": 9999 } if defeated.is_empty() else defeated
	if _option("--species"):
		paid = { _option("--species"): 9999, "16": 9999 }
	return Profile.new({
		"luck": 7,
		"nest": nest,
		"collection": { "pokemon": owned.map(func(number: int) -> Dictionary: return { "number": number }), "defeated": paid, "bag": bag },
	})


func _all_paid() -> Dictionary:
	var paid: Dictionary = {}
	for number: int in range(1, 152):
		paid[str(number)] = 9999
	return paid


func _wait(frames: int) -> void:
	for i: int in frames:
		await process_frame


func _save_at(title: String, visit: NestVisit, part: NestVisit.Part, age: float) -> void:
	while visit.part < part or visit.part == part and visit.age < age - 0.05:
		await process_frame
	await _save(title)


## Both screens as one picture, arranged like on the device.
func _save(title: String) -> void:
	if not _only.is_empty() and not title in _only:
		return
	RenderingServer.render_loop_enabled = true
	await _wait(3)
	await RenderingServer.frame_post_draw
	RenderingServer.render_loop_enabled = false
	var all: Image
	if _view == "two":
		var field: Image = _menus.arrangement.field.viewport.get_texture().get_image()
		var panel: Image = _menus.arrangement.panel.viewport.get_texture().get_image()
		all = Image.create_empty(maxi(field.get_width(), panel.get_width()), field.get_height() + 12 + panel.get_height(), false, Image.FORMAT_RGB8)
		field.convert(Image.FORMAT_RGB8)
		panel.convert(Image.FORMAT_RGB8)
		all.blit_rect(field, Rect2i(Vector2i.ZERO, field.get_size()), Vector2i(floori((all.get_width() - field.get_width()) * 0.5), 0))
		all.blit_rect(panel, Rect2i(Vector2i.ZERO, panel.get_size()), Vector2i(floori((all.get_width() - panel.get_width()) * 0.5), field.get_height() + 12))
	else:
		all = root.get_texture().get_image()
	all.save_png("%s/%s_%s.png" % [_folder, _view, title])
	_count += 1


func _option(title: String) -> String:
	for argument: String in OS.get_cmdline_user_args():
		if argument.begins_with(title + "="):
			return argument.get_slice("=", 1)
	return ""
