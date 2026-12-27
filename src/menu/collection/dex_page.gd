class_name DexPage
extends SpeciesGrid
## The collection. All open generations follow each other in one grid, and a tab leads to each of them. The next generation is
## still closed: it shows shapes and says what opens it.

## Who stands for a generation as long as nobody from it is there, found out only once.
static var _heralds: Dictionary[int, int] = {}


func read() -> void:
	var all: Array[int] = []
	all.assign(Array(SpeciesBook.numbers_up_to(profile.open_generation())))
	fill(all)


# --- Generations

static func tab_of(generation: int) -> StringName:
	return StringName("gen_%d" % generation)


static func generation_of(tab: StringName) -> int:
	return int(String(tab).trim_prefix("gen_"))


func tabs() -> Array[StringName]:
	var all: Array[StringName] = []
	for generation: int in range(1, mini(SpeciesBook.GENERATIONS, profile.open_generation() + 1) + 1):
		all.append(tab_of(generation))
	all.append(tab_of(SpeciesBook.REGIONAL))
	return all


func is_closed(tab: StringName) -> bool:
	return generation_of(tab) > profile.open_generation() and generation_of(tab) != SpeciesBook.REGIONAL


## That of the marked one as long as it can be seen, else of those in the middle.
func tab_in_view() -> StringName:
	var seen: Vector2i = list.seen_rows() # with one more at each end
	var index: int = list.entries.find(marked)
	var row: int = floori(float(index) / list.columns)
	if index < 0 or row <= seen.x and list.offset > list.pitch * 0.5 or row >= seen.y and seen.y * list.columns + 1 < list.entries.size() - list.columns:
		index = clampi(floori((seen.x + seen.y + 1) * 0.5) * list.columns, 0, list.entries.size() - 1)
	return tab_of(SpeciesBook.generation_of(int(list.entries[index])))


func turn_to(tab: StringName) -> void:
	list.follow(list.entries[-1]) # from below, so that it becomes the first row that can be seen
	list.follow(first_behind(tab))


func first_behind(tab: StringName) -> StringName:
	var generation: int = generation_of(tab) if not is_closed(tab) else profile.open_generation()
	if generation == SpeciesBook.REGIONAL:
		return list.entries[SpeciesBook.last_of(profile.open_generation())]
	return StringName(str(SpeciesBook.last_of(generation - 1) + 1 if generation > 1 else 1))


func _found(generation: int) -> int:
	return profile.owned_in(generation)


func _all(generation: int) -> int:
	return _everybody_in(generation).size()


## Of the regional forms only those that can be met already.
func _everybody_in(generation: int) -> Array[SpeciesRecord]:
	return SpeciesBook.of_generation(generation).filter(func(record: SpeciesRecord) -> bool: return generation != SpeciesBook.REGIONAL or record.since <= profile.open_generation())


## "Generation 3" or "Regionalformen"
func _name_of(generation: int) -> String:
	return Say.text("Regionalformen") if generation == SpeciesBook.REGIONAL else Say.text("Generation %d") % generation


# --- What is to be seen

## The pinned one, else the newest. Who has everybody begins at the beginning.
func first() -> StringName:
	var owned: Array[int] = profile.owned()
	if owned.size() == SpeciesBook.count() or owned.is_empty():
		return list.entries[0]
	var number: int = profile.pinned if profile.pinned > 0 and not profile.is_owned(profile.pinned) else owned[-1]
	return StringName(str(number)) if list.has(StringName(str(number))) else StringName(str(owned[-1]))


func make_face(entry: StringName) -> Face:
	var known: DexEntry = profile.entry(int(entry))
	var made: Face = Face.new()
	made.record = known.record()
	made.is_shiny = known.shiny
	made.is_lit = known.state == DexEntry.State.EGG_READY
	made.is_pinned = profile.pinned == known.number and known.state != DexEntry.State.OWNED
	if known.state == DexEntry.State.UNKNOWN:
		made.light = Light.SHAPE
		made.word = str(made.record.national)
	elif known.state != DexEntry.State.OWNED:
		made.light = Light.DIM
	return made


