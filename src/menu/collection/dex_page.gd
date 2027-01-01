class_name DexPage
extends SpeciesGrid
## The collection. All open generations follow each other in one grid, and a tab leads to each of them. The next generation is
## still closed: it shows shapes and says what opens it.
##
## They can also be sorted by their values or by height and weight. Then the tabs are the values, and the highest one comes first.
## A filter leaves only one type or only those that are missing.

## Leads to the order and the filter.
const SORT: StringName = &"sort"
const TOTAL: StringName = &"value_total"

## In the order of ValuesUpper.values_of(), behind the sum of them all.
const _VALUES: Array[StringName] = [TOTAL, &"value_hp", &"value_attack", &"value_defense", &"value_special_attack", &"value_special_defense", &"value_speed"]
const _SIZES: Array[StringName] = [&"size_height", &"size_weight"]
const _SHORT: Array[String] = ["GES.", "KP", "ANG.", "VERT.", "SP.A", "SP.V", "INIT."]
const _LONG: Array[String] = ["Gesamt", "KP", "Angriff", "Verteidigung", "Sp.-Angriff", "Sp.-Verteid.", "Initiative"]

## Who stands for a generation as long as nobody from it is there, found out only once.
static var _heralds: Dictionary[int, int] = {}

var filter: DexFilter = DexFilter.new()

var _value: StringName = TOTAL # the one that was looked at last
var _starts: Dictionary[int, StringName] = {} # generation -> the first one from it in the list, as long as the order is that of the numbers
var _sorted: Dictionary[StringName, Array] = {} # value -> numbers, only those that were looked at


func read() -> void:
	_sorted.clear()
	_starts.clear()
	if _is_by_value() and not _value in tabs():
		_value = _SIZES[0] if filter.order == DexFilter.Order.SIZE else TOTAL
	var all: Array[int] = filter.of_all(profile)
	if all.is_empty(): # the last missing one has come
		filter.clear()
		all = filter.of_all(profile)
	if _is_by_value():
		fill(_in_order(_value))
		return
	for number: int in all:
		var generation: int = SpeciesBook.generation_of(number)
		if not _starts.has(generation):
			_starts[generation] = StringName(str(number))
	fill(all)


# --- Values

func _is_by_value() -> bool:
	return filter.order != DexFilter.Order.NUMBER


func _in_order(value: StringName) -> Array[int]:
	if not _sorted.has(value):
		_sorted[value] = _sort(value)
	return _sorted[value]


## The highest one first, among equals the lower number. Whoever was not met yet keeps its values for itself and comes last.
func _sort(value: StringName) -> Array[int]:
	var all: Array[int] = filter.of_all(profile)
	var worth: Dictionary[int, int] = {}
	for number: int in all:
		worth[number] = _worth(number, value) if profile.entry(number).state != DexEntry.State.UNKNOWN else -1
	all.sort_custom(func(a: int, b: int) -> bool: return worth[a] > worth[b] if worth[a] != worth[b] else a < b)
	return all


## Height in centimetres, weight in tenths of a kilogram.
static func _worth(number: int, value: StringName) -> int:
	if value in _SIZES:
		return roundi(DexText.height_of(number) * 100.0) if value == _SIZES[0] else roundi(DexText.weight_of(number) * 10.0)
	var record: SpeciesRecord = SpeciesBook.record(number)
	return record.total() if value == TOTAL else ValuesUpper.values_of(record)[_VALUES.find(value) - 1]


## As it stands in a cell: metres and kilograms with one digit behind the comma as long as there is room.
static func _word_of(number: int, value: StringName) -> String:
	if not value in _SIZES:
		return str(_worth(number, value))
	var size: float = DexText.height_of(number) if value == _SIZES[0] else DexText.weight_of(number)
	return "?" if size <= 0.0 else LocalText.decimal(size) if size < 100.0 else str(roundi(size))


# --- Generations

static func tab_of(generation: int) -> StringName:
	return StringName("gen_%d" % generation)


static func generation_of(tab: StringName) -> int:
	return int(String(tab).trim_prefix("gen_"))


func tabs() -> Array[StringName]:
	if _is_by_value():
		return _VALUES if filter.order == DexFilter.Order.VALUES else _SIZES
	var all: Array[StringName] = []
	if not filter.is_open():
		for generation: int in _starts:
			all.append(tab_of(generation))
		return all
	for generation: int in range(1, mini(SpeciesBook.GENERATIONS, profile.open_generation() + 1) + 1):
		all.append(tab_of(generation))
	all.append(tab_of(SpeciesBook.REGIONAL))
	return all


func is_closed(tab: StringName) -> bool:
	return not _is_by_value() and generation_of(tab) > profile.open_generation() and generation_of(tab) != SpeciesBook.REGIONAL


func tab_in_view() -> StringName:
	return _value if _is_by_value() else tab_of(SpeciesBook.generation_of(int(list.entries[place_in_view()])))


func turn_to(tab: StringName) -> void:
	if not _is_by_value():
		pull_to(tab)
	elif tab != _value:
		_value = tab
		fill(_in_order(tab))


func rows() -> Array[Array]:
	return [tabs(), [LIST], [BACK, SORT, COUNT]]


## The count needs the most room in the last row.
func cut(row: int, column: int) -> float:
	return [0.3, 0.61][column] if row == 2 else 0.0


