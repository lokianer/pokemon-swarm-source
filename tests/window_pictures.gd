extends SceneTree
## Saves pictures of a round in one window: playing, cards, start menu, boss. Needs real rendering:
##   godot --path . --script res://tests/window_pictures.gd -- --view=wide --to=FOLDER [--scale=2]


func _initialize() -> void:
	AudioServer.set_bus_volume_linear(0, 0.01) # somebody may sit beside it
	_run.call_deferred()


func _run() -> void:
	var main: Main = (load("res://src/main/main.tscn") as PackedScene).instantiate()
	root.add_child(main)
	await _wait(5)
	var factor: int = 1
	var folder: String = "."
	for argument: String in OS.get_cmdline_user_args():
		factor = int(argument.get_slice("=", 1)) if argument.begins_with("--scale=") else factor
		folder = argument.get_slice("=", 1) if argument.begins_with("--to=") else folder
	DirAccess.make_dir_recursive_absolute(folder)
	root.size = ScreenPlan.WIDE * factor
	await _wait(5)
	main.new_round(Setups.round_of(101))
	var field: Battlefield = main.field
	var bot: Bot = Bot.new(null, 5, false, field)
	var has_cards: bool = false
	field.set_physics_process(false)
	while field.waves.time < 60.0 or field.state != Battlefield.State.RUNNING:
		field.player.heal(field.player.max_hp)
		if field.state == Battlefield.State.CHOOSING and not has_cards and field.progress.level > 5:
			has_cards = true
			await _wait(40)
			_save(folder + "/cards.png")
		if field.state == Battlefield.State.EVOLVING:
			field.player.step_evolution(1.0 / 60.0)
		else:
			bot.act(1.0 / 60.0)
			field._physics_process(1.0 / 60.0)
	await _wait(5)
	_save(folder + "/playing.png")
	field.player.hurt(ceili(field.player.max_hp * 0.8))
	field.hud.show_boss(SpeciesBook.record(143), false, 0.7, SpeciesBook.record(6))
	await _wait(60)
	_save(folder + "/boss.png")
	main._glass.stick.is_away = false
	field.set_physics_process(true)
	main.menus.press_start()
	await _wait(60)
	_save(folder + "/start.png")
	main.menus.flow.mark(&"attacks")
	await _wait(60)
	_save(folder + "/attacks.png")
	bot.free()
	quit()


func _wait(frames: int) -> void:
	for i: int in frames:
		await process_frame
	await RenderingServer.frame_post_draw


func _save(path: String) -> void:
	root.get_texture().get_image().save_png(path)
