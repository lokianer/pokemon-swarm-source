class_name ResearchTask
extends RefCounted
## One of the three tasks that the professor gives for a week. Rounds bring it closer, won or lost.

enum Kind {
	DIFFERENT, ## Defeat so many different Pokémon of a type.
	DEFEAT, ## Defeat so many Pokémon of a type.
	LEAD, ## Play so many rounds with a leader of a type.
	ARENAS, ## Play in so many different arenas.
	BOSSES, ## Defeat so many bosses.
	LEVEL, ## Reach a level in one round.
}

const _WITH_TYPE: Array[Kind] = [Kind.DIFFERENT, Kind.DEFEAT, Kind.LEAD]

var kind: Kind = Kind.BOSSES
var type: PokeType.Kind = PokeType.Kind.NORMAL
var goal: int = 1
var done: int = 0

var _seen: Dictionary[String, bool] = {} # what counts only once: species or arenas


static func make(new_kind: Kind, new_goal: int, new_type: PokeType.Kind = PokeType.Kind.NORMAL) -> ResearchTask:
	var task: ResearchTask = ResearchTask.new()
	task.kind = new_kind
	task.goal = new_goal
	task.type = new_type
	return task


func has_type() -> bool:
	return kind in _WITH_TYPE


func is_done() -> bool:
	return done >= goal


func share() -> float:
	return clampf(float(done) / goal, 0.0, 1.0)


## Says whether this round has finished it.
func count(result: RoundResult) -> bool:
	if is_done():
		return false
	match kind:
		Kind.DIFFERENT:
			for number: int in _of_type(result.defeated_by_species.keys()):
				if result.defeated_by_species[number] > 0:
					_seen[str(number)] = true
			done = _seen.size()
		Kind.DEFEAT:
			for number: int in _of_type(result.defeated_by_species.keys()):
				done += maxi(0, result.defeated_by_species[number])
		Kind.LEAD:
			done += int(not _of_type(result.leader_stages).is_empty())
		Kind.ARENAS:
			for id: StringName in result.arenas:
				_seen[String(id)] = true
			done = _seen.size()
		Kind.BOSSES:
			done += result.bosses.size()
		Kind.LEVEL:
			done = maxi(done, result.level)
	done = mini(done, goal)
	return is_done()


func _of_type(numbers: Array[int]) -> Array[int]:
	return numbers.filter(func(number: int) -> bool: return FamilyBook.exists(number) and type in SpeciesBook.record(number).types)


## "Besiege 8 verschiedene Käfer-Pokémon"
func text() -> String:
	match kind:
		Kind.DIFFERENT: return Say.text("Besiege %d verschiedene %s-Pokémon") % [goal, PokeType.title(type)]
		Kind.DEFEAT: return Say.text("Besiege %s %s-Pokémon") % [LocalText.count(goal), PokeType.title(type)]
		Kind.LEAD: return Say.text("Spiele %d Runden mit einem %s-Pokémon") % [goal, PokeType.title(type)]
		Kind.ARENAS: return Say.text("Spiele in %d verschiedenen Arenen") % goal
		Kind.BOSSES: return Say.text("Besiege %d Bosse") % goal
	return Say.text("Erreiche Level %d in einer Runde") % goal


## Only what it is about: "Käfer", "Level 60"
func short_text() -> String:
	match kind:
		Kind.ARENAS: return Say.text("Arenen")
		Kind.BOSSES: return Say.text("Bosse")
		Kind.LEVEL: return Say.text("Level %d") % goal
	return PokeType.title(type)


## "5 von 8"
func progress_text() -> String:
	return Say.text("Erledigt") if is_done() else Say.text("%s von %s") % [LocalText.count(done), LocalText.count(goal)]


func to_table() -> Dictionary:
	return { "kind": _key(Kind, kind), "type": _key(PokeType.Kind, type), "goal": goal, "done": done, "seen": _seen.keys() }


## Null if it makes no sense.
static func from_table(data: Dictionary) -> ResearchTask:
	var saved_kind: String = SaveFile.take_text(data, "kind").to_upper()
	var saved_type: String = SaveFile.take_text(data, "type").to_upper()
	var saved_goal: int = SaveFile.take_int(data, "goal")
	if not Kind.has(saved_kind) or not PokeType.Kind.has(saved_type) or saved_goal <= 0:
		return null
	var task: ResearchTask = make(Kind[saved_kind] as Kind, saved_goal, PokeType.Kind[saved_type] as PokeType.Kind)
	task.done = clampi(SaveFile.take_int(data, "done"), 0, saved_goal)
	for one: Variant in SaveFile.take_list(data, "seen"):
		if one is String:
			task._seen[one as String] = true
	return task


static func _key(names: Dictionary, value: int) -> String:
	return (names.find_key(value) as String).to_lower()
