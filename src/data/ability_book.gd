class_name AbilityBook
extends RefCounted
## The ability of each family: one that it has in the games, with an effect that fits this one. Only the leader has the use of it, and it
## keeps it for the whole round.

enum Effect {
	STAT, ## The same as an item with this StatUpgrade.Stat.
	TOUCH, ## Who touches the leader may suffer from this MoveExtra.Kind.
	PINCH, ## Attacks of this type are stronger below a third of the health.
	HURT, ## All attacks are stronger below half of the health.
	FRESH, ## The same above half of it.
	RAGE, ## All attacks grow with the number of defeated enemies.
	TYPE, ## Attacks of this type are stronger.
	OWN, ## Attacks of the own types are stronger.
	WEAK, ## Attacks that are not very effective are stronger.
	MOVE, ## Attacks with a certain trait are stronger, see _TRAITS.
	EXTRAS, ## Burning, freezing and so on happen more often.
	BOSS, ## Bosses take more damage.
	GUARD, ## Hits of these types do less damage.
	HARM, ## All hits do less damage.
	WHOLE, ## The same as long as hardly any health is missing.
	SKY, ## Attacks come faster in this weather.
	BERRY, ## Berries heal more.
}

const PINCH_BELOW: float = 1.0 / 3.0
const WHOLE_FROM: float = 0.8
## So many defeated enemies count as one step of RAGE, and so many steps at most.
const RAGE_FOR: int = 150
const RAGE_STEPS: int = 15

const _STATS: Dictionary[StatUpgrade.Stat, String] = {
	StatUpgrade.Stat.ATTACK: "+%s Schaden.",
	StatUpgrade.Stat.DEFENSE: "+%s Verteidigung.",
	StatUpgrade.Stat.SPEED: "+%s Tempo.",
	StatUpgrade.Stat.HASTE: "+%s Angriffstempo.",
	StatUpgrade.Stat.MAGNET: "Sammelt EP aus %s mehr Abstand ein.",
	StatUpgrade.Stat.REGENERATION: "Heilt %s der KP pro Minute.",
	StatUpgrade.Stat.CRITICAL: "+%s Volltreffer.",
	StatUpgrade.Stat.FLINCH: "Stößt Gegner bei %s der Treffer zurück.",
	StatUpgrade.Stat.PHYSICAL: "+%s Schaden für physische Attacken.",
	StatUpgrade.Stat.SPECIAL: "+%s Schaden für Spezial-Attacken.",
	StatUpgrade.Stat.THORNS: "Verletzt Gegner, die dich berühren.",
}
const _TOUCHES: Dictionary[MoveExtra.Kind, String] = {
	MoveExtra.Kind.PARALYSIS: "Lähmt Gegner bei Berührung, Chance %s.",
	MoveExtra.Kind.BURN: "Verbrennt Gegner bei Berührung, Chance %s.",
	MoveExtra.Kind.POISON: "Vergiftet Gegner bei Berührung, Chance %s.",
	MoveExtra.Kind.SLEEP: "Schläfert Gegner bei Berührung ein, Chance %s.",
	MoveExtra.Kind.CONFUSION: "Verwirrt Gegner bei Berührung, Chance %s.",
	MoveExtra.Kind.SLOW: "Macht Gegner bei Berührung langsamer, Chance %s.",
	MoveExtra.Kind.SOFT: "Senkt bei Berührung die Abwehr, Chance %s.",
}
const _TRAITS: Dictionary[String, String] = {
	"weak": "+%s Schaden für Attacken bis Stärke 60.",
	"punching": "+%s Schaden für Schlag-Attacken.",
	"biting": "+%s Schaden für Biss-Attacken.",
	"slicing": "+%s Schaden für Schnitt-Attacken.",
	"pulse": "+%s Schaden für Wellen-Attacken.",
	"contact": "+%s Schaden für Attacken mit Berührung.",
	"recoil": "+%s Schaden für Attacken mit Rückstoß.",
}
const _TEXTS: Dictionary[Effect, String] = {
	Effect.HURT: "+%s Schaden unter der Hälfte der KP.",
	Effect.FRESH: "+%s Schaden über der Hälfte der KP.",
	Effect.OWN: "+%s Schaden für Attacken vom eigenen Typ.",
	Effect.WEAK: "+%s Schaden, wenn die Attacke nicht sehr effektiv ist.",
	Effect.EXTRAS: "Zusatzeffekte treten %s häufiger auf.",
	Effect.BOSS: "+%s Schaden gegen Bosse.",
	Effect.HARM: "%s weniger Schaden durch Gegner.",
	Effect.BERRY: "Beeren heilen %s mehr.",
}


