extends SceneTree
## Walks through the menus and saves pictures of what is on the screens:
##   godot --path . --fixed-fps 60 --disable-vsync --script res://tests/menu_pictures.gd -- --view=two|tall|short|wide|handheld|narrow --to=FOLDER
##       [--scale=2] [--only=title,main_go] [--save=evenings|with_a_mark|everything|newcomer|fresh] [--play=150] [--frames=2,8,40] [--language=en] [--update=1.0.9] [--news=1.1.7]
## Needs real rendering, so not with --headless. With --frames there is a picture so many frames after each step instead of one
## when everything stands in its place.

const _SIZES: Dictionary[String, Vector2i] = {"tall": Vector2i(270, 600), "short": Vector2i(270, 480), "wide": Vector2i(600, 270), "handheld": ScreenPlan.WIDE, "narrow": Vector2i(540, 270)}
const _CALM: int = 100 # frames until everything has arrived

var _main: Main
var _folder: String = ""
var _view: String = ""
var _save_title: String = ""
var _only: PackedStringArray = []
var _frames: PackedStringArray = []
var _count: int = 0
var _has_played: bool = false


func _initialize() -> void:
	AudioServer.set_bus_volume_linear(0, 0.01) # somebody may sit beside it
	_run.call_deferred()


func _run() -> void:
	var errors: ErrorLog = ErrorLog.new()
	OS.add_logger(errors)
	Say.is_english = _option("--language") == "en"
	if _option("--news"):
		ProjectSettings.set_setting("application/config/version", _option("--news"))
	UpdateCheck.newer = _option("--update")
	_folder = _option("--to")
	DirAccess.make_dir_recursive_absolute(_folder)
	_view = _option("--view")
	_save_title = _option("--save") if _option("--save") else "evenings"
	_only = _option("--only").split(",", false)
	_frames = _option("--frames").split(",", false)
	RenderingServer.render_loop_enabled = false # drawn only when a picture is taken
	_main = (load("res://src/main/main.tscn") as PackedScene).instantiate()
	_main.profile = Callable(Profiles, _save_title).call()
	if _option("--day"): # 2026-12-24
		var now: float = Time.get_unix_time_from_datetime_string(_option("--day") + "T12:00:00")
		_main.profile.clock = func() -> float: return now
	root.add_child(_main)
	await _wait(20)
	_show_large(maxi(1, int(_option("--scale"))))
	await _wait(10)
	await _walk()
	var told: Dictionary[String, bool] = {}
	for line: String in errors.found:
		if not told.has(line) and told.size() < 20:
			print("ENGINE: ", line)
		told[line] = true
	print("done, %d pictures, %d errors" % [_count, errors.found.size()])
	quit(0 if errors.found.is_empty() else 1)


## Attacks with every rank, and a Pokémon that can take a star.
func _ranks() -> void:
	var damage: Dictionary[String, float] = { "flamethrower": 12_340_000.0, "ember": 6_200_000.0, "scratch": 1_480_000.0, "thunder_shock": 310_000.0, "tackle": 88_000.0, "bite": 5400.0 }
	var kept: Dictionary[String, float] = _main.profile.numbers.damage_by_move
	_main.profile.numbers.damage_by_move = damage
	for entry: DexEntry in [_main.profile.entry(4)]:
		entry.unlock(PackedStringArray(["ember", "scratch", "flamethrower"]))
	await _menu("more_moves", [&"more"], &"moves")
	for key: StringName in [&"flamethrower", &"ember", &"tackle"]:
		await _menu("ranks_" + key, [&"more", &"moves"], key)
		await _menu("rank_" + key, [&"more", &"moves", key])
	await _menu("ranks_statistics", [&"more", &"statistics"], &"moves")
	await _menu("ranks_species", [&"dex", &"4"], &"moves")
	var entry: DexEntry = _main.profile.entry(4)
	entry.deeds = Deeds.from_list([90000, 90, 9, 5, 9, 9])
	entry.rounds += 40
	entry.note_level(100)
	await _menu("prestige_ready", [&"dex", &"4"], &"mastery")
	await _menu("prestige", [&"dex", &"4", &"mastery"], &"take")
	_main.profile.take_star(4)
	await _menu("prestige_taken", [&"dex", &"4"], &"mastery")
	entry.stars = 42
	await _menu("prestige_many", [&"dex", &"4"], &"mastery")
	var others: Array[int] = [5, 6, 10, 13]
	for i: int in others.size():
		_main.profile.entry(others[i]).stars = [3, 100, 5, 12][i]
	await _menu("prestige_grid", [&"dex"], &"7")
	for number: int in others:
		_main.profile.entry(number).stars = 0
	_main.profile.numbers.damage_by_move = kept


