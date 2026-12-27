extends TestCase
## What is written over the battlefield has room on every screen and in every letter.

const _WIDTHS: Array[float] = [270.0, 480.0]


func test_every_boss_fits() -> void:
	for wide: float in _WIDTHS:
		var bad: Array[String] = []
		for number: int in range(1, SpeciesBook.count() + 1):
			for legend: bool in [false, true]:
				if not FieldLetters.boss_fits(SpeciesBook.record(number).title, legend, wide):
					bad.append(SpeciesBook.record(number).title)
		check(bad.is_empty(), "%d names do not fit on %.0f: %s" % [bad.size(), wide, bad.slice(0, 5)])


## Any two that can come together, in small letters if there is no other way.
func test_two_bosses_fit() -> void:
	var strong: Dictionary[int, bool] = {}
	for generation: int in range(1, SpeciesBook.GENERATIONS + 1):
		for type: PokeType.Kind in PokeType.Kind.values() as Array[PokeType.Kind]:
			for number: int in FamilyBook.of(generation).strongest_of(type):
				strong[number] = true
	var longest: Array[int] = strong.keys()
	longest.sort_custom(func(a: int, b: int) -> bool: return SpeciesBook.record(a).title.length() > SpeciesBook.record(b).title.length())
	longest = longest.slice(0, 40)
	for wide: float in _WIDTHS:
		var bad: Array[String] = []
		for first: int in longest:
			for second: int in longest:
				var title: String = FieldLetters.boss_title(SpeciesBook.record(first), SpeciesBook.record(second))
				if first != second and not FieldLetters.boss_fits(title, false, wide):
					bad.append(title)
		check(bad.is_empty(), "%d pairs do not fit on %.0f: %s" % [bad.size(), wide, bad.slice(0, 5)])


func test_the_bar_names_both_bosses() -> void:
	var letters: FieldLetters = FieldLetters.new()
	letters.size = Vector2(480, 270)
	letters.show_boss(SpeciesBook.record(143), false, 1.0, SpeciesBook.record(6))
	equal(letters._boss, "RELAXO & GLURAK", "both of them")
	letters.show_boss(SpeciesBook.record(6), false, 0.5)
	equal(letters._boss, "GLURAK", "the one who is left")
	near(letters.shown_share(), 1.0, "the bar glides on", 0.001)
	letters.free()


func test_every_message_fits() -> void:
	var longest: String = ""
	for number: int in range(1, SpeciesBook.count() + 1):
		if SpeciesBook.record(number).title.length() > longest.length():
			longest = SpeciesBook.record(number).title
	var messages: Array[String] = [
		Say.text("Schwarm: %s!") % longest, Say.text("%s entwickelt sich!") % longest, Say.text("%s wurde zu %s!") % [longest, longest],
		Say.text("Ein legendärer Boss kommt!"), Say.text("Boss: %s!") % longest, Say.text("Legendär: %s!") % longest,
		Say.text("%s flieht!") % longest, Say.text("%s ist besiegt!") % longest, Say.text("Wiederbelebt!")]
	for wide: float in _WIDTHS:
		for text: String in messages:
			var lines: Array[String] = FieldLetters.lines_for(text, wide)
			check(lines.size() <= 2, "%s on %.0f: %s" % [text, wide, lines])
			for line: String in lines:
				check(Lettering.width(FieldLetters.NEWS, line) <= wide - 24.0, "too long on %.0f: %s" % [wide, line])
				check(not Lettering.has_gaps(FieldLetters.NEWS, line) and not line.contains("ß"), "letters of %s" % line)


func test_every_arena_fits() -> void:
	for wide: float in _WIDTHS:
		for arena: ArenaData in ArenaBook.all():
			var font: FontFile = FieldLetters.title_font(arena.title, wide)
			check(Lettering.width(font, FieldLetters.capitals(arena.title)) <= wide - 24.0, "%s on %.0f" % [arena.title, wide])
			check(font == Lettering.LARGE or font == Lettering.MEDIUM, "large letters for %s on %.0f" % [arena.title, wide])


## The bar shows a boss from the moment it is there until it is gone, and a new one starts full.
func test_a_new_boss_starts_with_its_own_health() -> void:
	var letters: FieldLetters = FieldLetters.new()
	letters.size = Vector2(480, 270)
	letters.show_boss(SpeciesBook.record(143), false, 1.0)
	letters.show_boss(SpeciesBook.record(143), false, 0.2)
	near(letters.shown_share(), 1.0, "it glides", 0.001)
	letters.hide_boss()
	letters.show_boss(SpeciesBook.record(144), true, 0.7)
	near(letters.shown_share(), 0.7, "a legend that comes back wounded", 0.001)
	letters.free()
