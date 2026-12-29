extends TestCase
## Every move of the games becomes an attack: its values, its form and its line of text.

## A few by hand for every rule of the table in docs/design.md, so that a changed order is noticed.
const _FORMS: Dictionary[AttackData.Form, Array] = {
	AttackData.Form.QUAKE: ["earthquake", "hyper_voice", "explosion", "snore"],
	AttackData.Form.CHAIN: ["fury_attack", "double_kick", "thunder_shock", "thunderbolt"],
	AttackData.Form.POOL: ["fire_spin", "wrap", "sludge_bomb", "poison_sting"],
	AttackData.Form.ORBIT: ["rollout", "rapid_spin", "outrage", "gyro_ball"],
	AttackData.Form.RUSH: ["quick_attack", "take_down", "flare_blitz", "extreme_speed"],
	AttackData.Form.SLASH: ["scratch", "tackle", "vine_whip", "bite"],
	AttackData.Form.FAN: ["razor_leaf", "gust", "swift", "rock_slide"],
	AttackData.Form.IMPACT: ["solar_beam", "hydro_pump", "stone_edge", "fire_blast"],
	AttackData.Form.BEAM: ["flamethrower", "ice_beam", "water_pulse", "psychic"],
	AttackData.Form.SHOT: ["ember", "absorb", "water_gun", "rock_throw"],
}

var _lessons: Dictionary = {}


func test_values_of_moves() -> void:
	var quake: MoveRecord = SpeciesBook.move("earthquake")
	equal([quake.pp, quake.accuracy, quake.target, quake.contact], [10, 100, MoveRecord.Target.ALL, false], "Erdbeben")
	var quick: MoveRecord = SpeciesBook.move("quick_attack")
	equal([quick.priority, quick.contact, quick.target], [1, true, MoveRecord.Target.ONE], "Ruckzuckhieb comes first")
	var kick: MoveRecord = SpeciesBook.move("double_kick")
	equal([kick.strikes, kick.strikes_vary], [2, false], "Doppelkick strikes twice")
	check(SpeciesBook.move("fury_attack").strikes_vary, "Furienschlag strikes as often as it likes")
	check(SpeciesBook.move("hyper_voice").sound and SpeciesBook.move("water_pulse").pulse and SpeciesBook.move("gust").wind, "sound, pulse and wind")
	check(SpeciesBook.move("explosion").explosion and SpeciesBook.move("slash").slicing and SpeciesBook.move("bite").biting, "explosion, slicing and biting")
	check(SpeciesBook.move("shadow_ball").ballistic and not SpeciesBook.move("ember").ballistic, "ballistic")
	near(SpeciesBook.move("absorb").drain, 0.5, "Absorber heals half")
	check(SpeciesBook.move("take_down").recoil > 0.2 and SpeciesBook.move("take_down").recoil < 0.3, "Bodycheck hurts its user")
	var burns: Array[MoveExtra] = SpeciesBook.move("ember").extras
	equal([burns.size(), burns[0].kind, burns[0].chance], [1, MoveExtra.Kind.BURN, 0.1], "Glut burns one in ten")


func test_rules_of_the_forms() -> void:
	equal(AttackData.Form.size(), 10, "forms")
	for form: AttackData.Form in _FORMS:
		for key: String in _FORMS[form]:
			var found: AttackData.Form = AttackBook.form_by_rules(SpeciesBook.move(key))
			equal(AttackData.Form.keys()[found], AttackData.Form.keys()[form], SpeciesBook.move(key).title)


