class_name PlaceBook
extends RefCounted
## The special places: what they look like and in which arenas they stand. What they do says Places.

enum Kind { CENTER, MARKET, LAB, GRAVES, DOJO, NURSERY, BERRIES, SHRINE, RADIO }

const COUNT: int = 3 ## In each stage.
const COLOURS: Array[Color] = [Color("f0484a"), Color("4a90f0"), Color("9ff0d0"), Color("a884e0"), Color("e0a040"), Color("f08c3c"), Color("7cd05c"), Color("ff6a58"), Color("e8ecf4")]

const _FOLDER: String = "res://assets/world/places/%s.png"
const _FILES: Array[String] = ["center", "mart", "lab", "graves", "dojo", "nursery", "berries", "shrine", "radio"]
## Cells that are in the way, from the middle of the lower edge of the picture.
const _BLOCKS: Array[Array] = [
	[Rect2i(-3, -3, 6, 3)], [Rect2i(-2, -3, 4, 3)], [Rect2i(-3, -3, 7, 3)], [Rect2i(-3, -2, 6, 2)], [Rect2i(-3, -3, 6, 3)], [Rect2i(-2, -2, 4, 2)],
	[Rect2i(-3, -1, 1, 1), Rect2i(-1, -1, 2, 1), Rect2i(2, -1, 1, 1)], [Rect2i(-2, -1, 1, 1), Rect2i(1, -1, 1, 1)], [Rect2i(-1, -1, 2, 1)],
]
## Pixels from the middle of the lower edge to where somebody stands who comes in.
const _DOORS: Array[Vector2] = [Vector2(0, 9), Vector2(0, 9), Vector2(0, 9), Vector2(0, 9), Vector2(8, 9), Vector2(-8, 9), Vector2(0, 10), Vector2(0, -8), Vector2(0, 9)]
## Beside the center and the market, which stand everywhere.
const _ARENAS: Dictionary[Kind, Array] = {
	Kind.LAB: [&"factory", &"power_plant", &"alley", &"hideout", &"sewer", &"scrapyard", &"container_port", &"fossil_museum", &"rock_cave", &"mine", &"crystal_field", &"ice_cave", &"volcano", &"greenhouse", &"desert", &"diglett_tunnels", &"burnt_mansion", &"frozen_lake", &"sea_cave"],
	Kind.GRAVES: [&"graveyard", &"foggy_moor", &"night_forest", &"haunted_tower", &"moonless_cave", &"burnt_mansion", &"mirror_hall", &"swamp", &"old_wood", &"dragon_den", &"sewer", &"canyon", &"moonlit_lake", &"snow_field"],
	Kind.DOJO: [&"mountain_pass", &"cliffs", &"dojo_yard", &"canyon", &"quarry", &"stadium", &"rock_cave", &"sky_pillar", &"dragon_den", &"hot_springs", &"bamboo_grove", &"volcano", &"snow_field", &"mine", &"village_green", &"thunder_plain", &"diglett_tunnels", &"sea_cave", &"alley"],
	Kind.NURSERY: [&"village_green", &"country_road", &"safari_meadow", &"flower_garden", &"lake_bridges", &"coast", &"honey_grove", &"hot_springs", &"mountain_pass", &"stadium", &"cliffs", &"frozen_lake", &"rooftops"],
	Kind.BERRIES: [&"bug_forest", &"jungle", &"flower_garden", &"honey_grove", &"mushroom_glade", &"greenhouse", &"bamboo_grove", &"old_wood", &"night_forest", &"swamp", &"village_green", &"country_road", &"safari_meadow", &"coast", &"lake_bridges", &"cloud_garden"],
	Kind.SHRINE: [&"symbol_ruins", &"dragon_temple", &"cloud_garden", &"sky_pillar", &"moonlit_lake", &"bamboo_grove", &"mushroom_glade", &"desert", &"crystal_field", &"ice_cave", &"moonless_cave", &"mirror_hall", &"haunted_tower", &"graveyard", &"bug_forest", &"jungle", &"dragon_den", &"dojo_yard", &"fossil_museum", &"foggy_moor"],
	Kind.RADIO: [&"rooftops", &"container_port", &"thunder_plain", &"alley", &"power_plant", &"factory", &"scrapyard", &"hideout", &"mountain_pass", &"quarry", &"symbol_ruins", &"dragon_temple", &"stadium", &"safari_meadow"],
}


static func title(kind: Kind) -> String:
	match kind:
		Kind.CENTER: return Say.text("Pokémon-Center")
		Kind.MARKET: return Say.text("Pokémarkt")
		Kind.LAB: return Say.text("Verlassenes Labor")
		Kind.GRAVES: return Say.text("Geisterfriedhof")
		Kind.DOJO: return Say.text("Dojo")
		Kind.NURSERY: return Say.text("Pension")
		Kind.BERRIES: return Say.text("Beerenhain")
		Kind.SHRINE: return Say.text("Alter Schrein")
	return Say.text("Funkturm")


## What there is to get, for whoever sees it for the first time.
static func hint(kind: Kind) -> String:
	match kind:
		Kind.CENTER: return Say.text("30 Sekunden Heilung")
		Kind.MARKET: return Say.text("TMs und starke Items")
		Kind.LAB: return Say.text("bewachte TM")
		Kind.GRAVES: return Say.text("Geister für ein verfluchtes Item")
		Kind.DOJO: return Say.text("Kampf für eine stärkere Attacke")
		Kind.NURSERY: return Say.text("hilft deinen Helfern")
		Kind.BERRIES: return Say.text("eine Beere gratis")
		Kind.SHRINE: return Say.text("KP für ein besseres Item")
	return Say.text("zeigt die ganze Karte")


static func picture(kind: Kind) -> Texture2D:
	return load(_FOLDER % _FILES[kind])


static func blocks(kind: Kind) -> Array[Rect2i]:
	var found: Array[Rect2i] = []
	found.assign(_BLOCKS[kind])
	return found


static func door(kind: Kind) -> Vector2:
	return _DOORS[kind]


static func kinds_in(arena: StringName) -> Array[Kind]:
	var found: Array[Kind] = [Kind.CENTER, Kind.MARKET]
	for kind: Kind in _ARENAS:
		if arena in _ARENAS[kind]:
			found.append(kind)
	return found


## Those of a stage. No kind twice, and a center at least in every second one.
static func choose(arena: StringName, stage: int, luck: RandomNumberGenerator) -> Array[Kind]:
	var pool: Array[Kind] = kinds_in(arena)
	var found: Array[Kind] = []
	if posmod(stage, 2) == 0:
		found.append(Kind.CENTER)
	while found.size() < COUNT:
		pool = pool.filter(func(kind: Kind) -> bool: return not kind in found)
		found.append(pool[luck.randi() % pool.size()])
	for i: int in range(found.size() - 1, 0, -1): # in any direction
		var other: int = luck.randi() % (i + 1)
		var kind: Kind = found[i]
		found[i] = found[other]
		found[other] = kind
	return found
