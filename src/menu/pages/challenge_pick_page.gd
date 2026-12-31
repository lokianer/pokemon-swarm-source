class_name ChallengePickPage
extends MenuPage
## A long list to choose an arena, a boss or a type from.

signal picked(value: int)

enum What { ARENA, BOSS, TYPE }

const _TITLES: Array[String] = ["ARENA", "BOSS", "TYP"]

var what: What


func _init(of: What = What.ARENA) -> void:
	what = of
	list = MenuList.new()


func read() -> void:
	var all: Array[StringName] = []
	for value: int in values():
		all.append(StringName("value_%d" % value))
	list.fill(all, 2 if what == What.TYPE else 1, 42.0)


func values() -> Array[int]:
	var found: Array[int] = []
	match what:
		What.ARENA:
			for arena: StringName in profile.arenas():
				found.append(Challenge.ARENAS.find(arena))
		What.BOSS:
			found = [0]
			found.append_array(bosses(profile))
		What.TYPE:
			found = [-1]
			found.append_array(PokeType.Kind.values())
	return found


## Everybody who is a boss in the arenas, and the legends that the player has met.
static func bosses(of: Profile) -> Array[int]:
	var found: Dictionary[int, bool] = {}
	for type: PokeType.Kind in PokeType.Kind.values() as Array[PokeType.Kind]:
		for number: int in FamilyBook.of(of.open_generation()).strongest_of(type):
			found[number] = true
	for number: int in SpeciesBook.numbers_up_to(of.open_generation()):
		if FamilyBook.is_legend(number) and not GoalPosters.is_unknown(of, number):
			found[number] = true
	var all: Array[int] = found.keys()
	all.sort()
	return all


func title() -> String:
	return Say.text(_TITLES[what])


func rows() -> Array[Array]:
	return [[LIST], [BACK]]


func heights() -> Array[float]:
	return [214.0, 56.0]


func _value(entry: StringName) -> int:
	return int(String(entry).trim_prefix("value_"))


func kind(entry: StringName) -> PokeType.Kind:
	if not list.has(entry) or what != What.ARENA and _value(entry) < (1 if what == What.BOSS else 0):
		return PokeType.Kind.NORMAL
	match what:
		What.ARENA: return ArenaTable.find(Challenge.ARENAS[_value(entry)]).types[0]
		What.BOSS: return SpeciesBook.record(_value(entry)).types[0]
	return _value(entry) as PokeType.Kind


func look(entry: StringName) -> EntryLook:
	if not list.has(entry):
		return super(entry)
	var row: EntryLook = EntryLook.make(_name_of(_value(entry)).to_upper(), Lettering.SMALL, [], kind(entry))
	if what == What.BOSS:
		row.number = _value(entry)
	if what == What.ARENA:
		row.facts = [grounds(ArenaTable.find(Challenge.ARENAS[_value(entry)]).types)]
	elif what == What.BOSS and _value(entry) > 0:
		row.facts = [LocalText.types(SpeciesBook.record(_value(entry)).types, Say.text("und"))]
	return row


func _name_of(value: int) -> String:
	match what:
		What.ARENA: return ArenaTable.find(Challenge.ARENAS[value]).title
		What.BOSS: return SpeciesBook.record(value).title if value > 0 else Say.text("Überraschung")
	return PokeType.title(value as PokeType.Kind) if value >= 0 else Say.text("Alle erlaubt")


func poster(entry: StringName) -> Poster:
	var value: int = _value(entry)
	var show: Poster = Poster.make(kind(entry), title(), _name_of(value).to_upper(), [], HeroBook.picture(value) if what == What.BOSS and value > 0 else null)
	show.flock = Flock.of(show.kind, profile)
	return show


func choose(entry: StringName) -> void:
	picked.emit(_value(entry))
	flow.back()
