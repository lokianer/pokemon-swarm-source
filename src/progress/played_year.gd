class_name PlayedYear
extends RefCounted
## What one year has brought, for the look back in December.

var year: int = 0
var rounds: int = 0
var seconds: int = 0
var defeated: int = 0
var bosses: int = 0
## Rounds that somebody has led, by national number. Every stage counts.
var leaders: Dictionary[int, int] = {}
## Owned ones that became shiny in it.
var shinies: Array[int] = []

## The best round is the one with the highest level. Its time and arena are not known for years before 1.1.5.
var best_level: int = 0
var best_leader: int = 0
var best_seconds: int = 0
var best_bosses: int = 0
var best_arena: StringName = &""


func _init(new_year: int = 0) -> void:
	year = new_year


func count(result: RoundResult) -> void:
	rounds += 1
	seconds += maxi(0, result.seconds)
	defeated += maxi(0, result.defeated)
	bosses += maxi(0, result.stages)
	for number: int in result.leader_stages:
		if FamilyBook.exists(number):
			leaders[number] = leaders.get(number, 0) + 1
	if result.level > best_level or result.level == best_level and result.seconds > best_seconds:
		best_level = result.level
		best_leader = result.leader_stages[-1] if not result.leader_stages.is_empty() else 0
		best_seconds = maxi(0, result.seconds)
		best_bosses = maxi(0, result.stages)
		best_arena = result.arenas[-1] if not result.arenas.is_empty() else &""


## Who has led most, in its last form. 0 if nobody has.
func partner() -> int:
	var best: int = 0
	for number: int in leaders:
		if best == 0 or leaders[number] > leaders[best] or leaders[number] == leaders[best] and number > best:
			best = number
	return best


func to_table() -> Dictionary:
	return {
		"year": year, "rounds": rounds, "seconds": seconds, "defeated": defeated, "bosses": bosses,
		"leaders": leaders.duplicate(), "shinies": shinies.duplicate(),
		"best_level": best_level, "best_leader": best_leader, "best_seconds": best_seconds, "best_bosses": best_bosses, "best_arena": String(best_arena),
	}


static func from_table(data: Dictionary) -> PlayedYear:
	var past: PlayedYear = PlayedYear.new(SaveFile.take_int(data, "year"))
	past.rounds = maxi(0, SaveFile.take_int(data, "rounds"))
	past.seconds = maxi(0, SaveFile.take_int(data, "seconds"))
	past.defeated = maxi(0, SaveFile.take_int(data, "defeated"))
	past.bosses = maxi(0, SaveFile.take_int(data, "bosses"))
	var led: Dictionary[int, float] = RoundMemory.numbers(SaveFile.take_table(data, "leaders"))
	for number: int in led:
		if FamilyBook.exists(number) and led[number] >= 1.0:
			past.leaders[number] = int(led[number])
	past.shinies = RoundMemory.species(SaveFile.take_list(data, "shinies"))
	past.best_level = maxi(0, SaveFile.take_int(data, "best_level"))
	var leader: int = SaveFile.take_int(data, "best_leader")
	past.best_leader = leader if FamilyBook.exists(leader) else 0
	past.best_seconds = maxi(0, SaveFile.take_int(data, "best_seconds"))
	past.best_bosses = maxi(0, SaveFile.take_int(data, "best_bosses"))
	past.best_arena = StringName(SaveFile.take_text(data, "best_arena"))
	return past
