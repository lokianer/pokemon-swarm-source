class_name FirstPage
extends MenuPage
## The very first choice: one of three Pokémon, each in its own light. From here it goes straight into the first round.


func title() -> String:
	return Say.text("DEIN POKÉMON")


func rows() -> Array[Array]:
	var all: Array[Array] = []
	for number: int in profile.first_choices():
		all.append([StringName(str(number))])
	all.append([&"transfer"])
	return all


func heights() -> Array[float]:
	return [66.0, 66.0, 66.0, 70.0]


func kind(entry: StringName) -> PokeType.Kind:
	if entry == &"transfer":
		return PokeType.Kind.STEEL
	return SpeciesBook.record(int(entry)).types[0]


func look(entry: StringName) -> EntryLook:
	if entry == &"transfer":
		return EntryLook.make(Say.text("SPIELSTAND"), Lettering.SMALL, [Say.text("Von einem anderen Gerät importieren")], kind(entry))
	var record: SpeciesRecord = SpeciesBook.record(int(entry))
	return EntryLook.make(record.title.to_upper(), Lettering.LARGE, [LocalText.types(record.types, Say.text("und"))], record.types[0], HeroBook.picture(record.number))


func poster(entry: StringName) -> Poster:
	if entry == &"transfer":
		return Poster.make(kind(entry), Say.text("SPIELSTAND"), Say.text("IMPORTIEREN"), [Say.text("Von einem anderen Gerät importieren")], HeroBook.picture(137))
	var record: SpeciesRecord = SpeciesBook.record(int(entry))
	var show: Poster = Poster.make(record.types[0], Say.text("ERSTES POKÉMON"), record.title.to_upper(),
			[Say.text("Für die erste Runde."), Say.text("Die anderen gibt es als Ei.")], HeroBook.picture(record.number))
	show.flock = Flock.of(record.types[0], profile)
	show.formation = Herd.Formation.STAMPEDE
	return show


func voice() -> int:
	return int(marked)


func choose(entry: StringName) -> void:
	if entry == &"transfer":
		flow.open(TransferPage.new())
		return
	profile.choose_first(int(entry))
	var goals: Array[Goal] = profile.goals()
	flow.play(profile.setup_for(int(entry), goals[0].arena if not goals.is_empty() else profile.offers()[0].arena))
