class_name Profile
extends RefCounted
## Everything that stays between two rounds: Pokémon, nest, numbers and settings. All screens read from here.
##
## Choosing, taking a card, pinning and finishing a round save by themselves. Only after changing settings call save().

## Something in here is different, so read again.
signal changed

const PATH: String = "user://profile.json"
const VERSION: int = 1

## What every new profile looks at for the time. The tests put a fixed one here, because the day decides about a lot.
static var usual_clock: Callable = Time.get_unix_time_from_system

## Species the player wants next, 0 for none.
var pinned: int = 0:
	set(value):
		pinned = value if FamilyBook.exists(value) else 0
		nest.wanted = pinned
		_tell()
var nest: Nest
var numbers: PlayerNumbers = PlayerNumbers.new()
var settings: GameSettings = GameSettings.new()
## What the last round brought if the app was closed in the middle of it, else null. For showing it once after the start.
var recovered: RoundReward
## A round that was put aside and can go on, for Battlefield.resume(). Empty if there is none.
var run: Dictionary = {}
## Why the last attempt to save has failed, so that the menu can say it. OK if it worked.
var save_error: Error = OK
## Gives the Unix time, a test can put its own in here.
var clock: Callable = usual_clock:
	set(value):
		clock = value
		_collection.clock = value

var _rules: GrowthRules = GrowthRules.values()
var _path: String = ""
var _checkpoint: Checkpoint # null without a path
## What the player has chosen for attacks with a rank.
var mastery: MoveMastery = MoveMastery.new()
var _luck: int
var _collection: Collection = Collection.new()
var _research: Research = Research.new()
## The lot of the day, see draw_lot().
var lottery: Lottery = Lottery.new()
var quiz: CryQuiz = CryQuiz.new()
var challenges: ChallengeBook = ChallengeBook.new()
var purse: Purse = Purse.new()
var trainer: TrainerLook = TrainerLook.new()
var _director: float
var _arenas: Array[StringName] = [] # that were played last
var _plans: RoundPlanner # until something changes
## The version whose news have been shown, or with which the save began.
var seen_version: String = ""
var _rest: Dictionary = {}
var _is_loading: bool = true


## From the content of a save file, or without anything. It has no path, so nothing is ever written: good for tests and bots.
func _init(data: Dictionary = {}) -> void:
	_fill(data)
	_is_loading = false


func _fill(data: Dictionary) -> void:
	_collection.clock = clock
	_luck = SaveFile.take_int(data, "luck", randi_range(1, 1 << 30))
	_director = SaveFile.take_float(data, "director", _rules.first_director)
	for id: Variant in SaveFile.take_list(data, "arenas"):
		if id is String:
			_arenas.append(StringName(id as String))
	numbers.restore(SaveFile.take_table(data, "numbers"))
	settings.restore(SaveFile.take_table(data, "settings"))
	_collection.restore(SaveFile.take_table(data, "collection"))
	_collection.round_number = numbers.rounds
	_collection.round_arena = _arenas[-1] if not _arenas.is_empty() else &""
	numbers.shinies = _collection.count_shinies()
	_research = Research.new()
	_research.restore(SaveFile.take_table(data, "research"))
	purse = Purse.new()
	purse.restore(SaveFile.take_table(data, "purse"))
	trainer = TrainerLook.new()
	trainer.restore(SaveFile.take_table(data, "trainer"))
	mastery = MoveMastery.new()
	mastery.restore(SaveFile.take_table(data, "mastery"))
	lottery = Lottery.new()
	lottery.restore(SaveFile.take_table(data, "lottery"))
	quiz = CryQuiz.new()
	quiz.restore(SaveFile.take_table(data, "quiz"))
	challenges = ChallengeBook.new()
	challenges.restore(SaveFile.take_table(data, "challenges"))
	_remember_first_year()
	nest = Nest.new(_collection, _luck)
	pinned = SaveFile.take_int(data, "pinned")
	nest.restore(SaveFile.take_table(data, "nest"))
	nest.opened.connect(_on_nest_opened)
	seen_version = SaveFile.take_text(data, "seen_version")
	_rest = data


