class_name BestRun
extends RefCounted
## An entry in the list of the best runs of a mode.

const MOST: int = 5

var seconds: int = 0
var leader: int = 0
var grade: int = 0
## Unix time.
var at: int = 0
## Of a daily round, see RoundSetup.day.
var day: int = 0


## Puts it where it belongs. Gives back its place from 1 on, 0 if it is not good enough. The harder grade counts more than the time.
static func enter(list: Array[BestRun], run: BestRun, is_race: bool) -> int:
	var place: int = 0
	while place < list.size() and not _is_better(run, list[place], is_race):
		place += 1
	if place >= MOST:
		return 0
	list.insert(place, run)
	list.resize(mini(list.size(), MOST))
	return place + 1


static func _is_better(one: BestRun, other: BestRun, is_race: bool) -> bool:
	if one.grade != other.grade:
		return one.grade > other.grade
	return one.seconds < other.seconds if is_race else one.seconds > other.seconds


func to_table() -> Dictionary:
	return { "seconds": seconds, "leader": leader, "grade": grade, "at": at, "day": day }


static func from_table(data: Dictionary) -> BestRun:
	var run: BestRun = BestRun.new()
	run.seconds = maxi(0, SaveFile.take_int(data, "seconds"))
	run.leader = SaveFile.take_int(data, "leader")
	run.grade = clampi(SaveFile.take_int(data, "grade"), 0, RoundMode.GRADES.size() - 1)
	run.at = maxi(0, SaveFile.take_int(data, "at"))
	run.day = maxi(0, SaveFile.take_int(data, "day"))
	return run
