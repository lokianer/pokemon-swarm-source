class_name PlayerRecord
extends RefCounted
## A best mark and the moment it fell.

enum Kind { HIGHEST_LEVEL, MOST_DEFEATED, MOST_BOSSES, FASTEST_BOSS, LONGEST_ROUND }

const _TITLES: Dictionary[Kind, String] = {
	Kind.HIGHEST_LEVEL: "Höchstes Level",
	Kind.MOST_DEFEATED: "Meiste Gegner in einer Runde",
	Kind.MOST_BOSSES: "Meiste Bosse in einer Runde",
	Kind.FASTEST_BOSS: "Schnellster Boss",
	Kind.LONGEST_ROUND: "Längste Runde",
}

var kind: Kind = Kind.HIGHEST_LEVEL
## Level, enemies, bosses or seconds. 0 if there is none yet.
var value: int = 0
## The one before, 0 if it is the first.
var before: int = 0
## Unix time, number of the round and who led it.
var at: int = 0
var round_number: int = 0
var leader: int = 0

var _rest: Dictionary = {}


func _init(own_kind: Kind) -> void:
	kind = own_kind


## "Höchstes Level"
func title() -> String:
	return Say.text(_TITLES[kind])


## "Lv. 92", "2.898", "3", "0:38", or a dash if there is none yet.
func value_text() -> String:
	return _text(value)


func before_text() -> String:
	return _text(before)


## Day it fell as "26.12.2026", empty if there is none yet.
func day_text() -> String:
	return LocalText.day(at) if at > 0 else ""


## Takes the value if it is better, and says so. If before is still 0 then, it was the very first one.
func beat(new_value: int) -> bool:
	if new_value <= 0 or value > 0 and (new_value >= value if kind == Kind.FASTEST_BOSS else new_value <= value):
		return false
	before = value
	value = new_value
	return true


func to_table() -> Dictionary:
	var data: Dictionary = _rest.duplicate()
	data.merge({ "value": value, "before": before, "at": at, "round": round_number, "leader": leader }, true)
	return data


func restore(data: Dictionary) -> void:
	value = maxi(0, SaveFile.take_int(data, "value"))
	before = maxi(0, SaveFile.take_int(data, "before"))
	at = maxi(0, SaveFile.take_int(data, "at"))
	round_number = maxi(0, SaveFile.take_int(data, "round"))
	leader = SaveFile.take_int(data, "leader")
	_rest = data


func _text(what: int) -> String:
	if what == 0:
		return "–"
	match kind:
		Kind.HIGHEST_LEVEL:
			return Say.text("Lv. %d") % what
		Kind.FASTEST_BOSS, Kind.LONGEST_ROUND:
			return RoundResult.time_text(what)
	return LocalText.count(what)
