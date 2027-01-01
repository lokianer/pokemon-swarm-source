extends TestCase
## The list of titles, the files behind it, and what the jukebox makes of them.

const _JUKEBOX: PackedScene = preload("res://src/sound/jukebox.tscn")
const _TYPES: Array[String] = [
	"normal", "fire", "water", "electric", "grass", "ice", "fighting", "poison", "ground", "flying", "psychic", "bug", "rock",
	"ghost", "dragon", "dark", "steel", "fairy",
]
const _SECOND: int = 60 # frames
const _PATIENCE: int = 5000 # milliseconds for loading in the background

var _heard: Array[StringName] = []
var _pitches: Array[float] = []
var _volumes: Array[float] = []
var _complaints: Array[String] = []


func _jukebox() -> Jukebox:
	var jukebox: Jukebox = _JUKEBOX.instantiate()
	jukebox.started.connect(_on_started)
	jukebox.complain = func(problem: String) -> void: _complaints.append(problem)
	tree.root.add_child(jukebox)
	return jukebox


func _on_started(title: StringName, pitch: float, volume_db: float) -> void:
	_heard.append(title)
	_pitches.append(pitch)
	_volumes.append(volume_db)


## The pieces that can be heard, one or while they fade over two.
func _on_air(jukebox: Jukebox) -> Array[String]:
	var found: Array[String] = []
	for player: AudioStreamPlayer in [jukebox.get_node("Music1"), jukebox.get_node("Music2")]:
		if player.stream and not player.stream_paused:
			found.append(player.stream.resource_path.get_file().get_basename())
	return found


func _wait_for(jukebox: Jukebox, title: String) -> void:
	var end: int = Time.get_ticks_msec() + _PATIENCE
	while not title in _on_air(jukebox) and Time.get_ticks_msec() < end:
		await frames(1)
	check(title in _on_air(jukebox), "%s is on air" % title)


func test_every_title_has_a_file_and_every_file_a_title() -> void:
	for part: String in ["music", "fanfares", "effects"]:
		var titles: PackedStringArray = Jukebox.titles(part)
		check(titles.size() >= 5, "there are titles for the %s" % part)
		for title: String in titles:
			var path: String = Jukebox.path_of(part, title)
			check(ResourceLoader.exists(path), "%s is there" % path)
			var stream: AudioStream = load(path)
			check(stream != null and stream.get_length() > 0.03, "%s can be played" % path)
		for file: String in DirAccess.get_files_at(Jukebox.path_of(part, "x").get_base_dir()):
			check(file.get_basename().trim_suffix(".ogg").trim_suffix(".wav") in titles, "%s/%s has a title" % [part, file])


func test_every_type_has_its_attack() -> void:
	for type: String in _TYPES:
		check("attack_" + type in Jukebox.titles("effects"), "attack_%s" % type)


func test_every_pokemon_has_its_cry() -> void:
	for number: int in range(1, Jukebox.CRIES + 1):
		var cry: AudioStreamOggVorbis = Jukebox.cry_of(number)
		check(cry != null and cry.get_length() > 0.1 and cry.get_length() < 2.5, "cry %d takes %.2f s" % [number, cry.get_length() if cry else 0.0])
	for number: int in range(Jukebox.CRIES + 1, SpeciesBook.count() + 1):
		check(SpeciesBook.record(number).national <= Jukebox.CRIES, "%s has the cry of its usual form" % SpeciesBook.record(number).title)


## A click is a place where the curve bends much more sharply than it usually does. Godot itself plays over the seam here.
func test_every_arena_has_music_of_its_own() -> void:
	var taken: Dictionary[StringName, String] = {}
	for arena: ArenaData in ArenaBook.all():
		check(ResourceLoader.exists(Jukebox.path_of("music", arena.music)), "%s is there" % arena.music)
		equal(taken.get(arena.music, ""), "", "only %s plays %s" % [arena.title, arena.music])
		taken[arena.music] = arena.title


func test_music_goes_round_without_a_click() -> void:
	var rate: float = AudioServer.get_mix_rate()
	var half: int = floori(rate / 4.0)
	for title: String in Jukebox.titles("music"):
		var stream: AudioStreamOggVorbis = load(Jukebox.path_of("music", title))
		check(stream.loop, "%s goes round" % title)
		check(stream.loop_offset > 0.0 and stream.loop_offset < stream.get_length() - 10.0, "%s has a round of more than 10 s" % title)
		var playback: AudioStreamPlayback = stream.instantiate_playback()
		playback.start(stream.get_length() - 0.25)
		var values: PackedVector2Array = playback.mix_audio(1.0, 2 * half)
		equal(playback.get_loop_count(), 1, "rounds of %s after its end" % title)
		var bends: PackedFloat32Array = []
		for i: int in range(1, values.size() - 1):
			bends.append((values[i - 1] - 2.0 * values[i] + values[i + 1]).length())
		var sorted: PackedFloat32Array = bends.duplicate()
		sorted.sort()
		var usual: float = sorted[floori(sorted.size() * 0.998)] + 0.0001
		var at_seam: float = 0.0
		for i: int in range(half - 100, half + 100):
			at_seam = maxf(at_seam, bends[i])
		check(at_seam < usual * 1.6, "%s bends %.1f times as sharply at its seam as elsewhere" % [title, at_seam / usual])


