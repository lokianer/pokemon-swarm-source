class_name DexEntry
extends RefCounted
## One kind of Pokémon as the player knows it. Ask Profile.entry() for it, that brings everything up to date.

enum State {
	UNKNOWN, ## Never met.
	SEEN, ## Met, but there is no egg to pay for: it evolves from another one or waits as a boss.
	COUNTING, ## Some of its family are defeated, the egg is not paid yet.
	EGG_READY, ## The egg is paid and can be taken at the next mark of the nest.
	OWNED,
}
enum Origin {
	NONE,
	FIRST, ## The one the player began with.
	EGG,
	EVOLUTION, ## In a round, as the leader.
	BOSS, ## A legend, beaten in a round.
	TRAIL, ## A legend that lost its last health to a mark of the nest.
	STARTER, ## Chosen when its generation opened.
}

const NAME_LENGTH: int = 10
const NAME_SIGNS: String = "ABCDEFGHIJKLMNOPQRSTUVWXYZÄÖÜ-"
const _ORIGINS: Dictionary[Origin, String] = {
	Origin.NONE: "",
	Origin.FIRST: "first",
	Origin.EGG: "egg",
	Origin.EVOLUTION: "evolution",
	Origin.BOSS: "boss",
	Origin.TRAIL: "trail",
	Origin.STARTER: "starter",
}
const _ORIGIN_TEXTS: Dictionary[Origin, String] = {
	Origin.EGG: "Geschlüpft nach Runde %s",
	Origin.EVOLUTION: "Entwickelt in Runde %s",
	Origin.BOSS: "Besiegt in Runde %s",
	Origin.TRAIL: "Erhalten nach Runde %s",
	Origin.STARTER: "Gewählt nach Runde %s",
}

## National number.
var number: int = 0
var state: State = State.UNKNOWN
var shiny: bool = false
## Defeated enemies of its family since the beginning, every stage counts. They pay for the egg.
var defeated: int = 0
## Defeated enemies of exactly this kind.
var defeated_alone: int = 0
## What the egg costs in defeated enemies. 0 if it has no egg.
var price: int = 0
## It is there but not shiny: how many of its family still have to be defeated for a second egg, and the chance of that one.
var wants_second: bool = false
var second_left: int = 0
var second_chance: float = 0.0
## Share of its health that a legend has left, 1 for everybody else.
var health: float = 1.0
## How to get it, one German sentence.
var how: String = ""

## Rounds it led, as this kind or on the way to a later stage.
var rounds: int = 0
var best_level: int = 0
var defeated_as_leader: int = 0
## Stars of its Prestige. Rounds and level count anew after each: how many rounds it had then, and the best level since.
var stars: int = 0
var rounds_before: int = 0
var _level_since: int = 0
var bosses: int = 0
## What it has done as this kind, for its Mastery.
var deeds: Deeds = Deeds.new()
## Unix time, 0 if it is not owned.
var came_at: int = 0
var origin: Origin = Origin.NONE
## Number of the round after which it came, 0 for the first one.
var origin_round: int = 0
var origin_arena: StringName = &""

## It stands in front wherever the player chooses among the own ones.
var is_favorite: bool = false
## It has won a finale.
var has_crown: bool = false
## Keys of the attacks it has used in a round.
var moves: PackedStringArray = []

## What the player calls it, "" for its usual name.
var nickname: String = ""

## Key of the nature it has chosen, "" for neutral. Which ones it has: Profile.natures().
var nature: String = ""

var _rest: Dictionary = {}


func _init(own_number: int = 0) -> void:
	number = own_number


## Name, types and pictures.
func record() -> SpeciesRecord:
	return SpeciesBook.record(number)


## How much of the way is done, 0 to 1: the egg or the legend.
func share() -> float:
	if state == State.OWNED:
		return 1.0
	return minf(1.0, float(defeated) / price) if price > 0 else 1.0 - health


## Day it came as "26.12.2026", empty if it is not owned.
func day_text() -> String:
	return LocalText.day(came_at) if came_at > 0 else ""


