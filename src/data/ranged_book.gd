class_name RangedBook
extends RefCounted
## Which wild Pokémon do more than walk up to the leader, how they do it and with which type. Chosen by hand after the attacks they learn early in the
## games. Whole families: only the first stages are listed.

## Shooters keep their distance and shoot straight ahead. Throwers throw in an arc at the place where the leader stands. Clouds stay
## for a moment where one of them was beaten. Chargers show a lane and rush along it.
enum Kind { NONE, SHOOTER, THROWER, CLOUD, CHARGER }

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
const _CHARGERS: Dictionary[int, PokeType.Kind] = {
	19: PokeType.Kind.NORMAL, 56: PokeType.Kind.FIGHTING, 58: PokeType.Kind.FIRE, 77: PokeType.Kind.FIRE, 84: PokeType.Kind.NORMAL, 111: PokeType.Kind.GROUND, 128: PokeType.Kind.NORMAL,
	203: PokeType.Kind.NORMAL, 209: PokeType.Kind.FAIRY, 214: PokeType.Kind.BUG, 220: PokeType.Kind.ICE, 231: PokeType.Kind.GROUND, 234: PokeType.Kind.NORMAL, 241: PokeType.Kind.NORMAL,
	261: PokeType.Kind.DARK, 263: PokeType.Kind.NORMAL, 296: PokeType.Kind.FIGHTING, 318: PokeType.Kind.WATER, 335: PokeType.Kind.NORMAL, 371: PokeType.Kind.DRAGON,
	399: PokeType.Kind.NORMAL, 403: PokeType.Kind.ELECTRIC, 408: PokeType.Kind.ROCK, 443: PokeType.Kind.DRAGON,
	506: PokeType.Kind.NORMAL, 522: PokeType.Kind.ELECTRIC, 529: PokeType.Kind.GROUND, 551: PokeType.Kind.DARK, 588: PokeType.Kind.BUG, 610: PokeType.Kind.DRAGON, 626: PokeType.Kind.NORMAL,
	659: PokeType.Kind.NORMAL, 667: PokeType.Kind.FIRE, 672: PokeType.Kind.GRASS, 696: PokeType.Kind.ROCK,
	734: PokeType.Kind.NORMAL, 739: PokeType.Kind.FIGHTING, 749: PokeType.Kind.GROUND, 759: PokeType.Kind.FIGHTING,
	819: PokeType.Kind.NORMAL, 831: PokeType.Kind.NORMAL, 870: PokeType.Kind.FIGHTING, 878: PokeType.Kind.STEEL,
	915: PokeType.Kind.NORMAL, 942: PokeType.Kind.DARK, 967: PokeType.Kind.DRAGON, 968: PokeType.Kind.STEEL, 974: PokeType.Kind.ICE, 996: PokeType.Kind.ICE,
}

static var _known: Dictionary[int, int] = {} # number: listed number of its family, 0 if there is none


## First stages that do it, in the order of the Pokédex.
static func families(kind: Kind) -> Array[int]:
	var found: Array[int] = _table(kind).keys()
	found.sort()
	return found


static func kind_of(number: int) -> Kind:
	var family: int = _family(number)
	for kind: Kind in [Kind.SHOOTER, Kind.THROWER, Kind.CLOUD, Kind.CHARGER] as Array[Kind]:
		if _table(kind).has(family):
			return kind
	return Kind.NONE


## The type of what flies, stays or rushes. Only for who does any of it.
static func type_of(number: int) -> PokeType.Kind:
	return _table(kind_of(number))[_family(number)]


static func _table(kind: Kind) -> Dictionary[int, PokeType.Kind]:
	match kind:
		Kind.SHOOTER:
			return _SHOOTERS
		Kind.THROWER:
			return _THROWERS
		Kind.CLOUD:
			return _CLOUDS
	return _CHARGERS


## Goes back from stage to stage until one of them is listed.
static func _family(number: int) -> int:
	if not _known.has(number):
		var one: int = number
		while one > 0 and not (_SHOOTERS.has(one) or _THROWERS.has(one) or _CLOUDS.has(one) or _CHARGERS.has(one)):
			one = SpeciesBook.record(one).evolves_from
		_known[number] = one
	return _known[number]