## Reads the save file, or its copy if it is broken, or begins from nothing. A round that was interrupted can go on, see run. If it was
## over already it is booked now, see recovered.
static func load_or_new(path: String = PATH) -> Profile:
	var profile: Profile = Profile.new(SaveFile.read(path))
	profile._path = path
	profile._checkpoint = Checkpoint.new(path.get_basename() + "_round.json")
	var data: Dictionary = profile._checkpoint.read(profile.numbers.rounds)
	var kept: Variant = data.get("run")
	if kept is Dictionary and RoundMemory.is_usable(kept as Dictionary):
		profile.run = kept
		profile._keep_day()
		return profile
	var interrupted: RoundResult = RoundMemory.result_from(data)
	if interrupted.defeated > 0:
		profile.recovered = profile.finish_round(interrupted)
	profile._keep_day()
	return profile


## A copy for each day, see SaveDays. At the start, and after a round if the game has been open since yesterday.
func _keep_day() -> void:
	if _path != "" and not needs_first_choice():
		SaveDays.keep(_path, today(), self)


## Days to which the player can go back, the last one first.
func kept_days() -> Array[int]:
	return SaveDays.all(_path) if _path != "" else ([] as Array[int])


func kept_day(day: int) -> SaveTransfer:
	return SaveDays.read(_path, day)


func save() -> Error:
	save_error = SaveFile.write(_path, to_table()) if _path != "" else OK
	return save_error


## The content of the save file.
func to_table() -> Dictionary:
	var data: Dictionary = _rest.duplicate()
	data["version"] = maxi(VERSION, SaveFile.take_int(data, "version"))
	data["luck"] = _luck
	data["pinned"] = pinned
	data["seen_version"] = seen_version
	data["director"] = _director
	data["arenas"] = _arenas.map(func(id: StringName) -> String: return String(id))
	data["collection"] = _collection.to_table()
	data["nest"] = nest.to_table()
	data["numbers"] = numbers.to_table()
	data["research"] = _research.to_table()
	data["lottery"] = lottery.to_table()
	data["quiz"] = quiz.to_table()
	data["challenges"] = challenges.to_table()
	data["mastery"] = mastery.to_table()
	data["purse"] = purse.to_table()
	data["trainer"] = trainer.to_table()
	data["settings"] = settings.to_table()
	return data


## Nobody is there yet: ask for one of first_choices() and give it to choose_first().
func needs_first_choice() -> bool:
	return _collection.owned().is_empty()


func first_choices() -> PackedInt32Array:
	return _rules.first_choices


## Does nothing if there is somebody already or the number is none of the three.
func choose_first(number: int) -> void:
	if needs_first_choice() and number in first_choices():
		_collection.add(number, false, DexEntry.Origin.FIRST)
		_tell()


## The three of an open generation of which nobody has joined yet: ask for one and give it to choose_starter(). Empty if there is
## nothing to choose. The first generation has first_choices().
func starters() -> Array[int]:
	for generation: int in range(2, open_generation() + 1):
		var three: Array[int] = RivalBook.starters(generation)
		if not three.any(is_owned):
			return three
	return []


## Does nothing if the number is none of the three.
func choose_starter(number: int) -> void:
	if number in starters():
		_collection.add(number, false, DexEntry.Origin.STARTER)
		nest.refresh()
		_tell()


## Highest open generation, 1 to 9. The next one opens when every species up to here is owned.
func open_generation() -> int:
	return _collection.generation


func is_owned(number: int) -> bool:
	return _collection.owns(number)


func is_shiny(number: int) -> bool:
	return _collection.is_shiny(number)


## National numbers of everybody who can lead, in the order they came.
func owned() -> Array[int]:
	return _collection.owned().duplicate()