## The three tasks of a Pokémon, and the golden frames of some who have done them.
func _mastery() -> void:
	await _menu("mastery", [&"dex", _first_owned()], &"mastery")
	for number: int in _main.profile.owned().slice(0, 9):
		_master(number)
	await _menu("mastered", [&"dex", _first_owned()], &"mastery")
	await _menu("mastered_dex", [&"dex"], &"6")
	await _menu("mastered_dex_marked", [&"dex"], _first_owned())
	await _menu("mastered_pokemon", [&"pokemon"])


func _master(number: int) -> void:
	var known: DexEntry = _main.profile.entry(number)
	known.rounds = 5
	known.deeds = Deeds.from_list([5000, 5, 3, 10, 1, 1])


## One for each region.
func _souvenirs() -> Array[EvolutionThing]:
	var found: Dictionary[String, EvolutionThing] = {}
	for number: int in range(1, SpeciesBook.count() + 1):
		for way: EvolutionRecord in SpeciesBook.record(number).evolutions:
			if way.regional:
				found[SpeciesBook.record(way.into).region] = EvolutionThing.new(number, way.into)
	return found.values()


## The own trainer, dressed up, with a title.
func _trainer() -> void:
	var profile: Profile = _main.profile
	profile.purse.add(5000)
	for part: Array in [[TrainerBook.Part.HEAD, &"cap_red"], [TrainerBook.Part.FACE, &"sunglasses"], [TrainerBook.Part.BACK, &"backpack"]]:
		profile.dress(part[0] as TrainerBook.Part, part[1] as StringName)
	profile.numbers.bosses = 1000
	profile.numbers.longest_round.value = 3600
	profile.choose_title(&"long")
	await _menu("main_trainer", [], &"go")
	await _menu("more_trainer", [&"more"], &"trainer")
	await _menu("bag_empty", [&"more", &"bag"])
	for pair: Array in [[25, 26], [133, 134], [133, 135], [64, 65], [42, 169], [95, 208]]:
		profile._collection.put_into_bag(EvolutionThing.new(pair[0] as int, pair[1] as int))
	profile._collection._bag.append_array(_souvenirs())
	profile.lottery.items = ["leftovers"]
	await _menu("more_bag", [&"more"], &"bag")
	await _menu("bag", [&"more", &"bag"])
	await _menu("bag_item", [&"more", &"bag"], &"item_0")
	profile.lottery.items.clear()
	profile._collection._bag.clear()
	await _menu("trainer", [&"more", &"trainer"], &"head")
	for part: StringName in [&"figure", &"skin", &"style", &"hair", &"clothes", &"pants", &"head", &"face", &"neck", &"back", &"hand"]:
		await _menu("trainer_" + part, [&"more", &"trainer", part])
	await _menu("trainer_crown", [&"more", &"trainer", &"head"], &"crown")
	await _menu("titles", [&"more", &"trainer", &"title"], &"long")
	await _menu("titles_stars", [&"more", &"trainer", &"title"], &"many_stars")
	await _menu("titles_region", [&"more", &"trainer", &"title"], &"region_5")
	await _menu("titles_dragon", [&"more", &"trainer", &"title"], &"type_%d" % PokeType.Kind.DRAGON)


