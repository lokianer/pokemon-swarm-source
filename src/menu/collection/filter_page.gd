class_name FilterPage
extends MenuPage
## In which order the collection is, and what it leaves out. What is chosen glows, and the upper screen says how many are left.

const MISSING: StringName = &"missing"
const _COLUMNS: int = 4
const _PARADE: int = 60 # so many walk past at most
const _ORDERS: Array[StringName] = [&"order_number", &"order_values", &"order_size"]
const _ORDER_WORDS: Array[String] = ["NUMMER", "WERTE", "MASSE"]

var _filter: DexFilter
var _left: Dictionary[int, int] = {} # type or DexFilter.ALL -> how many there are of it, with the missing ones only if they are wanted
var _count_missing: int = 0


func _init(filter: DexFilter = DexFilter.new()) -> void:
	_filter = filter


func read() -> void:
	_left.clear()
	_count_missing = 0
	for number: int in SpeciesBook.numbers_up_to(profile.open_generation()):
		var is_there: bool = profile.is_owned(number)
		var types: Array[PokeType.Kind] = SpeciesBook.record(number).types
		if not is_there and (_filter.type == DexFilter.ALL or _filter.type in types):
			_count_missing += 1
		if _filter.is_missing and is_there:
			continue
		_left[DexFilter.ALL] = _left.get(DexFilter.ALL, 0) + 1
		for type: PokeType.Kind in types:
			_left[type] = _left.get(type, 0) + 1


func title() -> String:
	return Say.text("FILTER")


## The last types stand beside the way back.
func rows() -> Array[Array]:
	var all: Array[Array] = [_ORDERS + ([MISSING] as Array[StringName])]
	for start: int in range(0, PokeType.Kind.size(), _COLUMNS):
		all.append(range(start, mini(start + _COLUMNS, PokeType.Kind.size())).map(func(type: int) -> StringName: return StringName("type_%d" % type)))
	all[-1].push_front(BACK)
	return all


func heights() -> Array[float]:
	return [30.0, 32.0, 32.0, 32.0, 32.0, 41.0]


func first() -> StringName:
	return StringName("type_%d" % _filter.type) if _filter.type != DexFilter.ALL else _ORDERS[_filter.order]


func _type_of(entry: StringName) -> int:
	return String(entry).trim_prefix("type_").to_int() if String(entry).begins_with("type_") else DexFilter.ALL


func kind(entry: StringName) -> PokeType.Kind:
	return _type_of(entry) as PokeType.Kind if _type_of(entry) != DexFilter.ALL else super(entry)


func look(entry: StringName) -> EntryLook:
	if entry == MISSING:
		var all: EntryLook = EntryLook.make(Say.text("FEHLENDE"), Lettering.FINE, [], kind(entry))
		all.glows = _filter.is_missing
		all.is_pale = _count_missing == 0
		return all
	if entry in _ORDERS:
		var order: EntryLook = EntryLook.make(Say.text(_ORDER_WORDS[_ORDERS.find(entry)]), Lettering.FINE, [], kind(entry))
		order.glows = _ORDERS[_filter.order] == entry
		return order
	var type: int = _type_of(entry)
	if type == DexFilter.ALL:
		return super(entry)
	var one: EntryLook = EntryLook.make(PokeType.title(type as PokeType.Kind).to_upper(), Lettering.FINE, [], kind(entry))
	one.glows = type == _filter.type
	one.is_pale = not _left.has(type)
	return one


func upper_key(entry: StringName) -> String:
	return "FilterPage %s %d %s" % [entry, _filter.type, _filter.is_missing]


## Before it is chosen a type tells how many it has, and who they are.
func poster(entry: StringName) -> Poster:
	var type: int = _type_of(entry) if _type_of(entry) != DexFilter.ALL else _filter.type
	var count: int = _left.get(type, 0)
	var wanted: DexFilter = DexFilter.new()
	wanted.type = type
	wanted.is_missing = _filter.is_missing
	var some: Array[int] = wanted.of_all(profile)
	var show: Poster = Poster.make(kind(entry) if type == DexFilter.ALL else type as PokeType.Kind, title(),
			Say.text("%d FEHLEN") % count if _filter.is_missing else Say.text("%d POKÉMON") % count,
			[PokeType.title(type as PokeType.Kind) if type != DexFilter.ALL else Say.text("Alle Typen")],
			HeroBook.picture(some[0], profile.is_shiny(some[0])) if not some.is_empty() else null)
	show.is_secret = not some.is_empty() and profile.entry(some[0]).state == DexEntry.State.UNKNOWN
	show.formation = Herd.Formation.PARADE
	for number: int in some:
		if SpeciesBook.record(number).side == 32 and show.flock.size() < _PARADE:
			show.flock.append(number)
			if not profile.is_owned(number):
				show.unknown.append(number)
	return show


func choose(entry: StringName) -> void:
	var type: int = _type_of(entry)
	if entry in _ORDERS:
		_filter.order = _ORDERS.find(entry) as DexFilter.Order
	elif entry == MISSING and (_filter.is_missing or _count_missing > 0):
		_filter.is_missing = not _filter.is_missing
	elif type != DexFilter.ALL and _left.has(type):
		_filter.type = DexFilter.ALL if _filter.type == type else type
	else:
		return
	flow.refresh()
