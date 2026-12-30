class_name PlayerNumbers
extends RefCounted
## The player's numbers: sums that only grow, and records with the moment they fell.

var seconds: int = 0
var rounds: int = 0
var wins: int = 0
## All levels that went into the nest.
var levels: int = 0
var defeated: int = 0
## An enemy with two types counts for both.
var defeated_by_type: Dictionary[PokeType.Kind, int] = {}
## Also legends that fled.
var bosses: int = 0
## Pokémon that hatched, that evolved for the first time, and legends that joined.
var eggs: int = 0
var evolutions: int = 0
var legends: int = 0
## Shiny ones that the player owns now.
var shinies: int = 0
## By the key of the attack, see SpeciesBook.move().
var damage_by_move: Dictionary[String, float] = {}
## The newest one at the end, at most GrowthRules.rounds_to_show.
var last_rounds: Array[PlayedRound] = []

## The hardest grade with a win.
var best_grade: int = 0
## The best runs, by RoundMode.Kind, the best one first.
var runs: Dictionary[int, Array] = {}
## The longest daily round of the last day that had one, null if there was none yet.
var daily: BestRun

## Every win against an Elite Four, the newest one at the end.
var hall: Array[HallEntry] = []

## One for each year that has been played in.
var years: Dictionary[int, PlayedYear] = {}

var highest_level: PlayerRecord = PlayerRecord.new(PlayerRecord.Kind.HIGHEST_LEVEL)
var most_defeated: PlayerRecord = PlayerRecord.new(PlayerRecord.Kind.MOST_DEFEATED)
## Bosses beaten in one round.
var most_bosses: PlayerRecord = PlayerRecord.new(PlayerRecord.Kind.MOST_BOSSES)
## Seconds from its appearance to its defeat.
var fastest_boss: PlayerRecord = PlayerRecord.new(PlayerRecord.Kind.FASTEST_BOSS)
var longest_round: PlayerRecord = PlayerRecord.new(PlayerRecord.Kind.LONGEST_ROUND)

var _rules: GrowthRules
var _rest: Dictionary = {}


func _init(rules: GrowthRules = GrowthRules.values()) -> void:
	_rules = rules


## All five, for the statistics page.
func records() -> Array[PlayerRecord]:
	return [highest_level, most_defeated, most_bosses, fastest_boss, longest_round]


## The attacks with the most damage, strongest first.
func strongest_moves(most: int = 10) -> Array[MoveRecord]:
	var keys: Array[String] = damage_by_move.keys().filter(SpeciesBook.has_move)
	keys.sort_custom(func(a: String, b: String) -> bool: return damage_by_move[a] > damage_by_move[b] if damage_by_move[a] != damage_by_move[b] else a < b)
	var found: Array[MoveRecord] = []
	for key: String in keys.slice(0, most):
		found.append(SpeciesBook.move(key))
	return found


## "13 Std. 24 Min."
func time_text() -> String:
	return LocalText.duration(seconds)


## Puts a run into the list of its mode. Gives back its place, 0 if it has none.
func enter(result: RoundResult, now: int) -> int:
	var is_race: bool = result.mode == RoundMode.Kind.BOSSES
	if not RoundMode.has_list(result.mode) or is_race and not result.won or result.seconds <= 0:
		return 0
	var run: BestRun = BestRun.new()
	run.seconds = result.seconds
	run.leader = result.leader_stages[-1] if not result.leader_stages.is_empty() else 0
	run.grade = result.grade
	run.at = now
	run.day = result.day
	var list: Array[BestRun] = best_runs(result.mode)
	if result.mode == RoundMode.Kind.DAILY:
		var before: BestRun = best_of_day(result.day)
		if before and before.seconds >= run.seconds:
			return 0
		if daily == null or run.day >= daily.day: # one that began yesterday is no record of today
			daily = run
		list = list.filter(func(other: BestRun) -> bool: return other.day != run.day) # every day stands there once
	var place: int = BestRun.enter(list, run, is_race)
	runs[result.mode] = list
	return place