## The lot of the day before and after, with every sort of prize.
func _lottery() -> void:
	var lot: Lottery = _main.profile.lottery
	var kept: Dictionary = lot.to_table()
	lot.day = 0
	await _menu("main_more", [], &"more")
	await _menu("more_lottery", [&"more"], &"lottery")
	await _menu("lottery_open", [&"more", &"lottery"], &"draw")
	await _menu("lottery_prizes", [&"more", &"lottery"], &"prizes")
	_main.profile.draw_lot()
	await _menu("lottery_drawn", [&"more", &"lottery"], &"draw")
	for one: Array in [["shiny", Lottery.Prize.SHINY, 5, 133], ["thing", Lottery.Prize.THING, 4, 26], ["item", Lottery.Prize.ITEM, 3, 0]]:
		lot.prize = one[1]
		lot.hits = one[2]
		lot.amount = one[3]
		lot.items = ["leftovers"]
		await _menu("lottery_" + (one[0] as String), [&"more", &"lottery"], &"draw")
	lot.items.clear()
	lot.restore(kept)


## Own challenges, from the first menu to the code.
func _challenge() -> void:
	await _menu("arenas_challenge", [&"arenas"], &"challenge")
	await _menu("challenge_begin", [&"arenas", &"challenge"], &"new")
	if not _is_wanted("challenge"):
		return
	var flow: MenuFlow = _main.menus.flow
	flow.open_main()
	var profile: Profile = _main.profile
	var made: Challenge = profile.new_challenge(profile.arenas()[3])
	made.boss = 143
	made.grade = 1
	made.type = PokeType.Kind.FIRE
	made.world = 77
	made.rules = [Challenge.Rule.NO_ITEMS, Challenge.Rule.HALF_HEALTH, Challenge.Rule.FAST_ENEMIES]
	var build: ChallengeBuildPage = ChallengeBuildPage.new()
	build.challenge = made
	var code: CodePage = CodePage.new()
	code.text = Challenge.clean(made.code()).left(9)
	for one: Array in [["challenge_build", build], ["challenge_rules", ChallengeRulesPage.new(made)], ["challenge_boss", ChallengePickPage.new(ChallengePickPage.What.BOSS)],
			["challenge_type", ChallengePickPage.new(ChallengePickPage.What.TYPE)], ["challenge_start", ChallengeStartPage.new(made)], ["challenge_code", code]]:
		flow.open(one[1] as MenuPage)
		await _save(one[0] as String)
	var result: RoundResult = RoundResult.new()
	result.challenge = made.code()
	result.won = true
	result.seconds = 252
	profile.challenges.enter(result)
	made.world = 78
	made.boss = 0
	result.challenge = made.code()
	result.won = false
	profile.challenges.enter(result)
	await _menu("challenge_list", [&"arenas", &"challenge"], StringName("code_" + profile.challenges.entries[1].code))
	profile.challenges.entries.clear()


## The quiz before, while and after somebody is guessed, and its end.
func _quiz() -> void:
	await _menu("more_quiz", [&"more"], &"quiz")
	await _menu("quiz_begin", [&"more", &"quiz"], &"start")
	if not _is_wanted("quiz_begin"):
		return
	var flow: MenuFlow = _main.menus.flow
	var quiz: CryQuiz = _main.profile.quiz
	flow.choose_entry(&"start")
	await _save("quiz_question")
	for i: int in CryQuiz.QUESTIONS:
		var answers: Array[int] = quiz.question().answers
		flow.choose_entry(StringName("answer_%d" % (posmod(answers.find(quiz.question().number) + int(i in [1, 5, 8]), CryQuiz.ANSWERS))))
		if i < 2:
			await _save("quiz_right" if i == 0 else "quiz_wrong")
		flow.choose_entry(&"next")
	await _save("quiz_end")


