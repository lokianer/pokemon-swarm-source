class_name EvolutionThing
extends RefCounted
## What one kind of Pokémon needs to evolve when its level alone is not enough: "Donnerstein für Pikachu".
## It comes from the nest, lies in the bag and is used up in the next round that this Pokémon leads.

## Names from the German games, by the English key of the data.
const _ITEMS: Dictionary[String, String] = {
	"auspicious_armor": "Glorienrüstung",
	"black_augurite": "Schwarzaugit",
	"cracked_pot": "Rissige Kanne",
	"dawn_stone": "Funkelstein",
	"deep_sea_scale": "Abyssschuppe",
	"deep_sea_tooth": "Abysszahn",
	"dragon_scale": "Drachenschuppe",
	"dubious_disc": "Dubiosdisc",
	"dusk_stone": "Finsterstein",
	"electirizer": "Stromisierer",
	"galarica_cuff": "Galarnuss-Reif",
	"galarica_wreath": "Galarnuss-Kranz",
	"fire_stone": "Feuerstein",
	"ice_stone": "Eisstein",
	"kings_rock": "King-Stein",
	"leaf_stone": "Blattstein",
	"magmarizer": "Magmaisierer",
	"malicious_armor": "Fluchrüstung",
	"metal_alloy": "Legierungsmetall",
	"metal_coat": "Metallmantel",
	"moon_stone": "Mondstein",
	"oval_stone": "Ovaler Stein",
	"peat_block": "Torfblock",
	"protector": "Schützer",
	"razor_claw": "Scharfklaue",
	"razor_fang": "Scharfzahn",
	"reaper_cloth": "Düsterumhang",
	"sachet": "Duftbeutel",
	"shiny_stone": "Leuchtstein",
	"strawberry_sweet": "Zucker-Erdbeere",
	"sun_stone": "Sonnenstein",
	"sweet_apple": "Süßer Apfel",
	"syrupy_apple": "Saftiger Apfel",
	"tart_apple": "Saurer Apfel",
	"thunder_stone": "Donnerstein",
	"unremarkable_teacup": "Simple Teeschale",
	"upgrade": "Upgrade",
	"water_stone": "Wasserstein",
	"whipped_dream": "Sahnehäubchen",
}
## For ways without a thing in the games: something that fits, also from the games where there is one.
const _BY_KIND: Dictionary[EvolutionRecord.Kind, String] = {
	EvolutionRecord.Kind.LEVEL: "Sonderbonbon",
	EvolutionRecord.Kind.STONE: "Mondstein",
	EvolutionRecord.Kind.TRADE: "Verbindungsschnur",
	EvolutionRecord.Kind.FRIENDSHIP: "Sanftglocke",
	EvolutionRecord.Kind.ITEM: "Wunderding",
	EvolutionRecord.Kind.MOVE: "Herzschuppe",
	EvolutionRecord.Kind.PLACE: "Kompass",
	EvolutionRecord.Kind.BATTLE: "Muskelband",
	EvolutionRecord.Kind.STEPS: "Turbotreter",
	EvolutionRecord.Kind.PARTY: "Angel",
	EvolutionRecord.Kind.SPLIT: "Pokéball",
	EvolutionRecord.Kind.BEAUTY: "Schönschuppe",
	EvolutionRecord.Kind.COLLECT: "Münzbeutel",
	EvolutionRecord.Kind.CANDY: "Meltan-Bonbon",
	EvolutionRecord.Kind.OTHER: "Anführersymbol",
}
## Their icons, in the folder of those for the things.
const _ICONS: Dictionary[EvolutionRecord.Kind, String] = {
	EvolutionRecord.Kind.LEVEL: "rare_candy",
	EvolutionRecord.Kind.STONE: "moon_stone",
	EvolutionRecord.Kind.TRADE: "linking_cord",
	EvolutionRecord.Kind.FRIENDSHIP: "soothe_bell",
	EvolutionRecord.Kind.ITEM: "wonder",
	EvolutionRecord.Kind.MOVE: "heart_scale",
	EvolutionRecord.Kind.PLACE: "compass",
	EvolutionRecord.Kind.BATTLE: "muscle_band",
	EvolutionRecord.Kind.STEPS: "shoes",
	EvolutionRecord.Kind.PARTY: "rod",
	EvolutionRecord.Kind.SPLIT: "poke_ball",
	EvolutionRecord.Kind.BEAUTY: "prism_scale",
	EvolutionRecord.Kind.COLLECT: "coin_case",
	EvolutionRecord.Kind.CANDY: "meltan_candy",
	EvolutionRecord.Kind.OTHER: "leaders_crest",
}
const _PICTURE: String = "res://assets/items/evolution/%s.png"

## Souvenirs, for becoming a regional form.
const _REGIONS: Dictionary[String, String] = {
	"alola": "Alola-Andenken",
	"galar": "Galar-Andenken",
	"hisui": "Hisui-Andenken",
}

## National numbers: who evolves, and into whom.
var from: int = 0
var into: int = 0


func _init(who: int, next: int) -> void:
	from = who
	into = next


## The way it takes in the games, null if there is none between these two.
func evolution() -> EvolutionRecord:
	for found: EvolutionRecord in SpeciesBook.record(from).evolutions:
		if found.into == into:
			return found
	return null


## "Donnerstein"
func title() -> String:
	var way: EvolutionRecord = evolution()
	if way == null:
		return ""
	if way.regional:
		return Say.text(_REGIONS[SpeciesBook.record(into).region])
	return Say.text(_ITEMS.get(way.item, _BY_KIND[way.kind]) as String)


## Null if there is no way between these two.
func icon() -> Texture2D:
	var way: EvolutionRecord = evolution()
	if way == null:
		return null
	if way.regional:
		return load(_PICTURE % SpeciesBook.record(into).region)
	return load(_PICTURE % (way.item if _ITEMS.has(way.item) else _ICONS[way.kind]))


## "Donnerstein für Pikachu"
func label() -> String:
	return Say.text("%s für %s") % [title(), SpeciesBook.record(from).title]
