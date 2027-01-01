class_name TitleBook
extends RefCounted
## Titles for what the player has achieved. They follow from the numbers of the profile, so nothing about them is saved but the chosen one.

const TYPE_GOAL: int = 20
## Title, what is counted, and how many are needed.
const TITLES: Dictionary[StringName, Array] = {
	# the collection
	&"collector": ["Sammler", "Gefangene Pokémon", 151],
	&"half": ["Pokémon-Forscher", "Gefangene Pokémon", 500],
	&"everybody": ["Pokédex-Meister", "Gefangene Pokémon", 1025],
	&"region_1": ["Kanto-Kenner", "Pokémon aus Kanto", 151],
	&"region_2": ["Johto-Kenner", "Pokémon aus Johto", 100],
	&"region_3": ["Hoenn-Kenner", "Pokémon aus Hoenn", 135],
	&"region_4": ["Sinnoh-Kenner", "Pokémon aus Sinnoh", 107],
	&"region_5": ["Einall-Kenner", "Pokémon aus Einall", 156],
	&"region_6": ["Kalos-Kenner", "Pokémon aus Kalos", 72],
	&"region_7": ["Alola-Kenner", "Pokémon aus Alola", 88],
	&"region_8": ["Galar-Kenner", "Pokémon aus Galar", 96],
	&"region_9": ["Paldea-Kenner", "Pokémon aus Paldea", 120],
	&"regional": ["Globetrotter", "Gefangene Regionalformen", 20],
	&"shiny": ["Shiny-Jäger", "Schillernde Pokémon", 10],
	&"many_shinies": ["Farbenjäger", "Schillernde Pokémon", 50],
	&"rainbow": ["Regenbogenjäger", "Schillernde Pokémon", 100],
	&"legends": ["Legendenjäger", "Legendäre Pokémon", 10],
	&"many_legends": ["Mythenkenner", "Legendäre Pokémon", 40],
	&"eggs": ["Züchter", "Ausgebrütete Eier", 50],
	&"many_eggs": ["Brutmeister", "Ausgebrütete Eier", 250],
	&"most_eggs": ["Eiersammler", "Ausgebrütete Eier", 500],
	&"evolutions": ["Evolutionsforscher", "Entwickelte Pokémon", 100],
	# rounds
	&"first_win": ["Aufsteiger", "Gewonnene Runden", 1],
	&"wins": ["Siegertyp", "Gewonnene Runden", 50],
	&"many_wins": ["Seriensieger", "Gewonnene Runden", 200],
	&"rounds": ["Stammgast", "Gespielte Runden", 100],
	&"many_rounds": ["Urgestein", "Gespielte Runden", 500],
	&"unending": ["Unermüdlich", "Gespielte Runden", 1000],
	&"hours": ["Dauerbrenner", "Gespielte Stunden", 100],
	&"many_hours": ["Zeitlos", "Gespielte Stunden", 500],
	&"long": ["Marathonläufer", "Minuten in einer Runde", 60],
	&"two_hours": ["Nachteule", "Minuten in einer Runde", 120],
	&"level": ["Veteran", "Höchstes Level", 100],
	&"beyond": ["Gipfelstürmer", "Höchstes Level", 150],
	&"elite": ["Elitetrainer", "Sieg auf Schwierigkeit Meister", 1],
	# fights
	&"defeated": ["Schwarmjäger", "Besiegte Pokémon", 100000],
	&"million": ["Schwarmbrecher", "Besiegte Pokémon", 1000000],
	&"one_round": ["Schwarmschreck", "Besiegte Pokémon in einer Runde", 5000],
	&"bosses": ["Bossjäger", "Besiegte Bosse", 100],
	&"many_bosses": ["Bossbezwinger", "Besiegte Bosse", 1000],
	&"most_bosses": ["Bossalbtraum", "Besiegte Bosse", 5000],
	&"boss_row": ["Unaufhaltsam", "Bosse in einer Runde", 6],
	&"quick": ["Blitztrainer", "Boss in 10 Sekunden besiegt", 1],
	&"badges": ["Ordensträger", "Orden", 8],
	&"all_badges": ["Arenaschreck", "Orden", 72],
	&"champion": ["Champ", "Siege gegen die Top Vier", 1],
	&"league": ["Ligalegende", "Siege gegen die Top Vier", 25],
	&"rival": ["Erzrivale", "Siege gegen den Rivalen", 25],
	# what grows with time
	&"mastered": ["Perfektionist", "Gemeisterte Pokémon", 10],
	&"more_mastered": ["Goldsammler", "Gemeisterte Pokémon", 50],
	&"all_mastered": ["Vollender", "Gemeisterte Pokémon", 151],
	&"prestige": ["Sternenträger", "Sterne durch Prestige", 1],
	&"stars": ["Sternensammler", "Sterne durch Prestige", 25],
	&"many_stars": ["Sternenfänger", "Sterne durch Prestige", 100],
	&"galaxy": ["Galaxiewanderer", "Sterne durch Prestige", 500],
	&"ten_stars": ["Goldglanz", "Sterne eines Pokémon", 10],
	&"fifty_stars": ["Himmelsstürmer", "Sterne eines Pokémon", 50],
	&"most_stars": ["Lebende Legende", "Sterne eines Pokémon", 100],
	&"bronze": ["Attackenschüler", "Attacken mit Bronze", 5],
	&"more_bronze": ["Attackensammler", "Attacken mit Bronze", 25],
	&"silver": ["Attackenkünstler", "Attacken mit Silber", 5],
	&"more_silver": ["Farbkünstler", "Attacken mit Silber", 25],
	&"gold": ["Attackenmeister", "Attacken mit Gold", 3],
	&"more_gold": ["Attackenlegende", "Attacken mit Gold", 10],
	&"one_move": ["Spezialist", "Schaden mit einer Attacke", 50000000],
	&"damage": ["Naturgewalt", "Schaden mit allen Attacken", 100000000],
	# everything else
	&"friends": ["Bester Freund", "Pokémon mit Freundschaft 5", 10],
	&"leaders": ["Teamspieler", "Pokémon als Anführer gespielt", 50],
	&"many_leaders": ["Alleskönner", "Pokémon als Anführer gespielt", 150],
	&"nicknames": ["Namensgeber", "Pokémon mit Spitznamen", 10],
	&"nest": ["Nestbauer", "Level für das Nest", 10000],
	&"coins": ["Großverdiener", "Verdiente Münzen", 10000],
	&"many_coins": ["Münzmagnat", "Verdiente Münzen", 100000],
	&"rich": ["Goldesel", "Verdiente Münzen", 500000],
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
const _REGION: String = "region_"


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
		&"shiny", &"many_shinies", &"rainbow": return numbers.shinies
		&"legends", &"many_legends": return numbers.legends
		&"collector", &"half", &"everybody": return profile.owned().size()
		&"badges", &"all_badges": return profile.badges().size()
		&"champion", &"league": return numbers.hall.filter(func(win: HallEntry) -> bool: return not win.is_finale()).size()
		&"elite": return int(numbers.best_grade >= RoundMode.GRADES.size() - 1)
		&"mastered", &"more_mastered", &"all_mastered": return profile.owned().filter(func(number: int) -> bool: return profile.is_mastered(number) or profile.entry(number).stars > 0).size()
		&"bosses", &"many_bosses", &"most_bosses": return numbers.bosses
		&"defeated", &"million": return numbers.defeated
		&"quick": return int(numbers.fastest_boss.value > 0 and numbers.fastest_boss.value <= 10)
		&"level", &"beyond": return numbers.highest_level.value
		&"long", &"two_hours": return floori(numbers.longest_round.value / 60.0)
		&"rounds", &"many_rounds", &"unending": return numbers.rounds
		&"eggs", &"many_eggs", &"most_eggs": return numbers.eggs
		&"coins", &"many_coins", &"rich": return profile.purse.earned
		&"first_win", &"wins", &"many_wins": return numbers.wins
		&"rival": return profile.rival_wins()
		&"boss_row": return numbers.most_bosses.value
		&"hours", &"many_hours": return floori(numbers.seconds / 3600.0)
		&"evolutions": return numbers.evolutions
		&"nest": return numbers.levels
		&"friends": return profile.owned().filter(func(number: int) -> bool: return profile.entry(number).hearts() >= 5).size()
		&"bronze", &"more_bronze": return profile.moves_with(MoveMastery.Rank.BRONZE)
		&"silver", &"more_silver": return profile.moves_with(MoveMastery.Rank.SILVER)
		&"gold", &"more_gold": return profile.moves_with(MoveMastery.Rank.GOLD)
		&"prestige", &"stars", &"many_stars", &"galaxy": return profile.stars()
		&"ten_stars", &"fifty_stars", &"most_stars": return profile.owned().reduce(func(most: int, number: int) -> int: return maxi(most, profile.entry(number).stars), 0)
		&"damage": return int(numbers.damage_by_move.values().reduce(func(sum: float, damage: float) -> float: return sum + damage, 0.0) as float)
		&"one_move": return int(numbers.damage_by_move.values().reduce(func(most: float, damage: float) -> float: return maxf(most, damage), 0.0) as float)
		&"one_round": return numbers.most_defeated.value
		&"nicknames": return profile.owned().filter(func(number: int) -> bool: return profile.entry(number).nickname != "").size()
		&"leaders", &"many_leaders": return profile.owned().filter(func(number: int) -> bool: return profile.entry(number).rounds > 0).size()
		&"regional": return profile.owned_in(SpeciesBook.REGIONAL)
	if String(id).begins_with(_REGION):
		return profile.owned_in(int(String(id).trim_prefix(_REGION)))
	var type: int = type_of(id)
	return profile.owned().filter(func(number: int) -> bool: return type in SpeciesBook.record(number).types).size()