func _walk() -> void:
	await _save("title")
	if not _main.profile.needs_first_choice():
		await _trainer()
	if _main.profile.needs_first_choice():
		_main.menus.flow.start()
		for number: int in _main.profile.first_choices():
			_main.menus.flow.mark(StringName(str(number)))
			await _save("first_%d" % number)
		return
	for entry: StringName in [&"go", &"arenas", &"daily", &"pokemon", &"dex", &"nest", &"more", &"settings", &"leave"]:
		await _menu("main_" + entry, [], entry)
	if UpdateCheck.newer:
		await _menu("main_update", [], &"update")
	for entry: StringName in [&"0", &"1", &"2", &"all"]:
		await _menu("arenas_" + entry, [&"arenas"], entry)
	await _menu("all_arenas", [&"arenas", &"all"])
	for entry: StringName in [&"go", &"leader", &"mode"]:
		await _menu("departure_" + entry, [&"arenas", &"0"], entry)
	await _menu("daily", [&"daily"])
	for i: int in Research.EACH:
		await _menu("research_%d" % i, [&"more", &"research"], StringName("task_%d" % i))
	await _menu("more_research", [&"more"], &"research")
	await _menu("more_statistics", [&"more"], &"statistics")
	await _lottery()
	await _quiz()
	await _challenge()
	if _main.profile.year_to_show() > 0:
		await _menu("more_year", [&"more"], &"year")
		for entry: StringName in [&"partner", &"best", &"find", &"sums"]:
			await _menu("year_" + entry, [&"more", &"year"], entry)
	await _menu("arenas_league", [&"arenas"], &"league")
	await _menu("league_locked", [&"arenas", &"league"])
	await _menu("nature", [&"pokemon", _first_owned(), &"nature"], &"nature")
	await _menu("ability", [&"dex", _first_owned()], &"ability")
	await _menu("entry", [&"dex", _first_owned()], &"entry")
	await _menu("entry_long", [&"dex", &"899"], &"entry")
	await _menu("entry_kind", [&"dex", &"450"], &"entry")
	await _mastery()
	await _ranks()
	await _menu("heart", [&"dex", _first_owned(), &"heart"], &"heart")
	await _menu("favorite", [&"pokemon"])
	await _champion()
	await _menu("leader", [&"arenas", &"0", &"leader"])
	await _menu("pokemon", [&"pokemon"])
	await _menu("dex", [&"dex"], &"25")
	await _menu("dex_values", [&"dex", &"sort", &"order_values", &"back"], &"value_attack")
	await _menu("dex_total", [&"dex", &"sort", &"order_values", &"back", &"value_total"])
	await _menu("dex_size", [&"dex", &"sort", &"order_size", &"back", &"size_weight"])
	await _menu("filter", [&"dex", &"sort", &"missing", &"type_%d" % PokeType.Kind.DRAGON])
	await _menu("dex_filter", [&"dex", &"sort", &"type_%d" % PokeType.Kind.DRAGON, &"back"])
	await _menu("species", [&"dex", &"25"])
	await _menu("name", [&"dex", &"25", &"name"], &"letter_K")
	await _menu("moves", [&"dex", &"25"], &"moves")
	await _menu("retro", [&"dex", &"6"], &"retro")
	await _menu("retro_2", [&"dex", &"6", &"retro"], &"retro")
	await _menu("retro_last", [&"dex", &"6", &"retro", &"retro", &"retro", &"retro", &"retro", &"retro", &"retro", &"retro", &"retro", &"retro"], &"retro")
	await _menu("ditto", [&"dex", &"132"], &"moves")
	_main.menus.flow.open_main(NewsPage.new())
	await _save("news")
	await _menu("settings_keys", [&"settings"], &"keys")
	for entry: StringName in [&"up", &"view", &"lock", &"reset"]:
		await _menu("keys_" + entry, [&"settings", &"keys"], entry)
	await _menu("keys_wait", [&"settings", &"keys", &"view"])
	await _menu("transfer", [&"settings", &"transfer"])
	await _days()
	await _menu("settings_map", [&"settings"], &"map")
	await _menu("settings_erase", [&"settings"], &"erase")
	await _menu("erase", [&"settings", &"erase"])
	await _menu("nest", [&"nest"])
	await _nest_question()
	for entry: StringName in [&"foes", &"rounds", &"finds", &"badges", &"runs"]:
		await _menu("statistics_" + entry, [&"more", &"statistics"], entry)
	for entry: StringName in [&"music", &"light", &"stick_size", &"vibration", &"updates", &"discord", &"trainer"]:
		await _menu("settings_" + entry, [&"settings"], entry)
	for entry: StringName in [&"resume", &"values", &"attacks", &"dex", &"settings", &"put_aside", &"give_up"]:
		await _in_round("start_" + entry, [], entry)
	for entry: StringName in [&"values", &"attacks", &"give_up"]:
		await _in_round("start_page_" + entry, [entry])
	await _in_round("start_page_item", [&"values"], &"item_1")
	await _in_round("start_page_attack", [&"attacks"], &"attack_1")
	await _in_round("start_page_helper", [&"attacks"], &"helper_0")
	await _in_round("give_up_now", [&"give_up"], &"give_up_now")
	for entry: StringName in [&"home", &"on", &"put_aside"]:
		await _rest("rest_" + entry, entry)
	await _finale()
	await _result("result")
	await _saved("saved", [], &"go")
	await _saved("saved_new_round", [&"arenas", &"0", &"go"])