func owned_in(generation: int) -> int:
	return _collection.owned_in(generation)


## Who led the last round, in its last form, for the title picture. Before the first round the first Pokémon, 0 if nobody is there.
func partner() -> int:
	var last: int = numbers.last_rounds[-1].leader if not numbers.last_rounds.is_empty() else 0
	return last if is_owned(last) else 0 if needs_first_choice() else _collection.owned()[0]


func entry(number: int) -> DexEntry:
	return _collection.entry(number)


## Those that were defeated most, each kind for itself: see DexEntry.defeated_alone.
func most_defeated(most: int = 5) -> Array[DexEntry]:
	var found: Array[DexEntry] = []
	for number: int in _collection.most_defeated(most):
		found.append(entry(number))
	return found


## An empty name gives it back its usual one.
func rename(number: int, name_: String) -> void:
	_collection.rename(number, name_)
	_tell()


func set_favorite(number: int, is_one: bool) -> void:
	_collection.set_favorite(number, is_one)
	_tell()


## Keys of the natures it can choose from besides neutral, four for each heart.
func natures(number: int) -> PackedStringArray:
	return NatureBook.of(_luck, number, entry(number).hearts()) if is_owned(number) else PackedStringArray()


## Those and the ones that are still to come, in the order in which the hearts bring them.
func all_natures(number: int) -> PackedStringArray:
	return NatureBook.of(_luck, number, GrowthRules.values().heart_rounds.size())


## "" for neutral. One that it does not have changes nothing.
func choose_nature(number: int, key: String) -> void:
	if key == "" or key in natures(number):
		_collection.choose_nature(number, key)
		_tell()


## Things that wait for their Pokémon to lead.
func bag() -> Array[EvolutionThing]:
	return _collection.bag().duplicate()


## Everything that can be reached soon, nearest first. For the button next to one: setup_for(goal.leader, goal.arena, goal.number).
func goals() -> Array[Goal]:
	if needs_first_choice():
		return []
	return GoalFinder.new(_collection, nest, numbers, _planner(), pinned).find()


## Three recommended arenas for the next round. At a rest give the running round: what it has brought so far counts already.
func offers(so_far: RoundResult = null) -> Array[ArenaOffer]:
	return _planner(so_far).offers()


## The finale of the running round, null as long as it has not come far enough. Only a journey has one.
func finale(so_far: RoundResult) -> StageSetup:
	if so_far == null or so_far.mode != RoundMode.Kind.JOURNEY or so_far.challenge or so_far.stages + 1 < (load("res://data/round.tres") as RoundData).finale_from:
		return null
	return _planner(so_far).finale()


## Keys of all arenas that are open, for choosing freely before a round. A type opens its arenas when three families of the open generations have it.
func arenas() -> Array[StringName]:
	var found: Array[StringName] = []
	for arena: ArenaTable.Arena in ArenaTable.open_in(open_generation()):
		found.append(arena.id)
	return found


## Who should lead there: somebody who can still become a missing species, else the best types.
func best_leader(arena: StringName) -> int:
	return _planner().best_leader(arena)


## A whole round with its first stage. Leader 0 means the best one, an empty arena any one.
## The target is a species that the round is about, for example Goal.number. Without it, that is the pinned one or the nearest egg.
func setup_for(leader: int, arena: StringName, target: int = 0, mode: RoundMode.Kind = RoundMode.Kind.JOURNEY, grade: int = 0) -> RoundSetup:
	return _dated(_planner().setup_for(leader, arena, _director, target, mode, mini(grade, open_grades() - 1)))


func _dated(setup: RoundSetup) -> RoundSetup:
	setup.date = today()
	setup.coins = purse.coins if not setup.is_even() else 0
	mastery.prepare(setup, numbers.damage_by_move)
	if setup.challenge:
		setup.perks.clear()
	if not setup.is_even() and not lottery.items.is_empty(): # the round of the day is the same for everybody
		setup.gift = lottery.items[0]
	return setup


