extends TestCase
## German and English: nothing is missing in one of them, and everything has room in both.

const _ALWAYS_THE_SAME: Array[String] = ["", "???", "Pokémon", "Swarm"]


func test_every_text_has_an_english_one() -> void:
	var missing: Array[String] = []
	var literal: RegEx = RegEx.create_from_string("Say\\.text\\(\"((?:[^\"\\\\]|\\\\.)*)\"\\)")
	for path: String in _files("res://src", ".gd"):
		for found: RegExMatch in literal.search_all(FileAccess.get_file_as_string(path)):
			_look_up(found.get_string(1), missing)
	for item: StatUpgrade in (load("res://data/round.tres") as RoundData).upgrades + (load("res://data/round.tres") as RoundData).fusions:
		_look_up(item.title, missing)
		_look_up(item.text, missing)
	for form: AttackForm in AttackBook.rules().forms:
		_look_up(form.text, missing)
		for level: AttackLevel in form.levels:
			_look_up(level.text, missing)
	_look_up(FormBench.fused("FIRE+FIRE").levels[0].text, missing)
	for show: FusionShow in FusionShow.all().values():
		_look_up(show.text, missing)
	for arena: ArenaData in ArenaBook.all():
		_look_up(arena.title, missing)
	for words: Dictionary in [MoveExtra.TEXTS, TitleBook.TYPES, SettingsPage._TITLES, SettingsPage._TEXTS, PokemonPage._TITLES, PokemonPage._ORDERS, EvolutionThing._ITEMS, EvolutionThing._BY_KIND, DexEntry._ORIGIN_TEXTS, PlayerRecord._TITLES, WeatherData.TITLES, AbilityBook._STATS, AbilityBook._TOUCHES, AbilityBook._TRAITS, AbilityBook._TEXTS, NatureBook._VALUES, KeyBook.TITLES, KeyBook.TEXTS, KeyBook.KEY_NAMES]:
		for text: String in words.values():
			_look_up(text, missing)
	for row: Array in TitleBook.TITLES.values():
		_look_up(row[0] as String, missing)
		_look_up(row[1] as String, missing)
	for text: String in TrainerBook.texts() + UltraWorld.titles() + SettingsPage._MAPS + ValuesUpper._TITLES + RoundMode.TITLES + RoundMode.TEXTS + RoundMode.GRADES:
		_look_up(text, missing)
	check(missing.is_empty(), "%d without English: %s" % [missing.size(), missing])


## A gap that is not filled the same way in both would stop the game.
func test_the_gaps_are_the_same() -> void:
	var gap: RegEx = RegEx.create_from_string("%[sd%]")
	Say.english("")
	for german: String in Say._english:
		var texts: Array = [german, Say.english(german)].map(func(text: String) -> Array: return gap.search_all(text).map(func(found: RegExMatch) -> String: return found.get_string()))
		if " %" in german and not "%s" in german and not "%d" in german: # a share in a sentence, it is never filled
			continue
		equal(texts[1], texts[0], german)


func test_names_in_both_languages() -> void:
	var names: Callable = func() -> Array[String]: return [
		SpeciesBook.record(4).title, SpeciesBook.move("ember").title, AttackBook.for_move(SpeciesBook.move("ember")).title, PokeType.title(PokeType.Kind.FIGHTING),
		ArenaTable.find(&"volcano").title, SpeciesData.of(4).title, LocalText.count(1324), LocalText.percent(0.5), LocalText.types([PokeType.Kind.ICE, PokeType.Kind.FLYING])]
	equal(names.call(), ["Glumanda", "Glut", "Glut", "Kampf", "Vulkan", "Glumanda", "1.324", "50 %", "Eis oder Flug"] as Array[String], "German")
	Say.is_english = true
	equal(names.call(), ["Charmander", "Ember", "Ember", "Fighting", "Volcano", "Charmander", "1,324", "50%", "Ice or Flying"] as Array[String], "English")
	Say.is_english = false


func test_large_numbers_are_short() -> void:
	var values: Array[int] = [0, 999, 1000, 999999, 1000000, 1050000, 1239999, 12345678, 999999999, 1000000000, 25600000000, 1234000000000, -2500000]
	equal(values.map(LocalText.count), ["0", "999", "1.000", "999.999", "1 Mio.", "1,05 Mio.", "1,23 Mio.", "12,3 Mio.", "999 Mio.", "1 Mrd.", "25,6 Mrd.", "1.234 Mrd.", "-2,5 Mio."], "German")
	Say.is_english = true
	equal(values.map(LocalText.count), ["0", "999", "1,000", "999,999", "1M", "1.05M", "1.23M", "12.3M", "999M", "1B", "25.6B", "1,234B", "-2.5M"], "English")
	Say.is_english = false


## In the settings, and it stays after the next start.
func test_choosing_the_language() -> void:
	var profile: Profile = Profiles.evenings()
	var flow: MenuFlow = MenuFlow.new(profile)
	profile.changed.connect(flow.refresh)
	flow.open_main()
	var before: String = flow.page().look(&"go").title + profile.goals()[0].sentence
	flow.open(SettingsPage.new())
	flow.mark(&"language")
	flow.move(Vector2i.RIGHT)
	equal([Say.is_english, profile.settings.language, flow.page().poster(&"language").headline], [true, "en", "ENGLISH"], "English")
	check(flow.page().look(MenuPage.BACK).title == "BACK", "the menu speaks it at once")
	check(flow.page().look(&"go").title + profile.goals()[0].sentence != before, "and so do the goals")
	equal(Profile.new(profile.to_table()).settings.language, "en", "it is saved")
	flow.move(Vector2i.LEFT)
	equal([Say.is_english, profile.settings.language], [false, "de"], "and back")
	profile.changed.disconnect(flow.refresh) # otherwise they hold each other
	flow.close_all()


func _look_up(german: String, missing: Array[String]) -> void:
	if not Say.is_known(german) and not german in _ALWAYS_THE_SAME and not german in missing:
		missing.append(german)


func _files(folder: String, ending: String) -> Array[String]:
	var found: Array[String] = []
	for file: String in DirAccess.get_files_at(folder):
		if file.ends_with(ending):
			found.append(folder + "/" + file)
	for inner: String in DirAccess.get_directories_at(folder):
		found.append_array(_files(folder + "/" + inner, ending))
	return found


# --- Everything that is checked for room in German, once more in English

func test_pages_in_english() -> void:
	await _in_english(load("res://tests/test_menu.gd") as GDScript, ["test_every_page_fits_on_every_screen"])


func test_cards_and_names_in_english() -> void:
	await _in_english(load("res://tests/test_panel.gd") as GDScript, ["test_every_card_fits", "test_every_name_fits"])
	await _in_english(load("res://tests/test_field_hud.gd") as GDScript, ["test_every_boss_fits", "test_two_bosses_fit", "test_every_message_fits", "test_every_arena_fits"])


func _in_english(script: GDScript, methods: Array[String]) -> void:
	var other: TestCase = script.new()
	other.tree = tree
	Say.is_english = true
	for method: String in methods:
		await other.call(method)
	Say.is_english = false
	checks += other.checks
	failures.append_array(other.failures)