## From the main menu through these entries to the last one, which is only marked.
func _menu(title: String, way: Array[StringName], marked: StringName = &"") -> void:
	if not _is_wanted(title):
		return
	_main.menus.flow.open_main()
	await _go(way, marked)
	await _save(title)


## With copies of the last days, which only a save on the disk has.
func _days() -> void:
	if not (_is_wanted("days") or _is_wanted("day") or _is_wanted("transfer_days")):
		return
	var own: Profile = _main.profile
	var folder: String = "user://test/pictures%d/" % OS.get_process_id()
	DirAccess.make_dir_recursive_absolute(folder)
	SaveFile.write(folder + "profile.json", own.to_table())
	for day: int in 7:
		SaveDays.keep(folder + "profile.json", 20261225 + day, Profiles.evenings() if day < 5 else own)
	_main.profile = Profile.load_or_new(folder + "profile.json")
	_main.menus.flow.profile = _main.profile
	await _menu("transfer_days", [&"settings", &"transfer"], &"days")
	await _menu("days", [&"settings", &"transfer", &"days"], &"20261230")
	await _menu("day", [&"settings", &"transfer", &"days", &"20261230"])
	_main.profile = own
	_main.menus.flow.profile = own
	for file: String in DirAccess.get_files_at(folder):
		DirAccess.remove_absolute(folder + file)
	DirAccess.remove_absolute(folder)


## The same from the start menu, in a round that has gone on for a while.
func _in_round(title: String, way: Array[StringName], marked: StringName = &"") -> void:
	if not _is_wanted(title):
		return
	_play()
	_main.menus.flow.field = _main.field
	_main.menus.flow.show_round()
	_main.menus.flow.start()
	await _go(way, marked)
	await _save(title)


func _rest(title: String, marked: StringName) -> void:
	if not _is_wanted(title):
		return
	_play()
	_main.menus.flow.field = _main.field
	_main.menus.flow.show_round()
	_main.menus.show_rest(_example(), 1)
	await _go([], marked)
	await _save(title)


## The last fight of a round: the offers at the rest, its rewards, and the crown in the Pokédex.
func _finale() -> void:
	if not _is_wanted("finale_rest"):
		return
	_play()
	var flow: MenuFlow = _main.menus.flow
	flow.field = _main.field
	var so_far: RoundResult = _example()
	so_far.mode = RoundMode.Kind.JOURNEY
	so_far.stages = 8
	flow.show_round()
	flow.open(ArenasPage.new(so_far))
	await _go([], &"2")
	await _save("finale_before")
	so_far.stages = 9
	flow.show_round()
	_main.menus.show_rest(so_far, 1)
	await _go([], &"on")
	await _save("finale_rest")
	flow.open(ArenasPage.new(so_far))
	await _go([], &"finale")
	await _save("finale_offer")
	var reward: RoundReward = RoundReward.new()
	reward.crowned = so_far.leader_stages[-1]
	so_far.stages = 10
	so_far.finale_boss = 150
	so_far.finale_seconds = 154
	reward.hall = _main.profile._hall_entry(so_far)
	_main.profile.numbers.hall.append(reward.hall)
	_main.profile._collection.crown(reward.crowned)
	var page: ResultPage = ResultPage.new(reward, so_far)
	flow.open(page)
	page._show(1)
	await _save("finale_hall")
	page._show(2)
	await _save("finale_crown")
	await _menu("finale_statistics", [&"more", &"statistics"], &"hall")
	await _menu("finale_dex", [&"dex"], StringName(str(reward.crowned)))
	await _menu("finale_pokemon", [&"pokemon"], StringName(str(reward.crowned)))


