class_name PokemonPage
extends SpeciesGrid
## Everybody the player owns, the newest, the strongest or a single type first. With an arena it is the choice who leads
## there: those that suit it come first, and up to three lamps say how well.

## Somebody was chosen to lead, only with an arena.
signal picked(number: int)

const SUITS: StringName = &"suits"
const NEWEST: StringName = &"newest"
const LEVEL: StringName = &"level"
const TYPE: StringName = &"type"

const _TITLES: Dictionary[StringName, String] = {SUITS: "PASST", NEWEST: "NEU", LEVEL: "LEVEL", TYPE: "TYP"}
const _ORDERS: Dictionary[StringName, String] = {SUITS: "Passende zuerst", NEWEST: "Neueste zuerst", LEVEL: "Höchstes Level zuerst", TYPE: "Nach Typ"}
const _FEW: int = 6
const _LAMPS: PackedFloat64Array = [0.8, 1.25, 1.8] # from this matchup on

var arena: StringName = &""
## Only those of this type can be chosen, -1 for all.
var only_type: int = -1

var _order: StringName = NEWEST
var _best: int = 0 # the one that is recommended for the arena
var _sorted: Dictionary[StringName, Array] = {} # tab -> numbers, only those that were looked at
var _levels: Dictionary[int, int] = {}
var _matchups: Dictionary[Array, float] = {} # by types, many have the same


func _init(for_arena: StringName = &"") -> void:
	super()
	arena = for_arena
	_order = SUITS if arena != &"" else NEWEST


func read() -> void:
	_sorted.clear()
	_levels.clear()
	for number: int in profile.owned():
		_levels[number] = profile.entry(number).best_level
	if arena != &"":
		_best = profile.best_leader(arena)
	fill(_in_order(_order))


## Whom one hears: the one that is shown above. While the mark runs that does not change, so nobody chatters.
func voice() -> int:
	return int(_to_show(marked)) if list.has(marked) else 0


# --- Orders

func tabs() -> Array[StringName]:
	return [NEWEST, LEVEL, TYPE] if arena == &"" else [SUITS, NEWEST, LEVEL, TYPE]


func tab_in_view() -> StringName:
	return _order


func turn_to(tab: StringName) -> void:
	_order = tab
	fill(_in_order(tab))


func first_behind(tab: StringName) -> StringName:
	var all: Array[int] = _in_order(tab)
	return StringName(str(all[0])) if not all.is_empty() else &""


## A tab shows the first one behind it.
func _to_show(entry: StringName) -> StringName:
	return first_behind(entry) if entry in tabs() else super(entry)


func _in_order(tab: StringName) -> Array[int]:
	if not _sorted.has(tab):
		_sorted[tab] = _sort(tab)
	return _sorted[tab]


## Among equals the higher level comes first, then the newer one.
func _sort(tab: StringName) -> Array[int]:
	var all: Array[int] = profile.owned().filter(func(number: int) -> bool: return only_type < 0 or only_type in SpeciesBook.record(number).types)
	all.reverse()
	if tab == NEWEST:
		return _favorites_first(all)
	var worth: Dictionary[int, Vector3] = {}
	for i: int in all.size():
		var number: int = all[i]
		var first_of_all: float = 0.0
		if tab == TYPE:
			first_of_all = -SpeciesBook.record(number).types[0]
		elif tab == SUITS:
			first_of_all = _matchup(number) if number != _best else INF
		worth[number] = Vector3(first_of_all, _levels[number], -i)
	all.sort_custom(func(a: int, b: int) -> bool: return worth[a] > worth[b])
	return _favorites_first(all)


## Among themselves they keep their order.
func _favorites_first(all: Array[int]) -> Array[int]:
	var is_one: Callable = func(number: int) -> bool: return profile.entry(number).is_favorite
	var front: Array[int] = all.filter(is_one)
	return front + all.filter(func(number: int) -> bool: return not number in front)


## How well it does on the grounds of the arena, 1 is even.
func _matchup(number: int) -> float:
	var types: Array[PokeType.Kind] = SpeciesBook.record(number).types
	if not _matchups.has(types):
		var planner: RoundPlanner = RoundPlanner.new(Collection.new(), 0, 0, 0, [] as Array[StringName])
		_matchups[types] = planner.matchup(types, ArenaTable.find(arena))
	return _matchups[types]


