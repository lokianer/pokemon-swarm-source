extends SceneTree
## How much a bot loses to bosses alone: the five of a boss rush, with full damage, and nobody is ever beaten.
##   godot --headless --path . --script res://tests/measure_bosses.gd -- skilled|clumsy [gentle] first=1 step=1 seconds=40 [rules.blast_need=0.1]
## `gentle` is how bosses fought before 1.1: no anger, no blast, nothing on the ground, longer warnings. Prints one line of JSON for all rounds.

const _TICK: float = 1.0 / 30.0
const _LONGEST: int = 30 * 60 * 9 # ticks per round
const _LEADERS: Array[int] = [4, 7, 1, 25, 16, 60, 66, 74, 92, 133]

var _sums: Dictionary[String, float] = {"rounds": 0.0, "fights": 0.0, "lost": 0.0, "seconds": 0.0, "blasts": 0.0, "broken": 0.0, "burst": 0.0, "roars": 0.0}


func _initialize() -> void:
	_run.call_deferred()


func _run() -> void:
	for argument: String in OS.get_cmdline_user_args():
		if argument.begins_with("rules."):
			BossRules.values().set(argument.get_slice("=", 0).trim_prefix("rules."), argument.get_slice("=", 1).to_float())
	var number: int = _option("first", 1)
	var until: int = Time.get_ticks_msec() + _option("seconds", 40) * 1000
	while Time.get_ticks_msec() < until:
		_play(number)
		number += _option("step", 1)
		await process_frame
	print(JSON.stringify(_sums))
	quit()


func _play(number: int) -> void:
	var words: PackedStringArray = OS.get_cmdline_user_args()
	var screen: SubViewport = SubViewport.new()
	screen.size = ScreenPlan.FIELD
	root.add_child(screen)
	var field: Battlefield = (load("res://src/battlefield/battlefield.tscn") as PackedScene).instantiate()
	screen.add_child(field)
	field.set_physics_process(false)
	var setup: RoundSetup = Setups.round_of(number, _LEADERS[number % _LEADERS.size()], ArenaBook.pick(number * 7).id)
	RoundMode.prepare(setup, RoundMode.Kind.BOSSES, 0)
	field.round_data = field.round_data.duplicate()
	field.round_data.rush_harm = 1.0
	field.begin(setup)
	field.player.lost.connect(func(share: float) -> void: _sums.lost += share)
	var bot: Bot = Bot.new(null, number, "clumsy" in words, field)
	bot.stages = field.round_data.rush_bosses
	var last: Boss = null
	var was_charging: bool = false
	while not bot.is_done() and bot.ticks < _LONGEST:
		field.swarm.most = 0 # only the boss counts
		bot.act(_TICK)
		field._physics_process(_TICK)
		field.player.hp = field.player.max_hp
		var boss: Boss = field.swarm.boss
		if boss == null:
			last = null
			was_charging = false
			continue
		if boss != last:
			last = boss
			_sums.fights += 1.0
			boss.is_gentle = "gentle" in words
			boss.roared.connect(func() -> void: _sums.roars += 1.0)
		_sums.seconds += _TICK
		if boss.is_charging() and not was_charging:
			_sums.blasts += 1.0
		elif was_charging and boss.mood == Boss.Mood.TIRED:
			_sums.broken += 1.0
		elif was_charging and boss.mood == Boss.Mood.ACT and boss.threatens(field.player.position):
			_sums.burst += 1.0
		was_charging = boss.is_charging()
	_sums.rounds += 1.0
	bot.free()
	root.remove_child(screen)
	screen.free()


func _option(title: String, otherwise: int) -> int:
	for argument: String in OS.get_cmdline_user_args():
		if argument.begins_with(title + "="):
			return int(argument.get_slice("=", 1))
	return otherwise
