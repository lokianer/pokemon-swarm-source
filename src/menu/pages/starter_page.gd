class_name StarterPage
extends MenuPage
## A new generation is open: one of its three starters joins at once. Lies on the main menu until somebody is chosen.


func title() -> String:
	return Say.text("STARTER")


func rows() -> Array[Array]:
	var all: Array[Array] = []
	for number: int in profile.starters():
		all.append([StringName(str(number))])
	return all


func kind(entry: StringName) -> PokeType.Kind:
	return SpeciesBook.record(int(entry)).types[0]


func look(entry: StringName) -> EntryLook:
	var record: SpeciesRecord = SpeciesBook.record(int(entry))
	return EntryLook.make(record.title.to_upper(), Lettering.LARGE, [LocalText.types(record.types, Say.text("und"))], record.types[0], HeroBook.picture(record.number))


func poster(entry: StringName) -> Poster:
	var record: SpeciesRecord = SpeciesBook.record(int(entry))
	var show: Poster = Poster.make(record.types[0], Say.text("GENERATION %d") % SpeciesBook.since(record.number), record.title.to_upper(),
			[Say.text("Wähle einen Starter."), Say.text("Die anderen gibt es als Ei.")], HeroBook.picture(record.number))
	show.flock = Flock.of(record.types[0], profile)
	show.formation = Herd.Formation.STAMPEDE
	return show


func voice() -> int:
	return int(marked)


## Nobody has to choose right now, but the main menu asks again.
func back() -> bool:
	flow.open_title()
	return true


func choose(entry: StringName) -> void:
	profile.choose_starter(int(entry))
	flow.open_main()
