extends SceneTree
## Lets the bot play and saves pictures of what is on the screens:
##   godot --path . --fixed-fps 60 --disable-vsync --script res://tests/pictures.gd -- --view=two|tall --world=101 --to=FOLDER [--scale=4] [--leader=25] [--arena=volcano]
## Needs real rendering, so not with --headless.

var _main: Main
var _folder: String = ""
var _prefix: String = ""


func _initialize() -> void:
	AudioServer.set_bus_volume_linear(0, 0.01) # somebody may sit beside it
	_run.call_deferred()


func _run() -> void:
	var errors: ErrorLog = ErrorLog.new()
	OS.add_logger(errors)
	_folder = _option("--to")
	_prefix = _option("--view")
	RenderingServer.render_loop_enabled = false # drawn only when a picture is taken
	_main = (load("res://src/main/main.tscn") as PackedScene).instantiate()
	root.add_child(_main)
	await _wait(20)
	_show_large(maxi(1, int(_option("--scale"))))
	var world: int = int(_option("--world"))
	var setup: RoundSetup = Setups.round_of(world, int(_option("--leader")) if _option("--leader") else 4, StringName(_option("--arena")) if _option("--arena") else ArenaBook.pick(world).id)
	setup.helpers = [133, 25, 7]
	setup.helpers.erase(setup.leader)
	_main.new_round(setup)
	await _wait(10)
	await _save("0_start")
	var bot: Bot = Bot.new(_main, world)
	bot.stages = 2
	root.add_child(bot)
	var cards: int = 0
	var evolved: bool = false
	var boss_moods: Dictionary[int, bool] = {}
	var next: int = 0
	var times: Array[float] = [12.0, 35.0, 84.0, 140.0, 172.0, 215.0]
	var is_rested: bool = false
	while not bot.is_done():
		await process_frame
		var field: Battlefield = _main.field
		if field.player.hp < field.player.max_hp * 0.9: # all pictures are wanted, whoever wins
			field.player.heal(field.player.max_hp)
		if field.state == Battlefield.State.RESTING and not is_rested:
			is_rested = true
			await _wait(40)
			await _save("rast")
			while field.state != Battlefield.State.TRAVELLING:
				await process_frame
			bot.process_mode = Node.PROCESS_MODE_DISABLED
			await _wait(90)
			await _save("etappe_2")
			bot.process_mode = Node.PROCESS_MODE_INHERIT
		if field.state == Battlefield.State.CHOOSING and bot._wait > 0.3 and bot._wait < 0.33:
			cards += 1
			if cards in [1, 2, 4, 6, 9, 12, 15]:
				await _save("karten_%d" % cards)
		if field.state == Battlefield.State.EVOLVING and not evolved:
			evolved = true
			await _wait(70)
			await _save("entwicklung")
		if next < times.size() and field.clock > times[next] and field.state == Battlefield.State.RUNNING:
			await _save("welle_%d" % floori(times[next]))
			next += 1
		var boss: Boss = field.swarm.boss
		if boss and field.state == Battlefield.State.RUNNING and field.view().grow(-40).has_point(boss.position) and not boss_moods.has(boss.mood):
			boss_moods[boss.mood] = true
			await _wait(26 if boss.mood == Boss.Mood.WARN else 8)
			await _save("boss_%s" % (Boss.Mood.keys()[boss.mood] as String).to_lower())
	await _wait(60)
	await _save("ende")
	for line: String in errors.found:
		print("ENGINE: ", line)
	print("done, %d errors" % errors.found.size())
	quit(0 if errors.found.is_empty() else 1)


## Sizes of the real devices, no matter how large the monitor is.
func _show_large(factor: int) -> void:
	var arrangement: ScreenArrangement = _main.arrangement
	if arrangement.mode == ScreenArrangement.Mode.TWO_SCREENS:
		root.size = ScreenPlan.FIELD * factor
		arrangement.panel.get_window().size = ScreenPlan.PANEL * factor
	else:
		root.size = ScreenPlan.TALL * factor


func _wait(frames: int) -> void:
	for i: int in frames:
		await process_frame


## Both screens as one picture, arranged like on the device.
func _save(title: String) -> void:
	RenderingServer.render_loop_enabled = true
	await _wait(3)
	await RenderingServer.frame_post_draw
	RenderingServer.render_loop_enabled = false
	var field: Image = _main.arrangement.field.viewport.get_texture().get_image()
	var panel: Image = _main.arrangement.panel.viewport.get_texture().get_image()
	var gap: int = 12 if _prefix == "two" else 0
	var all: Image = Image.create_empty(maxi(field.get_width(), panel.get_width()), field.get_height() + gap + panel.get_height(), false, Image.FORMAT_RGB8)
	all.fill(Color("05070c"))
	field.convert(Image.FORMAT_RGB8)
	panel.convert(Image.FORMAT_RGB8)
	all.blit_rect(field, Rect2i(Vector2i.ZERO, field.get_size()), Vector2i(floori((all.get_width() - field.get_width()) * 0.5), 0))
	all.blit_rect(panel, Rect2i(Vector2i.ZERO, panel.get_size()), Vector2i(floori((all.get_width() - panel.get_width()) * 0.5), field.get_height() + gap))
	all.save_png("%s/%s_%s.png" % [_folder, _prefix, title])


func _option(title: String) -> String:
	for argument: String in OS.get_cmdline_user_args():
		if argument.begins_with(title + "="):
			return argument.get_slice("=", 1)
	return ""
