class_name BagPage
extends MenuPage
## Everything the player holds: stones, souvenirs and other things that let a Pokémon evolve, and items of the lottery.

const EMPTY: StringName = &"note_empty"
const _INDENT: float = 40.0

var _things: Array[EvolutionThing] = []
var _icons: Dictionary[StringName, Texture2D] = {} # held, because drawing alone does not keep them


func _init() -> void:
	list = MenuList.new()


static func size(of: Profile) -> int:
	return of.bag().size() + of.lottery.items.size()


func read() -> void:
	_things = profile.bag()
	var all: Array[StringName] = []
	for i: int in _things.size():
		all.append(StringName("thing_%d" % i))
	for i: int in profile.lottery.items.size():
		if Lottery.item(profile.lottery.items[i]) != null:
			all.append(StringName("item_%d" % i))
	list.fill(all, 1, 42.0)
	_icons.clear()
	for entry: StringName in all:
		_icons[entry] = _thing(entry).icon() if _thing(entry) else _item(entry).icon


func title() -> String:
	return Say.text("BEUTEL")


func rows() -> Array[Array]:
	return [[EMPTY if list.entries.is_empty() else LIST], [BACK]]


func heights() -> Array[float]:
	return [214.0, 56.0]


func _thing(entry: StringName) -> EvolutionThing:
	var place: int = int(String(entry).get_slice("_", 1))
	return _things[place] if String(entry).begins_with("thing_") and place < _things.size() else null


func _item(entry: StringName) -> StatUpgrade:
	var place: int = int(String(entry).get_slice("_", 1))
	return Lottery.item(profile.lottery.items[place]) if String(entry).begins_with("item_") and place < profile.lottery.items.size() else null


func kind(entry: StringName) -> PokeType.Kind:
	return SpeciesBook.record(_thing(entry).from).types[0] if _thing(entry) else PokeType.Kind.FAIRY if _item(entry) else PokeType.Kind.GROUND


func look(entry: StringName) -> EntryLook:
	if entry == EMPTY:
		var empty: EntryLook = EntryLook.make(Say.text("NOCH LEER"), Lettering.MEDIUM)
		empty.text = Say.text("Steine, Andenken und andere Items kommen aus dem Nest.")
		return empty
	if entry == BACK:
		return super(entry)
	var thing: EvolutionThing = _thing(entry)
	var row: EntryLook
	if thing:
		row = EntryLook.make(thing.title().to_upper(), Lettering.SMALL, [Say.text("%s wird %s") % [SpeciesBook.record(thing.from).title, SpeciesBook.record(thing.into).title]], kind(entry))
	else:
		row = EntryLook.make(Say.text(_item(entry).title).to_upper(), Lettering.SMALL, [Say.text("Für die nächste Runde")], kind(entry))
	row.indent = _INDENT
	return row


func draw_cell(on: CanvasItem, entry: StringName, area: Rect2, view: EntriesLower) -> void:
	super(on, entry, area, view)
	var icon: Texture2D = _icons.get(entry)
	if icon:
		var middle: Vector2 = Slant.to_screen(area.position.x + 28.0, area.get_center().y - 1.0)
		on.draw_texture(icon, (middle - icon.get_size() * 0.5).floor(), Color(0, 0, 0, 0))


func poster(entry: StringName) -> Poster:
	var thing: EvolutionThing = _thing(entry)
	var item: StatUpgrade = _item(entry)
	if thing == null and item == null:
		return overview(profile)
	var show: Poster
	if thing:
		show = Poster.make(kind(entry), title(), thing.title().to_upper(),
				Lettering.wrap(Lettering.TEXT, Say.text("Entwickelt %s zu %s.") % [SpeciesBook.record(thing.from).title, SpeciesBook.record(thing.into).title], 190.0), GoalPosters.picture(profile, thing.from))
		show.shadow_of = HeroBook.picture(thing.into)
	else:
		show = Poster.make(kind(entry), title(), Say.text(item.title).to_upper(), Lettering.wrap(Lettering.TEXT, Say.text(item.text), 190.0), HeroBook.picture(113))
		show.lines.append_array(Lettering.wrap(Lettering.TEXT, Say.text("Aus dem Glückslos, für die nächste Runde."), 190.0))
	show.icon = _icons.get(entry)
	show.flock = Flock.of(show.kind, profile)
	return show


## How much there is.
static func overview(of: Profile) -> Poster:
	var show: Poster = Poster.make(PokeType.Kind.GROUND, Say.text("BEUTEL"), LocalText.many(size(of), Say.text("Item"), Say.text("Items")).to_upper(), [], HeroBook.picture(115))
	for thing: EvolutionThing in of.bag().slice(0, 4):
		show.lines.append(thing.label())
	show.flock = Flock.of(show.kind, of)
	return show


## A round with the one that needs it.
func choose(entry: StringName) -> void:
	var thing: EvolutionThing = _thing(entry)
	if thing:
		flow.open(DeparturePage.new(profile.offers()[0].arena, thing.from, thing.into))
