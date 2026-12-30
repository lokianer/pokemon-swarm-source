class_name Deeds
extends RefCounted
## What a leader has done in a round while it was of one kind, or in all rounds together. See Mastery.

var defeated: int = 0
var bosses: int = 0
## The most of them in a single round.
var most_bosses: int = 0
## Seconds of the shortest fight against a boss, 0 for none.
var fastest: int = 0
## Bosses that never hurt it, and those of a round that was harder than usual.
var unhurt: int = 0
var hard: int = 0


func beat_boss(seconds: float, was_hurt: bool, is_hard: bool) -> void:
	bosses += 1
	most_bosses += 1
	unhurt += int(not was_hurt)
	hard += int(is_hard)
	_note_time(maxi(1, roundi(seconds)))


func _note_time(seconds: int) -> void:
	if seconds > 0:
		fastest = seconds if fastest == 0 else mini(fastest, seconds)


## Adds those of a round to those of all rounds.
func add(more: Deeds) -> void:
	defeated += more.defeated
	bosses += more.bosses
	unhurt += more.unhurt
	hard += more.hard
	most_bosses = maxi(most_bosses, more.most_bosses)
	_note_time(more.fastest)


func copy() -> Deeds:
	var twin: Deeds = Deeds.new()
	twin.add(self)
	return twin


func to_list() -> Array[int]:
	return [defeated, bosses, most_bosses, fastest, unhurt, hard]


## Nothing at all if the list makes no sense.
static func from_list(saved: Array) -> Deeds:
	var deeds: Deeds = Deeds.new()
	if saved.size() < 6 or not saved.all(RoundMemory.is_number):
		return deeds
	var all: Array = saved.map(func(value: Variant) -> int: return maxi(0, int(value as float)))
	deeds.defeated = all[0]
	deeds.bosses = all[1]
	deeds.most_bosses = all[2]
	deeds.fastest = all[3]
	deeds.unhurt = all[4]
	deeds.hard = all[5]
	return deeds
