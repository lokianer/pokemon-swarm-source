extends SceneTree
## Lets the bot play rounds without screens and without waiting for the engine, and prints one line of JSON for every stage.
## tools/measure_rounds.py starts several of these at once and adds them up:
##   godot --headless --path . --script res://tests/measure.gd -- skilled stages=3 first=1 step=1 seconds=20
## It plays the worlds 1, 2, 3 and so on until the time is up, and finishes the last one.
## data.health_doubles=3.5 tries another value of data/round.tres, data.boss_health=1000/2000/3000 a list.
## arena=village_green stays in one arena, pieces=0 makes it without its ChunkBook, as before 1.1.
## It takes 30 steps a second instead of 60. That is twice as fast and hardly changes the outcome, hz=60 is the real thing.

const _LONGEST: int = 60 * 60 * 15 # ticks per stage
const _LEADERS: Array[int] = [4, 7, 1, 25, 16, 60, 66, 74, 92, 133] # one after the other


func _initialize() -> void:
	_run.call_deferred()


func _run() -> void:
	var number: int = _option("first", 1)
	var until: int = Time.get_ticks_msec() + _option("seconds", 20) * 1000
	while Time.get_ticks_msec() < until:
		_play(number, "clumsy" in OS.get_cmdline_user_args())
		number += _option("step", 1)
		await process_frame
	quit()


func _play(number: int, clumsy: bool) -> void:
	var screen: SubViewport = SubViewport.new()
	screen.size = ScreenPlan.FIELD
	root.add_child(screen)
	var field: Battlefield = (load("res://src/battlefield/battlefield.tscn") as PackedScene).instantiate()
	screen.add_child(field)
	field.set_physics_process(false)
	var leader: int = _option("leader", _LEADERS[number % _LEADERS.size()])
	var setup: RoundSetup = Setups.round_of(number, leader, _arena(ArenaBook.pick(number * 7).id), _option("generation", 1))
	setup.director = _option("director", 100) / 100.0
	field.round_data = _changed(field.round_data)
	field.begin(setup)
	var bot: Bot = Bot.new(null, number, clumsy, field)
	bot.stages = _option("stages", 3)
	var tick: float = 1.0 / _option("hz", 30)
	var started: int = Time.get_ticks_usec()
	while not bot.is_done() and bot.ticks < _LONGEST * bot.stages:
		bot.act(tick)
		field._physics_process(tick)
	var milliseconds: float = (Time.get_ticks_usec() - started) / 1000.0 / bot.ticks
	for i: int in bot.notes.size():
		var note: Bot.StageNote = bot.notes[i]
		print(JSON.stringify({"bot": "clumsy" if clumsy else "skilled", "seed": number, "leader": leader, "stage": i + 1, "arena": note.arena, "done": note.is_done, "level": note.level, "lost": Array(note.lost),
				"crowd": note.crowd, "director": note.director, "boss": note.boss, "boss_seconds": note.boss_seconds, "seconds": note.seconds, "wind": field.second_winds, "ms": milliseconds}))
	bot.free()
	root.remove_child(screen)
	screen.free()


func _arena(otherwise: StringName) -> StringName:
	for argument: String in OS.get_cmdline_user_args():
		if argument.begins_with("arena="):
			otherwise = StringName(argument.get_slice("=", 1))
	if _option("pieces", 1) == 0:
		ArenaBook.find(otherwise).chunks = null
	return otherwise


## The values of the round with those from the command line.
func _changed(data: RoundData) -> RoundData:
	var changed: RoundData = data.duplicate()
	for argument: String in OS.get_cmdline_user_args():
		if argument.begins_with("data."):
			var title: String = argument.get_slice("=", 0).trim_prefix("data.")
			var value: String = argument.get_slice("=", 1)
			if not title in changed:
				push_error("RoundData has no " + title)
			elif changed.get(title) is PackedFloat32Array:
				changed.set(title, PackedFloat32Array(Array(value.split("/")).map(func(one: String) -> float: return one.to_float())))
			else:
				changed.set(title, value.to_float())
	return changed


func _option(title: String, otherwise: int) -> int:
	for argument: String in OS.get_cmdline_user_args():
		if argument.begins_with(title + "="):
			return int(argument.get_slice("=", 1))
	return otherwise
