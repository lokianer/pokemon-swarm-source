class_name RangedBook
extends RefCounted
## Which wild Pokémon hurt from afar, how they do it and with which type. Chosen by hand after the attacks they learn early in the
## games. Whole families: only the first stages are listed.

## Shooters keep their distance and shoot straight ahead. Throwers throw in an arc at the place where the leader stands. Clouds stay
## for a moment where one of them was beaten.
enum Kind { NONE, SHOOTER, THROWER, CLOUD }

const _SHOOTERS: Dictionary[int, PokeType.Kind] = {
	116: PokeType.Kind.WATER, 120: PokeType.Kind.WATER, 81: PokeType.Kind.ELECTRIC, 60: PokeType.Kind.WATER, 37: PokeType.Kind.FIRE,
	223: PokeType.Kind.WATER, 170: PokeType.Kind.WATER, 179: PokeType.Kind.ELECTRIC, 228: PokeType.Kind.FIRE, 177: PokeType.Kind.PSYCHIC, 167: PokeType.Kind.POISON,
	278: PokeType.Kind.WATER, 283: PokeType.Kind.WATER, 309: PokeType.Kind.ELECTRIC, 280: PokeType.Kind.PSYCHIC, 322: PokeType.Kind.FIRE, 331: PokeType.Kind.GRASS,
	456: PokeType.Kind.WATER, 422: PokeType.Kind.WATER, 418: PokeType.Kind.WATER, 417: PokeType.Kind.ELECTRIC, 420: PokeType.Kind.GRASS, 436: PokeType.Kind.PSYCHIC,
	535: PokeType.Kind.WATER, 592: PokeType.Kind.WATER, 607: PokeType.Kind.FIRE, 577: PokeType.Kind.PSYCHIC, 587: PokeType.Kind.ELECTRIC, 599: PokeType.Kind.ELECTRIC,
	692: PokeType.Kind.WATER, 690: PokeType.Kind.POISON, 694: PokeType.Kind.ELECTRIC, 669: PokeType.Kind.FAIRY, 686: PokeType.Kind.PSYCHIC, 704: PokeType.Kind.DRAGON,
	741: PokeType.Kind.FLYING, 777: PokeType.Kind.ELECTRIC, 747: PokeType.Kind.POISON, 751: PokeType.Kind.WATER, 753: PokeType.Kind.GRASS, 779: PokeType.Kind.WATER,
	833: PokeType.Kind.WATER, 871: PokeType.Kind.ELECTRIC, 850: PokeType.Kind.FIRE, 856: PokeType.Kind.PSYCHIC, 877: PokeType.Kind.ELECTRIC, 872: PokeType.Kind.ICE,
	921: PokeType.Kind.ELECTRIC, 938: PokeType.Kind.ELECTRIC, 940: PokeType.Kind.ELECTRIC, 951: PokeType.Kind.GRASS, 955: PokeType.Kind.PSYCHIC, 917: PokeType.Kind.BUG,
}
const _THROWERS: Dictionary[int, PokeType.Kind] = {
	74: PokeType.Kind.ROCK, 104: PokeType.Kind.GROUND, 102: PokeType.Kind.GRASS,
	225: PokeType.Kind.ICE, 246: PokeType.Kind.ROCK, 213: PokeType.Kind.ROCK, 191: PokeType.Kind.GRASS,
	299: PokeType.Kind.ROCK, 304: PokeType.Kind.ROCK, 361: PokeType.Kind.ICE,
	438: PokeType.Kind.ROCK, 459: PokeType.Kind.ICE, 449: PokeType.Kind.GROUND,
	524: PokeType.Kind.ROCK, 532: PokeType.Kind.ROCK, 511: PokeType.Kind.GRASS, 582: PokeType.Kind.ICE,
	703: PokeType.Kind.ROCK, 710: PokeType.Kind.GRASS, 712: PokeType.Kind.ICE,
	744: PokeType.Kind.ROCK, 766: PokeType.Kind.FIGHTING, 774: PokeType.Kind.ROCK,
	837: PokeType.Kind.ROCK, 874: PokeType.Kind.ROCK, 875: PokeType.Kind.ICE,
	932: PokeType.Kind.ROCK, 950: PokeType.Kind.ROCK, 962: PokeType.Kind.ROCK, 928: PokeType.Kind.GRASS,
}
const _CLOUDS: Dictionary[int, PokeType.Kind] = {
	109: PokeType.Kind.POISON, 88: PokeType.Kind.POISON, 43: PokeType.Kind.POISON,
	218: PokeType.Kind.FIRE, 187: PokeType.Kind.GRASS,
	316: PokeType.Kind.POISON, 324: PokeType.Kind.FIRE, 285: PokeType.Kind.GRASS,
	434: PokeType.Kind.POISON, 453: PokeType.Kind.POISON, 425: PokeType.Kind.GHOST,
	568: PokeType.Kind.POISON, 590: PokeType.Kind.POISON, 543: PokeType.Kind.POISON,
	682: PokeType.Kind.FAIRY,
	755: PokeType.Kind.GRASS, 757: PokeType.Kind.POISON, 764: PokeType.Kind.FAIRY,
	848: PokeType.Kind.POISON, 854: PokeType.Kind.GHOST,
	965: PokeType.Kind.POISON, 969: PokeType.Kind.POISON,
}

static var _known: Dictionary[int, int] = {} # number: listed number of its family, 0 if there is none


## First stages that do it, in the order of the Pokédex.
static func families(kind: Kind) -> Array[int]:
	var found: Array[int] = _table(kind).keys()
	found.sort()
	return found


static func kind_of(number: int) -> Kind:
	var family: int = _family(number)
	for kind: Kind in [Kind.SHOOTER, Kind.THROWER, Kind.CLOUD] as Array[Kind]:
		if _table(kind).has(family):
			return kind
	return Kind.NONE


## The type of what flies or stays. Only for who does any of it.
static func type_of(number: int) -> PokeType.Kind:
	return _table(kind_of(number))[_family(number)]


static func _table(kind: Kind) -> Dictionary[int, PokeType.Kind]:
	return _SHOOTERS if kind == Kind.SHOOTER else _THROWERS if kind == Kind.THROWER else _CLOUDS


## Goes back from stage to stage until one of them is listed.
static func _family(number: int) -> int:
	if not _known.has(number):
		var one: int = number
		while one > 0 and not (_SHOOTERS.has(one) or _THROWERS.has(one) or _CLOUDS.has(one)):
			one = SpeciesBook.record(one).evolves_from
		_known[number] = one
	return _known[number]
