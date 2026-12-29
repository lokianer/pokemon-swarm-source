extends TestCase
## The data of all kinds of Pokémon and the attack pictures of all types.


func test_all_kinds_are_there() -> void:
	var titles: Dictionary[String, int] = {}
	equal(SpeciesBook.count(), 1082, "kinds")
	for number: int in range(1, SpeciesBook.count() + 1):
		var record: SpeciesRecord = SpeciesBook.record(number)
		equal(record.number, number, "number")
		check(record.title.length() > 1 and record.key != "", "%d has a name" % number)
		check(not titles.has(record.title), "%s is there once" % record.title)
		titles[record.title] = number
		check(record.types.size() in [1, 2], record.title + " has one or two types")
		for value: int in [record.hp, record.attack, record.defense, record.special_attack, record.special_defense, record.speed]:
			check(value >= 1 and value <= 255, record.title + " has possible values")
		check(record.catch_rate >= 3 and record.catch_rate <= 255 and record.experience > 0, record.title + " has catch rate and experience")
	for number: int in [1, 151, 152, 251, 252, 386, 387, 493, 494, 649, 650, 721, 722, 809, 810, 905, 906, 1025, 1026, 1082]:
		equal(SpeciesBook.record(number).generation, SpeciesBook.generation_of(number), "generation of %d" % number)
		check(number <= SpeciesBook.last_of(SpeciesBook.generation_of(number)), "last number of the generation of %d" % number)


## A few by hand, so that a shifted table is noticed.
func test_known_values() -> void:
	var glumanda: SpeciesRecord = SpeciesBook.record(4)
	equal(glumanda.title, "Glumanda", "number 4")
	equal([glumanda.hp, glumanda.attack, glumanda.defense, glumanda.special_attack, glumanda.special_defense, glumanda.speed], [39, 52, 43, 60, 50, 65], "values of Glumanda")
	equal([glumanda.evolutions[0].into, glumanda.evolutions[0].level], [5, 16], "Glumanda evolves")
	equal(glumanda.attacks_at(5).map(func(move: MoveRecord) -> String: return move.title), ["Kratzer", "Glut"], "attacks of Glumanda at level 5")
	var glut: MoveRecord = SpeciesBook.move("ember")
	equal([glut.title, glut.type, glut.power, glut.category, glut.use], ["Glut", PokeType.Kind.FIRE, 40, MoveRecord.Category.SPECIAL, MoveRecord.Use.FLY], "Glut")
	equal(SpeciesBook.move("earthquake").use, MoveRecord.Use.AREA, "Erdbeben hits everybody")
	equal(SpeciesBook.move("scratch").use, MoveRecord.Use.HIT, "Kratzer touches")
	equal(SpeciesBook.record(149).types, [PokeType.Kind.DRAGON, PokeType.Kind.FLYING] as Array[PokeType.Kind], "types of Dragoran")
	check(SpeciesBook.record(150).is_legendary and SpeciesBook.record(151).is_mythical and SpeciesBook.record(172).is_baby, "Mewtu, Mew and Pichu are marked")
	equal(SpeciesBook.record(133).evolutions.size(), 8, "evolutions of Evoli")


func test_evolutions() -> void:
	for number: int in range(1, SpeciesBook.count() + 1):
		var record: SpeciesRecord = SpeciesBook.record(number)
		equal(record.hatches, record.stage == 1, record.title + " hatches only as stage 1")
		equal(record.evolves_from == 0, record.stage == 1, record.title + " has a stage before if it is not stage 1")
		check(record.stage in [1, 2, 3], record.title + " is stage 1 to 3")
		for evolution: EvolutionRecord in record.evolutions:
			check(evolution.into >= 1 and evolution.into <= SpeciesBook.count() and evolution.into != number, record.title + " evolves into somebody")
			equal(SpeciesBook.record(evolution.into).stage, record.stage + 1, "stage after " + record.title)
			equal(evolution.level > 0, evolution.kind == EvolutionRecord.Kind.LEVEL, record.title + " has a level exactly if it evolves by level")
		if record.evolves_from > 0:
			var before: SpeciesRecord = SpeciesBook.record(record.evolves_from)
			check(before.evolutions.any(func(evolution: EvolutionRecord) -> bool: return evolution.into == number), "%s comes from %s" % [record.title, before.title])


## Eleven kinds of the first generation got a baby later. Without the later generations they hatch themselves.
func test_eggs_by_generation() -> void:
	var hatching: Dictionary[int, int] = {}
	for up_to: int in [1, 2, 9]:
		for number: int in range(1, SpeciesBook.count() + 1):
			if SpeciesBook.record(number).hatches_with(up_to):
				hatching[up_to] = hatching.get(up_to, 0) + 1
	equal(hatching[1], 99, "eggs with generation 1")
	equal(hatching[9], 569, "eggs with all generations")
	equal(SpeciesBook.record(26).first_stage(1).title, "Pikachu", "first stage of Raichu in generation 1")
	equal(SpeciesBook.record(26).first_stage().title, "Pichu", "first stage of Raichu")
	equal(SpeciesBook.record(42).evolutions_with(1).size(), 0, "Golbat stays Golbat in generation 1")
	equal(SpeciesBook.record(42).evolutions_with(2).size(), 1, "Iksbat came with generation 2")