## Somebody in the nest who can evolve in several ways, before and after the question. Needs a save with a mark.
func _nest_question() -> void:
	if not _is_wanted("nest_question") and not _is_wanted("nest_answers"):
		return
	for number: int in [25, 133]:
		_main.profile._collection.add(number, false, DexEntry.Origin.EGG)
	_main.profile.nest.refresh()
	_main.menus.flow.open_main()
	await _go([&"nest"], &"")
	var page: NestPage = _main.menus.flow.page() as NestPage
	for entry: StringName in page.list.entries:
		if page.visit.part == NestVisit.Part.CARDS and page._is_question(entry):
			_main.menus.flow.mark(entry)
			await _save("nest_question")
			_main.menus.flow.choose()
			await _save("nest_answers")
			return


func _first_owned() -> StringName:
	return StringName(str(_main.profile.owned()[0]))


## All badges of the first generation are there, and the Elite Four has been beaten a few times.
func _champion() -> void:
	if not ["league", "league_leader", "hall", "result_hall"].any(_is_wanted):
		return
	for gym: GymBook.Gym in GymBook.of(1):
		if not gym.id in _main.profile.badges():
			_main.profile.badges().append(gym.id)
	var result: RoundResult = _example()
	result.mode = RoundMode.Kind.LEAGUE
	result.league = 1
	result.won = true
	var reward: RoundReward
	for i: int in 3:
		result.seconds = 280 - i * 17
		reward = _main.profile.finish_round(result)
	await _menu("league", [&"arenas", &"league"])
	await _menu("league_leader", [&"arenas", &"league"], &"leader")
	await _menu("hall", [&"more", &"statistics"], &"hall")
	if _is_wanted("result_hall"):
		reward.new_species.clear()
		reward.new_shinies.clear()
		reward.bright_eggs.clear()
		reward.badges.clear()
		_main.menus.show_result(reward, result)
		(_main.menus.flow.page() as ResultPage)._show(1)
		await _save("result_hall")


## Another round was put aside.
func _saved(title: String, way: Array[StringName], marked: StringName = &"") -> void:
	if not _is_wanted(title):
		return
	_play()
	_main.profile.checkpoint(_main.field.so_far(), _main.field.remember())
	await _menu(title, way, marked)


func _result(title: String) -> void:
	if not _is_wanted(title):
		return
	var result: RoundResult = _example()
	_main.menus.show_result(_main.profile.finish_round(result), result)
	await _save(title)
	if _is_wanted("history"):
		await _wait(120) # a tap that comes at once does not count
		_main.menus.flow.page().tap() # everything at once
		await _wait(20)
		_main.menus.flow.mark(&"history")
		await _save("history")


## A good round with two bosses.
func _example() -> RoundResult:
	var rng: RandomNumberGenerator = RandomNumberGenerator.new()
	rng.seed = 5
	var goal: Goal = _main.profile.goals()[0]
	var result: RoundResult = Profiles.result_of(_main.profile, goal.arena, goal.leader, 2, rng)
	var known: Array[AttackData] = AttackBook.learnable(SpeciesBook.record(result.leader_stages[-1]), result.level)
	for i: int in mini(4, known.size()):
		result.damage_by_move[known[i].key] = 90000.0 / (i + 1)
	return result


func _go(way: Array[StringName], marked: StringName) -> void:
	for entry: StringName in way:
		_main.menus.flow.choose_entry(entry)
		await _wait(2)
	if marked != &"":
		_main.menus.flow.mark(marked)


