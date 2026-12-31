class_name UltraWorld
extends RefCounted
## The worlds behind a rift: the land of an arena in strange colours, and who lives there. Nobody can choose them in the menu.

## Title, arena, turn of all colours (1 is once around), light near and far, music, and the giant that rules there.
const _WORLDS: Array[Array] = [
	["Ultratiefsee", &"sea_cave", 0.62, "ffe0ff", "7058b8", &"deep_cave", 793],
	["Ultradschungel", &"jungle", 0.45, "fff0e0", "a06078", &"deep_cave", 794],
	["Ultrawüste", &"desert", 0.55, "f0f0ff", "6878c8", &"deep_cave", 795],
	["Ultrakraftwerk", &"thunder_plain", 0.5, "f0f8ff", "5870c0", &"deep_cave", 796],
	["Ultrakrater", &"quarry", 0.3, "f0fff0", "508878", &"deep_cave", 797],
	["Ultrawald", &"bamboo_grove", 0.72, "fff4e0", "b07850", &"deep_cave", 798],
	["Ultraruinen", &"symbol_ruins", 0.8, "e8e0ff", "584890", &"deep_cave", 799],
]
## Ultra beasts do not appear before this stage of a round, counted from 1. Only one that somebody hunts comes earlier.
const FROM_STAGE: int = 5
## Everybody who runs around there.
const BEASTS: Array[int] = [793, 794, 795, 796, 797, 798, 799, 803, 804, 805, 806]

var arena: ArenaData
var giant: int = 0


static func pick(luck: RandomNumberGenerator) -> UltraWorld:
	return at(luck.randi() % _WORLDS.size())


static func at(index: int) -> UltraWorld:
	var row: Array = _WORLDS[index]
	var world: UltraWorld = UltraWorld.new()
	world.giant = row[6]
	world.arena = ArenaBook.find(row[1] as StringName).duplicate()
	world.arena.id = &"ultra"
	world.arena.title = row[0]
	world.arena.music = row[5]
	world.arena.climate = ArenaData.Climate.INSIDE
	world.arena.has_seasons = false
	world.arena.weather = load("res://data/ultra_dust.tres")
	var light: LightData = LightData.new()
	light.hue = row[2]
	light.tint = Color(row[3] as String)
	light.far = Color(row[4] as String)
	light.reach = 130.0
	light.mist = Color(light.far, 0.22)
	light.mist_drift = Vector2(9, -5)
	world.arena.light = light
	return world


static func count() -> int:
	return _WORLDS.size()


## For the tests.
static func titles() -> Array[String]:
	var found: Array[String] = []
	for row: Array in _WORLDS:
		found.append(row[0] as String)
	return found