## Null if nothing was played on that day.
func best_of_day(day: int) -> BestRun:
	if daily and daily.day == day:
		return daily
	for run: BestRun in best_runs(RoundMode.Kind.DAILY):
		if run.day == day:
			return run
	return null


func best_runs(mode: RoundMode.Kind) -> Array[BestRun]:
	var list: Array[BestRun] = []
	list.assign(runs.get(mode, []) as Array)
	return list


## The year of a moment, made if it is not there yet.
func year_of(now: int) -> PlayedYear:
	var year: int = floori(LocalText.day_number(now) / 10000.0)
	if not years.has(year):
		years[year] = PlayedYear.new(year)
	return years[year]


## Books a round with the levels it brought. Says which records fell.
func count(result: RoundResult, new_levels: int, now: int) -> Array[PlayerRecord]:
	rounds += 1
	year_of(now).count(result)
	wins += 1 if result.won and result.mode == RoundMode.Kind.JOURNEY else 0
	if result.stages > 0 and result.mode == RoundMode.Kind.JOURNEY:
		best_grade = maxi(best_grade, result.grade)
	seconds += maxi(0, result.seconds)
	levels += new_levels
	defeated += maxi(0, result.defeated)
	bosses += maxi(0, result.stages)
	for number: int in result.defeated_by_species:
		if FamilyBook.exists(number) and result.defeated_by_species[number] > 0:
			for type: PokeType.Kind in SpeciesBook.record(number).types:
				defeated_by_type[type] = defeated_by_type.get(type, 0) + result.defeated_by_species[number]
	for key: String in result.damage_by_move:
		if is_finite(result.damage_by_move[key]) and result.damage_by_move[key] > 0.0:
			damage_by_move[key] = damage_by_move.get(key, 0.0) + result.damage_by_move[key]
	var played: PlayedRound = PlayedRound.new()
	played.level = maxi(0, result.level)
	played.levels = new_levels
	played.defeated = maxi(0, result.defeated)
	played.won = result.won
	played.leader = result.leader_stages[-1] if not result.leader_stages.is_empty() else 0
	last_rounds.append(played)
	last_rounds = last_rounds.slice(-_rules.rounds_to_show)
	var values: Array[int] = [result.level, result.defeated, result.stages, result.fastest_boss, result.seconds]
	var fallen: Array[PlayerRecord] = []
	for i: int in values.size() if result.mode == RoundMode.Kind.JOURNEY else 0:
		var record: PlayerRecord = records()[i]
		if record.beat(values[i]):
			record.at = now
			record.round_number = rounds
			record.leader = played.leader
			if record.before > 0:
				fallen.append(record)
	return fallen


## What a round brings on average, to say how far away a goal is.
func usual_levels() -> float:
	return _average(_rules.usual_levels, func(played: PlayedRound) -> int: return played.levels)


func usual_defeated() -> float:
	return _average(_rules.usual_defeated, func(played: PlayedRound) -> int: return played.defeated)


func to_table() -> Dictionary:
	var data: Dictionary = _rest.duplicate()
	data.merge({
		"seconds": seconds, "rounds": rounds, "wins": wins, "levels": levels, "defeated": defeated, "bosses": bosses,
		"eggs": eggs, "evolutions": evolutions, "legends": legends,
		"last_rounds": last_rounds.map(func(played: PlayedRound) -> Dictionary: return played.to_table()),
	}, true)
	data["best_grade"] = best_grade
	data["hall"] = hall.map(func(entry: HallEntry) -> Dictionary: return entry.to_table())
	data["years"] = years.values().map(func(past: PlayedYear) -> Dictionary: return past.to_table())
	if daily:
		data["daily"] = daily.to_table()
	for mode: int in runs:
		data["runs_%d" % mode] = (runs[mode] as Array).map(func(run: BestRun) -> Dictionary: return run.to_table())
	var by_type: Dictionary = {}
	for type: PokeType.Kind in defeated_by_type:
		by_type[_key(PokeType.Kind, type)] = defeated_by_type[type]
	var kept: Dictionary = {}
	for record: PlayerRecord in records():
		kept[_key(PlayerRecord.Kind, record.kind)] = record.to_table()
	SaveFile.put_table(data, "damage", damage_by_move)
	SaveFile.put_table(data, "defeated_by_type", by_type)
	SaveFile.put_table(data, "records", kept)
	return data