func test_nothing_else_goes_round() -> void:
	for title: String in Jukebox.titles("fanfares"):
		check(not (load(Jukebox.path_of("fanfares", title)) as AudioStreamOggVorbis).loop, "%s ends" % title)
	for title: String in Jukebox.titles("effects"):
		equal((load(Jukebox.path_of("effects", title)) as AudioStreamWAV).loop_mode, AudioStreamWAV.LOOP_DISABLED, "%s ends" % title)


func test_a_missing_title_is_told_once_and_does_no_harm() -> void:
	var jukebox: Jukebox = _jukebox()
	for i: int in 3:
		jukebox.play_music(&"nonsense")
		jukebox.play_fanfare(&"nonsense")
		jukebox.play_effect(&"nonsense")
		jukebox.play_cry(0)
		jukebox.play_cry(SpeciesBook.count() + 1)
		await frames(2)
	equal(_complaints.size(), 5, "one complaint for each")
	for problem: String in _complaints:
		check(problem.contains("nonsense") or problem.contains("number 0 ") or problem.contains("number %d " % (SpeciesBook.count() + 1)), "it says what is missing: %s" % problem)
	equal(_heard.size(), 0, "nothing is heard")
	equal(jukebox.piece, &"", "no music")
	jukebox.free()


## Far more than ever happens: five hits in every frame, for five seconds.
func test_a_swarm_stays_bearable() -> void:
	var jukebox: Jukebox = _jukebox()
	var most: int = 0
	for i: int in 5 * _SECOND:
		for again: int in 5:
			jukebox.play_effect(&"hit")
		most = maxi(most, jukebox.sounding().size())
		await frames(1)
	check(_heard.size() >= 15, "it does not fall silent: %d in 5 s" % _heard.size())
	check(_heard.size() <= 40, "not more than 8 a second: %d in 5 s" % _heard.size())
	check(most <= 3, "three at once, not more: %d" % most)
	equal(_volumes[0], 0.0, "the first one has its full loudness")
	check(_volumes[-1] < -2.0 and _volumes[-1] >= -jukebox.quietest, "after a while they are quieter: %.1f dB" % _volumes[-1])
	check(_pitches.min() > 0.9 and _pitches.max() < 1.1, "the pitch changes a little only: %.2f to %.2f" % [_pitches.min(), _pitches.max()])
	check(_pitches.max() - _pitches.min() > 0.05, "but it does change")
	await frames(4 * _SECOND)
	jukebox.play_effect(&"hit")
	near(_volumes[-1], 0.0, "after a pause it is loud again", 0.1)
	jukebox.free()


func test_what_is_important_always_finds_a_place() -> void:
	var jukebox: Jukebox = _jukebox()
	var places: int = jukebox.most_voices - jukebox.kept_free
	for i: int in 2 * _SECOND:
		await frames(1)
		for title: String in Jukebox.titles("effects"):
			if title.begins_with("attack_") or title in ["hit", "enemy_defeated", "candy"]:
				jukebox.play_effect(title)
		equal(jukebox.sounding().size(), places, "all places but the free ones are taken")
	_heard.clear()
	var important: Array[StringName] = [&"warning", &"level_up", &"card"]
	for title: StringName in important:
		jukebox.play_effect(title)
	jukebox.play_cry(143)
	equal(_heard, important + ([&"cry"] as Array[StringName]), "all of them are heard at once")
	jukebox.play_effect(&"stomp")
	equal(jukebox.sounding().size(), jukebox.most_voices, "more than that is too much")
	jukebox.free()


func test_the_wanted_pitch_is_kept() -> void:
	var jukebox: Jukebox = _jukebox()
	jukebox.play_effect(&"cursor", 1.5)
	jukebox.play_cry(6, 0.8)
	near(_pitches[0], 1.5, "pitch of an effect without a spread")
	near(_pitches[1], 0.8, "pitch of a cry")
	jukebox.free()


