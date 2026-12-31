class_name Challenge
extends RefCounted
## A round that a player has put together: arena, boss, goal, grade and rules. It fits into a code of twelve signs. Whoever enters it gets the
## same world, the same enemies and the same boss.

enum Aim {
	STAGE, ## The waves of one stage, then the boss.
	BOSS, ## Only the boss.
	ENDLESS, ## As long as possible, the boss comes again and again.
}

enum Rule { NO_HELPERS, NO_ITEMS, NO_HEALING, ONE_ATTACK, NO_EVOLUTION, HALF_HEALTH, FAST_ENEMIES }

const AIMS: Array[String] = ["ETAPPE", "NUR BOSS", "ENDLOS"]
const AIM_TEXTS: Array[String] = ["Wellen, dann der Boss", "Start auf Level 30", "So lange wie möglich"]
const RULES: Array[String] = ["OHNE HELFER", "OHNE ITEMS", "KEINE HEILUNG", "EINE ATTACKE", "KEINE ENTWICKLUNG", "HALBE KP", "FLINKE GEGNER"]
const RULE_WORDS: Array[String] = ["Ohne Helfer", "Ohne Items", "Keine Heilung", "Eine Attacke", "Keine Entwicklung", "Halbe KP", "Flinke Gegner"]
const HALF: float = 0.5 ## Share of the health with HALF_HEALTH.
const HASTE: float = 1.3 ## Factor on the speed of the enemies with FAST_ENEMIES.
const LENGTH: int = 12
const WORLDS: int = 1024
## Without those that look alike.
const SIGNS: String = "23456789ABCDEFGHJKLMNPQRSTUVWXYZ"

const _VERSION: int = 1
const _ANY_TYPE: int = 31
const _BITS: int = 52 # without the check
const _SPREAD: int = 0x9E3779B97F4A7
## An arena is known by its place here, so new ones belong to the end.
const ARENAS: Array[StringName] = [
	&"alley", &"bamboo_grove", &"bug_forest", &"burnt_mansion", &"canyon", &"cliffs", &"cloud_garden", &"coast", &"container_port", &"country_road",
	&"crystal_field", &"desert", &"diglett_tunnels", &"dojo_yard", &"dragon_den", &"dragon_temple", &"factory", &"flower_garden", &"foggy_moor",
	&"fossil_museum", &"frozen_lake", &"graveyard", &"greenhouse", &"haunted_tower", &"hideout", &"honey_grove", &"hot_springs", &"ice_cave", &"jungle",
	&"lake_bridges", &"mine", &"mirror_hall", &"moonless_cave", &"moonlit_lake", &"mountain_pass", &"mushroom_glade", &"night_forest", &"old_wood",
	&"power_plant", &"quarry", &"rock_cave", &"rooftops", &"safari_meadow", &"scrapyard", &"sea_cave", &"sewer", &"sky_pillar", &"snow_field",
	&"stadium", &"swamp", &"symbol_ruins", &"thunder_plain", &"village_green", &"volcano",
]

var arena: StringName = &""
## 0 for a surprise.
var boss: int = 0
var aim: Aim = Aim.STAGE
var grade: int = 0
var rules: Array[Rule] = []
## Only Pokémon of this type can lead, -1 for all.
var type: int = -1
## Nobody from a later one appears.
var generation: int = 1
var world: int = 0


func has(rule: Rule) -> bool:
	return rule in rules


## Switches a rule on or off.
func turn(rule: Rule) -> void:
	if has(rule):
		rules.erase(rule)
	else:
		rules.append(rule)
		rules.sort()


func allows(number: int) -> bool:
	return type < 0 or type in SpeciesBook.record(number).types


## Shorter is better, except where it is about standing as long as possible.
func is_race() -> bool:
	return aim != Aim.ENDLESS


func copy() -> Challenge:
	return Challenge.read(code())


## "K7M2-P4XQ-9ABC"
func code() -> String:
	var body: int = _VERSION
	var about: int = 0
	for rule: Rule in rules:
		about |= 1 << rule
	for part: Vector2i in [Vector2i(maxi(0, ARENAS.find(arena)), 7), Vector2i(boss, 11), Vector2i(aim, 2), Vector2i(grade, 2), Vector2i(about, 8),
			Vector2i(type if type >= 0 else _ANY_TYPE, 5), Vector2i(generation, 4), Vector2i(world, 10)] as Array[Vector2i]:
		body = body << part.y | part.x & (1 << part.y) - 1
	var check: int = _check(body)
	var whole: int = (body ^ _mask(check)) << 8 | check
	var signs: String = ""
	for i: int in LENGTH:
		signs = SIGNS[whole >> i * 5 & 31] + signs
	return split(signs)


## With a line after every fourth sign, also while it is not complete.
static func split(signs: String) -> String:
	var parts: PackedStringArray = []
	for from: int in range(0, signs.length(), 4):
		parts.append(signs.substr(from, 4))
	return "-".join(parts)


## Only what can stand in a code.
static func clean(text: String) -> String:
	var signs: String = ""
	for letter: String in text.to_upper():
		if letter in SIGNS:
			signs += letter
	return signs


## Null if there is no such challenge.
static func read(text: String) -> Challenge:
	var signs: String = clean(text)
	if signs.length() != LENGTH:
		return null
	var whole: int = 0
	for letter: String in signs:
		whole = whole << 5 | SIGNS.find(letter)
	var check: int = whole & 255
	var body: int = whole >> 8 ^ _mask(check)
	if _check(body) != check:
		return null
	var found: Challenge = Challenge.new()
	var values: PackedInt32Array = []
	for bits: int in [10, 4, 5, 8, 2, 2, 11, 7] as Array[int]:
		values.append(body & (1 << bits) - 1)
		body >>= bits
	if body != _VERSION or values[7] >= ARENAS.size() or values[5] >= Aim.size() or values[3] >= 1 << Rule.size():
		return null
	found.world = values[0]
	found.generation = values[1]
	found.type = values[2] if values[2] != _ANY_TYPE else -1
	for rule: Rule in Rule.values() as Array[Rule]:
		if values[3] & 1 << rule:
			found.rules.append(rule)
	found.grade = values[4]
	found.aim = values[5] as Aim
	found.boss = values[6]
	found.arena = ARENAS[values[7]]
	return found if found._is_possible() else null


func _is_possible() -> bool:
	if generation < 1 or generation > SpeciesBook.GENERATIONS or type >= PokeType.Kind.size() or boss > SpeciesBook.count():
		return false
	return boss == 0 or SpeciesBook.since(boss) <= generation


static func _check(body: int) -> int:
	var sum: int = 17
	for i: int in 7:
		sum = sum * 31 + (body >> i * 8 & 255) & 0xFFFF
	return (sum ^ sum >> 8) & 255


static func _mask(check: int) -> int:
	return (check + 1) * _SPREAD & (1 << _BITS) - 1


## Every line that says what is special about it.
func texts() -> Array[String]:
	var all: Array[String] = []
	if grade > 0:
		all.append(Say.text(RoundMode.GRADES[grade]).capitalize())
	if type >= 0:
		all.append(Say.text("Nur Typ %s") % PokeType.title(type as PokeType.Kind))
	for rule: Rule in rules:
		all.append(Say.text(RULE_WORDS[rule]))
	return all