## Chosen by hand: the form, the pictures and the icon belong to the move and not to its type.
func test_moves_with_a_look_of_their_own() -> void:
	var chosen: Dictionary[String, AttackData.Form] = {
		"weather_ball": AttackData.Form.SHOT, "karate_chop": AttackData.Form.SLASH, "bubble": AttackData.Form.SHOT, "signal_beam": AttackData.Form.BEAM, "hidden_power": AttackData.Form.QUAKE, "feint": AttackData.Form.SLASH, "pay_day": AttackData.Form.FAN, "tri_attack": AttackData.Form.SHOT, "judgment": AttackData.Form.IMPACT,
		"mega_punch": AttackData.Form.SHOT, "mega_kick": AttackData.Form.SHOT, "leaf_blade": AttackData.Form.SLASH, "sludge_bomb": AttackData.Form.IMPACT, "anchor_shot": AttackData.Form.SHOT, "psychic": AttackData.Form.QUAKE,
		"wood_hammer": AttackData.Form.IMPACT, "gear_grind": AttackData.Form.ORBIT, "aura_sphere": AttackData.Form.SHOT, "bone_rush": AttackData.Form.CHAIN, "solar_beam": AttackData.Form.BEAM, "electroweb": AttackData.Form.POOL,
	}
	var parts: Dictionary[AttackData.Form, EffectBook.Part] = {
		AttackData.Form.SHOT: EffectBook.Part.FLY, AttackData.Form.QUAKE: EffectBook.Part.WAVE, AttackData.Form.SLASH: EffectBook.Part.MARK, AttackData.Form.FAN: EffectBook.Part.FAN, AttackData.Form.IMPACT: EffectBook.Part.FALL,
	}
	for key: String in chosen:
		var attack: AttackData = AttackBook.for_key(key)
		equal(attack.form, chosen[key], "form of " + attack.title)
		check(attack.icon != EffectBook.icon(attack.type, attack.form), attack.title + " has its own icon")
		check(parts.get(attack.form, -1) == -1 or TypeLook.of_attack(attack).own.has(parts[attack.form]), attack.title + " shows its own picture")
	var ember: AttackData = AttackBook.for_key("ember")
	check(TypeLook.of_attack(ember) == TypeLook.of(ember.type), "without pictures of its own it looks like its type")
	for key: String in ["body_slam", "fly", "dive"]:
		check(TypeLook.of_attack(AttackBook.for_key(key)).himself and AttackBook.for_key(key).form == AttackData.Form.IMPACT, key + ": the user falls down himself")
	for key: String in ["bide", "double_edge", "giga_impact", "rock_climb", "flail", "guillotine", "fling", "natural_gift", "spit_up"]:
		check(AttackBook.for_key(key) == null, key + " is gone")
	var triple: Array[MoveExtra] = SpeciesBook.move("tri_attack").extras
	equal([triple.size(), triple[0].kind, triple[0].chance], [1, MoveExtra.Kind.ANY, 0.2], "Triplette does one of three things")


func test_every_move_is_an_attack() -> void:
	var count: Dictionary[AttackData.Form, int] = {}
	for key: String in SpeciesBook.move_keys():
		var move: MoveRecord = SpeciesBook.move(key)
		var attack: AttackData = AttackBook.for_move(move)
		count[attack.form] = count.get(attack.form, 0) + 1
		check(attack == AttackBook.for_move(move), move.title + " is made once")
		equal([attack.title, attack.type, attack.key], [move.title, move.type, move.key], "name and type of " + move.title)
		equal(attack.levels.size(), 5, move.title + " has five levels")
		check(attack.text.length() > 8 and attack.text.length() <= 90 and not "%" in attack.text.replace(" %", ""), "line of %s: %s" % [move.title, attack.text])
		for level: AttackLevel in attack.levels:
			check(level.power > 0.0 and level.cooldown > 0.2 and level.count > 0 and level.text != "", move.title + " has values")
	equal(count.size(), 10, "every form is used")


## The first card always has something new to offer, and nearly everybody has four attacks when the first boss comes.
func test_everybody_has_attacks() -> void:
	var short: Dictionary[String, bool] = {}
	for number: int in range(1, SpeciesBook.count() + 1):
		var record: SpeciesRecord = SpeciesBook.record(number)
		check(AttackBook.first_for(record) in AttackBook.learnable(record, 5), record.title + " starts with one it knows")
		for level: int in [5, 10, 14, 25, 40, 100]:
			var known: Array[AttackData] = AttackBook.learnable(record, level)
			var least: int = 2 if level < 10 else 3 if level < 14 else 4
			check(known.size() >= 1 + int(level >= 10), "%s has %d attacks at level %d" % [record.title, known.size(), level])
			if known.size() < least:
				short[record.title] = true
			var different: Dictionary[AttackData, bool] = {}
			for attack: AttackData in known:
				different[attack] = true
			equal(different.size(), known.size(), "%s has none twice at level %d" % [record.title, level])
			for move: MoveRecord in record.attacks_at(level):
				check(AttackBook.for_move(move) in known, "%s keeps %s of its own" % [record.title, move.title])
	check(short.size() <= 25, "%d kinds have fewer: %s" % [short.size(), ", ".join(short.keys())])


## Everybody helps with an attack that the kind can learn in some way, and those who evolve later help with stronger ones.
func test_everybody_can_help() -> void:
	var different: Dictionary[AttackData, bool] = {}
	for number: int in range(1, SpeciesBook.count() + 1):
		var record: SpeciesRecord = SpeciesBook.record(number)
		var attack: AttackData = AttackBook.for_helper(record)
		different[attack] = true
		check(AttackBook.possible(record).any(func(one: LearnedMove) -> bool: return one.move == attack.move) or _teaches(record, attack.key), "%s can have %s" % [record.title, attack.title])
	check(different.size() > 300, "a good mixture: %d" % different.size())
	equal([6, 25, 150, 1028].map(func(number: int) -> String: return AttackBook.for_helper(SpeciesBook.record(number)).key), ["flamethrower", "thunder_shock", "psychic", "thunder"], "some of them")


