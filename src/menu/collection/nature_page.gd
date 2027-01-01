class_name NaturePage
extends MenuPage
## All natures of one Pokémon: neutral, those it has, and those that come with more friendship.

const NEUTRAL: StringName = &"neutral"

var number: int

var _hearts: Dictionary[StringName, int] = {} # so many it takes


func _init(chosen: int = 1) -> void:
	number = chosen
	list = MenuList.new()


func read() -> void:
	var all: Array[StringName] = [NEUTRAL]
	_hearts = {NEUTRAL: 0}
	for key: String in profile.all_natures(number):
		_hearts[StringName(key)] = floori((all.size() - 1.0) / NatureBook.EACH_HEART) + 1
		all.append(StringName(key))
	list.fill(all, 1, 42.0)


func title() -> String:
	return Say.text("WESEN")


func rows() -> Array[Array]:
	return [[LIST], [BACK]]


func heights() -> Array[float]:
	return [214.0, 56.0]


func first() -> StringName:
	return _chosen()


func _chosen() -> StringName:
	return StringName(profile.entry(number).nature) if profile.entry(number).nature else NEUTRAL


static func key_of(entry: StringName) -> String:
	return "" if entry == NEUTRAL else String(entry)


func _has(entry: StringName) -> bool:
	return entry == NEUTRAL or key_of(entry) in profile.natures(number)


func kind(_entry: StringName) -> PokeType.Kind:
	return SpeciesBook.record(number).types[0]


func look(entry: StringName) -> EntryLook:
	if not list.has(entry):
		return super(entry)
	var nature: NatureBook.Nature = NatureBook.find(key_of(entry))
	var row: EntryLook = EntryLook.make(NatureBook.title_of(key_of(entry)).to_upper(), Lettering.SMALL, [nature.text() if nature else Say.text("Keine Änderung")], kind(entry))
	row.is_pale = not _has(entry)
	row.glows = entry == _chosen()
	return row


func upper_key(entry: StringName) -> String:
	return "nature %d %s %s" % [number, entry, _chosen()]


func upper(entry: StringName) -> PageView:
	var shown: StringName = entry if list.has(entry) else _chosen()
	var view: NaturesUpper = NaturesUpper.new(profile, number, profile.is_shiny(number), key_of(shown), _hearts[shown])
	view.size = room.upper
	return view


func choose(entry: StringName) -> void:
	if list.has(entry) and _has(entry):
		profile.choose_nature(number, key_of(entry))
		flow.refresh()
		flow.change_picture()
	else:
		super(entry)
