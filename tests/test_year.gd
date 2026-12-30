extends TestCase
## The look back at a year: what is counted, when it can be seen, and saves from before it was there.

var _now: float = 0.0


func _at(date: String) -> void:
	_now = Time.get_unix_time_from_datetime_string(date + "T12:00:00")


func _player(data: Dictionary = {}) -> Profile:
	var profile: Profile = Profile.new(data)
	profile.clock = func() -> float: return _now
	return profile


func _play(profile: Profile, level: int, stages: Array[int]) -> void:
	var result: RoundResult = RoundResult.new()
	result.defeated = 100
	result.level = level
	result.seconds = 600
	result.stages = 2
	result.leader_stages = stages
	result.arenas = [&"volcano"]
	profile.finish_round(result)


func test_each_year_counts_for_itself() -> void:
	_at("2026-12-20")
	var profile: Profile = _player({ "luck": 7 })
	profile.choose_first(4)
	_play(profile, 30, [4, 5])
	_play(profile, 45, [4, 5, 6])
	_at("2027-01-05")
	_play(profile, 50, [4])
	var old: PlayedYear = profile.numbers.years[2026]
	equal([old.rounds, old.seconds, old.defeated, old.bosses], [2, 1200, 200, 4], "the sums of the first one")
	equal([old.best_level, old.best_leader, old.best_arena, old.partner()], [45, 6, &"volcano", 5], "its best round, and who led most in its last form")
	equal([profile.numbers.years[2027].rounds, profile.numbers.years[2027].best_level], [1, 50], "the next one begins anew")
	equal(profile.caught_in(2026), [4, 5, 6] as Array[int], "who came")
	equal(profile.caught_in(2027), [] as Array[int], "nobody new")
	var again: Profile = _player(JSON.parse_string(JSON.stringify(profile.to_table())) as Dictionary)
	equal(again.numbers.years[2026].to_table(), old.to_table(), "saved")


func test_when_it_can_be_seen() -> void:
	_at("2026-06-20")
	var profile: Profile = _player({ "luck": 7 })
	profile.choose_first(4)
	_play(profile, 30, [4, 5])
	for pair: Array in [["2026-06-21", 0], ["2026-11-30", 0], ["2026-12-01", 2026], ["2026-12-31", 2026], ["2027-01-31", 2026], ["2027-02-01", 0], ["2027-12-05", 0]]:
		_at(pair[0] as String)
		equal(profile.year_to_show(), pair[1], "on %s" % pair[0])
		var page: MorePage = MorePage.new()
		page.profile = profile
		page.read()
		equal(page.has(&"year"), pair[1] != 0, "in the menu on %s" % pair[0])
		check(page.has(MenuPage.BACK), "and the way out is always there")


func test_a_shiny_one_is_the_rarest() -> void:
	_at("2026-12-20")
	var profile: Profile = _player({ "luck": 7 })
	profile.choose_first(4)
	equal(profile.rarest_of(2026), 4, "the only one")
	profile._collection.add(150, false, DexEntry.Origin.BOSS)
	equal(profile.rarest_of(2026), 150, "a legend")
	profile._collection.add(16, true, DexEntry.Origin.EGG)
	equal(profile.rarest_of(2026), 16, "a shiny one, however common")
	equal(profile.rarest_of(2025), 0, "nobody came in that year")
	profile.numbers.year_of(roundi(_now) + 40 * 86400).shinies.append(16)
	equal(profile.rarest_of(2027), 16, "one that turned shiny later belongs to that year")


## Everything in an old save happened in one year if everybody came in it.
func test_an_old_save() -> void:
	var data: Dictionary = Profiles.evenings().to_table()
	(data["numbers"] as Dictionary).erase("years")
	_at("2026-12-20")
	var pokemon: Array = (data["collection"] as Dictionary)["pokemon"]
	for one: Dictionary in pokemon:
		one["came_at"] = _now
	var profile: Profile = _player(data.duplicate(true))
	equal(profile.year_to_show(), 2026, "it can be seen at once")
	equal([profile.numbers.years[2026].rounds, profile.numbers.years[2026].defeated], [profile.numbers.rounds, profile.numbers.defeated], "with everything so far")
	check(profile.numbers.years[2026].partner() > 0, "and who led most")
	(pokemon[0] as Dictionary)["came_at"] = _now - 365.0 * 86400.0
	check(_player(data).numbers.years.is_empty(), "nobody knows how to divide two years")


func test_the_page() -> void:
	_at("2026-12-20")
	var profile: Profile = _player({ "luck": 7 })
	profile.choose_first(4)
	_play(profile, 30, [4, 5])
	var flow: MenuFlow = MenuFlow.new(profile)
	flow.open_main()
	flow.choose_entry(&"more")
	flow.choose_entry(&"year")
	equal(["partner", "best", "find"].map(func(entry: String) -> String: return flow.page().poster(StringName(entry)).headline), ["GLUTEXO", "LEVEL 30", "GLUTEXO"], "the three most important facts")
