extends SceneTree
## Saves pictures of an alpha with its pack, of the egg that is guarded, of a rift and of every world behind it. Needs real rendering:
##   python tools/hidden.py 90 godot --path . --fixed-fps 60 --script res://tests/encounter_pictures.gd -- --to=FOLDER [--only=alpha,egg,rift,ultra] [--language=en]

var _main: Main
var _field: Battlefield
var _to: String = "."


func _initialize() -> void:
	AudioServer.set_bus_volume_linear(0, 0.01) # somebody may sit beside it
	_run.call_deferred()


func _run() -> void:
	var options: Dictionary[String, String] = {"--to": ".", "--language": "de", "--only": "alpha,egg,rift,ultra"}
	for argument: String in OS.get_cmdline_user_args():
		options[argument.get_slice("=", 0)] = argument.get_slice("=", 1)
	Say.is_english = options["--language"] == "en"
	_to = options["--to"]
	DirAccess.make_dir_recursive_absolute(_to)
	root.size = ScreenPlan.WIDE * 2
	for part: String in options["--only"].split(","):
		await Callable(self, "_" + part).call()
	quit()


func _alpha() -> void:
	var data: RoundData = load("res://data/round.tres")
	data.alpha_chance = 1.0
	for one: Array in [["alpha_1", &"village_green", 103], ["alpha_2", &"jungle", 105], ["alpha_3", &"volcano", 104]]:
		await _begin(one[2] as int, one[1] as StringName)
		_field.player.position = _field.alphas.den + Vector2(-96, 40)
		_field.world.keep_around(_field.view(), true)
		await _play(1.2)
		_save(one[0] as String)
		_field.player.position = _field.alphas.den + Vector2(-60, 20)
		await _play(0.6)
		_save(one[0] + "_awake")
		_main.free()


func _egg() -> void:
	await _begin(106, &"country_road", RoundMode.Kind.DEFENSE)
	_field.waves.time = 130.0
	_field.player.position += Vector2(46, 6)
	await _play(9.0)
	_save("egg")
	_field.waves.time = 239.9
	await _play(6.0)
	_save("egg_boss")
	_main.free()


func _rift() -> void:
	await _begin(107, &"flower_field")
	_field.waves.time = 60.0
	await _play(2.0)
	_field.rift.open()
	_field.player.position = _field.rift.position - Vector2(60, -10)
	await _play(1.1)
	_save("rift")
	_main.free()


func _ultra() -> void:
	for i: int in UltraWorld.count():
		await _begin(108 + i, &"village_green")
		_field.rift.other = UltraWorld.at(i)
		_field.rift._go_through()
		await _play(_field.round_data.travel_time + 9.0)
		_save("ultra_%d" % i)
		_main.free()


func _begin(world_seed: int, arena: StringName, mode: RoundMode.Kind = RoundMode.Kind.JOURNEY) -> void:
	_main = (load("res://src/main/main.tscn") as PackedScene).instantiate()
	root.add_child(_main)
	await _wait(5)
	var setup: RoundSetup = Setups.round_of(world_seed, 4, ArenaBook.find(arena).id if ArenaBook.find(arena) else ArenaBook.pick(world_seed).id)
	RoundMode.prepare(setup, mode, 0)
	_main.new_round(setup)
	_main.profile.settings.map = MiniMap.Mode.SMALL
	_field = _main.field
	_field.set_physics_process(false)
	_field.hud.hide_title()
	_field.state = Battlefield.State.RUNNING


func _play(seconds: float) -> void:
	for i: int in roundi(seconds * 60.0):
		if _field.state == Battlefield.State.CHOOSING:
			_field.hand.choose(0)
		_field.player.hp = _field.player.max_hp
		_field._physics_process(1.0 / 60.0)
		if i % 60 == 0:
			await process_frame
	_field.hud.hide_title()
	await _wait(12)


func _wait(frames: int) -> void:
	for i: int in frames:
		await process_frame
	await RenderingServer.frame_post_draw


func _save(name: String) -> void:
	if _main.arrangement.mode == ScreenArrangement.Mode.TWO_SCREENS:
		_main.arrangement.field.viewport.get_texture().get_image().save_png("%s/%s.png" % [_to, name])
	else:
		root.get_texture().get_image().save_png("%s/%s.png" % [_to, name])