class Ability:
	extends RefCounted
	var key: String
	var effect: Effect
	var amount: float
	## What the effect is about, as numbers of the enum that belongs to it.
	var about: PackedInt32Array = []
	## Only for Effect.MOVE.
	var trait_name: String = ""
	var title: String:
		get:
			return _english if Say.is_english else _german

	var _german: String
	var _english: String

	func _init(own_key: String, data: Array) -> void:
		key = own_key
		_german = data[0]
		_english = data[1]
		effect = data[2]
		amount = data[4]
		for word: String in data[3] as Array:
			match effect:
				Effect.STAT: about.append(StatUpgrade.Stat[word] as int)
				Effect.TOUCH: about.append(MoveExtra.Kind[word] as int)
				Effect.SKY: about.append(WeatherData.Kind[word] as int)
				Effect.MOVE: trait_name = word
				_: about.append(PokeType.Kind[word] as int)

	## One sentence about what it does here.
	func text() -> String:
		var share: String = LocalText.percent(amount)
		match effect:
			Effect.STAT:
				var words: String = Say.text(_STATS[about[0] as StatUpgrade.Stat])
				if about[0] == StatUpgrade.Stat.REGENERATION:
					share = LocalText.percent(amount * 60.0)
				return words % share if "%" in words else words
			Effect.TOUCH:
				return Say.text(_TOUCHES[about[0] as MoveExtra.Kind]) % share
			Effect.MOVE:
				return Say.text(_TRAITS[trait_name]) % share
			Effect.PINCH:
				return Say.text("+%s Schaden für Typ %s unter einem Drittel der KP.") % [share, _types()]
			Effect.TYPE:
				return Say.text("+%s Schaden für Typ %s.") % [share, _types()]
			Effect.GUARD:
				return Say.text("%s weniger Schaden durch Typ %s.") % [share, _types()]
			Effect.WHOLE:
				return Say.text("%s weniger Schaden, solange du mindestens %s der KP hast.") % [share, LocalText.percent(WHOLE_FROM)]
			Effect.RAGE:
				return Say.text("+%s Schaden je %d besiegte Gegner, höchstens %s.") % [share, RAGE_FOR, LocalText.percent(amount * RAGE_STEPS)]
			Effect.SKY:
				var skies: PackedStringArray = []
				for sky: int in about:
					skies.append(Say.text(WeatherData.TITLES[sky as WeatherData.Kind]))
				return Say.text("+%s Angriffstempo bei %s.") % [share, ", ".join(skies)]
		return Say.text(_TEXTS[effect]) % share

	## Only for Effect.MOVE.
	func fits(attack: AttackData) -> bool:
		if not attack.parts.is_empty():
			return attack.parts.any(fits)
		var move: MoveRecord = attack.move
		if move == null:
			return false
		match trait_name:
			"weak": return move.power > 0 and move.power <= 60
			"punching": return move.punching
			"biting": return move.biting
			"slicing": return move.slicing
			"pulse": return move.pulse
			"contact": return move.contact
			"recoil": return move.recoil > 0.0
		return false

	func _types() -> String:
		var types: Array[PokeType.Kind] = []
		for type: int in about:
			types.append(type as PokeType.Kind)
		return LocalText.types(types, Say.text("und"))