## The tasks of this week. New ones are there as soon as somebody looks at them.
func research() -> Research:
	_research.renew(_now(), _luck, _collection, numbers)
	return _research


## Whether it has done its three tasks.
func is_mastered(number: int) -> bool:
	return Mastery.is_mastered(entry(number))


## Gives its golden frame away for a star. False if it is not ready for that.
func take_star(number: int) -> bool:
	if not is_owned(number) or not Prestige.is_ready(entry(number)):
		return false
	_collection.take_star(number)
	_tell()
	return true


## Stars of all own ones together.
func stars() -> int:
	return owned().reduce(func(sum: int, number: int) -> int: return sum + entry(number).stars, 0)


func move_rank(key: String) -> MoveMastery.Rank:
	return MoveMastery.rank_of(numbers.damage_by_move.get(key, 0.0) as float)


## How many attacks have this rank or a higher one.
func moves_with(rank: MoveMastery.Rank) -> int:
	return numbers.damage_by_move.keys().filter(func(key: String) -> bool: return SpeciesBook.has_move(key) and move_rank(key) >= rank).size()


func switch_move_colour(key: String) -> void:
	mastery.switch_colour(key)
	_tell()


func switch_move_perk(key: String) -> void:
	mastery.switch_perk(key)
	_tell()


func rival_wins() -> int:
	return _collection.rival_wins


## Seven digits that belong to this save, for good. They say nothing about who plays.
func trainer_id() -> String:
	return "%07d" % Luck.of(_luck, "trainer id", 0).randi_range(0, 9999999)


## The last cry was guessed.
func finish_quiz() -> void:
	purse.add(quiz.finish(today(), GrowthRules.values().coins_per_cry))
	_tell()


## Draws the lot of today. False if that has happened already.
func draw_lot() -> bool:
	if not lottery.draw(today(), _luck, _collection, nest):
		return false
	if lottery.prize == Lottery.Prize.SHINY:
		numbers.eggs += 1
		numbers.year_of(_now()).shinies.append(lottery.amount)
		numbers.shinies = _collection.count_shinies()
	_tell()
	return true


## Pays for something. False if there are not enough coins, then nothing changes.
func pay(price: int) -> bool:
	if not purse.pay(price):
		return false
	_tell()
	return true


## Puts something on the trainer, or gives it another colour. What is not there yet is bought. False if there are not enough coins.
func dress(part: TrainerBook.Part, id: StringName) -> bool:
	if not TrainerBook.has(part, id) or not trainer.owns(part, id) and not purse.pay(trainer.price(part, id)):
		return false
	if not trainer.owns(part, id):
		trainer.buy(id)
	trainer.wear(part, id)
	_tell()
	return true


## The title of the player as text, "" for none.
func title() -> String:
	return TitleBook.text(trainer.title) if TitleBook.is_earned(trainer.title, self) else ""


## "" for none. One that has not been earned changes nothing.
func choose_title(id: StringName) -> void:
	if id == &"" or TitleBook.is_earned(id, self):
		trainer.title = id
		_tell()


## The number that is drawn today.
func lot_of_today() -> int:
	return Lottery.drawn_on(_luck, today())


## Of the numbers that a Pokémon has in the lottery the one that fits best today.
func lot_number(pokemon: int) -> int:
	return Lottery.best_number(_luck, pokemon, today())


## How likely it is on any day that at least so many last digits fit.
func lot_chance(digits: int) -> float:
	return Lottery.chance(digits, _collection.owned().size())


## The year to look back at: this one in December, the last one in January. 0 in the other months, or if nothing was played.
func year_to_show() -> int:
	var month: int = floori(today() / 100.0) % 100
	var year: int = floori(today() / 10000.0) - int(month == 1)
	return year if month in [1, 12] and numbers.years.has(year) and numbers.years[year].rounds > 0 else 0


