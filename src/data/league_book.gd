class_name LeagueBook
extends RefCounted
## The Elite Four of each generation and the champion behind them. Galar has none, there the strongest ones of the champion cup wait.


class Member:
	extends RefCounted
	var generation: int
	var type: PokeType.Kind
	## National number of the Pokémon.
	var species: int
	var is_champion: bool = false
	var title: String:
		get:
			return _english if Say.is_english else _german

	var _german: String
	var _english: String

	func _init(data: Array, champion: bool) -> void:
		generation = data[0]
		_german = data[1]
		_english = data[2]
		type = PokeType.Kind[data[3] as String]
		species = data[4]
		is_champion = champion


const EACH: int = 5 # the champion is the last one

## Generation, German name, English name, type, national number.
const _DATA: Array[Array] = [
	[1, "Lorelei", "Lorelei", "ICE", 131],
	[1, "Bruno", "Bruno", "FIGHTING", 68],
	[1, "Agathe", "Agatha", "GHOST", 94],
	[1, "Siegfried", "Lance", "DRAGON", 149],
	[1, "Blau", "Blue", "WATER", 9],
	[2, "Willi", "Will", "PSYCHIC", 178],
	[2, "Koga", "Koga", "POISON", 169],
	[2, "Bruno", "Bruno", "FIGHTING", 68],
	[2, "Melanie", "Karen", "DARK", 229],
	[2, "Siegfried", "Lance", "DRAGON", 149],
	[3, "Ulrich", "Sidney", "DARK", 359],
	[3, "Antonia", "Phoebe", "GHOST", 356],
	[3, "Frosina", "Glacia", "ICE", 365],
	[3, "Dragan", "Drake", "DRAGON", 373],
	[3, "Troy", "Steven", "STEEL", 376],
	[4, "Herbaro", "Aaron", "POISON", 452],
	[4, "Teresa", "Bertha", "GROUND", 464],
	[4, "Ignaz", "Flint", "FIRE", 467],
	[4, "Lucian", "Lucian", "PSYCHIC", 437],
	[4, "Cynthia", "Cynthia", "DRAGON", 445],
	[5, "Anissa", "Shauntal", "GHOST", 609],
	[5, "Astor", "Grimsley", "DARK", 625],
	[5, "Kattlea", "Caitlin", "PSYCHIC", 376],
	[5, "Eugen", "Marshal", "FIGHTING", 534],
	[5, "Lauro", "Alder", "BUG", 637],
	[6, "Pachira", "Malva", "FIRE", 663],
	[6, "Narcisse", "Siebold", "WATER", 689],
	[6, "Thymelot", "Wikstrom", "STEEL", 681],
	[6, "Dracena", "Drasna", "DRAGON", 715],
	[6, "Diantha", "Diantha", "FAIRY", 282],
	[7, "Hala", "Hala", "FIGHTING", 740],
	[7, "Mayla", "Olivia", "ROCK", 745],
	[7, "Lola", "Acerola", "GHOST", 770],
	[7, "Kahili", "Kahili", "FLYING", 733],
	[7, "Professor Kukui", "Professor Kukui", "FIRE", 727],
	[8, "Mary", "Marnie", "DARK", 861],
	[8, "Betys", "Bede", "FAIRY", 858],
	[8, "Hop", "Hop", "NORMAL", 832],
	[8, "Roy", "Raihan", "DRAGON", 884],
	[8, "Delion", "Leon", "FIRE", 6],
	[9, "Cay", "Rika", "GROUND", 980],
	[9, "Poppy", "Poppy", "STEEL", 959],
	[9, "Aoki", "Larry", "FLYING", 973],
	[9, "Sinius", "Hassel", "DRAGON", 998],
	[9, "Sagaria", "Geeta", "ROCK", 970],
]

static var _all: Array[Member] = []


## In the order in which they fight.
static func of(generation: int) -> Array[Member]:
	if _all.is_empty():
		for i: int in _DATA.size():
			_all.append(Member.new(_DATA[i], i % EACH == EACH - 1))
	return _all.filter(func(member: Member) -> bool: return member.generation == generation)


static func champion(generation: int) -> Member:
	return of(generation)[-1]
