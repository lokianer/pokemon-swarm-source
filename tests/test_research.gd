extends TestCase
## The tasks of the professor: new ones every Monday, what brings them closer, and what they give.

const _DAY: float = 86400.0
const _MONDAY: float = 1782129600.0 # 22 June 2026, noon

var _now: float = _MONDAY


func _player(from: Callable = Profiles.evenings) -> Profile:
	var profile: Profile = from.call()
	profile.clock = func() -> float: return _now
	return profile


func _texts(profile: Profile) -> Array:
	return profile.research().tasks.map(func(task: ResearchTask) -> String: return task.text())


func test_every_week_has_its_own() -> void:
	var profile: Profile = _player()
	var first: Array = _texts(profile)
	equal(first.size(), Research.EACH, "three of them")
	equal(Research.days_left(roundi(_now)), 7, "on a Monday")
	_now += 6.0 * _DAY
	equal([_texts(profile), Research.days_left(roundi(_now))], [first, 1], "the same on Sunday")
	_now += _DAY
	check(_texts(profile) != first, "new ones on the next Monday")
	var again: Profile = Profile.new(JSON.parse_string(JSON.stringify(profile.to_table())) as Dictionary)
	again.clock = profile.clock
	equal(_texts(again), _texts(profile), "saved")


## In every generation and week they can be done with what is open.
func test_they_can_be_done() -> void:
	var seen: Dictionary[ResearchTask.Kind, bool] = {}
	for from: Callable in [Profiles.newcomer, Profiles.evenings, Profiles.everything]:
		var profile: Profile = _player(from)
		for week: int in 40:
			_now = _MONDAY + week * 7.0 * _DAY
			for task: ResearchTask in profile.research().tasks:
				seen[task.kind] = true
				check(task.goal > 0 and task.done == 0, "%s begins at nothing" % task.text())
				match task.kind:
					ResearchTask.Kind.DIFFERENT:
						var living: int = SpeciesBook.of_type(task.type, 1).size()
						check(profile.open_generation() > 1 or task.goal <= living, "%s: there are %d" % [task.text(), living])
						check(ArenaTable.open_in(profile.open_generation()).any(func(arena: ArenaTable.Arena) -> bool: return arena.types[0] == task.type), "%s has an arena" % task.text())
					ResearchTask.Kind.LEAD:
						check(profile.owned().any(func(number: int) -> bool: return task.type in SpeciesBook.record(number).types), "%s: somebody can lead" % task.text())
					ResearchTask.Kind.ARENAS:
						check(profile.arenas().size() >= task.goal, "%s: %d are open" % [task.text(), profile.arenas().size()])
	equal(seen.size(), ResearchTask.Kind.size(), "all kinds of tasks come")


func test_what_counts() -> void:
	var result: RoundResult = RoundResult.new()
	result.defeated_by_species = { 10: 30, 13: 5, 16: 7, 11: 0 }
	result.leader_stages = [4, 5, 6]
	result.arenas = [&"volcano", &"coast"]
	result.bosses = [130]
	result.level = 33
	for pair: Array in [[ResearchTask.Kind.DIFFERENT, PokeType.Kind.BUG, 2, 2], [ResearchTask.Kind.DEFEAT, PokeType.Kind.BUG, 35, 70], [ResearchTask.Kind.LEAD, PokeType.Kind.FLYING, 1, 2],
			[ResearchTask.Kind.LEAD, PokeType.Kind.WATER, 0, 0], [ResearchTask.Kind.ARENAS, PokeType.Kind.NORMAL, 2, 2], [ResearchTask.Kind.BOSSES, PokeType.Kind.NORMAL, 1, 2], [ResearchTask.Kind.LEVEL, PokeType.Kind.NORMAL, 33, 33]]:
		var task: ResearchTask = ResearchTask.make(pair[0] as ResearchTask.Kind, 100, pair[1] as PokeType.Kind)
		task.count(result)
		equal(task.done, pair[2], "%s after one round" % task.text())
		var back: ResearchTask = ResearchTask.from_table(JSON.parse_string(JSON.stringify(task.to_table())) as Dictionary)
		back.count(result)
		equal(back.done, pair[3], "%s after another one, saved in between" % task.text())
	var last: ResearchTask = ResearchTask.make(ResearchTask.Kind.BOSSES, 1)
	equal([last.count(result), last.count(result), last.done], [true, false, 1], "it is finished once")
	equal([ResearchTask.from_table({}), ResearchTask.from_table({ "kind": "bosses", "type": "nothing", "goal": 3 })], [null, null], "nonsense is left out")


func test_a_finished_one_gives_levels() -> void:
	var profile: Profile = _player()
	var tasks: Array[ResearchTask] = profile.research().tasks
	tasks[0] = ResearchTask.make(ResearchTask.Kind.LEVEL, 20)
	tasks[1] = ResearchTask.make(ResearchTask.Kind.BOSSES, 1)
	tasks[2] = ResearchTask.make(ResearchTask.Kind.LEVEL, 99)
	var before: int = profile.nest.total_levels
	var result: RoundResult = RoundResult.new()
	result.defeated = 10
	result.level = 20
	result.bosses = [130]
	result.leader_stages = [4]
	var reward: RoundReward = profile.finish_round(result)
	equal([reward.tasks.size(), reward.research, reward.levels], [2, 80, 100], "two tasks and 20 levels")
	equal(profile.nest.total_levels - before, 100, "all of them are in the nest")
	equal(profile.finish_round(result).research, 0, "only once")
	var page: ResultPage = ResultPage.new(reward, result)
	var flow: MenuFlow = MenuFlow.new(profile)
	flow.open(page)
	check(page._acts.any(func(act: ResultPage.Act) -> bool: return act.look.title == "AUFTRAG ERLEDIGT"), "the result tells it")


func test_the_page_leads_to_an_arena() -> void:
	var profile: Profile = _player()
	for kind: ResearchTask.Kind in ResearchTask.Kind.values() as Array[ResearchTask.Kind]:
		profile.research().tasks[0] = ResearchTask.make(kind, 5, PokeType.Kind.FIRE)
		var flow: MenuFlow = MenuFlow.new(profile)
		flow.open_main()
		flow.choose_entry(&"more")
		flow.choose_entry(&"research")
		check(flow.page().poster(&"task_0").lines.size() >= 3, "what, how much and how long")
		flow.choose_entry(&"task_0")
		var next: MenuPage = flow.page()
		if kind == ResearchTask.Kind.DIFFERENT or kind == ResearchTask.Kind.DEFEAT:
			equal(ArenaTable.find((next as DeparturePage).arena).types[0], PokeType.Kind.FIRE, "where that type lives")
		elif kind == ResearchTask.Kind.LEAD:
			check(PokeType.Kind.FIRE in SpeciesBook.record((next as DeparturePage).leader).types, "with a leader of that type")
		else:
			check(next is ArenasPage, "any arena")
