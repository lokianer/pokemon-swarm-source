class_name ChallengeBook
extends RefCounted
## The challenges that were played last, with the best try of each.

const MOST: int = 12


class Entry:
	extends RefCounted
	var code: String
	var tries: int = 0
	## Of the best try, 0 as long as the goal was not reached.
	var seconds: int = 0
	var leader: int = 0

	func challenge() -> Challenge:
		return Challenge.read(code)


## The last one first.
var entries: Array[Entry] = []


## Null if it was not played yet.
func find(code: String) -> Entry:
	for entry: Entry in entries:
		if entry.code == code:
			return entry
	return null


## Says whether this was the best try.
func enter(result: RoundResult) -> bool:
	var played: Challenge = Challenge.read(result.challenge)
	if played == null:
		return false
	var entry: Entry = find(result.challenge)
	if entry == null:
		entry = Entry.new()
		entry.code = result.challenge
	entries.erase(entry)
	entries.push_front(entry)
	entries.resize(mini(entries.size(), MOST))
	entry.tries += 1
	var counts: bool = result.seconds > 0 and (result.won or not played.is_race())
	if not counts or entry.seconds > 0 and (result.seconds >= entry.seconds if played.is_race() else result.seconds <= entry.seconds):
		return false
	entry.seconds = result.seconds
	entry.leader = result.leader_stages[-1] if not result.leader_stages.is_empty() else 0
	return true


func to_table() -> Dictionary:
	return {"entries": entries.map(func(entry: Entry) -> Dictionary: return {"code": entry.code, "tries": entry.tries, "seconds": entry.seconds, "leader": entry.leader})}


func restore(data: Dictionary) -> void:
	entries = []
	for one: Variant in SaveFile.take_list(data, "entries").slice(0, MOST):
		if not one is Dictionary:
			continue
		var kept: Dictionary = (one as Dictionary).duplicate()
		var entry: Entry = Entry.new()
		entry.code = SaveFile.take_text(kept, "code")
		entry.tries = maxi(0, SaveFile.take_int(kept, "tries"))
		entry.seconds = maxi(0, SaveFile.take_int(kept, "seconds"))
		entry.leader = SaveFile.take_int(kept, "leader")
		if entry.challenge() != null and find(entry.code) == null:
			entries.append(entry)