## Lets the bot play until that moment of the round, all at once.
func _play() -> void:
	if _has_played:
		return
	_has_played = true
	_main.new_round(_main.profile.setup_for(0, _main.profile.offers()[0].arena))
	var field: Battlefield = _main.field
	var seconds: float = float(_option("--play")) if _option("--play") else 150.0
	field.set_physics_process(false)
	var bot: Bot = Bot.new(null, 5, false, field)
	var ticks: int = 0
	while field.clock < seconds and ticks < 60 * 400 and field.state != Battlefield.State.ENDED:
		if field.state == Battlefield.State.EVOLVING: # takes its time
			field.player.step_evolution(1.0 / 60.0)
		else:
			field.player.heal(1)
			bot.act(1.0 / 60.0)
			field._physics_process(1.0 / 60.0)
		ticks += 1
	field.set_physics_process(true)
	field.set_move(Vector2.ZERO)
	bot.free()
	for item: StatUpgrade in field.round_data.upgrades: # what a longer round would have
		if field.sheet.items.size() < field.round_data.item_slots:
			field.sheet.add(item)
	for number: int in _main.profile.owned().slice(0, 2):
		if field.helpers.present.size() < 2:
			field.helpers.add(number, field.player, field.progress.level)
	print("round at %.0f s: level %d, %d enemies, %d of %d hp" % [field.clock, field.progress.level, field.swarm.enemies.size(), field.player.hp, field.player.max_hp])


func _show_large(factor: int) -> void:
	var arrangement: ScreenArrangement = _main.arrangement
	if arrangement.mode == ScreenArrangement.Mode.TWO_SCREENS:
		root.size = ScreenPlan.FIELD * factor
		arrangement.panel.get_window().size = ScreenPlan.PANEL * factor
	else:
		root.size = _SIZES[_view] * factor


func _wait(frames: int) -> void:
	for i: int in frames:
		await process_frame


func _is_wanted(title: String) -> bool:
	return _only.is_empty() or title in _only


## Both screens as one picture, arranged like on the device.
func _save(title: String) -> void:
	if not _is_wanted(title):
		return
	if _frames.is_empty():
		await _wait(_CALM)
		await _take(title)
	var gone: int = 0
	for frame: String in _frames:
		RenderingServer.render_loop_enabled = true # both sheets of a cut are needed
		await _wait(int(frame) - gone)
		gone = int(frame) + await _take("%s_%03d" % [title, int(frame)])


## Says how many frames it took.
func _take(title: String) -> int:
	RenderingServer.render_loop_enabled = true
	var waited: int = 3 if _frames.is_empty() else 0
	await _wait(waited)
	await RenderingServer.frame_post_draw
	RenderingServer.render_loop_enabled = not _frames.is_empty()
	var arrangement: ScreenArrangement = _main.arrangement
	var all: Image
	if _view == "two":
		var field: Image = arrangement.field.viewport.get_texture().get_image()
		var panel: Image = arrangement.panel.viewport.get_texture().get_image()
		all = Image.create_empty(maxi(field.get_width(), panel.get_width()), field.get_height() + 12 + panel.get_height(), false, Image.FORMAT_RGB8)
		all.fill(Color("000000"))
		field.convert(Image.FORMAT_RGB8)
		panel.convert(Image.FORMAT_RGB8)
		all.blit_rect(field, Rect2i(Vector2i.ZERO, field.get_size()), Vector2i(floori((all.get_width() - field.get_width()) * 0.5), 0))
		all.blit_rect(panel, Rect2i(Vector2i.ZERO, panel.get_size()), Vector2i(floori((all.get_width() - panel.get_width()) * 0.5), field.get_height() + 12))
	else:
		all = root.get_texture().get_image()
	all.save_png("%s/%s_%s%s.png" % [_folder, _view, title, "" if _save_title == "evenings" else "_" + _save_title])
	_count += 1
	return waited


func _option(title: String) -> String:
	for argument: String in OS.get_cmdline_user_args():
		if argument.begins_with(title + "="):
			return argument.get_slice("=", 1)
	return ""