func test_music_fades_over_and_goes_on() -> void:
	var jukebox: Jukebox = _jukebox()
	jukebox.play_music(&"home")
	await _wait_for(jukebox, "home")
	await frames(_SECOND)
	var players: Array[AudioStreamPlayer] = [jukebox.get_node("Music1"), jukebox.get_node("Music2")]
	var player: AudioStreamPlayer = players[0] if players[0].stream else players[1]
	var playback: AudioStreamPlayback = player.get_stream_playback()
	near(player.volume_linear, 1.0, "the piece is there")
	jukebox.play_music(&"home")
	await frames(5)
	check(player.get_stream_playback() == playback, "the same piece again changes nothing")
	jukebox.play_music(&"boss")
	await _wait_for(jukebox, "boss")
	equal(_on_air(jukebox).size(), 2, "for a moment both are heard")
	await frames(2 * _SECOND)
	equal(_on_air(jukebox), ["boss"] as Array[String], "then only the new one")
	jukebox.play_music(&"home")
	jukebox.play_music(&"boss")
	await frames(_SECOND)
	equal(_on_air(jukebox), ["boss"] as Array[String], "a change of mind")
	jukebox.stop_music(0.5)
	await frames(10)
	equal(_on_air(jukebox).size(), 1, "it ends slowly")
	await frames(_SECOND)
	check(players[0].stream == null and players[1].stream == null, "nothing stays in memory")
	jukebox.free()


func test_a_third_piece_cuts_nobody_off() -> void:
	var jukebox: Jukebox = _jukebox()
	jukebox.play_music(&"home")
	await _wait_for(jukebox, "home")
	await frames(_SECOND)
	var players: Array[AudioStreamPlayer] = [jukebox.get_node("Music1"), jukebox.get_node("Music2")]
	var first: AudioStreamPlayer = players[0] if players[0].stream else players[1]
	var home: AudioStream = first.stream
	jukebox.play_music(&"boss")
	await _wait_for(jukebox, "boss")
	jukebox.play_music(&"cave")
	var last: float = 1.0
	for i: int in 2 * _SECOND:
		if first.stream == home:
			last = first.volume_linear
		await frames(1)
	check(last < 0.1, "the first piece fades out to its end, last seen at %.2f" % last)
	await _wait_for(jukebox, "cave")
	await frames(2 * _SECOND)
	equal(_on_air(jukebox), ["cave"] as Array[String], "only the last wish is left")
	jukebox.free()


func test_music_makes_room_for_a_fanfare() -> void:
	var jukebox: Jukebox = _jukebox()
	jukebox.play_music(&"meadow")
	await _wait_for(jukebox, "meadow")
	var players: Array[AudioStreamPlayer] = [jukebox.get_node("Music1"), jukebox.get_node("Music2")]
	var player: AudioStreamPlayer = players[0] if players[0].stream else players[1]
	var playback: AudioStreamPlayback = player.get_stream_playback()
	jukebox.play_fanfare(&"level_up")
	var length: float = (jukebox.get_node("Fanfare") as AudioStreamPlayer).stream.get_length()
	await frames(15)
	equal(_on_air(jukebox).size(), 0, "the music is silent")
	await frames(ceili(length * _SECOND))
	equal(_on_air(jukebox), ["meadow"] as Array[String], "the music comes back")
	check(player.get_stream_playback() == playback, "where it was")
	jukebox.play_fanfare(&"level_up")
	jukebox.play_music(&"boss")
	await frames(15)
	equal(_on_air(jukebox).size(), 0, "another piece waits for the end")
	await frames(ceili(length * _SECOND))
	await _wait_for(jukebox, "boss")
	await frames(_SECOND)
	equal(_on_air(jukebox), ["boss"] as Array[String], "then it starts")
	jukebox.free()


func test_the_volumes() -> void:
	var jukebox: Jukebox = _jukebox()
	var music: int = AudioServer.get_bus_index(&"Music")
	var effects: int = AudioServer.get_bus_index(&"Effects")
	check(music > 0 and effects > 0, "both busses exist")
	near(AudioServer.get_bus_volume_db(music), 0.0, "full volume at first")
	jukebox.music_volume = 0.5
	near(AudioServer.get_bus_volume_db(music), -12.0, "half of the slider", 0.1)
	near(AudioServer.get_bus_volume_db(effects), 0.0, "the effects stay as they are")
	jukebox.effect_volume = 7.0
	equal(jukebox.effect_volume, 1.0, "not more than everything")
	jukebox.effect_volume = -1.0
	equal(jukebox.effect_volume, 0.0, "not less than nothing")
	jukebox.play_effect(&"hit")
	equal(_heard.size(), 0, "nothing is computed that nobody hears")
	jukebox.play_music(&"home")
	await _wait_for(jukebox, "home")
	jukebox.music_volume = 0.0
	await frames(2)
	equal(_on_air(jukebox).size(), 0, "neither is the music")
	jukebox.music_volume = 1.0
	await frames(2)
	equal(_on_air(jukebox), ["home"] as Array[String], "and there it is again")
	jukebox.free()
	# The audio server lets go of a sound some 50 ms later. If this is the last test, that would look like a leak.
	OS.delay_msec(150)
	await frames(2)
