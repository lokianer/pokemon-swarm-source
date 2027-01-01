class_name HallEntry
extends RefCounted
## A win against the Elite Four and the champion of a generation or in a finale, as it stands in the hall of fame.

const MOVES: int = 4

var generation: int = 1
## Who was beaten in a finale, 0 for the Elite Four.
var boss: int = 0
## Keys of the strongest attacks in a finale.
var moves: PackedStringArray = []
## Who led, in its last form, and what the player called it then.
var leader: int = 0
var shiny: bool = false
var nickname: String = ""
var level: int = 0
## Of the whole round, in a finale only of the fight.
var seconds: int = 0
var grade: int = 0
## Unix time.
var at: int = 0


func to_table() -> Dictionary:
	var data: Dictionary = { "generation": generation, "leader": leader, "shiny": shiny, "nickname": nickname, "level": level, "seconds": seconds, "grade": grade, "at": at }
	if boss > 0:
		data["boss"] = boss
		data["moves"] = Array(moves)
	return data


## Null if nobody knows this leader or generation.
static func from_table(data: Dictionary) -> HallEntry:
	var entry: HallEntry = HallEntry.new()
	entry.generation = SaveFile.take_int(data, "generation")
	entry.leader = SaveFile.take_int(data, "leader")
	if entry.generation < 1 or entry.generation > SpeciesBook.GENERATIONS or not FamilyBook.exists(entry.leader):
		return null
	entry.boss = SaveFile.take_int(data, "boss")
	if entry.boss < 0 or entry.boss > SpeciesBook.count():
		return null
	entry.moves = RoundMemory.moves(SaveFile.take_list(data, "moves")).slice(0, MOVES)
	entry.shiny = SaveFile.take_bool(data, "shiny")
	entry.nickname = DexEntry.clean_name(SaveFile.take_text(data, "nickname"))
	entry.level = maxi(0, SaveFile.take_int(data, "level"))
	entry.seconds = maxi(0, SaveFile.take_int(data, "seconds"))
	entry.grade = clampi(SaveFile.take_int(data, "grade"), 0, RoundMode.GRADES.size() - 1)
	entry.at = maxi(0, SaveFile.take_int(data, "at"))
	return entry


func is_finale() -> bool:
	return boss > 0


func moves_text() -> String:
	return ", ".join(Array(moves).map(func(key: String) -> String: return SpeciesBook.move(key).title))


func title() -> String:
	return nickname if nickname else SpeciesBook.record(leader).title