func title() -> String:
	return Say.text("POKÉDEX")


func kind(entry: StringName) -> PokeType.Kind:
	if entry in tabs():
		return SpeciesBook.record(_hero_of(generation_of(entry))).types[0]
	return super(entry)


func look(entry: StringName) -> EntryLook:
	if entry in tabs():
		var generation: int = generation_of(entry)
		var word: String = Say.text("GEN. %d") % generation if tabs().size() <= 5 else str(generation)
		if generation == SpeciesBook.REGIONAL:
			word = Say.text("REGIONAL") if tabs().size() <= 3 else "REG." if tabs().size() <= 5 else "R"
		var tab: EntryLook = EntryLook.make(word, Lettering.SMALL, [], kind(entry))
		tab.is_pale = is_closed(entry)
		return tab
	if entry == COUNT:
		var seen: int = generation_of(tab_in_view())
		return EntryLook.make(Say.text("%d VON %d") % [_found(seen), _all(seen)], Lettering.SMALL, [_name_of(seen)], PokeType.Kind.NORMAL, null, float(_found(seen)) / _all(seen))
	return super(entry)


func portrait(entry: StringName) -> PageView:
	var number: int = int(entry)
	var view: SpeciesUpper = SpeciesUpper.new(profile, number, SpeciesUpper.story(profile, number), profile.is_shiny(number))
	view.poster.share = SpeciesUpper.way(profile, number)
	return view


## A whole generation: everybody walks past, those that are missing as shapes.
func poster(entry: StringName) -> Poster:
	if not entry in tabs():
		return super(entry)
	var generation: int = generation_of(entry)
	var hero: int = _hero_of(generation)
	var left: int = _all(generation) - _found(generation)
	var show: Poster = Poster.make(kind(entry), _name_of(generation).to_upper(), Say.text("%d VON %d") % [_found(generation), _all(generation)],
			[_missing(left)], HeroBook.picture(hero, profile.is_shiny(hero)))
	show.share = float(_found(generation)) / _all(generation)
	show.formation = Herd.Formation.PARADE
	for record: SpeciesRecord in _everybody_in(generation):
		if record.side == 32:
			show.flock.append(record.number)
			if not profile.is_owned(record.number):
				show.unknown.append(record.number)
	if is_closed(entry):
		var last: int = SpeciesBook.last_of(generation - 1)
		var missing: int = _all(generation - 1) - _found(generation - 1)
		show.kicker = Say.text("GESPERRT")
		show.headline = Say.text("GENERATION %d") % generation
		show.lines = Lettering.wrap(Lettering.TEXT, Say.text("Generation %d wird freigeschaltet, wenn du alle bis Nr. %d hast. %s") % [generation, last, _missing(missing)], 190.0)
		show.share = float(last - missing) / last
		show.is_secret = true
	return show


## The newest one from there, or who stands for it.
func _hero_of(generation: int) -> int:
	var owned: Array[int] = profile.owned()
	for i: int in range(owned.size() - 1, -1, -1):
		if SpeciesBook.generation_of(owned[i]) == generation:
			return owned[i]
	if not _heralds.has(generation):
		var strongest: SpeciesRecord = null
		for record: SpeciesRecord in _everybody_in(generation):
			if strongest == null or record.total() > strongest.total():
				strongest = record
		_heralds[generation] = strongest.number
	return _heralds[generation]


static func _missing(count: int) -> String:
	return Say.text("Vollständig.") if count <= 0 else Say.text("1 fehlt.") if count == 1 else Say.text("%d fehlen.") % count


func choose(entry: StringName) -> void:
	super(entry)
	if list.has(entry):
		flow.open(SpeciesPage.new(int(entry)))
