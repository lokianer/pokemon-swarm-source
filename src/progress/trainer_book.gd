class_name TrainerBook
extends RefCounted
## Everything the player can choose for the own trainer: figures, colours, and things to wear. Most of it costs coins.
## The pictures are drawn by tools/draw_trainer.py.

enum Part { FIGURE, SKIN, STYLE, HAIR, CLOTHES, PANTS, HEAD, FACE, NECK, BACK, HAND }

const PART_TITLES: Array[String] = ["FIGUR", "HAUT", "FRISUR", "HAARFARBE", "KLEIDUNG", "HOSE", "KOPF", "GESICHT", "HALS", "RÜCKEN", "HAND"]
## The names of the parts in the save file.
const KEYS: Array[String] = ["figure", "skin", "style", "hair", "clothes", "pants", "head", "face", "neck", "back", "hand"]
## The choice for wearing nothing there, and for the colours the figure was drawn with.
const NONE: StringName = &"none"
const OWN: StringName = &"own"

## Titles, prices, and the line in which their eyes are: things are drawn for line 20. The first figure is for nothing if it is a
## plain one, see TrainerLook.price(). Those with a name of their own are for saving up.
const PLAIN_PRICE: int = 500
const FIGURES: Dictionary[StringName, Array] = {
	&"boy": ["Junge", 500, 21],
	&"lass": ["Mädchen", 500, 21],
	&"youngster": ["Knirps", 500, 21],
	&"girl_1": ["Göre", 500, 21],
	&"cooltrainer_m": ["Ass-Trainer", 500, 20],
	&"cooltrainer_f": ["Ass-Trainerin", 500, 20],
	&"rocker": ["Rocker", 500, 19],
	&"beauty": ["Schönheit", 500, 20],
	&"school_kid_m": ["Schüler", 500, 21],
	&"girl_3": ["Schülerin", 500, 20],
	&"black_belt": ["Schwarzgurt", 500, 20],
	&"crush_girl": ["Kämpferin", 500, 20],
	&"psychic_m": ["Psycho", 500, 21],
	&"hex_maniac": ["Hexe", 500, 20],
	&"camper": ["Camper", 500, 21],
	&"picnicker": ["Pfadfinderin", 500, 21],
	&"man": ["Mann", 500, 20],
	&"woman_2": ["Frau", 500, 20],
	&"bug_catcher": ["Käfersammler", 500, 21],
	&"hiker": ["Wanderer", 500, 20],
	&"fisher": ["Angler", 500, 20],
	&"sailor": ["Matrose", 500, 20],
	&"chef": ["Koch", 500, 20],
	&"scientist": ["Forscher", 500, 20],
	&"maniac": ["Pokémaniac", 500, 20],
	&"channeler": ["Medium", 500, 20],
	&"rich_boy": ["Schnösel", 500, 20],
	&"gentleman": ["Gentleman", 500, 20],
	&"policeman": ["Polizist", 500, 20],
	&"captain": ["Kapitän", 500, 20],
	&"nurse": ["Schwester", 500, 20],
	&"clerk": ["Verkäufer", 500, 20],
	&"worker_m": ["Arbeiter", 500, 20],
	&"reporter_m": ["Reporter", 500, 20],
	&"reporter_f": ["Reporterin", 500, 20],
	&"cameraman": ["Kameramann", 500, 20],
	&"pokefan_m": ["Pokéfan", 500, 20],
	&"pokefan_f": ["Pokéfan 2", 500, 20],
	&"running_triathlete_f": ["Läuferin", 500, 20],
	&"unused_woman": ["Dame", 500, 20],
	&"gym_guy": ["Arena-Berater", 500, 20],
	&"expert_m": ["Experte", 500, 20],
	&"old_man_2": ["Opa", 500, 20],
	&"old_woman": ["Oma", 500, 20],
	&"rocket_m": ["Rocket-Rüpel", 1500, 20],
	&"rocket_f": ["Rocket-Rüpel 2", 1500, 20],
	&"misty": ["Misty", 8000, 20],
	&"brock": ["Rocko", 8000, 20],
	&"lt_surge": ["Major Bob", 8000, 20],
	&"erika": ["Erika", 8000, 20],
	&"koga": ["Koga", 8000, 20],
	&"sabrina": ["Sabrina", 8000, 20],
	&"blaine": ["Pyro", 8000, 20],
	&"bill": ["Bill", 8000, 20],
	&"daisy": ["Daisy", 8000, 20],
	&"bruno": ["Bruno", 12000, 20],
	&"agatha": ["Agathe", 12000, 20],
	&"lance": ["Siegfried", 20000, 20],
	&"rs_brendan": ["Brix", 10000, 19],
	&"rs_may": ["Maike", 10000, 20],
	&"blue": ["Blau", 15000, 20],
	&"prof_oak": ["Professor Eich", 12000, 20],
	&"lorelei": ["Lorelei", 12000, 20],
	&"steven": ["Troy", 20000, 19],
	&"giovanni": ["Giovanni", 25000, 20],
}
## Figures that have something on their head already. It comes off for everything else that goes there, and then this hair is below it.
const BARE: Dictionary[StringName, Array] = {
	&"youngster": [&"style_boy", &"brown"], &"camper": [&"style_boy", &"brown"], &"picnicker": [&"style_lass", &"brown"], &"bug_catcher": [&"style_boy", &"brown"],
	&"hiker": [&"style_boy", &"brown"], &"fisher": [&"style_boy", &"brown"], &"sailor": [&"style_boy", &"grey"], &"chef": [&"style_boy", &"grey"],
	&"gentleman": [&"style_boy", &"grey"], &"policeman": [&"style_boy", &"black"], &"captain": [&"style_boy", &"white"], &"rocket_m": [&"style_boy", &"black"],
	&"rocket_f": [&"style_lass", &"red"], &"rs_brendan": [&"style_boy", &"black"], &"rs_may": [&"style_lass", &"brown"], &"worker_m": [&"style_boy", &"brown"],
	&"cameraman": [&"style_boy", &"blond"], &"nurse": [&"style_lass", &"pink"], &"running_triathlete_f": [&"style_crush_girl", &"brown"],
}
## Hair that stands up: what sits on top of a head sits so many pixels higher.
const HIGH: Dictionary[StringName, int] = {&"style_afro": 5, &"style_spikes": 2, &"style_mohawk": 3, &"style_quiff": 2, &"style_curls": 2, &"style_bun": 2, &"style_buns": 1}
## Too much hair for a hat that covers the head: it is pressed into this.
const PRESSED: Dictionary[StringName, StringName] = {&"style_afro": &"style_curls"}
## These go around the head instead of on top of it.
const AROUND: Array[StringName] = [&"headband", &"headphones", &"flower_crown"]
## Three shades, the lightest one first. Some cost coins.
const SKINS: Dictionary[StringName, Array] = {
	&"light": ["Hell", "ffe8d8", "f8ccb0", "d89880"], &"tan": ["Gebräunt", "ecb888", "d49868", "a86848"],
	&"brown": ["Braun", "c08858", "a06c40", "784828"], &"dark": ["Dunkel", "946040", "744830", "50301c"],
	&"pale": ["Blass", "fff4ec", "f4dcd0", "c8a49c"], &"olive": ["Oliv", "dcb07c", "bc8c58", "8c6038"], &"deep": ["Tiefbraun", "704838", "543228", "341c18"],
	&"skin_ghost": ["Geist", "e8e0ff", "b8a8e8", "7864b0", 1500], &"skin_alien": ["Außerirdisch", "c8f0a0", "90c868", "4c8840", 1500], &"skin_robot": ["Roboter", "e8f0f8", "a8b8c8", "606c80", 2500],
}
## Heads of others, with titles and prices.
const STYLES: Dictionary[StringName, Array] = {
	&"style_boy": ["Kurz", 0],
	&"style_lass": ["Schulterlang", 0],
	&"style_girl_1": ["Bob", 0],
	&"style_cooltrainer_m": ["Mittelscheitel", 0],
	&"style_cooltrainer_f": ["Hochgesteckt", 0],
	&"style_bald": ["Glatze", 0],
	&"style_girl_3": ["Zopf mit Haarband", 200],
	&"style_rocker": ["Topfschnitt", 200],
	&"style_psychic_m": ["Seitenscheitel", 200],
	&"style_woman_2": ["Glatt", 200],
	&"style_crush_girl": ["Pferdeschwanz", 200],
	&"style_black_belt": ["Mit Stirnband", 200],
	&"style_bill": ["Strubbel", 200],
	&"style_daisy": ["Mit Haarspange", 300],
	&"style_beauty": ["Locken", 300],
	&"style_hex_maniac": ["Lang und dunkel", 300],
	&"style_bun": ["Dutt", 300],
	&"style_buns": ["Zwei Dutts", 400],
	&"style_pigtails": ["Zwei Zöpfe", 400],
	&"style_long": ["Sehr lang", 400],
	&"style_spikes": ["Stacheln", 500],
	&"style_mohawk": ["Irokese", 600],
	&"style_afro": ["Afro", 600],
	&"style_curls": ["Kleine Locken", 400],
	&"style_side_tail": ["Seitlicher Zopf", 400],
	&"style_braid": ["Geflochtener Zopf", 400],
	&"style_quiff": ["Tolle", 500],
	&"style_misty": ["Wie Misty", 800],
	&"style_brock": ["Wie Rocko", 800],
	&"style_lt_surge": ["Wie Major Bob", 800],
	&"style_erika": ["Wie Erika", 800],
	&"style_koga": ["Wie Koga", 800],
	&"style_sabrina": ["Wie Sabrina", 800],
	&"style_blaine": ["Wie Pyro", 800],
	&"style_bruno": ["Wie Bruno", 800],
	&"style_agatha": ["Wie Agathe", 800],
	&"style_prof_oak": ["Wie Professor Eich", 800],
	&"style_giovanni": ["Wie Giovanni", 1000],
	&"style_blue": ["Wie Blau", 1000],
	&"style_steven": ["Wie Troy", 1000],
	&"style_lance": ["Wie Siegfried", 1000],
}
const HAIRS: Dictionary[StringName, Array] = {
	&"black": ["Schwarz", "606070", "383844", "1c1c28"], &"brown": ["Braun", "b07848", "805030", "482c1c"], &"blond": ["Blond", "ffe878", "e0b038", "886018"],
	&"red": ["Rot", "f08858", "c84c28", "702414"], &"white": ["Weiß", "ffffff", "ccd0dc", "787c90"], &"blue": ["Blau", "78b0f8", "3c70c8", "203c78"],
	&"green": ["Grün", "90d880", "489850", "205430"], &"pink": ["Pink", "ffb0d8", "e868a8", "883060"], &"purple": ["Lila", "b898f0", "7c58c0", "402c70"],
	&"orange": ["Orange", "ffc070", "f08828", "904410"], &"wine": ["Weinrot", "c86078", "903048", "501828"], &"mint": ["Mint", "c8f8d8", "80d0a8", "3c8068"], &"navy": ["Dunkelblau", "6078b8", "304880", "182448"],
	&"grey": ["Grau", "b0b0b8", "80808c", "484854"], &"turquoise": ["Türkis", "80e8d8", "30a8a0", "185c60"], &"hair_neon": ["Neon", "e8ff70", "a0f020", "488810", 500], &"hair_gold": ["Gold", "fff8b0", "f8c820", "a86808", 1000],
}
const CLOTHES: Dictionary[StringName, Array] = {
	&"red": ["Rot", "f87870", "d84040", "802028"], &"blue": ["Blau", "78b0f8", "3c70c8", "203c78"], &"green": ["Grün", "90d880", "489850", "205430"],
	&"yellow": ["Gelb", "ffe870", "e0b030", "886018"], &"orange": ["Orange", "ffb068", "e87828", "883c14"], &"pink": ["Pink", "ffb0d8", "e868a8", "883060"],
	&"purple": ["Lila", "b898f0", "7c58c0", "402c70"], &"black": ["Schwarz", "686878", "404050", "20202c"], &"white": ["Weiß", "ffffff", "d0d4e0", "80849c"],
	&"grey": ["Grau", "c0c4cc", "888c98", "4c505c"], &"wine": ["Weinrot", "c86078", "903048", "501828"], &"mint": ["Mint", "c8f8d8", "80d0a8", "3c8068"], &"navy": ["Dunkelblau", "6078b8", "304880", "182448"], &"beige": ["Beige", "f4e4c4", "d0b48c", "8c7050"],
	&"brown": ["Braun", "b88858", "885830", "48301c"], &"turquoise": ["Türkis", "80e8d8", "30a8a0", "185c60"], &"clothes_neon": ["Neon", "e8ff70", "a0f020", "488810", 500], &"clothes_gold": ["Gold", "fff8b0", "f8c820", "a86808", 1000],
}
## Titles and prices in coins. A usual round brings about a hundred.
const THINGS: Dictionary[Part, Dictionary] = {
	Part.HEAD: {
		&"cap_red": ["Rote Kappe", 100],
		&"cap_blue": ["Blaue Kappe", 100],
		&"cap_green": ["Grüne Kappe", 100],
		&"cap_black": ["Schwarze Kappe", 100],
		&"cap_white": ["Weiße Kappe", 100],
		&"cap_yellow": ["Gelbe Kappe", 100],
		&"cap_pink": ["Pinke Kappe", 100],
		&"cap_purple": ["Lila Kappe", 100],
		&"headband": ["Stirnband", 150],
		&"beanie": ["Blaue Mütze", 200],
		&"beanie_red": ["Rote Mütze", 200],
		&"beanie_green": ["Grüne Mütze", 200],
		&"bow": ["Schleife", 200],
		&"bow_red": ["Rote Schleife", 200],
		&"bow_blue": ["Blaue Schleife", 200],
		&"beret": ["Rotes Barett", 300],
		&"beret_blue": ["Blaues Barett", 300],
		&"beret_black": ["Schwarzes Barett", 300],
		&"mushroom_hat": ["Pilzhut", 600],
		&"mushroom_hat_green": ["Grüner Pilzhut", 600],
		&"frog_hat": ["Froschmütze", 600],
		&"graduation_cap": ["Doktorhut", 700],
		&"viking_helmet": ["Wikingerhelm", 900],
		&"gengar_hat": ["Gengar-Mütze", 1200],
		&"tiara": ["Diadem", 1500],
		&"straw_hat": ["Strohhut", 250],
		&"flower_crown": ["Blumenkranz", 300],
		&"headphones": ["Kopfhörer", 300],
		&"party_hat": ["Partyhut", 400],
		&"chef_hat": ["Kochmütze", 400],
		&"santa_hat": ["Weihnachtsmütze", 400],
		&"miner_helmet": ["Bergarbeiterhelm", 500],
		&"cowboy_hat": ["Cowboyhut", 500],
		&"cat_ears": ["Katzenohren", 500],
		&"bunny_ears": ["Hasenohren", 500],
		&"pikachu_ears": ["Pikachu-Ohren", 600],
		&"eevee_ears": ["Evoli-Ohren", 600],
		&"pokeball_hat": ["Pokéball-Hut", 700],
		&"witch_hat": ["Hexenhut", 700],
		&"wizard_hat": ["Zauberhut", 700],
		&"top_hat": ["Zylinder", 800],
		&"pirate_hat": ["Piratenhut", 800],
		&"devil_horns": ["Teufelshörner", 1000],
		&"knight_helmet": ["Ritterhelm", 1200],
		&"halo": ["Heiligenschein", 1500],
		&"magikarp_hat": ["Karpador-Hut", 1500],
		&"crown": ["Krone", 2000],
	},
	Part.FACE: {
		&"glasses": ["Brille", 100],
		&"mask": ["Maske", 100],
		&"pikachu_cheeks": ["Pikachu-Backen", 150],
		&"moustache": ["Schnurrbart", 200],
		&"clown_nose": ["Clownsnase", 200],
		&"plaster": ["Pflaster", 100],
		&"blush": ["Rote Wangen", 100],
		&"full_beard": ["Vollbart", 300],
		&"carnival_mask": ["Karnevalsmaske", 500],
		&"pixel_glasses": ["Pixelbrille", 800],
		&"sunglasses": ["Sonnenbrille", 250],
		&"heart_glasses": ["Herzbrille", 300],
		&"glasses_3d": ["3D-Brille", 300],
		&"eyepatch": ["Augenklappe", 350],
		&"beard": ["Weißer Bart", 400],
		&"ninja_mask": ["Ninja-Maske", 400],
		&"ski_goggles": ["Skibrille", 400],
		&"monocle": ["Monokel", 600],
		&"sunglasses_gold": ["Goldene Sonnenbrille", 1200],
	},
	Part.NECK: {
		&"scarf_red": ["Roter Schal", 150],
		&"scarf_blue": ["Blauer Schal", 150],
		&"scarf_green": ["Grüner Schal", 150],
		&"scarf_yellow": ["Gelber Schal", 150],
		&"scarf_black": ["Schwarzer Schal", 150],
		&"bow_tie": ["Fliege", 250],
		&"tie": ["Krawatte", 250],
		&"bandana": ["Rotes Halstuch", 150],
		&"bandana_blue": ["Blaues Halstuch", 150],
		&"tie_blue": ["Blaue Krawatte", 250],
		&"bell": ["Glöckchen", 400],
		&"pearls": ["Perlenkette", 700],
		&"flower_chain": ["Blumenkette", 300],
		&"medal": ["Medaille", 800],
		&"gold_chain": ["Goldkette", 1000],
	},
	Part.BACK: {
		&"backpack": ["Blauer Rucksack", 200],
		&"backpack_red": ["Roter Rucksack", 200],
		&"backpack_green": ["Grüner Rucksack", 200],
		&"pikachu_tail": ["Pikachu-Schweif", 600],
		&"eevee_tail": ["Evoli-Schweif", 600],
		&"charmander_tail": ["Glumanda-Schweif", 800],
		&"bulb": ["Bisasam-Knospe", 1000],
		&"shell": ["Schiggy-Panzer", 1000],
		&"jetpack": ["Raketenrucksack", 2000],
		&"guitar": ["Gitarre", 800],
		&"cape": ["Roter Umhang", 1000],
		&"cape_blue": ["Blauer Umhang", 1000],
		&"cape_purple": ["Lila Umhang", 1000],
		&"cape_black": ["Schwarzer Umhang", 1000],
		&"sword": ["Schwert", 1200],
		&"butterfly_wings": ["Schmetterlingsflügel", 1500],
		&"angel_wings": ["Engelsflügel", 2000],
		&"dragon_wings": ["Drachenflügel", 2500],
		&"cape_gold": ["Goldener Umhang", 3000],
	},
	Part.HAND: {
		&"poke_ball": ["Pokéball", 150],
		&"flower": ["Blume", 150],
		&"ice_cream": ["Eis am Stiel", 150],
		&"walking_stick": ["Wanderstab", 200],
		&"balloon_red": ["Roter Ballon", 250],
		&"balloon_yellow": ["Gelber Ballon", 250],
		&"great_ball": ["Superball", 300],
		&"lollipop": ["Lutscher", 150],
		&"book": ["Buch", 200],
		&"balloon_blue": ["Blauer Ballon", 250],
		&"umbrella": ["Roter Schirm", 350],
		&"umbrella_blue": ["Blauer Schirm", 350],
		&"torch": ["Fackel", 400],
		&"torch_blue": ["Blaue Fackel", 600],
		&"microphone": ["Mikrofon", 400],
		&"ultra_ball": ["Hyperball", 600],
		&"wand": ["Zauberstab", 1000],
		&"bug_net": ["Kescher", 300],
		&"fishing_rod": ["Angelrute", 300],
		&"lantern": ["Laterne", 400],
		&"flag": ["Fahne", 400],
		&"master_ball": ["Meisterball", 2000],
		&"trophy": ["Pokal", 2500],
	},
}


