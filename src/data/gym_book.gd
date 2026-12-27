class_name GymBook
extends RefCounted
## The gym leaders: eight of each generation, in Alola captains and a kahuna. Each waits as a boss with one Pokémon in an arena of
## its type until its badge is won.


class Gym:
	extends RefCounted
	## Generation and place: 11 is the first one of the first generation. It is saved, so it never changes.
	var id: int
	var generation: int
	var type: PokeType.Kind
	## National number of its Pokémon.
	var species: int
	var title: String:
		get:
			return _english if Say.is_english else _german

	var _german: String
	var _english: String

	func _init(data: Array, place: int) -> void:
		generation = data[0]
		id = generation * 10 + place
		_german = data[1]
		_english = data[2]
		type = PokeType.Kind[data[3] as String]
		species = data[4]


## Generation, German name, English name, type, national number.
const _DATA: Array[Array] = [
	[1, "Rocko", "Brock", "ROCK", 95],
	[1, "Misty", "Misty", "WATER", 121],
	[1, "Major Bob", "Lt. Surge", "ELECTRIC", 26],
	[1, "Erika", "Erika", "GRASS", 45],
	[1, "Koga", "Koga", "POISON", 110],
	[1, "Sabrina", "Sabrina", "PSYCHIC", 65],
	[1, "Pyro", "Blaine", "FIRE", 59],
	[1, "Giovanni", "Giovanni", "GROUND", 112],
	[2, "Falk", "Falkner", "FLYING", 18],
	[2, "Kai", "Bugsy", "BUG", 123],
	[2, "Bianka", "Whitney", "NORMAL", 241],
	[2, "Jens", "Morty", "GHOST", 94],
	[2, "Hartwig", "Chuck", "FIGHTING", 62],
	[2, "Jasmin", "Jasmine", "STEEL", 208],
	[2, "Norbert", "Pryce", "ICE", 221],
	[2, "Sandra", "Clair", "DRAGON", 230],
	[3, "Felizia", "Roxanne", "ROCK", 299],
	[3, "Kamillo", "Brawly", "FIGHTING", 297],
	[3, "Walter", "Wattson", "ELECTRIC", 310],
	[3, "Flavia", "Flannery", "FIRE", 324],
	[3, "Norman", "Norman", "NORMAL", 289],
	[3, "Wibke", "Winona", "FLYING", 334],
	[3, "Ben und Svenja", "Tate and Liza", "PSYCHIC", 337],
	[3, "Wassili", "Wallace", "WATER", 350],
	[4, "Veit", "Roark", "ROCK", 409],
	[4, "Silvana", "Gardenia", "GRASS", 407],
	[4, "Hilda", "Maylene", "FIGHTING", 448],
	[4, "Marinus", "Crasher Wake", "WATER", 419],
	[4, "Lamina", "Fantina", "GHOST", 429],
	[4, "Adam", "Byron", "STEEL", 411],
	[4, "Frida", "Candice", "ICE", 460],
	[4, "Volkner", "Volkner", "ELECTRIC", 466],
	[5, "Benny", "Cilan", "GRASS", 512],
	[5, "Aloe", "Lenora", "NORMAL", 505],
	[5, "Artie", "Burgh", "BUG", 542],
	[5, "Kamilla", "Elesa", "ELECTRIC", 523],
	[5, "Turner", "Clay", "GROUND", 530],
	[5, "Géraldine", "Skyla", "FLYING", 581],
	[5, "Sandro", "Brycen", "ICE", 615],
	[5, "Lysander", "Drayden", "DRAGON", 612],
	[6, "Viola", "Viola", "BUG", 666],
	[6, "Lino", "Grant", "ROCK", 699],
	[6, "Connie", "Korrina", "FIGHTING", 701],
	[6, "Amaro", "Ramos", "GRASS", 673],
	[6, "Citro", "Clemont", "ELECTRIC", 695],
	[6, "Valerie", "Valerie", "FAIRY", 700],
	[6, "Astrid", "Olympia", "PSYCHIC", 678],
	[6, "Galantho", "Wulfric", "ICE", 713],
	[7, "Elima", "Ilima", "NORMAL", 735],
	[7, "Tracy", "Lana", "WATER", 752],
	[7, "Kiawe", "Kiawe", "FIRE", 776],
	[7, "Maho", "Mallow", "GRASS", 763],
	[7, "Chrys", "Sophocles", "ELECTRIC", 777],
	[7, "Lola", "Acerola", "GHOST", 778],
	[7, "Matsurika", "Mina", "FAIRY", 743],
	[7, "Hapu'u", "Hapu", "GROUND", 750],
	[8, "Yarro", "Milo", "GRASS", 830],
	[8, "Kate", "Nessa", "WATER", 834],
	[8, "Kabu", "Kabu", "FIRE", 851],
	[8, "Saida", "Bea", "FIGHTING", 853],
	[8, "Papella", "Opal", "FAIRY", 869],
	[8, "Mac", "Gordie", "ROCK", 839],
	[8, "Nezz", "Piers", "DARK", 862],
	[8, "Roy", "Raihan", "DRAGON", 884],
	[9, "Ronah", "Katy", "BUG", 918],
	[9, "Colzo", "Brassius", "GRASS", 930],
	[9, "Enigmara", "Iono", "ELECTRIC", 939],
	[9, "Kombu", "Kofu", "WATER", 976],
	[9, "Aoki", "Larry", "NORMAL", 982],
	[9, "Etta", "Ryme", "GHOST", 972],
	[9, "Tulia", "Tulip", "PSYCHIC", 956],
	[9, "Grusha", "Grusha", "ICE", 975],
]

const EACH: int = 8 # in a generation

static var _all: Array[Gym] = []


static func all() -> Array[Gym]:
	if _all.is_empty():
		for i: int in _DATA.size():
			_all.append(Gym.new(_DATA[i], i % EACH + 1))
	return _all


static func of(generation: int) -> Array[Gym]:
	return all().filter(func(gym: Gym) -> bool: return gym.generation == generation)


## Null if there is none with this number.
static func find(id: int) -> Gym:
	for gym: Gym in all():
		if gym.id == id:
			return gym
	return null


## The earliest one of this type whose badge is still missing, null if there is none.
static func next(type: PokeType.Kind, up_to_generation: int, badges: Array[int]) -> Gym:
	for gym: Gym in all():
		if gym.type == type and gym.generation <= up_to_generation and not gym.id in badges:
			return gym
	return null
