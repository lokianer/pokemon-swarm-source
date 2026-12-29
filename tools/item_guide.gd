extends SceneTree
## Writes the lists of items and attacks for the web guide, tools/guide/lists.<language>.json, with the names and rules of the game.
## tools/guide_site.py makes the pages of them.
##   godot --headless --path . --script res://tools/item_guide.gd

const _STATS: Array[StatUpgrade.Stat] = [StatUpgrade.Stat.MAX_HP, StatUpgrade.Stat.ATTACK, StatUpgrade.Stat.DEFENSE, StatUpgrade.Stat.SPEED,
	StatUpgrade.Stat.HASTE, StatUpgrade.Stat.PHYSICAL, StatUpgrade.Stat.SPECIAL, StatUpgrade.Stat.YOUNG]
const _ATTACKS: Array[StatUpgrade.Stat] = [StatUpgrade.Stat.CRITICAL, StatUpgrade.Stat.SHARP, StatUpgrade.Stat.EXPERT, StatUpgrade.Stat.AGAIN, StatUpgrade.Stat.FLINCH,
	StatUpgrade.Stat.COUNT, StatUpgrade.Stat.SIZE, StatUpgrade.Stat.STAY, StatUpgrade.Stat.FROZEN, StatUpgrade.Stat.PINCH]
const _SUPPORT: Array[StatUpgrade.Stat] = [StatUpgrade.Stat.MAGNET, StatUpgrade.Stat.EXPERIENCE, StatUpgrade.Stat.TREASURES, StatUpgrade.Stat.HELPERS]
const _GROUPS_DE: Array[String] = ["Werte", "Attacken", "Schutz und Heilung", "Unterstützung", "Typen", "Verflucht"]
const _GROUPS_EN: Array[String] = ["Stats", "Attacks", "Protection and healing", "Support", "Types", "Cursed"]


func _initialize() -> void:
	for english: bool in [false, true]:
		Say.is_english = english
		var file: FileAccess = FileAccess.open("res://tools/guide/lists.%s.json" % ("en" if english else "de"), FileAccess.WRITE)
		file.store_string(JSON.stringify({"items": _items(english), "attacks": _attacks(english)}, "", false) + "\n")
	quit()


## Groups of items: title and [name, what it does, how often, type or ""].
func _items(english: bool) -> Array:
	var groups: Array = []
	for title: String in _GROUPS_EN if english else _GROUPS_DE:
		groups.append([title, []])
	for item: StatUpgrade in (load("res://data/round.tres") as RoundData).upgrades:
		var text: String = item.text
		if item.stat == StatUpgrade.Stat.REGENERATION: # the game names the points instead
			text = ("Heals %s of your HP per minute." if english else "Heilt %s der KP pro Minute.") % LocalText.percent(item.amount * 60.0)
		var often: String = ("Up to level %d" if english else "Bis Stufe %d") % item.most_levels
		if item.most_levels == 0:
			often = "Works at once, takes no place" if english else "Wirkt sofort, belegt keinen Platz"
		elif item.most_levels == 1:
			often = "One level" if english else "Eine Stufe"
		(groups[_group_of(item)][1] as Array).append([item.title, text, often, _light(item.type) if item.stat == StatUpgrade.Stat.TYPE else ""])
	return groups


func _group_of(item: StatUpgrade) -> int:
	if item.is_cursed:
		return 5
	if item.stat == StatUpgrade.Stat.TYPE:
		return 4
	return 0 if item.stat in _STATS else 1 if item.stat in _ATTACKS else 3 if item.stat in _SUPPORT else 2


## Types: title, light and [name, physical or special, pattern, what it does, whether there is a TM, who learns it with the level].
func _attacks(english: bool) -> Array:
	var learners: Dictionary[String, PackedStringArray] = {}
	for number: int in range(1, SpeciesBook.count() + 1):
		if number in [132, 235]: # Ditto and Smeargle know them all
			continue
		var record: SpeciesRecord = SpeciesBook.record(number)
		for one: LearnedMove in AttackBook.possible(record):
			var names: PackedStringArray = learners.get(one.move.key, PackedStringArray())
			names.append("%s (%d)" % [record.title, one.level])
			learners[one.move.key] = names
	var all: Array = []
	for type: PokeType.Kind in PokeType.Kind.values() as Array[PokeType.Kind]:
		var own: Array = []
		for key: String in SpeciesBook.move_keys():
			var move: MoveRecord = SpeciesBook.move(key)
			var has_machine: bool = move.key in MachineBook.moves()
			if move.type != type or not (has_machine or learners.has(move.key)):
				continue
			var attack: AttackData = AttackBook.for_move(move)
			var category: String = ("Special" if english else "Speziell") if move.category == MoveRecord.Category.SPECIAL else ("Physical" if english else "Physisch")
			own.append([move.title, category, attack.form_title(), attack.text, has_machine, Array(learners.get(move.key, PackedStringArray()) as PackedStringArray)])
		own.sort_custom(func(a: Array, b: Array) -> bool: return (a[0] as String).naturalnocasecmp_to(b[0] as String) < 0)
		all.append([PokeType.title(type), _light(type), own])
	return all


func _light(type: PokeType.Kind) -> String:
	return (PokeType.Kind.find_key(type) as String).to_lower()
