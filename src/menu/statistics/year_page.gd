class_name YearPage
extends MenuPage
## A look back at one year: who led most, the best round, the rarest find and the sums.

var year: int
var past: PlayedYear

var _find: int = 0


func _init(new_year: int = 0) -> void:
	year = new_year


func read() -> void:
	past = profile.numbers.years.get(year, PlayedYear.new(year))
	_find = profile.rarest_of(year)


func title() -> String:
	return Say.text("DEIN JAHR %d") % year


func rows() -> Array[Array]:
	return [[&"partner"], [&"best"], [&"find"], [&"sums", BACK]]


func heights() -> Array[float]:
	return [60.0, 60.0, 60.0, 70.0]


func _hero(entry: StringName) -> int:
	match entry:
		&"best": return maxi(1, past.best_leader)
		&"find": return maxi(1, _find)
	return maxi(1, past.partner())


func kind(entry: StringName) -> PokeType.Kind:
	return SpeciesBook.record(_hero(entry)).types[0]


func _name(number: int) -> String:
	return profile.entry(number).title() if number > 0 else Say.text("Noch keins")


func look(entry: StringName) -> EntryLook:
	match entry:
		&"partner":
			return EntryLook.make(Say.text("LIEBSTES POKÉMON"), Lettering.SMALL, [_name(past.partner())], kind(entry), GoalPosters.picture(profile, _hero(entry)))
		&"best":
			return EntryLook.make(Say.text("BESTER LAUF"), Lettering.SMALL, [Say.text("Level %d") % past.best_level], kind(entry), GoalPosters.picture(profile, _hero(entry)))
		&"find":
			return EntryLook.make(Say.text("SELTENSTER FUND"), Lettering.SMALL, [_name(_find)], kind(entry), GoalPosters.picture(profile, _hero(entry)))
		&"sums":
			return EntryLook.make(Say.text("ÜBERBLICK"), Lettering.MEDIUM, [LocalText.many(past.rounds, Say.text("Runde"), Say.text("Runden"))], kind(entry))
	return super(entry)


func poster(entry: StringName) -> Poster:
	var number: int = _hero(entry)
	var show: Poster = Poster.make(kind(entry), "", "", [], GoalPosters.picture(profile, number))
	show.flock = Flock.of(show.kind, profile)
	match entry:
		&"best":
			show.kicker = Say.text("BESTER LAUF %d") % year
			show.headline = Say.text("LEVEL %d") % past.best_level
			show.lines = [_name(past.best_leader)]
			if past.best_seconds > 0:
				show.lines.append(Say.text("%s in %s") % [LocalText.many(past.best_bosses, Say.text("Boss"), Say.text("Bosse")), RoundResult.time_text(past.best_seconds)])
			if ArenaTable.find(past.best_arena):
				show.lines.append(ArenaTable.find(past.best_arena).title)
			show.formation = Herd.Formation.STAMPEDE
		&"find":
			show.kicker = Say.text("SELTENSTER FUND %d") % year
			show.headline = _name(_find).to_upper()
			if _find > 0:
				show.lines = [profile.entry(_find).origin_text(), profile.entry(_find).day_text()]
				if profile.is_shiny(_find):
					show.lines.push_front(Say.text("Schillernd"))
				elif FamilyBook.is_legend(_find):
					show.lines.push_front(Say.text("Legendär"))
			show.formation = Herd.Formation.RING
		&"sums":
			show.kicker = Say.text("DEIN JAHR %d") % year
			show.headline = LocalText.many(past.rounds, Say.text("RUNDE"), Say.text("RUNDEN"))
			show.lines = [Say.text("Spielzeit %s") % LocalText.duration(past.seconds), Say.text("%s besiegt") % LocalText.count(past.defeated),
					LocalText.many(past.bosses, Say.text("Boss"), Say.text("Bosse")), Say.text("%s gefangen") % LocalText.count(profile.caught_in(year).size())]
			show.formation = Herd.Formation.GRID
		_:
			show.kicker = Say.text("LIEBSTES POKÉMON %d") % year
			show.headline = _name(past.partner()).to_upper()
			show.lines = [Say.text("Hat %s angeführt") % LocalText.many(past.leaders.get(past.partner(), 0) as int, Say.text("Runde"), Say.text("Runden"))]
			show.formation = Herd.Formation.STAMPEDE
	return show