## Where it comes from: "Geschlüpft nach Runde 34, Vulkan". Empty if it is not owned.
func origin_text() -> String:
	if origin == Origin.NONE:
		return ""
	if origin == Origin.FIRST:
		return Say.text("Erstes Pokémon")
	var text: String = Say.text(_ORIGIN_TEXTS[origin]) % LocalText.count(origin_round)
	var arena: ArenaTable.Arena = ArenaTable.find(origin_arena)
	return "%s, %s" % [text, arena.title] if arena != null else text


## Its own name if it has one.
func title() -> String:
	return nickname if nickname else record().title


func level_since_star() -> int:
	return best_level if stars == 0 else _level_since


func note_level(level: int) -> void:
	best_level = maxi(best_level, level)
	_level_since = maxi(_level_since, level)


## One star more, and everything for the next one begins anew.
func take_star() -> void:
	stars += 1
	rounds_before = rounds
	_level_since = 0
	deeds = Deeds.new()


## Only signs that can be written here, and not too many of them.
static func clean_name(text: String) -> String:
	var found: String = ""
	for sign_: String in text.to_upper():
		if sign_ in NAME_SIGNS or sign_ == " " and found:
			found += sign_
	return found.left(NAME_LENGTH).strip_edges()


## 0 to 5, one more after some rounds that it has led.
func hearts() -> int:
	return GrowthRules.values().hearts_after(rounds)


func unlock(keys: PackedStringArray) -> void:
	for key: String in keys:
		if not key in moves:
			moves.append(key)


## What is worth saving of an owned one.
func to_table(is_shiny: bool) -> Dictionary:
	var data: Dictionary = _rest.duplicate()
	data["number"] = number
	data["shiny"] = is_shiny
	data["rounds"] = rounds
	data["best_level"] = best_level
	data["defeated"] = defeated_as_leader
	data["bosses"] = bosses
	data["came_at"] = came_at
	data["deeds"] = deeds.to_list()
	data["origin"] = _ORIGINS[origin]
	data["origin_round"] = origin_round
	data["origin_arena"] = String(origin_arena)
	data["moves"] = Array(moves)
	if stars > 0:
		data["stars"] = [stars, rounds_before, _level_since]
	else:
		data.erase("stars")
	if is_favorite:
		data["favorite"] = true
	else:
		data.erase("favorite")
	if has_crown:
		data["crown"] = true
	else:
		data.erase("crown")
	if nickname:
		data["nickname"] = nickname
	else:
		data.erase("nickname")
	if nature:
		data["nature"] = nature
	else:
		data.erase("nature")
	return data


## Number and shiny are read already.
func restore(data: Dictionary) -> void:
	rounds = maxi(0, SaveFile.take_int(data, "rounds"))
	best_level = maxi(0, SaveFile.take_int(data, "best_level"))
	defeated_as_leader = maxi(0, SaveFile.take_int(data, "defeated"))
	bosses = maxi(0, SaveFile.take_int(data, "bosses"))
	deeds = Deeds.from_list(SaveFile.take_list(data, "deeds"))
	came_at = maxi(0, SaveFile.take_int(data, "came_at"))
	var from: Variant = _ORIGINS.find_key(SaveFile.take_text(data, "origin"))
	origin = from if from != null else Origin.NONE
	origin_round = maxi(0, SaveFile.take_int(data, "origin_round"))
	origin_arena = StringName(SaveFile.take_text(data, "origin_arena"))
	nickname = clean_name(SaveFile.take_text(data, "nickname"))
	nature = SaveFile.take_text(data, "nature")
	var saved: Array = SaveFile.take_list(data, "stars")
	if saved.size() == 3 and saved.all(RoundMemory.is_number):
		stars = clampi(int(saved[0] as float), 0, Prestige.MOST)
		rounds_before = clampi(int(saved[1] as float), 0, rounds)
		_level_since = maxi(0, int(saved[2] as float))
	is_favorite = SaveFile.take_bool(data, "favorite")
	has_crown = SaveFile.take_bool(data, "crown")
	moves = RoundMemory.moves(SaveFile.take_list(data, "moves"))
	_rest = data
