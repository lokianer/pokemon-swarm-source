extends SceneTree
## How hard the finale is for somebody who has really come that far. Nothing can hurt the bot in the first nine stages, in the finale everything does.
## godot --headless --path . --fixed-fps 60 --script res://tests/bot_finale.gd -- 101 [leader=4] [tries=4] [health=0.5] [helpers=0.25] [clumsy] [keep=FILE]
## With `keep` the first nine stages are written there, and read from there the next time.

const _TICK: float = 1.0 / 60.0
const _LONGEST: int = 60 * 60 * 75
const _FIGHT: int = 60 * 60 * 6


func _initialize() -> void:
	_run.call_deferred()


func _run() -> void:
	var data: RoundData = load("res://data/round.tres")
	data.finale_health = _option("health", data.finale_health)
	data.finale_helper_health = _option("helpers", data.finale_helper_health)
	var luck: int = int(OS.get_cmdline_user_args()[0])
	var field: Battlefield = _make()
	field.begin(Setups.round_of(luck, int(_option("leader", 4)), ArenaBook.pick(luck).id))
	var file: String = ""
	for argument: String in OS.get_cmdline_user_args():
		if argument.begins_with("keep="):
			file = argument.trim_prefix("keep=")
	if file and FileAccess.file_exists(file):
		_fight(JSON.parse_string(FileAccess.get_file_as_string(file)) as Dictionary, luck)
		return
	var bot: Bot = Bot.new(null, luck, false, field)
	bot.stages = 99
	var ticks: int = 0
	while ticks < _LONGEST and not (field.state == Battlefield.State.RESTING and field.so_far().stages >= data.finale_from - 1):
		ticks += 1
		if field.player.hp > 0:
			field.player.hp = field.player.max_hp
		bot.act(_TICK)
		field._physics_process(_TICK)
		if ticks % 600 == 0:
			await process_frame
	var so_far: RoundResult = field.so_far()
	print("world %d: %s, %s Lv %d after %s, K %.2f, boss 9 in %d s, %s" % [luck, Battlefield.State.keys()[field.state], so_far.species.title, so_far.level, RoundResult.time_text(so_far.seconds), field.director.factor, roundi(bot.notes[-1].boss_seconds),
			", ".join(field.attacks.slots.map(func(slot: AttackSlot) -> String: return "%s %d" % [slot.attack.title, slot.level]))])
	var run: Dictionary = field.remember()
	if file:
		FileAccess.open(file, FileAccess.WRITE).store_string(JSON.stringify(run))
	_fight(run, luck)


func _fight(run: Dictionary, luck: int) -> void:
	var so_far: RoundResult = RoundMemory.result_from(run["result"] as Dictionary)
	var stage: StageSetup = Profiles.evenings().finale(so_far)
	for i: int in int(_option("tries", 4)):
		var again: Battlefield = _make()
		if not again.resume(run):
			print("    cannot go on")
			break
		again.dice.seed = luck * 10 + i
		again.go_on(stage)
		var fighter: Bot = Bot.new(null, luck * 10 + i, "clumsy" in OS.get_cmdline_user_args(), again)
		var least: float = 1.0
		var lowest: float = 1.0
		for tick: int in _FIGHT:
			fighter.act(_TICK)
			again._physics_process(_TICK)
			if tick > 200:
				least = minf(least, float(again.player.hp) / again.player.max_hp)
			if again.swarm.boss:
				lowest = minf(lowest, again.fight.health())
			if again.state == Battlefield.State.ENDED:
				break
		print("    %s after %d s, Mewtu at %d %%, leader at least %d %%, second winds %d" % ["WON" if again.so_far().finale_boss > 0 else "FELL" if again.player.hp == 0 else "NOT OVER", roundi(again.fight.clock), roundi(100.0 * lowest), roundi(100.0 * least), again.second_winds])
		again.free()
	quit()


func _make() -> Battlefield:
	var screen: SubViewport = SubViewport.new()
	screen.size = ScreenPlan.FIELD
	root.add_child(screen)
	var field: Battlefield = (load("res://src/battlefield/battlefield.tscn") as PackedScene).instantiate()
	screen.add_child(field)
	field.set_physics_process(false)
	return field


func _option(title: String, otherwise: float) -> float:
	for argument: String in OS.get_cmdline_user_args():
		if argument.begins_with(title + "="):
			return float(argument.get_slice("=", 1))
	return otherwise
