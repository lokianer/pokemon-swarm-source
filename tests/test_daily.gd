extends TestCase
## The round of the day and its record, and the version in the settings.

const _DAY: float = 86400.0

var _now: float = 1766750000.0


func test_a_day_has_one_world() -> void:
	var profile: Profile = _someone()
	var first: RoundSetup = profile.daily_setup(4)
	profile.finish_round(_round(first, 100))
	var second: RoundSetup = profile.daily_setup(4)
	equal(_facts(second), _facts(first), "the same after a round")
	equal(_facts(Profiles.evenings()._planner().daily_for(4, first.day)), _facts(first), "and for somebody else")
	equal([first.mode, first.grade, first.stage.arena in profile.arenas(), first.stage.boss > 0], [RoundMode.Kind.DAILY, 0, true, true], "a whole round")
	var worlds: Dictionary[int, bool] = {}
	var arenas: Dictionary[StringName, bool] = {}
	for i: int in 30:
		var setup: RoundSetup = profile.daily_setup()
		worlds[setup.world_seed] = true
		arenas[setup.stage.arena] = true
		_now += _DAY
	equal(worlds.size(), 30, "another world every day")
	check(arenas.size() > 12, "%d arenas in 30 days" % arenas.size())


func test_every_day_has_its_record() -> void:
	var profile: Profile = _someone()
	check(profile.best_today() == null, "nothing yet")
	var records: Array = profile.numbers.records().map(func(record: PlayerRecord) -> int: return record.value)
	var fallen: Array[bool] = []
	for seconds: int in [300, 200, 300, 400]:
		fallen.append(profile.finish_round(_round(profile.daily_setup(4), seconds)).is_best_of_day)
	equal(fallen, [true, false, false, true] as Array[bool], "only a longer one is a record")
	equal(profile.best_today().seconds, 400, "the longest one")
	equal(profile.numbers.best_runs(RoundMode.Kind.DAILY).size(), 1, "every day stands in the list once")
	var yesterday: RoundSetup = profile.daily_setup(4)
	_now += _DAY
	check(profile.best_today() == null, "a new day, a new record")
	equal(profile.finish_round(_round(profile.daily_setup(4), 50)).is_best_of_day, true, "the first one always counts")
	equal(profile.best_today().seconds, 50, "of today")
	equal(profile.numbers.best_runs(RoundMode.Kind.DAILY).map(func(run: BestRun) -> int: return run.seconds), [400, 50], "both days")
	var again: Profile = Profile.new(JSON.parse_string(JSON.stringify(profile.to_table())) as Dictionary)
	again.clock = func() -> float: return _now
	equal([again.best_today().seconds, again.numbers.best_runs(RoundMode.Kind.DAILY).size()], [50, 2], "saved")
	equal([again.finish_round(_round(yesterday, 100)).is_best_of_day, again.finish_round(_round(yesterday, 500)).is_best_of_day], [false, false], "one from yesterday is no record of today")
	equal(again.best_today().seconds, 50, "which stays")
	equal(profile.numbers.records().map(func(record: PlayerRecord) -> int: return record.value), records, "the usual records are for journeys")


func test_it_goes_on_without_a_rest_and_after_a_break() -> void:
	var setup: RoundSetup = _someone().daily_setup(4)
	var stage: StageSetup = RoundMemory.stage_from(JSON.parse_string(JSON.stringify(RoundMemory.of_stage(setup.stage))) as Dictionary)
	var back: RoundSetup = RoundMemory.setup_from(JSON.parse_string(JSON.stringify(RoundMemory.of_setup(setup))) as Dictionary, stage)
	equal([back.day, back.mode, back.world_seed], [setup.day, setup.mode, setup.world_seed], "a kept round knows its day")
	equal(RoundLog.new(back).copy().day, setup.day, "and its result too")
	check(RoundMode.is_endless(back.mode) and not RoundMode.Kind.DAILY in RoundMode.FREE, "without a rest, and not in any other arena")


func test_the_page() -> void:
	var profile: Profile = _someone()
	var flow: MenuFlow = MenuFlow.new(profile)
	flow.open_main()
	flow.mark(&"daily")
	flow.choose()
	var page: DailyPage = flow.page() as DailyPage
	equal(page.poster(&"go").headline, "KEIN REKORD", "no record yet")
	profile.finish_round(_round(page.setup, 754))
	equal(page.poster(&"go").headline, "REKORD 12:34", "now there is one")
	var played: Array[RoundSetup] = []
	flow.round_wanted.connect(played.append)
	flow.mark(&"go")
	flow.choose()
	equal(played.map(func(setup: RoundSetup) -> int: return setup.day), [profile.today()], "it begins")


func test_the_version_stands_in_the_settings() -> void:
	var page: SettingsPage = SettingsPage.new()
	check(SettingsPage.version().split(".").size() in [2, 3], "it is %s" % SettingsPage.version())
	check(SettingsPage.version() in page.look(MenuPage.NOTE).facts, "and can be read there")
	var presets: ConfigFile = ConfigFile.new()
	equal(presets.load("res://export_presets.cfg"), OK, "the presets")
	for section: String in presets.get_sections():
		if presets.has_section_key(section, "version/name"):
			equal(presets.get_value(section, "version/name"), SettingsPage.version(), "the app says the same")


func _someone() -> Profile:
	var profile: Profile = Profiles.evenings()
	profile.clock = func() -> float: return _now
	return profile


func _facts(setup: RoundSetup) -> Array:
	return [setup.world_seed, setup.stage.arena, setup.stage.families, setup.stage.boss, setup.director, setup.day]


func _round(setup: RoundSetup, seconds: int) -> RoundResult:
	var result: RoundResult = RoundLog.new(setup).copy()
	result.seconds = seconds
	result.defeated = 10
	return result
