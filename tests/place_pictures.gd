extends SceneTree
## Saves a picture of each special place as it stands in the game, and one of what it asks. Needs real rendering:
##   python tools/hidden.py 90 godot --path . --script res://tests/place_pictures.gd -- --to=FOLDER [--only=center,mart] [--language=en]

const _WHERE: Array[StringName] = [&"village_green", &"country_road", &"factory", &"graveyard", &"mountain_pass", &"safari_meadow", &"bug_forest", &"cloud_garden", &"thunder_plain"]


func _initialize() -> void:
	AudioServer.set_bus_volume_linear(0, 0.01) # somebody may sit beside it
	_run.call_deferred()


func _run() -> void:
	var options: Dictionary[String, String] = {"--to": ".", "--language": "de", "--only": ""}
	for argument: String in OS.get_cmdline_user_args():
		options[argument.get_slice("=", 0)] = argument.get_slice("=", 1)
	Say.is_english = options["--language"] == "en"
	DirAccess.make_dir_recursive_absolute(options["--to"])
	root.size = ScreenPlan.WIDE * 2
	for kind: PlaceBook.Kind in PlaceBook.Kind.values() as Array[PlaceBook.Kind]:
		var name: String = (PlaceBook.Kind.keys()[kind] as String).to_lower()
		if options["--only"] and not name in options["--only"].split(","):
			continue
		var main: Main = (load("res://src/main/main.tscn") as PackedScene).instantiate()
		root.add_child(main)
		await _wait(5)
		var setup: RoundSetup = Setups.round_of(101 + kind, 4, _WHERE[kind])
		setup.coins = 900
		main.new_round(setup)
		main.profile.settings.map = MiniMap.Mode.SMALL
		var field: Battlefield = main.field
		field.set_physics_process(false)
		field.hud.hide_title()
		field.state = Battlefield.State.RUNNING
		field.helpers.waiting = [1, 7, 25]
		var place: Places.Place = field.places.places[0]
		field.places.places.assign([place])
		place.picture.queue_free()
		place.picture = null
		place.kind = kind
		field.places._put_up()
		field.player.position = place.door() + Vector2(-34, 44)
		field.world.keep_around(field.view(), true)
		for i: int in 80:
			field.player.hp = field.player.max_hp
			field._physics_process(1.0 / 60.0)
		field.hud.hide_title()
		field.hud._letters.visible = false
		await _wait(20)
		_save(main, options["--to"] + "/" + name)
		field.player.position = place.door()
		for i: int in 30:
			if field.state == Battlefield.State.RUNNING:
				field.player.hp = field.player.max_hp
				field._physics_process(1.0 / 60.0)
				for enemy: Enemy in field.places._guards.duplicate():
					if i == 25:
						field.swarm.hurt(enemy, 99999999, Vector2.ZERO)
				if field.places.haunting > 0.0 and i == 25:
					field.places.haunting = 0.01
			if i == 20:
				await _wait(5)
				_save(main, options["--to"] + "/" + name + "_meanwhile")
		await _wait(60)
		_save(main, options["--to"] + "/" + name + "_inside")
		if kind == PlaceBook.Kind.MARKET:
			field.hand.choose(4)
			await _wait(60)
			_save(main, options["--to"] + "/" + name + "_shelf")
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
