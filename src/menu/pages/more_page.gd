class_name MorePage
extends MenuPage
## The second page of the main menu: everything that is not needed for the next round.


func title() -> String:
	return Say.text("MEHR")


func rows() -> Array[Array]:
	var found: Array[Array] = [[&"trainer"], [&"bag", &"lottery"], [&"research", &"statistics"], [&"moves", &"quiz"]]
	if profile.year_to_show() > 0:
		found.append([&"year"])
	found.append([BACK])
	return found


func heights() -> Array[float]:
	if profile.year_to_show() > 0:
		return [62.0, 54.0, 54.0, 54.0, 46.0, 44.0]
	return [66.0, 56.0, 56.0, 52.0, 50.0]


func _has_lot() -> bool:
	return profile.lottery.is_open(profile.today())


func kind(entry: StringName) -> PokeType.Kind:
	match entry:
		&"trainer": return PokeType.Kind.FLYING
		&"bag": return PokeType.Kind.GROUND
		&"lottery": return PokeType.Kind.FAIRY
		&"research": return PokeType.Kind.GRASS
		&"statistics": return PokeType.Kind.PSYCHIC
		&"year": return PokeType.Kind.ICE
		&"moves": return PokeType.Kind.FIRE
		&"quiz": return PokeType.Kind.FLYING
	return PokeType.Kind.NORMAL


func look(entry: StringName) -> EntryLook:
	match entry:
		&"trainer":
			return EntryLook.make(Say.text("TRAINER"), Lettering.LARGE, [TrainerPage.coins_text(profile)], kind(entry), TrainerPicture.wanted(profile))
		&"bag":
			return EntryLook.make(Say.text("BEUTEL"), Lettering.SMALL, [LocalText.many(BagPage.size(profile), Say.text("Item"), Say.text("Items"))], kind(entry))
		&"lottery":
			var lot: EntryLook = EntryLook.make(Say.text("GLÜCKSLOS"), Lettering.SMALL, [Say.text("Bereit") if _has_lot() else Say.text("Morgen wieder")], kind(entry), HeroBook.picture(_hero(entry)))
			lot.glows = _has_lot()
			return lot
		&"research":
			return EntryLook.make(Say.text("PROFESSOR"), Lettering.SMALL, [Say.text("%d von %d erledigt") % [profile.research().done(), Research.EACH]], kind(entry), HeroBook.picture(_hero(entry)))
		&"statistics":
			return EntryLook.make(Say.text("STATISTIK"), Lettering.SMALL, [Say.text("%s besiegt") % LocalText.count(profile.numbers.defeated)], kind(entry), HeroBook.picture(_hero(entry)))
		&"moves":
			return EntryLook.make(Say.text("ATTACKEN"), Lettering.SMALL, [MoveRanksPage.short(profile)], kind(entry))
		&"quiz":
			return EntryLook.make(Say.text("RUFE-QUIZ"), Lettering.SMALL, [Say.text("Rekord: %d") % profile.quiz.best if profile.quiz.games > 0 else Say.text("Wer ruft da?")], kind(entry), HeroBook.picture(_hero(entry)))
		&"year":
			return EntryLook.make(Say.text("DEIN JAHR %d") % profile.year_to_show(), Lettering.SMALL, [Say.text("Rückblick")], kind(entry), GoalPosters.picture(profile, _hero(entry)))
	return super(entry)


func _hero(entry: StringName) -> int:
	match entry:
		&"lottery": return 113
		&"research": return 133
		&"quiz": return 441
		&"year": return maxi(1, profile.numbers.years[profile.year_to_show()].partner())
	return 65


func poster(entry: StringName) -> Poster:
	if entry == &"trainer":
		return TrainerPage.portrait(profile)
	if entry == &"bag":
		return BagPage.overview(profile)
	if entry == &"quiz":
		var game: QuizPage = QuizPage.new()
		game.profile = profile
		game.read()
		return game.poster(&"start")
	if entry == &"moves":
		var ranks: MoveRanksPage = MoveRanksPage.new()
		ranks.profile = profile
		return ranks.poster(NOTE)
	var show: Poster = Poster.make(kind(entry), "", "", [], HeroBook.picture(_hero(entry)))
	show.formation = Herd.Formation.GRID
	match entry:
		&"lottery":
			var lot: LotteryPage = LotteryPage.new()
			lot.profile = profile
			return lot.poster(&"draw")
		&"research":
			show.kicker = Say.text("AUFTRÄGE DER WOCHE")
			show.headline = Say.text("%d VON %d") % [profile.research().done(), Research.EACH]
			for task: ResearchTask in profile.research().tasks:
				show.lines.append("%s: %s" % [task.short_text(), task.progress_text()])
		&"statistics":
			_show_numbers(show)
		&"year":
			show.hero = GoalPosters.picture(profile, _hero(entry))
			show.kicker = Say.text("RÜCKBLICK")
			show.headline = Say.text("DEIN JAHR %d") % profile.year_to_show()
			show.lines = [Say.text("Liebstes Pokémon"), Say.text("Bester Lauf"), Say.text("Seltenster Fund")]
			show.formation = Herd.Formation.PARADE
		_:
			return super(entry)
	show.flock = Flock.of(show.kind, profile)
	return show


func _show_numbers(show: Poster) -> void:
	var numbers: PlayerNumbers = profile.numbers
	show.kicker = Say.text("BESIEGT")
	show.headline = LocalText.count(numbers.defeated)
	show.lines = [Say.text("Pokémon in %s") % LocalText.many(numbers.rounds, Say.text("Runde"), Say.text("Runden")),
			Say.text("Spielzeit %s") % numbers.time_text(), Say.text("Bestes Level %d") % numbers.highest_level.value]


func choose(entry: StringName) -> void:
	match entry:
		&"trainer": flow.open(TrainerPage.new())
		&"bag": flow.open(BagPage.new())
		&"lottery": flow.open(LotteryPage.new())
		&"research": flow.open(ResearchPage.new())
		&"statistics": flow.open(StatisticsPage.new())
		&"moves": flow.open(MoveRanksPage.new())
		&"quiz": flow.open(QuizPage.new())
		&"year": flow.open(YearPage.new(profile.year_to_show()))
