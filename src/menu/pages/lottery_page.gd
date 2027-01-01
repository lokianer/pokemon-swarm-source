class_name LotteryPage
extends MenuPage
## The lot of the day: drawing it, what it brought, and what there is to win.


func title() -> String:
	return Say.text("GLÜCKSLOS")


func rows() -> Array[Array]:
	return [[&"draw"], [&"prizes"], [BACK]]


func heights() -> Array[float]:
	return [100.0, 80.0, 60.0]


func _lot() -> Lottery:
	return profile.lottery


func _is_open() -> bool:
	return _lot().is_open(profile.today())


func _has_result() -> bool:
	return not _is_open() and _lot().prize != Lottery.Prize.NONE


func _is_shiny() -> bool:
	return _has_result() and _lot().prize == Lottery.Prize.SHINY


func _hero(entry: StringName) -> int:
	if entry == &"draw" and _has_result():
		return _lot().amount if _is_shiny() else _lot().winner
	return 113


func kind(entry: StringName) -> PokeType.Kind:
	if entry == &"draw" and _has_result():
		return SpeciesBook.record(_hero(entry)).types[0]
	return PokeType.Kind.FAIRY if entry == &"draw" else PokeType.Kind.ELECTRIC if entry == &"prizes" else PokeType.Kind.NORMAL


func look(entry: StringName) -> EntryLook:
	match entry:
		&"draw":
			if _is_open():
				return EntryLook.make(Say.text("LOS ZIEHEN"), Lettering.LARGE, [Say.text("Einmal am Tag")], kind(entry), HeroBook.picture(_hero(entry)))
			return EntryLook.make(Lottery.text_of(profile.lot_of_today()), Lettering.LARGE, [Say.text("Morgen wieder")], kind(entry), GoalPosters.picture(profile, _hero(entry)))
		&"prizes":
			return EntryLook.make(Say.text("GEWINNE"), Lettering.MEDIUM, [Say.text("Für 0 bis 5 Endziffern")], kind(entry))
	return super(entry)


func upper_key(entry: StringName) -> String:
	return "lottery %s %s" % [entry, _is_open()]


func upper(entry: StringName) -> PageView:
	if entry == &"draw" and _is_shiny():
		return RewardUpper.new(poster(entry), room, true, true)
	return super(entry)


func poster(entry: StringName) -> Poster:
	var show: Poster = Poster.make(kind(entry), Say.text("GLÜCKSLOS"), "", [], HeroBook.picture(_hero(entry)))
	match entry:
		&"draw" when _has_result():
			_show_result(show)
		&"draw":
			show.headline = Say.text("LOS VON HEUTE")
			show.lines = _wrapped(Say.text("Jedes deiner Pokémon hat %d Nummern. Je mehr Endziffern zur gezogenen passen, desto besser der Gewinn.") % Lottery.EACH)
		&"prizes":
			_show_prizes(show)
		_:
			return super(entry)
	show.flock = Flock.of(show.kind, profile)
	return show


func _show_result(show: Poster) -> void:
	var lot: Lottery = _lot()
	show.hero = HeroBook.picture(lot.amount, true) if _is_shiny() else GoalPosters.picture(profile, lot.winner)
	show.kicker = LocalText.many(lot.hits, Say.text("RICHTIGE ZIFFER"), Say.text("RICHTIGE ZIFFERN"))
	show.headline = Lottery.text_of(profile.lot_of_today())
	show.lines = _wrapped(Say.text("%s hat %s.") % [SpeciesBook.record(lot.winner).title, Lottery.text_of(profile.lot_number(lot.winner))])
	show.lines.append_array(_wrapped(prize_text()))


## What was won.
func prize_text() -> String:
	var lot: Lottery = _lot()
	match lot.prize:
		Lottery.Prize.LEVELS:
			return Say.text("Gewinn: %d Level für das Nest.") % lot.amount
		Lottery.Prize.MARK:
			return Say.text("Gewinn: eine Marke für das Nest.")
		Lottery.Prize.THING:
			var from: int = SpeciesBook.record(lot.amount).evolves_from
			return Say.text("Gewinn: %s für %s, liegt im Beutel.") % [EvolutionThing.new(from, lot.amount).title(), SpeciesBook.record(from).title]
		Lottery.Prize.SHINY:
			return Say.text("Hauptgewinn: ein schillerndes %s!") % SpeciesBook.record(lot.amount).title
		Lottery.Prize.ITEM when not lot.items.is_empty():
			return Say.text("Gewinn: %s für die nächste Runde.") % Lottery.item(lot.items[-1]).title
		Lottery.Prize.ITEM:
			return Say.text("Der Gewinn ist schon benutzt.")
	return ""


func _show_prizes(show: Poster) -> void:
	var levels: Vector2i = GrowthRules.values().lot_levels
	show.headline = Say.text("GEWINNE")
	show.lines = _wrapped(Say.text("Chance auf mindestens diesen Gewinn. Sie steigt mit jedem Pokémon."))
	show.tell(Say.text("0 oder 1: %d Level") % levels.x, _percent(1.0))
	var prizes: Array[String] = [Say.text("2: %d Level") % levels.y, Say.text("3: Item für eine Runde"), Say.text("4: Entwicklungsitem"), Say.text("5: schillerndes Pokémon")]
	for i: int in prizes.size():
		show.tell(prizes[i], _percent(profile.lot_chance(i + 2)))
	show.formation = Herd.Formation.RING


## Small chances keep a digit: "0,5 %"
static func _percent(share: float) -> String:
	if share >= 0.1:
		return LocalText.percent(share if share >= 1.0 else minf(share, 0.99))
	var text: String = "%.1f" % (share * 100.0)
	return text + "%" if Say.is_english else text.replace(".", ",") + " %"


func _wrapped(text: String) -> Array[String]:
	return Lettering.wrap(Lettering.TEXT, text, 190.0)


func choose(entry: StringName) -> void:
	if entry == &"draw" and profile.draw_lot():
		flow.refresh()
		flow.change_picture()