func test_everybody_can_attack() -> void:
	var borrowed: int = 0
	for number: int in range(1, SpeciesBook.count() + 1):
		var record: SpeciesRecord = SpeciesBook.record(number)
		var attacks: Array[MoveRecord] = record.attacks_at(1)
		check(not attacks.is_empty() and (attacks[0].power >= 10 or attacks[0].power == 0) and attacks[0].title != "", record.title + " has an attack from the start")
		var level: int = 0
		for learned: LearnedMove in record.moves:
			check(learned.level >= level and learned.level <= 100, record.title + " learns in order")
			level = learned.level
		borrowed += 1 if record.has_borrowed_moves else 0
	equal(borrowed, 10, "kinds with borrowed attacks")


func test_lists() -> void:
	var sum: int = 0
	for generation: int in range(1, SpeciesBook.REGIONAL + 1):
		sum += SpeciesBook.of_generation(generation).size()
		for type: PokeType.Kind in PokeType.Kind.values():
			for record: SpeciesRecord in SpeciesBook.of_type(type, generation):
				check(type in record.types and record.generation == generation, record.title + " belongs into its list")
	equal(sum, SpeciesBook.count(), "all generations together")
	equal(SpeciesBook.of_type(PokeType.Kind.GHOST, 1).map(func(record: SpeciesRecord) -> String: return record.title), ["Nebulak", "Alpollo", "Gengar"], "ghosts of generation 1")
	equal(SpeciesBook.of_type(PokeType.Kind.DARK, 1).size(), 0, "no dark kinds in generation 1")


## Every single picture has a figure in it, normal and shiny.
func test_walking_pictures() -> void:
	for generation: int in range(1, SpeciesBook.GENERATIONS + 1):
		for shiny: bool in [false, true]:
			var sheet: Image = SpeciesBook.sheet(generation, shiny).get_image()
			for record: SpeciesRecord in SpeciesBook.of_generation(generation):
				var strip: AtlasTexture = record.picture(shiny)
				equal(strip.get_size(), Vector2(record.side * 6, record.side), record.title + " has six pictures")
				check(Rect2(Vector2.ZERO, sheet.get_size()).encloses(strip.region), record.title + " lies in the sheet")
				for i: int in 6:
					var used: Rect2i = sheet.get_region(Rect2i(Vector2i(strip.region.position) + Vector2i(i * record.side, 0), Vector2i(record.side, record.side))).get_used_rect()
					check(used.size.x >= 3 and used.size.y >= 10, "%s, picture %d%s" % [record.title, i, " shiny" if shiny else ""])
			await tree.process_frame
	for record: SpeciesRecord in SpeciesBook.of_generation(1):
		check(record.body.get_area() >= 100 and Rect2i(0, 0, record.side, record.side).encloses(record.body), record.title + " has a body")
	for file: String in ["egg", "egg_shiny"]:
		equal((load("res://assets/pokemon/%s.png" % file) as Texture2D).get_size(), Vector2(128, 32), file)


func test_attack_pictures() -> void:
	for type: PokeType.Kind in PokeType.Kind.values():
		for use: MoveRecord.Use in MoveRecord.Use.values():
			var what: String = "%s %d" % [PokeType.title(type), use]
			var picture: EffectPicture = EffectBook.picture(type, use)
			var sheet: Image = picture.texture.atlas.get_image()
			equal(picture.texture.get_size(), Vector2(picture.size.x * picture.count(), picture.size.y), what + " has its size")
			check(picture.duration() > 0.0 and picture.directions in [1, 16], what + " can be played")
			for i: int in picture.count():
				check(not sheet.get_region(Rect2i(Vector2i(picture.texture.region.position) + Vector2i(i * picture.size.x, 0), picture.size)).is_invisible(), "%s, picture %d" % [what, i])
	var ice: EffectPicture = EffectBook.picture(PokeType.Kind.ICE, MoveRecord.Use.FLY)
	equal([ice.frame_at(0.0, Vector2.RIGHT), ice.frame_at(0.0, Vector2.DOWN), ice.frame_at(0.0, Vector2.LEFT), ice.frame_at(0.0, Vector2.UP)], [0, 4, 8, 12], "directions of the ice spear")
	var burst: EffectPicture = EffectBook.picture(PokeType.Kind.NORMAL, MoveRecord.Use.HIT)
	equal(burst.frame_at(99.0), burst.frames - 1, "what plays once stays at the end")
	var flames: EffectPicture = EffectBook.picture(PokeType.Kind.FIRE, MoveRecord.Use.AREA)
	equal(flames.frame_at(flames.duration()), 0, "flames start again")