func restore(data: Dictionary) -> void:
	seconds = maxi(0, SaveFile.take_int(data, "seconds"))
	rounds = maxi(0, SaveFile.take_int(data, "rounds"))
	wins = maxi(0, SaveFile.take_int(data, "wins"))
	levels = maxi(0, SaveFile.take_int(data, "levels"))
	defeated = maxi(0, SaveFile.take_int(data, "defeated"))
	bosses = maxi(0, SaveFile.take_int(data, "bosses"))
	eggs = maxi(0, SaveFile.take_int(data, "eggs"))
	evolutions = maxi(0, SaveFile.take_int(data, "evolutions"))
	legends = maxi(0, SaveFile.take_int(data, "legends"))
	best_grade = clampi(SaveFile.take_int(data, "best_grade"), 0, RoundMode.GRADES.size() - 1)
	var kept_day: Dictionary = SaveFile.take_table(data, "daily")
	if not kept_day.is_empty():
		daily = BestRun.from_table(kept_day)
	for saved: Variant in SaveFile.take_list(data, "hall"):
		var entry: HallEntry = HallEntry.from_table(saved as Dictionary) if saved is Dictionary else null
		if entry:
			hall.append(entry)
	for saved: Variant in SaveFile.take_list(data, "years"):
		var past: PlayedYear = PlayedYear.from_table(saved as Dictionary) if saved is Dictionary else null
		if past and past.year > 0:
			years[past.year] = past
	for mode: RoundMode.Kind in RoundMode.Kind.values() as Array[RoundMode.Kind]:
		var list: Array[BestRun] = []
		for saved: Variant in SaveFile.take_list(data, "runs_%d" % mode):
			if saved is Dictionary and list.size() < BestRun.MOST:
				list.append(BestRun.from_table(saved as Dictionary))
		if not list.is_empty():
			runs[mode] = list
	var by_type: Dictionary = SaveFile.take_table(data, "defeated_by_type")
	for type: PokeType.Kind in PokeType.Kind.values():
		var amount: int = SaveFile.take_int(by_type, _key(PokeType.Kind, type))
		if amount > 0:
			defeated_by_type[type] = amount
	data["defeated_by_type"] = by_type # what is left over
	var damage: Dictionary = SaveFile.take_table(data, "damage")
	for key: String in damage.keys():
		var amount: float = SaveFile.take_float(damage, key)
		if amount > 0.0:
			damage_by_move[key] = amount
	for saved: Variant in SaveFile.take_list(data, "last_rounds"):
		if saved is Dictionary:
			last_rounds.append(PlayedRound.from_table(saved as Dictionary))
	var kept: Dictionary = SaveFile.take_table(data, "records")
	for record: PlayerRecord in records():
		record.restore(SaveFile.take_table(kept, _key(PlayerRecord.Kind, record.kind)))
	data["records"] = kept
	_rest = data


func _average(usual: float, amount: Callable) -> float:
	var sum: float = 0.0
	var some: Array[PlayedRound] = last_rounds.slice(-_rules.rounds_to_remember)
	for played: PlayedRound in some:
		sum += amount.call(played)
	return maxf(1.0, sum / some.size()) if not some.is_empty() else usual


## FASTEST_BOSS → "fastest_boss"
static func _key(names: Dictionary, value: int) -> String:
	return (names.find_key(value) as String).to_lower()