class Choice:
	extends RefCounted
	var part: Part
	var id: StringName
	var title: String ## In the language of the player.
	var price: int = 0
	var shades: PackedColorArray = [] ## For dyeing, from light to dark.


## In the order of the menu, the usual one first.
static func ids(part: Part) -> Array[StringName]:
	var found: Array[StringName] = []
	if part >= Part.HEAD:
		found.append(NONE)
	elif part != Part.FIGURE:
		found.append(OWN)
	found.assign(found + _table(part).keys())
	return found


static func has(part: Part, id: StringName) -> bool:
	return id in ids(part)


static func usual(part: Part) -> StringName:
	return ids(part)[0]


static func choice(part: Part, id: StringName) -> Choice:
	var made: Choice = Choice.new()
	made.part = part
	made.id = id
	if id == NONE or id == OWN:
		made.title = Say.text("Nichts") if id == NONE else Say.text("Standard")
		return made
	var row: Array = _table(part)[id]
	made.title = Say.text(row[0] as String)
	if part >= Part.HEAD or part in [Part.FIGURE, Part.STYLE]:
		made.price = row[1]
		return made
	for shade: String in row.slice(1, 4):
		made.shades.append(Color(shade))
	made.price = row[4] if row.size() > 4 else 0
	return made


static func eyes(figure: StringName) -> int:
	return FIGURES[figure][2]


## How many can be bought to wear.
static func count_things() -> int:
	var count: int = 0
	for part: Part in THINGS:
		count += THINGS[part].size()
	return count


## Every title in German, for the tests.
static func texts() -> Array[String]:
	var found: Array[String] = PART_TITLES.duplicate()
	for part: Part in Part.values():
		for row: Array in _table(part).values():
			found.append(row[0] as String)
	return found


static func _table(part: Part) -> Dictionary:
	match part:
		Part.FIGURE: return FIGURES
		Part.SKIN: return SKINS
		Part.STYLE: return STYLES
		Part.HAIR: return HAIRS
		Part.CLOTHES, Part.PANTS: return CLOTHES
	return THINGS[part]