## Everybody who joined in a year, in the order they came.
func caught_in(year: int) -> Array[int]:
	return owned().filter(func(number: int) -> bool: return floori(LocalText.day_number(entry(number).came_at) / 10000.0) == year)


## The most special one that a year has brought: a shiny one, else a legend, else the one with the dearest egg. 0 if nobody came.
func rarest_of(year: int) -> int:
	var found: Array[int] = caught_in(year)
	for number: int in numbers.years[year].shinies if numbers.years.has(year) else ([] as Array[int]):
		if is_owned(number) and not number in found:
			found.append(number)
	var best: int = 0
	var most: float = 0.0
	for number: int in found:
		var worth: float = (1000.0 if is_shiny(number) else 0.0) + (500.0 if FamilyBook.is_legend(number) else 0.0) + 256.0 - SpeciesBook.record(number).catch_rate
		if worth >= most: # among equals the last one, it is often the later stage
			most = worth
			best = number
	return best


## A Pokémon against the grounds of an arena, 1 is even.
func matchup(number: int, arena: StringName) -> float:
	return _planner().matchup(SpeciesBook.record(number).types, ArenaTable.find(arena))


func _now() -> int:
	return roundi(clock.call() as float)


## Saves from before 1.1.5 have no years. If everybody came in the same one, all numbers belong to it.
func _remember_first_year() -> void:
	if not numbers.years.is_empty() or numbers.rounds == 0:
		return
	var first: int = 0
	for number: int in owned():
		var year: int = floori(LocalText.day_number(entry(number).came_at) / 10000.0) if entry(number).came_at > 0 else 0
		if year == 0 or first not in [0, year]:
			return
		first = year
	if first == 0:
		return
	var past: PlayedYear = PlayedYear.new(first)
	past.rounds = numbers.rounds
	past.seconds = numbers.seconds
	past.defeated = numbers.defeated
	past.bosses = numbers.bosses
	past.best_level = numbers.highest_level.value
	past.best_leader = numbers.highest_level.leader if FamilyBook.exists(numbers.highest_level.leader) else 0
	for number: int in owned():
		if entry(number).rounds > 0:
			past.leaders[number] = entry(number).rounds
	numbers.years[first] = past


## The day on this device, see LocalText.day_number().
func today() -> int:
	return LocalText.day_number(roundi(clock.call() as float))


## The round of today. Leader 0 means the best one.
func daily_setup(leader: int = 0) -> RoundSetup:
	return _dated(_planner().daily_for(leader, today()))


## The longest one of today, null if there was none.
func best_today() -> BestRun:
	return numbers.best_of_day(today())


## A new one that anybody could play: a stage in this arena without special rules.
func new_challenge(arena: StringName) -> Challenge:
	var made: Challenge = Challenge.new()
	made.arena = arena
	made.generation = open_generation()
	made.world = randi() % Challenge.WORLDS
	return made


## Leader 0 means the best one of those that the challenge allows.
func challenge_setup(challenge: Challenge, leader: int = 0) -> RoundSetup:
	if leader == 0 or not challenge.allows(leader):
		leader = best_for(challenge)
	return _dated(_planner().challenge_for(leader, challenge))


## Who should lead in a challenge, 0 if nobody can.
func best_for(challenge: Challenge) -> int:
	var best: int = best_leader(challenge.arena)
	if challenge.allows(best):
		return best
	best = 0
	for number: int in owned():
		if challenge.allows(number) and (best == 0 or entry(number).best_level > entry(best).best_level):
			best = number
	return best


## Generations whose Elite Four can be challenged, because all eight badges are there.
func open_leagues() -> Array[int]:
	return _collection.open_leagues()


## Leader 0 means the best one.
func league_setup(league: int, leader: int = 0, grade: int = 0) -> RoundSetup:
	return _dated(_planner().league_for(leader, league, _director, mini(grade, open_grades() - 1)))


