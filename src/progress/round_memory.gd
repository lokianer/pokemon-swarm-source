class_name RoundMemory
extends RefCounted
## Turns what a running round consists of into tables for a file and back. The Battlefield puts the whole together, see
## Battlefield.remember() and Battlefield.resume().
##
## Numbers come back from JSON as floats and keys as texts. What does not make sense is left out, never trusted.

const VERSION: int = 1


static func of_setup(setup: RoundSetup) -> Dictionary:
	return {
		"leader": setup.leader,
		"shiny": setup.shiny,
		"generation": setup.generation,
		"world_seed": setup.world_seed,
		"is_first": setup.is_first,
		"director": setup.director,
		"mode": setup.mode,
		"day": setup.day,
		"date": setup.date,
		"league": setup.league,
		"challenge": setup.challenge.code() if setup.challenge else "",
		"gift": setup.gift,
		"nature": setup.nature,
		"rival_wins": setup.rival_wins,
		"starters_from": setup.starters_from.duplicate(),
		"grade": setup.grade,
		"badges": setup.badges,
		"hearts": setup.hearts,
		"stars": setup.stars,
		"coins": setup.coins,
		"second_colours": Array(setup.second_colours),
		"perks": setup.perks.duplicate(),
		"nickname": setup.nickname,
		"fossils": setup.fossils.duplicate(),
		"helpers": setup.helpers.duplicate(),
		"shiny_helpers": setup.shiny_helpers.duplicate(),
		"prepared": [setup.prepared.from, setup.prepared.into] if setup.prepared else [],
		"evolves_into": setup.evolves_into.duplicate(),
		"evolves_at": setup.evolves_at.duplicate(),
		"branches": setup.branches.duplicate(),
	}


## Null if nobody could play this round.
static func setup_from(data: Dictionary, stage: StageSetup) -> RoundSetup:
	var setup: RoundSetup = RoundSetup.new()
	setup.leader = int(_number(data, "leader"))
	if not _exists(setup.leader) or stage == null:
		return null
	setup.stage = stage
	setup.shiny = data.get("shiny") == true
	setup.generation = clampi(int(_number(data, "generation", 1.0)), 1, SpeciesBook.GENERATIONS)
	setup.world_seed = int(_number(data, "world_seed"))
	setup.is_first = data.get("is_first") == true
	setup.director = _number(data, "director", setup.director)
	setup.mode = _mode(data)
	setup.day = maxi(0, int(_number(data, "day")))
	setup.date = maxi(0, int(_number(data, "date")))
	setup.league = clampi(int(_number(data, "league")), 0, SpeciesBook.GENERATIONS)
	if setup.mode == RoundMode.Kind.LEAGUE and setup.league == 0:
		return null
	if setup.mode == RoundMode.Kind.CHALLENGE:
		setup.challenge = Challenge.read(str(data.get("challenge", "")))
		if setup.challenge == null:
			return null
	setup.gift = str(data.get("gift", ""))
	setup.nature = str(data.get("nature", ""))
	setup.rival_wins = maxi(0, int(_number(data, "rival_wins")))
	if data.has("starters_from"): # older ones do not have it
		setup.starters_from.assign(range(1, setup.generation + 1).filter(func(generation: int) -> bool: return float(generation) in _list(data, "starters_from") or generation in _list(data, "starters_from")))
	setup.grade = clampi(int(_number(data, "grade")), 0, RoundMode.GRADES.size() - 1)
	setup.badges = maxi(0, int(_number(data, "badges")))
	setup.hearts = maxi(0, int(_number(data, "hearts")))
	setup.coins = maxi(0, int(_number(data, "coins")))
	setup.stars = clampi(int(_number(data, "stars")), 0, Prestige.MOST)
	setup.second_colours = moves(_list(data, "second_colours"))
	var perks: Dictionary = _table(data, "perks")
	for key: String in moves(perks.keys()):
		setup.perks[key] = clampi(int(_number(perks, key)), 0, MoveMastery.Perk.size() - 1)
	setup.nickname = DexEntry.clean_name(str(data.get("nickname", "")))
	setup.fossils = species(_list(data, "fossils")).filter(func(number: int) -> bool: return number in FossilBook.all())
	setup.helpers = species(_list(data, "helpers"))
	setup.shiny_helpers = species(_list(data, "shiny_helpers"))
	var prepared: Array[int] = species(_list(data, "prepared"))
	if prepared.size() == 2:
		setup.prepared = EvolutionThing.new(prepared[0], prepared[1])
	var into: Dictionary[int, float] = numbers(_table(data, "evolves_into"))
	var at: Dictionary[int, float] = numbers(_table(data, "evolves_at"))
	for number: int in into:
		if _exists(number) and _exists(int(into[number])) and at.has(number):
			setup.evolves_into[number] = int(into[number])
			setup.evolves_at[number] = int(at[number])
	var branches: Dictionary[int, float] = numbers(_table(data, "branches"))
	for number: int in branches:
		if _exists(number):
			setup.branches[number] = int(branches[number])
	return setup


