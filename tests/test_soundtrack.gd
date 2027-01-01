extends TestCase
## What can be heard, and when: the music follows the menus and the round, and a swarm stays calm enough for the evening.

var _main: Main
var _heard: Array[StringName] = []
var _complaints: Array[String] = []


func test_every_arena_has_its_music() -> void:
	var titles: PackedStringArray = Jukebox.titles("music")
	for arena: ArenaData in ArenaBook.all():
		check(String(arena.music) in titles, "%s wants \"%s\"" % [arena.id, arena.music])


func test_the_music_follows_the_round() -> void:
	_begin()
	equal(_piece(), &"home", "at the start")
	_main.new_round(Setups.round_of(101, 25, &"volcano"))
	equal(_piece(), &"volcano", "that of the arena")
	check(&"cry" in _heard, "the leader says hello")
	var field: Battlefield = _main.field
	field.boss_appeared.emit(143, false)
	equal(_piece(), &"boss", "the boss is there")
	field.boss_gone.emit(false)
	equal(_piece(), &"volcano", "it has fled")
	field.boss_appeared.emit(144, true)
	equal(_piece(), &"legendary_boss", "a legend has its own")
	field.boss_gone.emit(true)
	equal(_piece(), &"victory", "beaten")
	check(&"boss_defeated" in _heard, "it falls")
	field.go_home()
	await frames(2)
	_main.menus.flow.open_main()
	equal(_piece(), &"home", "back in the main menu")
	_end()


func test_menus_make_small_sounds() -> void:
	_begin()
	var flow: MenuFlow = _main.menus.flow
	_main.profile.choose_first(4)
	flow.open_main()
	_heard.clear()
	flow.move(Vector2i(0, 1))
	await frames(8)
	flow.press(&"dex")
	await frames(8)
	equal(_piece(), &"dex", "the books have their own piece")
	flow.back()
	await frames(8)
	equal(_heard, [&"cursor", &"cursor", &"confirm", &"cancel"] as Array[StringName], "to another entry, taken, and back")
	equal(_piece(), &"home", "the piece of the main menu")
	flow.open(NestPage.new())
	equal(_piece(), &"night_camp", "at the nest it is night")
	_end()


func test_the_sliders_are_heard_at_once() -> void:
	_begin()
	_main.profile.settings.music = 0.25
	_main.profile.settings.effects = 0.0
	_main.profile.settings.cries = 0.5
	var jukebox: Jukebox = _main.soundtrack.jukebox
	equal([jukebox.music_volume, jukebox.effect_volume, jukebox.cry_volume], [0.25, 0.0, 0.5], "three sliders")
	_heard.clear()
	jukebox.play_effect(&"confirm")
	jukebox.play_cry(25)
	equal(_heard, [&"cry"] as Array[StringName], "without effects a cry can still be heard")
	_end()


func test_a_piece_goes_on_where_it_was_left() -> void:
	_begin()
	var jukebox: Jukebox = _main.soundtrack.jukebox
	await _wait_for(jukebox, "home")
	var end: int = Time.get_ticks_msec() + 3000
	while jukebox.place() < 0.5 and Time.get_ticks_msec() < end: # music takes its own time, however fast the frames are
		await frames(1)
	jukebox.play_music(&"dex")
	await _wait_for(jukebox, "dex")
	await frames(90)
	jukebox.play_music(&"home")
	await _wait_for(jukebox, "home")
	check(jukebox.place() >= 0.4, "not from the beginning: %.1f" % jukebox.place())
	jukebox.play_music(&"dex", true)
	await _wait_for(jukebox, "dex")
	check(jukebox.place() < 0.4, "unless somebody wants that: %.1f" % jukebox.place())
	_end()


## A minute in a crowd: something can be heard all the time, but never a wall of noise.
func test_a_swarm_stays_calm() -> void:
	_begin()
	_main.new_round(Setups.round_of(102, 25, &"volcano")) # in some worlds the bot only runs away
	var bot: Bot = Bot.new(_main, 102)
	tree.root.add_child(bot)
	while _main.field.clock < 60.0 and not bot.is_done():
		await tree.process_frame
	var each: float = _heard.size() / maxf(1.0, _main.field.clock)
	check(each > 1.0 and each < 9.0, "%.1f sounds in a second" % each)
	check(_heard.has(&"attack_electric") and _heard.has(&"candy") and _heard.has(&"enemy_defeated"), "what happens can be heard")
	bot.free()
	_end()


func _piece() -> StringName:
	return _main.soundtrack.jukebox.piece


func _wait_for(jukebox: Jukebox, title: String) -> void:
	var end: int = Time.get_ticks_msec() + 5000
	while jukebox.on_air() != title and Time.get_ticks_msec() < end:
		await frames(1)
	equal(jukebox.on_air(), StringName(title), "is on air")


func _begin() -> void:
	_heard.clear()
	_complaints.clear()
	_main = (load("res://src/main/main.tscn") as PackedScene).instantiate()
	tree.root.add_child(_main)
	var jukebox: Jukebox = _main.soundtrack.jukebox
	jukebox.started.connect(func(title: StringName, _pitch: float, _volume_db: float) -> void: _heard.append(title))
	jukebox.complain = func(problem: String) -> void: _complaints.append(problem)


func _end() -> void:
	equal(_complaints, [] as Array[String], "every title is there")
	_main.free()
