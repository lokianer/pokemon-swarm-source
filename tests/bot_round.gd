extends SceneTree
## Lets the bot play whole rounds through the real screens, as fast as the computer can:
##   godot --headless --path . --fixed-fps 60 --script res://tests/bot_round.gd -- 101 102 103
## The numbers are worlds, the word clumsy lets the clumsy bot play, stages=3 lets it go on at the rests, leader=25 plays another Pokémon,
## cursed=0 leaves the cursed items out, plain=1 night, weather, the rival and Team Rocket, gift=1 leftovers from the lottery, wins=5 how often the rival was beaten before, news=1 tells everything that is said on the way.
## mode=2 is the third RoundMode.Kind, mode=5 league=1 the Elite Four of the first generation, code=ABCD-EFGH-JKLM a challenge.
## Ends with 1 if the engine reports an error or a warning or a round does not end.

const _LONGEST: int = 60 * 60 * 15 # ticks per stage


func _initialize() -> void:
	AudioServer.set_bus_volume_linear(0, 0.01) # somebody may sit beside it
	_run.call_deferred()


func _run() -> void:
	var errors: ErrorLog = ErrorLog.new()
	OS.add_logger(errors)
	var main: Main = (load("res://src/main/main.tscn") as PackedScene).instantiate()
	root.add_child(main)
	var bad: int = 0
	if _option("cursed", 1) == 0:
		(load("res://data/round.tres") as RoundData).cursed_weight = 0.0
	if _option("plain", 0) == 1:
		var data: RoundData = load("res://data/round.tres")
		data.night_ghosts = 0.0
		data.weather_power = 1.0
		data.gang_chance = 0.0
		data.rival_from = 100000.0
		data.rival_until = 100000.0
	for argument: String in OS.get_cmdline_user_args():
		if not argument.is_valid_int():
			continue
		var setup: RoundSetup = Setups.round_of(int(argument), _option("leader", 4), ArenaBook.pick(int(argument)).id)
		setup.league = _option("league", 0)
		RoundMode.prepare(setup, _option("mode", 0) as RoundMode.Kind, _option("grade", 0))
		setup.rival_wins = _option("wins", 0)
		setup.badges = _option("badges", 0)
		setup.gift = "leftovers" if _option("gift", 0) == 1 else ""
		setup.hearts = _option("hearts", 0)
		for option: String in OS.get_cmdline_user_args():
			if option.begins_with("code="):
				setup = Profiles.everything().challenge_setup(Challenge.read(option.trim_prefix("code=")), _option("leader", 4))
		main.new_round(setup)
		var tell: Callable = func(text: String) -> void: print("        %s %s, %d %% health" % [RoundResult.time_text(floori(main.field.clock)), text, roundi(100.0 * main.field.player.hp / main.field.player.max_hp)])
		if _option("news", 0) == 1:
			main.field.message.connect(tell)
		var bot: Bot = Bot.new(main, int(argument), "clumsy" in OS.get_cmdline_user_args())
		bot.stages = _option("stages", 1)
		root.add_child(bot)
		var started: int = Time.get_ticks_msec()
		while not bot.is_done() and bot.ticks < _LONGEST * bot.stages:
			await physics_frame
		var result: RoundResult = main.field.so_far()
		print("world %s: %s at %s, %s Lv %d, %d defeated, %d bosses, %.2f ms per tick" % [argument, "NOT OVER" if not bot.is_done() else "HOME" if main.field.player.hp > 0 else "FELL",
				RoundResult.time_text(result.seconds), result.species.title, result.level, result.defeated, result.stages, (Time.get_ticks_msec() - started) / float(bot.ticks)])
		for number: int in result.deeds:
			var deeds: Deeds = result.deeds[number]
			print("    as %s: %d defeated, %d bosses, fastest %d s, %d without a hit" % [SpeciesBook.record(number).title, deeds.defeated, deeds.bosses, deeds.fastest, deeds.unhurt])
		if result.gangs > 0 or result.gift:
			print("    %d gangs, from the lottery: %s, carries %s" % [result.gangs, result.gift, ", ".join(main.field.carried().keys().map(func(item: StatUpgrade) -> String: return item.title))])
		for note: Bot.StageNote in bot.notes:
			var lost: PackedStringArray = []
			for share: float in note.lost:
				lost.append("%d" % roundi(share * 100.0))
			print("    %-14s %s %s Lv %d, lost %s %%, crowd %d, K %.2f, %s in %d s" % [note.arena, RoundResult.time_text(note.seconds), "done" if note.is_done else "FELL", note.level, " ".join(lost), note.crowd, note.director,
					note.boss if note.boss else "nobody", roundi(note.boss_seconds)])
		if not bot.is_done():
			bad += 1
		bot.queue_free()
		if main.field.message.is_connected(tell):
			main.field.message.disconnect(tell)
	for line: String in errors.found:
		print("ENGINE: ", line)
	print("%d errors or warnings" % errors.found.size())
	quit(1 if bad > 0 or not errors.found.is_empty() else 0)


func _option(title: String, otherwise: int) -> int:
	for argument: String in OS.get_cmdline_user_args():
		if argument.begins_with(title + "="):
			return int(argument.get_slice("=", 1))
	return otherwise