## The last row is entered at the way back, whatever the column.
func entry_in(row: Array, side: int) -> StringName:
	return BACK if BACK in row else super(row, side)


func first_behind(tab: StringName) -> StringName:
	if _is_by_value():
		return StringName(str(_in_order(tab)[0]))
	if not filter.is_open():
		return _starts.get(generation_of(tab), list.entries[0])
	var generation: int = generation_of(tab) if not is_closed(tab) else profile.open_generation()
	if generation == SpeciesBook.REGIONAL:
		return list.entries[SpeciesBook.last_of(profile.open_generation())]
	return StringName(str(SpeciesBook.last_of(generation - 1) + 1 if generation > 1 else 1))


func _found(generation: int) -> int:
	if not filter.is_open():
		return _everybody_in(generation).filter(func(record: SpeciesRecord) -> bool: return profile.is_owned(record.number)).size()
	return profile.owned_in(generation)


func _all(generation: int) -> int:
	return _everybody_in(generation).size()


## Of the regional forms only those that can be met already, and only whom the filter lets through.
func _everybody_in(generation: int) -> Array[SpeciesRecord]:
	return SpeciesBook.of_generation(generation).filter(func(record: SpeciesRecord) -> bool: return generation != SpeciesBook.REGIONAL or record.since <= profile.open_generation()).filter(
			func(record: SpeciesRecord) -> bool: return filter.lets(profile, record.number))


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
	for one: int in [number, owned[-1]]:
		if list.has(StringName(str(one))):
			return StringName(str(one))
	return list.entries[0]


func make_face(entry: StringName) -> Face:
	var known: DexEntry = profile.entry(int(entry))
	var made: Face = Face.new()
	made.record = known.record()
	made.is_shiny = known.shiny
	made.is_mastered = Mastery.is_mastered(known)
	made.has_crown = known.has_crown
	made.stars = known.stars
	made.is_lit = known.state == DexEntry.State.EGG_READY
	made.is_pinned = profile.pinned == known.number and known.state != DexEntry.State.OWNED
	if _is_by_value():
		made.word = _word_of(known.number, _value)
		made.is_word_first = known.state != DexEntry.State.UNKNOWN
	if known.state == DexEntry.State.UNKNOWN:
		made.light = Light.SHAPE
		made.word = str(made.record.national)
	elif known.state != DexEntry.State.OWNED:
		made.light = Light.DIM
	return made


func title() -> String:
	return Say.text("POKÉDEX")


## A value shows who is the best in it.
func _to_show(entry: StringName) -> StringName:
	return first_behind(entry) if _is_by_value() and entry in tabs() else first_behind(tab_in_view()) if entry == SORT else super(entry)


func kind(entry: StringName) -> PokeType.Kind:
	if entry == SORT or _is_by_value() and entry in tabs():
		return super(_to_show(entry))
	if entry in tabs():
		return SpeciesBook.record(_hero_of(generation_of(entry))).types[0]
	return super(entry)


func look(entry: StringName) -> EntryLook:
	if entry == SORT:
		var net: EntryLook = EntryLook.make(Say.text("FILTER"), Lettering.SMALL,
				[filter.word() if not filter.is_open() else Say.text(["Nummer", "Werte", "Maße"][filter.order] as String)])
		net.glows = not filter.is_open()
		return net
	if entry in _SIZES:
		return EntryLook.make(Say.text("GRÖSSE") if entry == _SIZES[0] else Say.text("GEWICHT"), Lettering.SMALL, [], kind(entry))
	if _is_by_value() and entry in tabs():
		return EntryLook.make(Say.text(_SHORT[_VALUES.find(entry)]), Lettering.SMALL, [], kind(entry))
	if entry == COUNT and filter.is_missing:
		return EntryLook.make(Say.text("%d FEHLEN") % list.entries.size(), Lettering.SMALL, [_subject()])
	if entry == COUNT and (_is_by_value() or not filter.is_open()):
		var owned: int = list.entries.filter(func(one: StringName) -> bool: return profile.is_owned(int(one))).size()
		return EntryLook.make(Say.text("%d VON %d") % [owned, list.entries.size()], Lettering.SMALL, [_subject()], PokeType.Kind.NORMAL, null, float(owned) / list.entries.size())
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


## What the numbers on the page are about.
func _subject() -> String:
	if filter.order == DexFilter.Order.SIZE:
		return Say.text("Größe") if _value == _SIZES[0] else Say.text("Gewicht")
	return Say.text(_LONG[_VALUES.find(_value)]) if filter.order == DexFilter.Order.VALUES else filter.word()


func portrait(entry: StringName) -> PageView:
	var number: int = int(entry)
	if profile.entry(number).state != DexEntry.State.UNKNOWN:
		return DetailUpper.new(profile, number, profile.is_shiny(number))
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
		show.lines = Lettering.wrap(Lettering.TEXT, Say.text("Generation %d: benötigt alle Pokémon bis Nr. %d. %s") % [generation, last, _missing(missing)], 190.0)
		show.share = float(last - missing) / last
		show.is_secret = true
	return show


## The newest one from there, or who stands for it.
func _hero_of(generation: int) -> int:
	if not filter.is_open():
		return int(_starts[generation])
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
	if entry == SORT:
		flow.open(FilterPage.new(filter))
		return
	super(entry)
	if list.has(entry):
		flow.open(SpeciesPage.new(int(entry)))
