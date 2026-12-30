extends TestCase
## The three tasks of every Pokémon and the golden frame for them.


func _result(leader: int, deeds: Array[int]) -> RoundResult:
	var result: RoundResult = RoundResult.new()
	result.leader_stages = [leader]
	result.defeated = 1
	result.defeated_by_species = { 10: 1 }
	result.level = 10
	result.deeds = { leader: Deeds.from_list(deeds) }
	return result


func test_everybody_has_three() -> void:
	var seen: Dictionary[Mastery.Task, int] = {}
	for number: int in range(1, SpeciesBook.count() + 1):
		var tasks: Array[Mastery.Task] = Mastery.tasks_of(number)
		check(tasks.size() == Mastery.EACH and tasks[0] == Mastery.Task.UNHURT and tasks[1] != tasks[2], "number %d" % number)
		for task: Mastery.Task in tasks:
			seen[task] = seen.get(task, 0) + 1
	equal(seen.size(), Mastery.Task.size(), "all sorts come")


func test_each_task_can_be_done() -> void:
	var nearly: Dictionary[Mastery.Task, Array] = {
		Mastery.Task.UNHURT: [9999, 9, 9, 1, 0, 9], Mastery.Task.DEFEAT: [4999, 9, 9, 1, 9, 9], Mastery.Task.BOSSES: [9999, 4, 4, 1, 9, 9],
		Mastery.Task.IN_A_ROW: [9999, 9, 2, 1, 9, 9], Mastery.Task.QUICK: [9999, 9, 9, Mastery.QUICK_TIME + 1, 9, 9], Mastery.Task.HARD: [9999, 9, 9, 1, 9, 0],
	}
	for task: Mastery.Task in Mastery.GOALS:
		var entry: DexEntry = DexEntry.new(4)
		check(not Mastery.is_done(task, entry), "%s: not from the beginning" % Mastery.text(task))
		entry.deeds = Deeds.from_list([5000, 5, 3, Mastery.QUICK_TIME, 1, 1])
		entry.rounds = 5
		check(Mastery.is_done(task, entry), "%s: done" % Mastery.text(task))
		entry.rounds = 4
		if nearly.has(task):
			entry.deeds = Deeds.from_list(nearly[task])
		check(not Mastery.is_done(task, entry), "%s: nearly is not enough" % Mastery.text(task))


func test_the_round_notes_it() -> void:
	var setup: RoundSetup = RoundSetup.new()
	setup.leader = 4
	var notes: RoundLog = RoundLog.new(setup)
	notes.defeated(10)
	notes.fought_boss(6, 1.0, 50.0, true, true)
	notes.evolved_into(5)
	notes.defeated(10)
	notes.defeated(10)
	notes.fought_boss(6, 1.0, 30.0, true, false)
	notes.fought_boss(6, 0.5, 5.0, false, false)
	var result: RoundResult = notes.copy()
	equal(result.deeds[4].to_list(), [1, 1, 1, 50, 0, 0] as Array[int], "before it evolved")
	equal(result.deeds[5].to_list(), [2, 1, 1, 30, 1, 0] as Array[int], "and afterwards, without the boss that was not beaten")
	var again: RoundResult = RoundMemory.result_from(JSON.parse_string(JSON.stringify(RoundMemory.of_result(result))) as Dictionary)
	equal([again.deeds[4].to_list(), again.deeds[5].to_list()], [result.deeds[4].to_list(), result.deeds[5].to_list()], "kept with the round")
	setup.grade = 1
	notes = RoundLog.new(setup)
	notes.fought_boss(6, 1.0, 50.0, true, true)
	equal(notes.copy().deeds[4].hard, 1, "a harder round")


func test_rounds_add_up() -> void:
	var profile: Profile = Profile.new({ "luck": 7 })
	profile.choose_first(4) # 2 for a round, patience: 5 rounds, skill: a quick boss
	equal(Mastery.tasks_of(4), [Mastery.Task.UNHURT, Mastery.Task.ROUNDS, Mastery.Task.QUICK] as Array[Mastery.Task], "its tasks")
	equal(profile.finish_round(_result(4, [10, 1, 1, 90, 0, 0])).mastery, {} as Dictionary[int, Array], "nothing yet")
	equal(profile.finish_round(_result(4, [10, 1, 1, 15, 1, 0])).mastery, { 4: [Mastery.Task.UNHURT, Mastery.Task.QUICK] } as Dictionary[int, Array], "two at once")
	check(not profile.is_mastered(4), "one is missing")
	for i: int in 2:
		equal(profile.finish_round(_result(4, [10, 0, 0, 0, 0, 0])).mastery.size(), 0, "not told again")
	equal(profile.finish_round(_result(4, [10, 0, 0, 0, 0, 0])).mastery, { 4: [Mastery.Task.ROUNDS] } as Dictionary[int, Array], "the last one")
	check(profile.is_mastered(4), "a golden frame")
	var again: Profile = Profile.new(JSON.parse_string(JSON.stringify(profile.to_table())) as Dictionary)
	check(again.is_mastered(4) and not again.is_mastered(5), "saved, and nobody else has it")
	equal(again.entry(4).deeds.to_list(), [50, 2, 1, 15, 1, 0] as Array[int], "the sums")


func test_it_can_be_seen() -> void:
	var profile: Profile = Profiles.evenings()
	var page: SpeciesPage = SpeciesPage.new(4)
	page.profile = profile
	page.read()
	check(page.has(&"mastery"), "on its page")
	var missing: SpeciesPage = SpeciesPage.new(150)
	missing.profile = profile
	missing.read()
	check(not missing.has(&"mastery"), "not as long as it is missing")
	profile.entry(4).rounds = 5
	profile.entry(4).deeds = Deeds.from_list([5000, 5, 3, 10, 1, 1])
	var dex: DexPage = DexPage.new()
	dex.profile = profile
	check(dex.make_face(&"4").is_mastered and not dex.make_face(&"5").is_mastered, "a frame in the grid")
