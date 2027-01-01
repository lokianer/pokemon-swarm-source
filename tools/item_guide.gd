extends SceneTree
## Writes the lists of items, attacks and homes for the web guide, tools/guide/lists.<language>.json, with the names and rules of the game.
## tools/guide_site.py makes the pages of them.
##   godot --headless --path . --script res://tools/item_guide.gd

const _STATS: Array[StatUpgrade.Stat] = [StatUpgrade.Stat.MAX_HP, StatUpgrade.Stat.ATTACK, StatUpgrade.Stat.DEFENSE, StatUpgrade.Stat.SPEED,
	StatUpgrade.Stat.HASTE, StatUpgrade.Stat.PHYSICAL, StatUpgrade.Stat.SPECIAL, StatUpgrade.Stat.YOUNG]
const _ATTACKS: Array[StatUpgrade.Stat] = [StatUpgrade.Stat.CRITICAL, StatUpgrade.Stat.SHARP, StatUpgrade.Stat.EXPERT, StatUpgrade.Stat.AGAIN, StatUpgrade.Stat.FLINCH,
	StatUpgrade.Stat.COUNT, StatUpgrade.Stat.SIZE, StatUpgrade.Stat.STAY, StatUpgrade.Stat.FROZEN, StatUpgrade.Stat.PINCH, StatUpgrade.Stat.BOSS, StatUpgrade.Stat.STEADY, StatUpgrade.Stat.RAGE]
const _SUPPORT: Array[StatUpgrade.Stat] = [StatUpgrade.Stat.MAGNET, StatUpgrade.Stat.EXPERIENCE, StatUpgrade.Stat.TREASURES, StatUpgrade.Stat.HELPERS]
const _GENERATIONS: int = 9
const _GROUPS_DE: Array[String] = ["Werte", "Attacken", "Schutz und Heilung", "Unterstützung", "Typen", "Verflucht", "Nur im Pokémarkt", "Item-Fusionen"]
const _GROUPS_EN: Array[String] = ["Stats", "Attacks", "Protection and healing", "Support", "Types", "Cursed", "Only at the Poké Mart", "Item fusions"]


func _initialize() -> void:
	for english: bool in [false, true]:
		Say.is_english = english
		var file: FileAccess = FileAccess.open("res://tools/guide/lists.%s.json" % ("en" if english else "de"), FileAccess.WRITE)
		file.store_string(JSON.stringify({"items": _items(english), "attacks": _attacks(english), "arenas": _arenas(english), "places": _places(english)}, "", false) + "\n")
	quit()


## Groups of items: title and [name, what it does, how often, type or ""]. Fused ones say what they are made of instead of how often.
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
		if item.price > 0:
			often = ("%d coins" if english else "%d Münzen") % item.price
		(groups[_group_of(item)][1] as Array).append([item.title, text, often, _light(item.type) if item.stat == StatUpgrade.Stat.TYPE else ""])
	for fused: StatUpgrade in (load("res://data/round.tres") as RoundData).fusions:
		(groups[-1][1] as Array).append([fused.title, fused.text, "%s + %s" % [_complete(fused.first, english), _complete(fused.second, english)], ""])
	return groups


## "Leftovers (level 3)", the level it needs for a fusion.
func _complete(item: StatUpgrade, english: bool) -> String:
	return ("%s (level\u00a0%d)" if english else "%s (Stufe\u00a0%d)") % [item.title, item.most_levels]


func _group_of(item: StatUpgrade) -> int:
	if item.price > 0:
		return 6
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
			own.append([move.title, category, AttackBook.rules().forms[attack.form].title, attack.text, has_machine, Array(learners.get(move.key, PackedStringArray()) as PackedStringArray)])
		own.sort_custom(func(a: Array, b: Array) -> bool: return (a[0] as String).naturalnocasecmp_to(b[0] as String) < 0)
		all.append([PokeType.title(type), _light(type), own])
	return all


func _light(type: PokeType.Kind) -> String:
	return (PokeType.Kind.find_key(type) as String).to_lower()


## Arenas: title, light, types and from which generation it is open.
func _arenas(english: bool) -> Array:
	var all: Array = []
	for arena: ArenaTable.Arena in ArenaTable.all():
		var names: PackedStringArray = []
		for type: PokeType.Kind in arena.types:
			names.append(PokeType.title(type))
		all.append([arena.title, _light(arena.types[0]), ", ".join(names), ("From generation %d" if english else "Ab Generation %d") % _opens(arena)])
	all.sort_custom(func(a: Array, b: Array) -> bool: return (a[0] as String).naturalnocasecmp_to(b[0] as String) < 0)
	return all


func _opens(arena: ArenaTable.Arena) -> int:
	for generation: int in range(1, _GENERATIONS + 1):
		if arena in ArenaTable.open_in(generation):
			return generation
	return _GENERATIONS + 1


## Where everybody lives: one group per generation, then regional forms and legends. In them [names, light, arenas, the most frequent
## first]. Those of a family who live in the same arenas share a line.
func _places(english: bool) -> Array:
	var groups: Array = []
	for generation: int in range(1, _GENERATIONS + 1):
		groups.append(["Generation %d" % generation, []])
	groups.append(["Regional forms" if english else "Regionalformen", []])
	groups.append(["Legendary" if english else "Legendäre", []])
	var lines: Dictionary[String, Array] = {}
	for number: int in range(1, SpeciesBook.count() + 1):
		var record: SpeciesRecord = SpeciesBook.record(number)
		var group: int = _GENERATIONS + 1 if FamilyBook.is_legend(number) else _GENERATIONS if SpeciesBook.is_regional(number) else SpeciesBook.generation_of(number) - 1
		var arenas: PackedStringArray = []
		for arena: ArenaTable.Arena in _homes(number):
			var opens: int = _opens(arena)
			arenas.append(arena.title if opens <= SpeciesBook.since(number) else "%s (Gen %d)" % [arena.title, opens])
		var first: int = FamilyBook.of(_GENERATIONS).first_stage(number)
		var key: String = "%d %d %s" % [group, number if group > _GENERATIONS else first, ",".join(arenas)]
		if lines.has(key):
			lines[key][0] += ", " + record.title
			continue
		lines[key] = [record.title, _light(record.types[0]), Array(arenas)]
		(groups[group][1] as Array).append(lines[key])
	return groups


## Arenas where somebody is at home from its own generation on, whatever opens later.
func _homes(number: int) -> Array[ArenaTable.Arena]:
	var from: int = SpeciesBook.since(number)
	var share: Dictionary[ArenaTable.Arena, float] = {}
	var missing: Dictionary[ArenaTable.Arena, bool] = {}
	for generation: int in range(from, _GENERATIONS + 1):
		var book: FamilyBook = FamilyBook.of(generation)
		var home: int = book.first_stage(number)
		var here: Array[ArenaTable.Arena] = ArenaTable.homes_of(home, generation)
		for arena: ArenaTable.Arena in ArenaTable.open_in(generation):
			if arena in here:
				share[arena] = maxf(share.get(arena, 0.0), arena.share_of(book.grounds_of(home)))
			else:
				missing[arena] = true
	var always: Array[ArenaTable.Arena] = share.keys()
	always = always.filter(func(arena: ArenaTable.Arena) -> bool: return not missing.has(arena))
	if always.is_empty():
		print("no lasting home: ", SpeciesBook.record(number).title)
		always = share.keys()
	always.sort_custom(func(a: ArenaTable.Arena, b: ArenaTable.Arena) -> bool: return share[a] > share[b] if share[a] != share[b] else a.title < b.title)
	return always