## How many grades can be chosen. The first win opens the second one, a win there the third one.
func open_grades() -> int:
	return 1 if numbers.wins == 0 else clampi(numbers.best_grade + 2, 2, RoundMode.GRADES.size())


## GymBook numbers.
func badges() -> Array[int]:
	return _collection.badges


## Who lives in an arena now and who is its boss. At a rest give the running round: what it has brought so far counts already.
func stage_for(arena: StringName, so_far: RoundResult = null) -> StageSetup:
	return _planner(so_far).stage_for(arena)


## Call it every ten seconds in a round, and when it is put aside. After the next start it goes on from here. Without
## `going_on` it is over, and counts as it is.
func checkpoint(so_far: RoundResult, going_on: Dictionary = {}) -> void:
	run = going_on
	if _checkpoint != null:
		_checkpoint.write(so_far, numbers.rounds, going_on)


## Another language: what was put into words before has to be said anew.
func renew() -> void:
	_plans = null
	changed.emit()


func has_run() -> bool:
	return not run.is_empty()


## Forgets the round that was put aside, with everything it has brought.
func drop_run() -> void:
	run = {}
	if _checkpoint != null:
		_checkpoint.clear()


## Everything for another device in one table, see SaveTransfer.
func to_transfer() -> Dictionary:
	return SaveTransfer.pack(to_table(), _checkpoint.content() if _checkpoint != null and has_run() else {})


## Takes the place of everything that was here, only the settings of this device stay. What was here is kept in a file next to the
## save, in the same form. If something goes wrong before that nothing has changed.
func take_over(transfer: SaveTransfer) -> Error:
	if transfer.problem != SaveTransfer.Problem.NONE:
		return ERR_INVALID_DATA
	if _path != "" and not needs_first_choice():
		var kept: Error = SaveFile.write(_path.get_basename() + "_before_import.json", to_transfer())
		if kept != OK:
			return kept
	drop_run()
	recovered = null
	_is_loading = true
	numbers = PlayerNumbers.new()
	_collection = Collection.new()
	_collection.clock = clock
	_arenas = []
	var data: Dictionary = transfer.profile.duplicate(true)
	data["settings"] = settings.to_table()
	_fill(data)
	_is_loading = false
	if transfer.has_run():
		run = (transfer.round_data["run"] as Dictionary).duplicate(true)
		if _checkpoint != null:
			_checkpoint.put(transfer.round_data)
	_tell()
	return save_error


## Forgets everything, also what was put aside, and begins as after the first start. Only the language stays.
func erase() -> void:
	drop_run()
	if _path != "":
		var folder: String = _path.get_base_dir()
		var own: String = _path.get_file().get_basename()
		for file: String in DirAccess.get_files_at(folder):
			if file.begins_with(own + ".json") or file.begins_with(own + "_round.json") or file.begins_with(own + "_before_import.json") or file.begins_with(own + "_day_"):
				DirAccess.remove_absolute(folder.path_join(file))
	recovered = null
	_is_loading = true
	numbers = PlayerNumbers.new()
	_collection = Collection.new()
	_collection.clock = clock
	_arenas = []
	var fresh: GameSettings = GameSettings.new()
	fresh.language = settings.language
	_fill({ "settings": fresh.to_table() })
	_is_loading = false
	_tell()


## Books a round, won or lost. Afterwards the nest may have open marks. A round without a defeated enemy does not count.
func finish_round(result: RoundResult) -> RoundReward:
	var reward: RoundReward = RoundReward.new()
	run = {}
	if result.defeated > 0:
		reward = _book(result)
		_tell()
	if _checkpoint != null and save_error == OK:
		_checkpoint.clear()
	_keep_day()
	return reward