static func of_stage(stage: StageSetup) -> Dictionary:
	var families: Dictionary = {}
	for type: PokeType.Kind in stage.families:
		families[type] = Array(stage.families[type])
	return {
		"arena": String(stage.arena),
		"families": families,
		"target": stage.target,
		"defeated": stage.defeated.duplicate(),
		"prices": stage.prices.duplicate(),
		"seconds": stage.seconds.duplicate(),
		"boss": stage.boss,
		"boss_is_legend": stage.boss_is_legend,
		"boss_fights": stage.boss_fights,
		"gym": stage.gym,
		"partner": stage.partner,
		"boss_health": stage.boss_health,
		"is_finale": stage.is_finale,
	}


## Null if the arena or its inhabitants are not known any more.
static func stage_from(data: Dictionary) -> StageSetup:
	var stage: StageSetup = StageSetup.new()
	stage.arena = StringName(str(data.get("arena", "")))
	if ArenaTable.find(stage.arena) == null:
		return null
	var families: Dictionary = _table(data, "families")
	for type: PokeType.Kind in PokeType.Kind.values() as Array[PokeType.Kind]:
		var living: Array[int] = species(_list(families, str(type)))
		if living.is_empty():
			return null
		stage.families[type] = PackedInt32Array(living)
	stage.target = int(_number(data, "target"))
	var defeated: Dictionary[int, float] = numbers(_table(data, "defeated"))
	for number: int in defeated:
		stage.defeated[number] = int(defeated[number])
	var prices: Dictionary[int, float] = numbers(_table(data, "prices"))
	for number: int in prices:
		stage.prices[number] = int(prices[number])
	stage.seconds = species(_list(data, "seconds"))
	stage.boss = int(_number(data, "boss"))
	if stage.boss != 0 and not _exists(stage.boss):
		return null
	stage.boss_is_legend = data.get("boss_is_legend") == true
	stage.gym = int(_number(data, "gym")) if GymBook.find(int(_number(data, "gym"))) else 0
	stage.partner = int(_number(data, "partner")) if _exists(int(_number(data, "partner"))) else 0
	stage.boss_fights = maxi(1, int(_number(data, "boss_fights", 1.0)))
	stage.is_finale = data.get("is_finale") == true and stage.boss > 0
	stage.boss_health = clampf(_number(data, "boss_health", 1.0), 0.01, 1.0)
	return stage


static func of_result(result: RoundResult) -> Dictionary:
	return {
		"won": result.won,
		"mode": result.mode,
		"day": result.day,
		"league": result.league,
		"challenge": result.challenge,
		"gift": result.gift,
		"rivals": result.rivals.duplicate(),
		"gangs": result.gangs,
		"alphas": result.alphas,
		"spent": result.spent,
		"deeds": _deeds_of(result),
		"grade": result.grade,
		"badges": result.badges.duplicate(),
		"fossils": result.fossils.duplicate(),
		"shinies": result.shinies.duplicate(),
		"history": Array(result.history),
		"cards": result.cards.duplicate(true),
		"seconds": result.seconds,
		"level": result.level,
		"defeated": result.defeated,
		"defeated_by_species": result.defeated_by_species.duplicate(),
		"leader_stages": result.leader_stages.duplicate(),
		"stages": result.stages,
		"bosses": result.bosses.duplicate(),
		"fastest_boss": result.fastest_boss,
		"finale": [result.finale_boss, result.finale_seconds],
		"boss_damage": result.boss_damage.duplicate(),
		"arenas": result.arenas.map(func(id: StringName) -> String: return String(id)),
		"damage_by_move": result.damage_by_move.duplicate(),
		"learned": result.learned.duplicate(),
		"director": result.director,
	}


static func _deeds_of(result: RoundResult) -> Dictionary:
	var all: Dictionary = {}
	for number: int in result.deeds:
		all[number] = result.deeds[number].to_list()
	return all