## Whether the kind learns it in the games, by itself or with the help of somebody.
func _teaches(record: SpeciesRecord, key: String) -> bool:
	if _lessons.is_empty():
		_lessons = JSON.parse_string(FileAccess.get_file_as_string("res://assets/pokemon/lessons.json"))
	var found: Dictionary = _lessons[record.key if record.number > SpeciesBook.last_of(SpeciesBook.GENERATIONS) else str(record.number)]
	return key in found["other"] or (found["level"] as Array).any(func(one: Array) -> bool: return one[1] == key)


## The lists are those of the games: nobody is offered an attack that neither the kind nor a stage before it can learn.
func test_nobody_has_foreign_attacks() -> void:
	var strangers: Array[String] = []
	var kept: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://data/attacks/kept.json"))
	for kind: String in kept: # chosen by hand
		var own: Array[LearnedMove] = AttackBook.possible(SpeciesBook.record(range(1, SpeciesBook.count() + 1).filter(func(number: int) -> bool: return SpeciesBook.record(number).key == kind)[0]))
		for move: String in kept[kind]:
			check(own.any(func(one: LearnedMove) -> bool: return one.move.key == move and maxi(5, one.level) == roundi((kept[kind] as Dictionary)[move] as float)), "%s keeps %s" % [kind, move])
	for number: int in range(1, SpeciesBook.count() + 1):
		var record: SpeciesRecord = SpeciesBook.record(number)
		for one: LearnedMove in AttackBook.possible(record):
			var stage: SpeciesRecord = record
			while not _teaches(stage, one.move.key) and stage.evolves_from > 0:
				stage = SpeciesBook.record(stage.evolves_from)
			if not _teaches(stage, one.move.key) and not (kept.get(record.key, {}) as Dictionary).has(one.move.key) and not record.title in strangers:
				strangers.append(record.title)
	equal(strangers, ["Karpador", "Ditto", "Icognito", "Farbeagle", "Gufa", "Cosmog", "Cosmovum"] as Array[String], "those who learn next to nothing")
	for wanted: Array in [["pikachu", "electro_ball"], ["machop", "karate_chop"], ["krabby", "bubble"], ["cubone", "bone_club"], ["wobbuffet", "counter"], ["golem", "steamroller"]]:
		var record: SpeciesRecord = SpeciesBook.record(range(1, SpeciesBook.count() + 1).filter(func(number: int) -> bool: return SpeciesBook.record(number).key == wanted[0])[0])
		check(AttackBook.possible(record).any(func(one: LearnedMove) -> bool: return one.move.key == wanted[1]), "%s learns %s" % wanted)


## Who learns enough gets nothing that is not its own. The others are taught something, and only the last few inherit.
func test_who_knows_little_inherits() -> void:
	var own: Array[MoveRecord] = SpeciesBook.record(4).attacks_at(40)
	equal(AttackBook.learnable(SpeciesBook.record(4), 40).size(), own.size(), "Glumanda needs no help")
	var strangers: Array[String] = []
	for number: int in range(1, SpeciesBook.count() + 1):
		var record: SpeciesRecord = SpeciesBook.record(number)
		var possible: Array[String] = []
		for learned: LearnedMove in record.moves + record.taught:
			possible.append(learned.move.key)
		for level: int in [5, 14, 40, 100]:
			if _keys(AttackBook.learnable(record, level)).any(func(key: String) -> bool: return not key in possible) and not record.title in strangers:
				strangers.append(record.title)
	check(strangers.size() <= 30, "%d kinds use something they never learn in the games: %s" % [strangers.size(), ", ".join(strangers)])
	check(not "Pikachu" in strangers and not "Machollo" in strangers, "nobody that can be taught enough")
	var fish: Array[String] = _keys(AttackBook.learnable(SpeciesBook.record(129), 25))
	check(fish.all(func(key: String) -> bool: return key == "tackle" or SpeciesBook.move(key).type == PokeType.Kind.WATER), "Karpador is only taught water: %s" % ", ".join(fish))
	check(AttackBook.learnable(SpeciesBook.record(132), 40).size() > 200, "Ditto can use everything")
	var letter: Array[String] = _keys(AttackBook.learnable(SpeciesBook.record(201), 25))
	check("hidden_power" in letter and "confusion" in letter, "Icognito has no family, so it gets what is usual for its type: %s" % ", ".join(letter))
	for type: PokeType.Kind in PokeType.Kind.values():
		var usual: Array[LearnedMove] = SpeciesBook.usual_moves(type)
		equal(usual.size(), 4, "usual moves of " + PokeType.title(type))
		for i: int in usual.size():
			equal(usual[i].move.type, type, "type of " + usual[i].move.title)
			check(usual[i].move.power > 0 and (i == 0 or usual[i].level >= usual[i - 1].level), usual[i].move.title + " can be used and comes in order")


func _keys(attacks: Array[AttackData]) -> Array[String]:
	var keys: Array[String] = []
	for attack: AttackData in attacks:
		keys.append(attack.key)
	return keys
