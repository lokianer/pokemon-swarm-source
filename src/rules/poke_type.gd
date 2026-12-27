class_name PokeType
extends RefCounted
## The 18 types: German names, colours and what is effective against what.

## Resource files store the number, so the order stays as it is.
enum Kind { NORMAL, FIRE, WATER, ELECTRIC, GRASS, ICE, FIGHTING, POISON, GROUND, FLYING, PSYCHIC, BUG, ROCK, GHOST, DRAGON, DARK, STEEL, FAIRY }

## In German, see title().
const TITLES: Dictionary[Kind, String] = {
	Kind.NORMAL: "Normal",
	Kind.FIRE: "Feuer",
	Kind.WATER: "Wasser",
	Kind.ELECTRIC: "Elektro",
	Kind.GRASS: "Pflanze",
	Kind.ICE: "Eis",
	Kind.FIGHTING: "Kampf",
	Kind.POISON: "Gift",
	Kind.GROUND: "Boden",
	Kind.FLYING: "Flug",
	Kind.PSYCHIC: "Psycho",
	Kind.BUG: "Käfer",
	Kind.ROCK: "Gestein",
	Kind.GHOST: "Geist",
	Kind.DRAGON: "Drache",
	Kind.DARK: "Unlicht",
	Kind.STEEL: "Stahl",
	Kind.FAIRY: "Fee",
}
const COLORS: Dictionary[Kind, Color] = {
	Kind.NORMAL: Color("a8a078"),
	Kind.FIRE: Color("e8703a"),
	Kind.WATER: Color("5a88e0"),
	Kind.ELECTRIC: Color("ecc430"),
	Kind.GRASS: Color("68b848"),
	Kind.ICE: Color("74c8d0"),
	Kind.FIGHTING: Color("c83c48"),
	Kind.POISON: Color("b84cb0"),
	Kind.GROUND: Color("dcb864"),
	Kind.FLYING: Color("90a4f0"),
	Kind.PSYCHIC: Color("f06494"),
	Kind.BUG: Color("98a828"),
	Kind.ROCK: Color("b08c48"),
	Kind.GHOST: Color("8068b4"),
	Kind.DRAGON: Color("7058f0"),
	Kind.DARK: Color("8c7468"),
	Kind.STEEL: Color("a0a4b0"),
	Kind.FAIRY: Color("f09cbc"),
}
const STRONG: float = 2.0
const WEAK: float = 0.5
const NONE: float = 0.0
## One row for each attacking type, one sign for each defending type, both in the order of Kind:
## 2 twice, 5 half, 0 no effect, a dot once.
const _TABLE: Array[String] = [
	"............50..5.", # Normal
	".55.22.....25.5.2.", # Feuer
	".25.5...2...2.5...", # Wasser
	"..255...02....5...", # Elektro
	".52.5..525.52.5.5.", # Pflanze
	".55.25..22....2.5.", # Eis
	"2....2.5.55520.225", # Kampf
	"....2..55...55..02", # Gift
	".2.25..2.0.52...2.", # Boden
	"...52.2....25...5.", # Flug
	"......22..5....05.", # Psycho
	".5..2.55.52..5.255", # Käfer
	".2...25.52.2....5.", # Gestein
	"0.........2..2.5..", # Geist
	"..............2.50", # Drache
	"......5...2..2.5.5", # Unlicht
	".555.2......2...52", # Stahl
	".5....25......225.", # Fee
]


## Factor for an attack of this type on a Pokémon with one or two types: 0, 0.25, 0.5, 1, 2 or 4.
static func effectiveness(attack: Kind, defender: Array[Kind]) -> float:
	var factor: float = 1.0
	for type: Kind in defender:
		match _TABLE[attack][type]:
			"2":
				factor *= STRONG
			"5":
				factor *= WEAK
			"0":
				factor = NONE
	return factor


## The name in the language of the player: in English it is the name in this list.
static func title(kind: Kind) -> String:
	return (Kind.keys()[kind] as String).capitalize() if Say.is_english else TITLES[kind]
