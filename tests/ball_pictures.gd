extends SceneTree
## Saves pictures of the balls of a stage: one on the ground without a map, with the small and with the large one, and the choice.
## Needs real rendering:
##   python tools/hidden.py 60 godot --path . --script res://tests/ball_pictures.gd -- --to=FOLDER [--view=two] [--arena=village_green]


func _initialize() -> void:
	AudioServer.set_bus_volume_linear(0, 0.01) # somebody may sit beside it
	_run.call_deferred()


func _run() -> void:
	var main: Main = (load("res://src/main/main.tscn") as PackedScene).instantiate()
	root.add_child(main)
	var options: Dictionary[String, String] = {"--to": ".", "--arena": "village_green", "--language": "de"}
	for argument: String in OS.get_cmdline_user_args():
		options[argument.get_slice("=", 0)] = argument.get_slice("=", 1)
	Say.is_english = options["--language"] == "en"
	DirAccess.make_dir_recursive_absolute(options["--to"])
	root.size = ScreenPlan.WIDE * 2
	await _wait(5)
	main.new_round(Setups.round_of(101, 4, StringName(options["--arena"])))
	var field: Battlefield = main.field
	field.set_physics_process(false)
	field.state = Battlefield.State.RUNNING
	var ball: Vector2 = field._treasures.hidden[0]
	for i: int in 14: # walks there, so that some ground has been seen
		field.player.position = ball * i / 14.0 if i < 13 else field.world.free_near(ball - Vector2(60, 10), WorldGenerator.SOLID)
		field.world.keep_around(field.view(), true)
		field.hud.map.world = field.world
		field.hud.map.look_around()
	field.hud.hide_title()
	for i: int in 60:
		field.player.hp = field.player.max_hp
		field._physics_process(1.0 / 60.0)
	for mode: MiniMap.Mode in MiniMap.Mode.values() as Array[MiniMap.Mode]:
		main.profile.settings.map = mode
		await _wait(20)
		_save(main, options["--to"] + "/map_%d" % mode)
	field.finds.balls = 1
	field._physics_process(1.0 / 60.0)
	await _wait(60)
	_save(main, options["--to"] + "/choice")
	main.free()
	quit()


func _wait(frames: int) -> void:
	for i: int in frames:
		await process_frame
	await RenderingServer.frame_post_draw


func _save(main: Main, name: String) -> void:
	if main.arrangement.mode == ScreenArrangement.Mode.TWO_SCREENS:
		main.arrangement.field.viewport.get_texture().get_image().save_png(name + "_field.png")
		main.arrangement.panel.viewport.get_texture().get_image().save_png(name + "_panel.png")
	else:
		root.get_texture().get_image().save_png(name + ".png")