## Key: German name, English name, effect, what it is about, how much. Those that make a family what it is stand above _LATE.
const _DATA: Dictionary[String, Array] = {
	"overgrow": ["Notdünger", "Overgrow", Effect.PINCH, ["GRASS"], 0.3],
	"blaze": ["Großbrand", "Blaze", Effect.PINCH, ["FIRE"], 0.3],
	"torrent": ["Sturzbach", "Torrent", Effect.PINCH, ["WATER"], 0.3],
	"swarm": ["Hexaplaga", "Swarm", Effect.PINCH, ["BUG"], 0.3],
	"static": ["Statik", "Static", Effect.TOUCH, ["PARALYSIS"], 0.3],
	"flame_body": ["Flammkörper", "Flame Body", Effect.TOUCH, ["BURN"], 0.3],
	"poison_point": ["Giftdorn", "Poison Point", Effect.TOUCH, ["POISON"], 0.3],
	"effect_spore": ["Sporenwirt", "Effect Spore", Effect.TOUCH, ["SLEEP"], 0.15],
	"cute_charm": ["Charmebolzen", "Cute Charm", Effect.TOUCH, ["CONFUSION"], 0.3],
	"gooey": ["Viskosität", "Gooey", Effect.TOUCH, ["SLOW"], 0.4],
	"tangling_hair": ["Lockenkopf", "Tangling Hair", Effect.TOUCH, ["SLOW"], 0.4],
	"toxic_chain": ["Giftkette", "Toxic Chain", Effect.TOUCH, ["POISON"], 0.3],
	"poison_puppeteer": ["Giftpuppenspiel", "Poison Puppeteer", Effect.TOUCH, ["CONFUSION"], 0.3],
	"bad_dreams": ["Alptraum", "Bad Dreams", Effect.TOUCH, ["SLEEP"], 0.15],
	"toxic_debris": ["Giftbelag", "Toxic Debris", Effect.TOUCH, ["POISON"], 0.3],
	"mummy": ["Mumie", "Mummy", Effect.TOUCH, ["SOFT"], 0.3],
	"wandering_spirit": ["Rastlose Seele", "Wandering Spirit", Effect.TOUCH, ["SOFT"], 0.3],
	"cursed_body": ["Tastfluch", "Cursed Body", Effect.TOUCH, ["SLOW"], 0.3],
	"poison_touch": ["Giftgriff", "Poison Touch", Effect.TOUCH, ["POISON"], 0.3],
	"shadow_tag": ["Wegsperre", "Shadow Tag", Effect.TOUCH, ["SLOW"], 0.4],
	"rough_skin": ["Rauhaut", "Rough Skin", Effect.STAT, ["THORNS"], 10.0],
	"iron_barbs": ["Eisenstachel", "Iron Barbs", Effect.STAT, ["THORNS"], 10.0],
	"innards_out": ["Magenkrempler", "Innards Out", Effect.STAT, ["THORNS"], 10.0],
	"gulp_missile": ["Würggeschoss", "Gulp Missile", Effect.STAT, ["THORNS"], 10.0],
	"magic_bounce": ["Magiespiegel", "Magic Bounce", Effect.STAT, ["THORNS"], 10.0],
	"aftermath": ["Finalschlag", "Aftermath", Effect.STAT, ["THORNS"], 10.0],
	"thick_fat": ["Speckschicht", "Thick Fat", Effect.GUARD, ["FIRE", "ICE"], 0.3],
	"volt_absorb": ["Voltabsorber", "Volt Absorb", Effect.GUARD, ["ELECTRIC"], 0.5],
	"flash_fire": ["Feuerfänger", "Flash Fire", Effect.GUARD, ["FIRE"], 0.5],
	"water_absorb": ["H2O-Absorber", "Water Absorb", Effect.GUARD, ["WATER"], 0.5],
	"sap_sipper": ["Vegetarier", "Sap Sipper", Effect.GUARD, ["GRASS"], 0.5],
	"lightning_rod": ["Blitzfänger", "Lightning Rod", Effect.GUARD, ["ELECTRIC"], 0.5],
	"storm_drain": ["Sturmsog", "Storm Drain", Effect.GUARD, ["WATER"], 0.5],
	"motor_drive": ["Starthilfe", "Motor Drive", Effect.GUARD, ["ELECTRIC"], 0.5],
	"heatproof": ["Hitzeschutz", "Heatproof", Effect.GUARD, ["FIRE"], 0.5],
	"levitate": ["Schwebe", "Levitate", Effect.GUARD, ["GROUND"], 0.5],
	"justified": ["Redlichkeit", "Justified", Effect.GUARD, ["DARK"], 0.5],
	"earth_eater": ["Bodenschmaus", "Earth Eater", Effect.GUARD, ["GROUND"], 0.5],
	"wind_rider": ["Windreiter", "Wind Rider", Effect.GUARD, ["FLYING"], 0.5],
	"well_baked_body": ["Knusperkruste", "Well-Baked Body", Effect.GUARD, ["FIRE"], 0.5],
	"immunity": ["Immunität", "Immunity", Effect.GUARD, ["POISON"], 0.5],
	"huge_power": ["Kraftkoloss", "Huge Power", Effect.STAT, ["PHYSICAL"], 0.2],
	"pure_power": ["Mentalkraft", "Pure Power", Effect.STAT, ["PHYSICAL"], 0.2],
	"technician": ["Techniker", "Technician", Effect.MOVE, ["weak"], 0.25],
	"iron_fist": ["Eisenfaust", "Iron Fist", Effect.MOVE, ["punching"], 0.25],
	"strong_jaw": ["Titankiefer", "Strong Jaw", Effect.MOVE, ["biting"], 0.25],
	"sharpness": ["Scharfkantig", "Sharpness", Effect.MOVE, ["slicing"], 0.25],
	"mega_launcher": ["Megawumme", "Mega Launcher", Effect.MOVE, ["pulse"], 0.25],
	"tough_claws": ["Krallenwucht", "Tough Claws", Effect.MOVE, ["contact"], 0.15],
	"reckless": ["Achtlos", "Reckless", Effect.MOVE, ["recoil"], 0.25],
	"adaptability": ["Anpassung", "Adaptability", Effect.OWN, [], 0.1],
	"protean": ["Wandlungskunst", "Protean", Effect.OWN, [], 0.1],
	"tinted_lens": ["Aufwertung", "Tinted Lens", Effect.WEAK, [], 0.3],
	"super_luck": ["Glückspilz", "Super Luck", Effect.STAT, ["CRITICAL"], 0.06],
	"sniper": ["Superschütze", "Sniper", Effect.STAT, ["CRITICAL"], 0.06],
	"sheer_force": ["Rohe Gewalt", "Sheer Force", Effect.EXTRAS, [], 0.5],
	"serene_grace": ["Edelmut", "Serene Grace", Effect.EXTRAS, [], 0.5],
	"guts": ["Adrenalin", "Guts", Effect.HURT, [], 0.2],
	"berserk": ["Wutausbruch", "Berserk", Effect.HURT, [], 0.2],
	"zero_to_hero": ["Superwechsel", "Zero to Hero", Effect.HURT, [], 0.2],
	"defeatist": ["Schwächling", "Defeatist", Effect.FRESH, [], 0.15],
	"moxie": ["Hochmut", "Moxie", Effect.RAGE, [], 0.01],
	"beast_boost": ["Bestien-Boost", "Beast Boost", Effect.RAGE, [], 0.01],
	"chilling_neigh": ["Helles Wiehern", "Chilling Neigh", Effect.RAGE, [], 0.01],
	"grim_neigh": ["Dunkles Wiehern", "Grim Neigh", Effect.RAGE, [], 0.01],
	"soul_heart": ["Seelenherz", "Soul-Heart", Effect.RAGE, [], 0.01],
	"sturdy": ["Robustheit", "Sturdy", Effect.STAT, ["DEFENSE"], 0.12],
	"filter": ["Filter", "Filter", Effect.STAT, ["DEFENSE"], 0.12],
	"solid_rock": ["Felskern", "Solid Rock", Effect.STAT, ["DEFENSE"], 0.12],
	"prism_armor": ["Prismarüstung", "Prism Armor", Effect.STAT, ["DEFENSE"], 0.12],
	"fur_coat": ["Fellkleid", "Fur Coat", Effect.STAT, ["DEFENSE"], 0.15],
	"dauntless_shield": ["Wackerer Schild", "Dauntless Shield", Effect.STAT, ["DEFENSE"], 0.15],
	"intimidate": ["Bedroher", "Intimidate", Effect.HARM, [], 0.1],
	"ice_scales": ["Eisflügelstaub", "Ice Scales", Effect.HARM, [], 0.1],
	"tablets_of_ruin": ["Unheilstafeln", "Tablets of Ruin", Effect.HARM, [], 0.1],
	"vessel_of_ruin": ["Unheilsgefäß", "Vessel of Ruin", Effect.HARM, [], 0.1],
	"good_as_gold": ["Goldkörper", "Good as Gold", Effect.HARM, [], 0.1],
	"multiscale": ["Multischuppe", "Multiscale", Effect.WHOLE, [], 0.25],
	"disguise": ["Kostümspuk", "Disguise", Effect.WHOLE, [], 0.25],
	"ice_face": ["Tiefkühlkopf", "Ice Face", Effect.WHOLE, [], 0.25],
	"illusion": ["Trugbild", "Illusion", Effect.WHOLE, [], 0.25],
	"schooling": ["Fischschwarm", "Schooling", Effect.WHOLE, [], 0.25],
	"shields_down": ["Limitschild", "Shields Down", Effect.WHOLE, [], 0.25],
	"tera_shift": ["Tera-Wandel", "Tera Shift", Effect.WHOLE, [], 0.25],
	"hustle": ["Übereifer", "Hustle", Effect.STAT, ["PHYSICAL"], 0.1],
	"intrepid_sword": ["Kühnes Schwert", "Intrepid Sword", Effect.STAT, ["PHYSICAL"], 0.12],
	"sword_of_ruin": ["Unheilsschwert", "Sword of Ruin", Effect.STAT, ["PHYSICAL"], 0.12],
	"orichalcum_pulse": ["Orichalkum-Puls", "Orichalcum Pulse", Effect.STAT, ["PHYSICAL"], 0.12],
	"beads_of_ruin": ["Unheilsjuwelen", "Beads of Ruin", Effect.STAT, ["SPECIAL"], 0.12],
	"hadron_engine": ["Hadronen-Motor", "Hadron Engine", Effect.STAT, ["SPECIAL"], 0.12],
	"transistor": ["Transistor", "Transistor", Effect.TYPE, ["ELECTRIC"], 0.15],
	"dragons_maw": ["Drachenkiefer", "Dragon’s Maw", Effect.TYPE, ["DRAGON"], 0.15],
	"steelworker": ["Stahlprofi", "Steelworker", Effect.TYPE, ["STEEL"], 0.15],
	"fairy_aura": ["Feenaura", "Fairy Aura", Effect.TYPE, ["FAIRY"], 0.15],
	"dark_aura": ["Dunkelaura", "Dark Aura", Effect.TYPE, ["DARK"], 0.15],
	"turboblaze": ["Turbobrand", "Turboblaze", Effect.TYPE, ["FIRE"], 0.15],
	"teravolt": ["Teravolt", "Teravolt", Effect.TYPE, ["ELECTRIC"], 0.15],
	"refrigerate": ["Frostschicht", "Refrigerate", Effect.TYPE, ["ICE"], 0.15],
	"electric_surge": ["Elektro-Erzeuger", "Electric Surge", Effect.TYPE, ["ELECTRIC"], 0.15],
	"psychic_surge": ["Psycho-Erzeuger", "Psychic Surge", Effect.TYPE, ["PSYCHIC"], 0.15],
	"grassy_surge": ["Gras-Erzeuger", "Grassy Surge", Effect.TYPE, ["GRASS"], 0.15],
	"misty_surge": ["Nebel-Erzeuger", "Misty Surge", Effect.TYPE, ["FAIRY"], 0.15],
	"drought": ["Dürre", "Drought", Effect.TYPE, ["FIRE"], 0.15],
	"drizzle": ["Niesel", "Drizzle", Effect.TYPE, ["WATER"], 0.15],
	"snow_warning": ["Hagelalarm", "Snow Warning", Effect.TYPE, ["ICE"], 0.15],
	"speed_boost": ["Temposchub", "Speed Boost", Effect.STAT, ["SPEED"], 0.12],
	"regenerator": ["Belebekraft", "Regenerator", Effect.STAT, ["REGENERATION"], 0.0005],
	"multitype": ["Variabilität", "Multitype", Effect.OWN, [], 0.1],
	"rks_system": ["Alpha-System", "RKS System", Effect.OWN, [], 0.1],
	"mimicry": ["Mimese", "Mimicry", Effect.OWN, [], 0.1],
	"color_change": ["Farbwechsel", "Color Change", Effect.OWN, [], 0.1],
	"forecast": ["Prognose", "Forecast", Effect.SKY, ["RAIN", "SUN", "HAIL"], 0.15],
}
## These count only for a family that has none of the others.
const _LATE: Dictionary[String, Array] = {
	"swift_swim": ["Wassertempo", "Swift Swim", Effect.SKY, ["RAIN"], 0.2],
	"chlorophyll": ["Chlorophyll", "Chlorophyll", Effect.SKY, ["SUN"], 0.2],
	"sand_rush": ["Sandscharrer", "Sand Rush", Effect.SKY, ["SANDSTORM"], 0.2],
	"slush_rush": ["Schneescharrer", "Slush Rush", Effect.SKY, ["HAIL"], 0.2],
	"protosynthesis": ["Paläosynthese", "Protosynthesis", Effect.SKY, ["SUN"], 0.2],
	"pressure": ["Erzwinger", "Pressure", Effect.BOSS, [], 0.12],
	"unnerve": ["Anspannung", "Unnerve", Effect.BOSS, [], 0.12],
	"stakeout": ["Beschattung", "Stakeout", Effect.BOSS, [], 0.12],
	"air_lock": ["Klimaschutz", "Air Lock", Effect.BOSS, [], 0.12],
	"run_away": ["Angsthase", "Run Away", Effect.STAT, ["SPEED"], 0.1],
	"pickup": ["Mitnahme", "Pickup", Effect.STAT, ["MAGNET"], 0.4],
	"magician": ["Zauberer", "Magician", Effect.STAT, ["MAGNET"], 0.4],
	"pickpocket": ["Langfinger", "Pickpocket", Effect.STAT, ["MAGNET"], 0.4],
	"frisk": ["Schnüffler", "Frisk", Effect.STAT, ["MAGNET"], 0.4],
	"gluttony": ["Völlerei", "Gluttony", Effect.BERRY, [], 0.5],
	"harvest": ["Reiche Ernte", "Harvest", Effect.BERRY, [], 0.5],
	"honey_gather": ["Honigmaul", "Honey Gather", Effect.BERRY, [], 0.5],
	"shed_skin": ["Expidermis", "Shed Skin", Effect.STAT, ["REGENERATION"], 0.00034],
	"natural_cure": ["Innere Kraft", "Natural Cure", Effect.STAT, ["REGENERATION"], 0.00034],
	"healer": ["Heilherz", "Healer", Effect.STAT, ["REGENERATION"], 0.00034],
	"sweet_veil": ["Zuckerhülle", "Sweet Veil", Effect.STAT, ["REGENERATION"], 0.00034],
	"aroma_veil": ["Dufthülle", "Aroma Veil", Effect.STAT, ["REGENERATION"], 0.00034],
	"flower_veil": ["Blütenhülle", "Flower Veil", Effect.STAT, ["REGENERATION"], 0.00034],
	"comatose": ["Dauerschlaf", "Comatose", Effect.STAT, ["REGENERATION"], 0.00034],
	"inner_focus": ["Konzentrator", "Inner Focus", Effect.STAT, ["HASTE"], 0.05],
	"keen_eye": ["Adlerauge", "Keen Eye", Effect.STAT, ["CRITICAL"], 0.05],
	"victory_star": ["Triumphstern", "Victory Star", Effect.STAT, ["CRITICAL"], 0.05],
	"no_guard": ["Schildlos", "No Guard", Effect.STAT, ["CRITICAL"], 0.05],
	"solar_power": ["Solarkraft", "Solar Power", Effect.SKY, ["SUN"], 0.2],
	"sand_force": ["Sandgewalt", "Sand Force", Effect.SKY, ["SANDSTORM"], 0.2],
	"rain_dish": ["Regengenuss", "Rain Dish", Effect.SKY, ["RAIN"], 0.2],
	"ice_body": ["Eishaut", "Ice Body", Effect.SKY, ["HAIL"], 0.2],
	"sand_veil": ["Sandschleier", "Sand Veil", Effect.SKY, ["SANDSTORM"], 0.2],
	"snow_cloak": ["Schneemantel", "Snow Cloak", Effect.SKY, ["HAIL"], 0.2],
	"hydration": ["Hydration", "Hydration", Effect.SKY, ["RAIN"], 0.2],
	"leaf_guard": ["Floraschild", "Leaf Guard", Effect.SKY, ["SUN"], 0.2],
	"dry_skin": ["Trockenheit", "Dry Skin", Effect.SKY, ["RAIN"], 0.2],
	"shell_armor": ["Panzerhaut", "Shell Armor", Effect.STAT, ["DEFENSE"], 0.1],
	"battle_armor": ["Kampfpanzer", "Battle Armor", Effect.STAT, ["DEFENSE"], 0.1],
	"clear_body": ["Neutraltorso", "Clear Body", Effect.STAT, ["DEFENSE"], 0.1],
	"white_smoke": ["Pulverrauch", "White Smoke", Effect.STAT, ["DEFENSE"], 0.1],
	"soundproof": ["Lärmschutz", "Soundproof", Effect.STAT, ["DEFENSE"], 0.1],
	"bulletproof": ["Kugelsicher", "Bulletproof", Effect.STAT, ["DEFENSE"], 0.1],
	"overcoat": ["Partikelschutz", "Overcoat", Effect.STAT, ["DEFENSE"], 0.1],
	"shield_dust": ["Puderabwehr", "Shield Dust", Effect.STAT, ["DEFENSE"], 0.1],
	"water_compaction": ["Verklumpen", "Water Compaction", Effect.STAT, ["DEFENSE"], 0.1],
	"slow_start": ["Saumselig", "Slow Start", Effect.STAT, ["DEFENSE"], 0.1],
	"aura_break": ["Aura-Umkehr", "Aura Break", Effect.STAT, ["DEFENSE"], 0.1],
	"water_veil": ["Aquahülle", "Water Veil", Effect.STAT, ["DEFENSE"], 0.1],
	"big_pecks": ["Brustbieter", "Big Pecks", Effect.STAT, ["DEFENSE"], 0.1],
	"sticky_hold": ["Klebekörper", "Sticky Hold", Effect.STAT, ["DEFENSE"], 0.1],
	"hyper_cutter": ["Scherenmacht", "Hyper Cutter", Effect.STAT, ["PHYSICAL"], 0.1],
	"defiant": ["Siegeswille", "Defiant", Effect.STAT, ["PHYSICAL"], 0.1],
	"competitive": ["Unbeugsamkeit", "Competitive", Effect.STAT, ["SPECIAL"], 0.1],
	"plus": ["Plus", "Plus", Effect.STAT, ["SPECIAL"], 0.1],
	"imposter": ["Doppelgänger", "Imposter", Effect.STAT, ["ATTACK"], 0.08],
	"download": ["Download", "Download", Effect.STAT, ["ATTACK"], 0.08],
	"contrary": ["Umkehrung", "Contrary", Effect.STAT, ["ATTACK"], 0.08],
	"simple": ["Wankelmut", "Simple", Effect.STAT, ["ATTACK"], 0.08],
	"unaware": ["Unkenntnis", "Unaware", Effect.STAT, ["ATTACK"], 0.08],
	"rivalry": ["Rivalität", "Rivalry", Effect.STAT, ["ATTACK"], 0.08],
	"stance_change": ["Taktikwechsel", "Stance Change", Effect.STAT, ["ATTACK"], 0.08],
	"power_spot": ["Kraftquelle", "Power Spot", Effect.STAT, ["ATTACK"], 0.08],
	"gorilla_tactics": ["Affenfokus", "Gorilla Tactics", Effect.STAT, ["ATTACK"], 0.08],
	"hunger_switch": ["Heißhunger", "Hunger Switch", Effect.STAT, ["ATTACK"], 0.08],
	"scrappy": ["Rauflust", "Scrappy", Effect.WEAK, [], 0.25],
	"mold_breaker": ["Überbrückung", "Mold Breaker", Effect.WEAK, [], 0.25],
	"corrosion": ["Korrosion", "Corrosion", Effect.WEAK, [], 0.25],
	"mycelium_might": ["Myzelienkraft", "Mycelium Might", Effect.WEAK, [], 0.25],
	"stench": ["Duftnote", "Stench", Effect.STAT, ["FLINCH"], 0.06],
	"steadfast": ["Felsenfest", "Steadfast", Effect.STAT, ["SPEED"], 0.1],
	"weak_armor": ["Bruchrüstung", "Weak Armor", Effect.STAT, ["SPEED"], 0.1],
	"limber": ["Flexibilität", "Limber", Effect.STAT, ["SPEED"], 0.1],
	"rattled": ["Hasenfuß", "Rattled", Effect.STAT, ["SPEED"], 0.1],
	"wimp_out": ["Reißaus", "Wimp Out", Effect.STAT, ["SPEED"], 0.1],
	"tangled_feet": ["Fußangel", "Tangled Feet", Effect.STAT, ["SPEED"], 0.1],
	"own_tempo": ["Tempomacher", "Own Tempo", Effect.STAT, ["HASTE"], 0.05],
	"oblivious": ["Dösigkeit", "Oblivious", Effect.STAT, ["HASTE"], 0.05],
	"synchronize": ["Synchro", "Synchronize", Effect.STAT, ["HASTE"], 0.05],
	"vital_spirit": ["Munterkeit", "Vital Spirit", Effect.STAT, ["HASTE"], 0.05],
	"insomnia": ["Insomnia", "Insomnia", Effect.STAT, ["HASTE"], 0.05],
	"early_bird": ["Frühwecker", "Early Bird", Effect.STAT, ["HASTE"], 0.05],
	"unburden": ["Entlastung", "Unburden", Effect.STAT, ["HASTE"], 0.05],
	"prankster": ["Strolch", "Prankster", Effect.STAT, ["HASTE"], 0.05],
	"dancer": ["Tänzer", "Dancer", Effect.STAT, ["HASTE"], 0.05],
	"quark_drive": ["Quantenantrieb", "Quark Drive", Effect.STAT, ["HASTE"], 0.05],
	"receiver": ["Receiver", "Receiver", Effect.STAT, ["HASTE"], 0.05],
	"telepathy": ["Telepathie", "Telepathy", Effect.STAT, ["HASTE"], 0.05],
	"anticipation": ["Vorahnung", "Anticipation", Effect.STAT, ["HASTE"], 0.05],
	"forewarn": ["Vorwarnung", "Forewarn", Effect.STAT, ["HASTE"], 0.05],
}

static var _of_family: Dictionary[int, Ability] = {}


## The one of the whole family, whatever stage somebody is in.
static func of(number: int) -> Ability:
	var first: int = SpeciesBook.record(number).first_stage().number
	if not _of_family.has(first):
		_of_family[first] = _choose(first)
	return _of_family[first]


static func _choose(first: int) -> Ability:
	var keys: PackedStringArray = _keys_of(first)
	for data: Dictionary in [_DATA, _LATE]:
		for key: String in keys:
			if data.has(key):
				return Ability.new(key, data[key] as Array)
	return null


## Everything that somebody of the family can have in the games, the earliest stage first.
static func _keys_of(number: int) -> PackedStringArray:
	var record: SpeciesRecord = SpeciesBook.record(number)
	var found: PackedStringArray = record.abilities.duplicate()
	for evolution: EvolutionRecord in record.evolutions:
		if SpeciesBook.record(evolution.into).evolves_from == number:
			found.append_array(_keys_of(evolution.into))
	return found