# --- What is to be seen

## The first few have the whole screen for themselves.
func cell_size() -> Vector2:
	return Vector2(60, 43) if _levels.size() > _FEW else Vector2(86, 82)


func make_face(entry: StringName) -> Face:
	var number: int = int(entry)
	var made: Face = Face.new()
	made.record = SpeciesBook.record(number)
	made.is_shiny = profile.is_shiny(number)
	made.is_tinted = true
	made.is_favorite = profile.entry(number).is_favorite
	made.is_mastered = profile.is_mastered(number)
	made.stars = profile.entry(number).stars
	made.word = str(_levels[number]) if _levels[number] > 0 else Say.text("NEU")
	if arena != &"":
		made.fits = 0
		for least: float in _LAMPS:
			made.fits += 1 if _matchup(number) >= least else 0
	return made


func title() -> String:
	return Say.text("POKÉMON") if arena == &"" else Say.text("DEIN POKÉMON")


func kind(entry: StringName) -> PokeType.Kind:
	return super(_to_show(entry)) if entry in tabs() else super(entry)


func look(entry: StringName) -> EntryLook:
	if entry in tabs():
		return EntryLook.make(Say.text(_TITLES[entry]), Lettering.SMALL, [], kind(entry))
	if entry == COUNT:
		return EntryLook.make(Say.text("%d POKÉMON") % list.entries.size() if list.entries.size() != 1 else Say.text("1 POKÉMON"), Lettering.SMALL,
				[Say.text(_ORDERS[_order])], PokeType.Kind.NORMAL)
	return super(entry)


func portrait(entry: StringName) -> PageView:
	var number: int = int(entry)
	var words: Array[String] = _chances(number) if arena != &"" else SpeciesUpper.story(profile, number)
	words.append_array(_next_form(number))
	var view: SpeciesUpper = SpeciesUpper.new(profile, number, words, profile.is_shiny(number))
	view.poster.kicker = Say.text("LEVEL %d") % _levels[number] if _levels[number] > 0 else Say.text("NOCH NICHT GESPIELT")
	view.badge = Say.text("EMPFOHLEN") if arena != &"" and number == _best else ""
	return view


## What its types are good for in this arena.
func _chances(number: int) -> Array[String]:
	var types: Array[PokeType.Kind] = SpeciesBook.record(number).types
	var strong: Array[PokeType.Kind] = []
	var weak: Array[PokeType.Kind] = []
	for ground: PokeType.Kind in ArenaTable.find(arena).types:
		if types.any(func(type: PokeType.Kind) -> bool: return PokeType.effectiveness(type, [ground]) > 1.0):
			strong.append(ground)
		if PokeType.effectiveness(ground, types) > 1.0:
			weak.append(ground)
	var words: Array[String] = []
	if not strong.is_empty():
		words.append(Say.text("Stark gegen %s.") % _list(strong))
	if not weak.is_empty():
		words.append(Say.text("Schwach gegen %s.") % _list(weak))
	if words.is_empty():
		words.append(Say.text("Hier neutral."))
	return words


static func _list(types: Array[PokeType.Kind]) -> String:
	var titles: PackedStringArray = []
	for type: PokeType.Kind in types:
		titles.append(PokeType.title(type))
	return ", ".join(titles.slice(0, -1)) + (Say.text(" und ") if titles.size() > 1 else "") + titles[-1]


## Somebody new could come out of a round with it.
func _next_form(number: int) -> Array[String]:
	var things: Array[EvolutionThing] = profile.bag().filter(func(thing: EvolutionThing) -> bool: return thing.from == number)
	if not things.is_empty():
		return [Say.text("Im Beutel: %s.") % things[0].title()]
	var family: FamilyBook = FamilyBook.of(profile.open_generation())
	for next: EvolutionRecord in SpeciesBook.record(number).evolutions:
		if FamilyBook.exists(next.into) and SpeciesBook.since(next.into) <= profile.open_generation() and not profile.is_owned(next.into) and family.way_to(next.into) == FamilyBook.Way.LEVEL:
			return [Say.text("Entwickelt sich ab Level %d.") % next.level]
	return []


func choose(entry: StringName) -> void:
	super(entry)
	if not list.has(entry):
		return
	if arena == &"":
		flow.open(SpeciesPage.new(int(entry)))
	else:
		picked.emit(int(entry))
		flow.back()