static func result_from(data: Dictionary) -> RoundResult:
	var result: RoundResult = RoundResult.new()
	result.won = data.get("won") == true
	result.mode = _mode(data)
	result.day = maxi(0, int(_number(data, "day")))
	result.league = clampi(int(_number(data, "league")), 0, SpeciesBook.GENERATIONS)
	result.challenge = str(data.get("challenge", ""))
	result.gift = str(data.get("gift", ""))
	var deeds: Dictionary = _table(data, "deeds")
	for number: Variant in deeds:
		if _exists(int(str(number))) and deeds[number] is Array:
			result.deeds[int(str(number))] = Deeds.from_list(deeds[number] as Array)
	result.gangs = maxi(0, int(_number(data, "gangs")))
	result.alphas = maxi(0, int(_number(data, "alphas")))
	result.spent = maxi(0, int(_number(data, "spent")))
	result.rivals = species(_list(data, "rivals"))
	result.grade = clampi(int(_number(data, "grade")), 0, RoundMode.GRADES.size() - 1)
	result.badges = _whole(_list(data, "badges"))
	result.fossils = species(_list(data, "fossils"))
	result.shinies = species(_list(data, "shinies"))
	result.history = PackedInt32Array(_whole(_list(data, "history")))
	for card: Variant in _list(data, "cards"):
		var pair: Array = card if card is Array else []
		if pair.size() == 2 and is_number(pair[0]) and pair[1] is String and SpeciesBook.has_move(pair[1] as String):
			result.cards.append([maxi(0, int(pair[0] as float)), pair[1]])
	result.seconds = int(_number(data, "seconds"))
	result.level = int(_number(data, "level"))
	result.defeated = int(_number(data, "defeated"))
	result.leader_stages = _whole(_list(data, "leader_stages"))
	result.stages = int(_number(data, "stages"))
	result.bosses = _whole(_list(data, "bosses"))
	result.fastest_boss = int(_number(data, "fastest_boss"))
	var finale: Array[int] = _whole(_list(data, "finale"))
	if finale.size() == 2 and _exists(finale[0]):
		result.finale_boss = finale[0]
		result.finale_seconds = maxi(1, finale[1])
	result.director = _number(data, "director")
	for id: Variant in _list(data, "arenas"):
		result.arenas.append(StringName(str(id)))
	var defeated: Dictionary[int, float] = numbers(_table(data, "defeated_by_species"))
	for number: int in defeated:
		result.defeated_by_species[number] = int(defeated[number])
	var hurt: Dictionary[int, float] = numbers(_table(data, "boss_damage"))
	for number: int in hurt:
		result.boss_damage[number] = hurt[number]
	var damage: Dictionary = _table(data, "damage_by_move")
	for key: String in damage:
		result.damage_by_move[key] = _number(damage, key)
	var learned: Dictionary = _table(data, "learned")
	for number: Variant in learned:
		if _exists(int(str(number))) and learned[number] is Array or learned[number] is PackedStringArray:
			result.learned[int(str(number))] = moves(Array(learned[number]))
	return result


## Whether a file holds a round that can go on. Cheap enough for the menu.
static func is_usable(run: Dictionary) -> bool:
	if int(_number(run, "version")) != VERSION:
		return false
	var stage: StageSetup = stage_from(_table(run, "stage"))
	return setup_from(_table(run, "setup"), stage) != null and _exists(int(_number(run, "species"))) and _number(run, "hp") >= 1.0


#region Reading
static func place(value: Variant) -> Vector2:
	var pair: Array = value if value is Array else []
	return Vector2(pair[0] as float, pair[1] as float) if pair.size() == 2 and pair.all(is_number) else Vector2.ZERO


## Lists of a name or a number, as a text, and its level.
static func pairs(data: Dictionary, key: String) -> Array[Array]:
	var found: Array[Array] = []
	for one: Variant in _list(data, key):
		var pair: Array = one if one is Array else []
		if pair.size() == 2 and is_number(pair[1]) and int(pair[1] as float) > 0:
			found.append([str(int(pair[0] as float)) if is_number(pair[0]) else str(pair[0]), int(pair[1] as float)])
	return found


static func is_number(value: Variant) -> bool:
	return (value is float or value is int) and is_finite(value as float)


## Keys of moves that exist.
static func moves(list: Array) -> PackedStringArray:
	var found: PackedStringArray = []
	for key: Variant in list:
		if key is String and SpeciesBook.has_move(key as String) and not key in found:
			found.append(key as String)
	return found


## National numbers that exist.
static func species(list: Array) -> Array[int]:
	return _whole(list).filter(_exists)


## A table with national numbers as its keys.
static func numbers(data: Dictionary) -> Dictionary[int, float]:
	var found: Dictionary[int, float] = {}
	for key: Variant in data:
		if is_number(data[key]) and str(key).is_valid_int():
			found[str(key).to_int()] = data[key]
	return found


static func _whole(list: Array) -> Array[int]:
	var found: Array[int] = []
	for value: Variant in list:
		if is_number(value):
			found.append(int(value as float))
	return found


static func _mode(data: Dictionary) -> RoundMode.Kind:
	return clampi(int(_number(data, "mode")), 0, RoundMode.Kind.size() - 1) as RoundMode.Kind


static func _exists(number: int) -> bool:
	return number >= 1 and number <= SpeciesBook.count()


static func _number(data: Dictionary, key: String, fallback: float = 0.0) -> float:
	var value: Variant = data.get(key)
	return value if is_number(value) else fallback


static func _list(data: Dictionary, key: String) -> Array:
	var value: Variant = data.get(key)
	return value if value is Array else []


static func _table(data: Dictionary, key: String) -> Dictionary:
	var value: Variant = data.get(key)
	return value if value is Dictionary else {}
#endregion