func _book(result: RoundResult) -> RoundReward:
	_collection.round_number = numbers.rounds + 1
	var tasks: Array[ResearchTask] = research().count(result)
	lottery.items.erase(result.gift)
	var reward: RoundReward = _collection.book(result)
	for number: int in reward.new_species:
		if _collection.entry(number).origin == DexEntry.Origin.BOSS:
			numbers.legends += 1
		else:
			numbers.evolutions += 1
	if result.mode == RoundMode.Kind.LEAGUE and result.won and result.league > 0 and not result.leader_stages.is_empty():
		reward.hall = _hall_entry(result)
		numbers.hall.append(reward.hall)
	elif result.finale_boss > 0 and not result.leader_stages.is_empty():
		reward.hall = _hall_entry(result)
		numbers.hall.append(reward.hall)
	var levels: Vector2i = _rules.levels_of(result)
	reward.tasks = tasks
	reward.research = tasks.size() * _rules.research_levels
	reward.levels = levels.x + reward.research
	reward.bonus = levels.y
	reward.levels_before = nest.levels
	reward.marks = nest.add_levels(reward.levels)
	reward.coins = _rules.coins_of(result, reward.badges.size())
	purse.add(reward.coins)
	purse.pay(mini(result.spent, purse.coins))
	var best_before: BestRun = numbers.daily
	reward.place = numbers.enter(result, roundi(clock.call() as float))
	reward.is_best_of_day = numbers.daily != best_before
	reward.is_best_try = challenges.enter(result)
	var before: Dictionary[String, float] = numbers.damage_by_move.duplicate()
	reward.records = numbers.count(result, reward.levels, roundi(clock.call() as float))
	for key: String in result.damage_by_move:
		if SpeciesBook.has_move(key) and move_rank(key) > MoveMastery.rank_of(before.get(key, 0.0) as float):
			reward.ranks[key] = move_rank(key)
	numbers.year_of(_now()).shinies.append_array(reward.new_shinies)
	numbers.shinies = _collection.count_shinies()
	_arenas = (_arenas + result.arenas).slice(-_rules.arenas_to_skip)
	if is_finite(result.director) and result.director > 0.0 and result.grade == 0 and result.mode == RoundMode.Kind.JOURNEY:
		_director = result.director
	return reward


func _hall_entry(result: RoundResult) -> HallEntry:
	var entered: HallEntry = HallEntry.new()
	entered.generation = result.league if result.league > 0 else SpeciesBook.since(result.finale_boss)
	entered.leader = result.leader_stages[-1]
	entered.shiny = is_shiny(entered.leader)
	entered.nickname = entry(result.leader_stages[0]).nickname
	entered.level = result.level
	entered.seconds = result.seconds
	if result.finale_boss > 0:
		entered.boss = result.finale_boss
		entered.seconds = result.finale_seconds
		entered.moves = _strongest_moves(result)
	entered.grade = result.grade
	entered.at = roundi(clock.call() as float)
	return entered


## What the leader knew at the end, those with the most damage first.
func _strongest_moves(result: RoundResult) -> PackedStringArray:
	var known: Array = Array(result.learned.get(result.leader_stages[-1], PackedStringArray()) as PackedStringArray)
	known = known.filter(func(key: String) -> bool: return result.damage_by_move.get(key, 0.0) > 0.0)
	known.sort_custom(func(one: String, other: String) -> bool: return result.damage_by_move[one] > result.damage_by_move[other])
	return PackedStringArray(known.slice(0, HallEntry.MOVES))


func _planner(so_far: RoundResult = null) -> RoundPlanner:
	if _plans == null:
		_plans = RoundPlanner.new(_collection, _luck, numbers.rounds, pinned, _arenas)
	return _plans.during(so_far) if so_far != null else _plans


func _on_nest_opened(result: NestResult) -> void:
	numbers.eggs += 1 if result.number > 0 else 0
	if result.shiny:
		numbers.year_of(_now()).shinies.append(result.number)
	numbers.legends += 1 if result.legend != null and result.legend.has_joined() else 0
	numbers.shinies = _collection.count_shinies()
	_tell()


## Something has changed: plan anew, save, and tell everybody.
func _tell() -> void:
	_plans = null
	if not _is_loading:
		save()
		changed.emit()
