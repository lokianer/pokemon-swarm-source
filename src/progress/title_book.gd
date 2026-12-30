class_name TitleBook
extends RefCounted
## Titles for what the player has achieved. They follow from the numbers of the profile, so nothing about them is saved but the chosen one.

const TYPE_GOAL: int = 20
## Title, what is counted, and how many are needed.
const TITLES: Dictionary[StringName, Array] = {
	&"shiny": ["Shiny-Jäger", "Schillernde Pokémon", 10],
	&"legends": ["Legendenjäger", "Legendäre Pokémon", 10],
	&"collector": ["Sammler", "Gefangene Pokémon", 151],
	&"everybody": ["Pokédex-Meister", "Gefangene Pokémon", 1025],
	&"badges": ["Ordensträger", "Orden", 8],
	&"champion": ["Champ", "Siege gegen die Top Vier", 1],
	&"elite": ["Elitetrainer", "Sieg auf Schwierigkeit Meister", 1],
	&"mastered": ["Perfektionist", "Gemeisterte Pokémon", 10],
	&"bosses": ["Bossjäger", "Besiegte Bosse", 100],
	&"defeated": ["Schwarmjäger", "Besiegte Pokémon", 100000],
	&"quick": ["Blitztrainer", "Boss in 10 Sekunden besiegt", 1],
	&"level": ["Veteran", "Höchstes Level", 100],
	&"long": ["Marathonläufer", "Minuten in einer Runde", 60],
	&"rounds": ["Stammgast", "Gespielte Runden", 100],
	&"eggs": ["Züchter", "Ausgebrütete Eier", 50],
	&"coins": ["Großverdiener", "Verdiente Münzen", 10000],
}
## For so many caught ones of a type.
const TYPES: Dictionary[PokeType.Kind, String] = {
	PokeType.Kind.NORMAL: "Normalmeister", PokeType.Kind.FIRE: "Feuermeister", PokeType.Kind.WATER: "Wassermeister", PokeType.Kind.GRASS: "Pflanzenmeister",
	PokeType.Kind.ELECTRIC: "Elektromeister", PokeType.Kind.ICE: "Eismeister", PokeType.Kind.FIGHTING: "Kampfmeister", PokeType.Kind.POISON: "Giftmeister",
	PokeType.Kind.GROUND: "Bodenmeister", PokeType.Kind.FLYING: "Flugmeister", PokeType.Kind.PSYCHIC: "Psychomeister", PokeType.Kind.BUG: "Käfermeister",
	PokeType.Kind.ROCK: "Gesteinsmeister", PokeType.Kind.GHOST: "Geistermeister", PokeType.Kind.DRAGON: "Drachenmeister", PokeType.Kind.DARK: "Unlichtmeister",
	PokeType.Kind.STEEL: "Stahlmeister", PokeType.Kind.FAIRY: "Feenmeister",
}
const _TYPE: String = "type_"


static func all() -> Array[StringName]:
	var found: Array[StringName] = TITLES.keys()
	for type: PokeType.Kind in TYPES:
		found.append(StringName(_TYPE + str(type)))
	return found


## The type of "Drachenmeister" and the like, -1 for the others.
static func type_of(id: StringName) -> int:
	var number: String = String(id).trim_prefix(_TYPE)
	return int(number) if String(id).begins_with(_TYPE) and number.is_valid_int() and TYPES.has(int(number) as PokeType.Kind) else -1


static func has(id: StringName) -> bool:
	return TITLES.has(id) or type_of(id) >= 0


static func text(id: StringName) -> String:
	return Say.text(TITLES[id][0] as String if TITLES.has(id) else TYPES[type_of(id) as PokeType.Kind])


## What is counted for it.
static func task(id: StringName) -> String:
	return Say.text(TITLES[id][1] as String) if TITLES.has(id) else Say.text("Gefangen vom Typ %s") % PokeType.title(type_of(id) as PokeType.Kind)


static func goal(id: StringName) -> int:
	return TITLES[id][2] if TITLES.has(id) else TYPE_GOAL


static func is_earned(id: StringName, profile: Profile) -> bool:
	return has(id) and count(id, profile) >= goal(id)


## How far the player is, never more than the goal.
static func count(id: StringName, profile: Profile) -> int:
	return clampi(_count(id, profile), 0, goal(id))


static func _count(id: StringName, profile: Profile) -> int:
	var numbers: PlayerNumbers = profile.numbers
	match id:
		&"shiny": return numbers.shinies
		&"legends": return numbers.legends
		&"collector", &"everybody": return profile.owned().size()
		&"badges": return profile.badges().size()
		&"champion": return numbers.hall.size()
		&"elite": return int(numbers.best_grade >= RoundMode.GRADES.size() - 1)
		&"mastered": return profile.owned().filter(profile.is_mastered).size()
		&"bosses": return numbers.bosses
		&"defeated": return numbers.defeated
		&"quick": return int(numbers.fastest_boss.value > 0 and numbers.fastest_boss.value <= 10)
		&"level": return numbers.highest_level.value
		&"long": return floori(numbers.longest_round.value / 60.0)
		&"rounds": return numbers.rounds
		&"eggs": return numbers.eggs
		&"coins": return profile.purse.earned
	var type: int = type_of(id)
	return profile.owned().filter(func(number: int) -> bool: return type in SpeciesBook.record(number).types).size()
