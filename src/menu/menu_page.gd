class_name MenuPage
extends RefCounted
## One page of the menus: its entries, what both screens show while one of them is marked, and what happens when it is
## chosen. Every page is a class of its own in a file of its own, SpeciesPage for example. It reads the Profile directly and
## opens the next page through the flow:  flow.open(SpeciesPage.new(25))
##
## For most pages it is enough to write rows(), look(), poster(), kind() and choose(). Those that look different give their
## own views in upper() and lower(). Without a word it shows its title and an entry for going back.

## Stands in rows() for all rows of the list.
const LIST: StringName = &"list"
## A surface with words that cannot be marked. A page can have more of them: &"note_2".
const NOTE: StringName = &"note"
const BACK: StringName = &"back"

## The flow is not held, because it holds the pages.
var flow: MenuFlow:
	get:
		return _flow.get_ref() as MenuFlow
	set(value):
		_flow = weakref(value)
var profile: Profile
## The round behind the menu, null outside of a round.
var field: Battlefield
## Sizes of both screens: a grid has more columns on a wide one.
var room: MenuRoom = MenuRoom.new()
var marked: StringName = &""
## Many entries that can be scrolled, null if there are none. Make it in _init() and fill it in read().
var list: MenuList

var _flow: WeakRef = weakref(null)
var _kept: Array[Control] = []


## Reads everything it shows. Called when the page comes on top, whenever the profile has changed and when the size is another one.
func read() -> void:
	pass


## Once in every frame while it is on top.
func step(_delta: float) -> void:
	pass


## Whether it waits for a key or a button. Then none of them does what it usually does.
func listens() -> bool:
	return false


## Something was pressed while it waits. Says whether the page has taken it.
func hear(_event: InputEvent) -> bool:
	return false


## The page has been left for good, not only covered by another one.
func closed() -> void:
	pass


## The entries as they lie on the lower screen, row by row. May depend on what read() has found.
func rows() -> Array[Array]:
	return [[NOTE], [BACK]]


## How high the rows are, compared with each other. The same for all if there is nothing.
func heights() -> Array[float]:
	return []


## Share of the width that the left one of two entries gets, for each row. Half if there is nothing.
func splits() -> Array[float]:
	return []


## Where an entry of a row with more than two ends, as a share of the width. 0 if all are equally wide.
func cut(_row: int, _column: int) -> float:
	return 0.0


## In capitals, for example POKÉDEX. Stands at the head of the lower screen and says where the player is.
func title() -> String:
	return (get_script() as Script).get_global_name().trim_suffix("Page").to_upper()


## The entry that is marked at the beginning.
func first() -> StringName:
	var all: Array[Array] = all_rows()
	return all[0][0] if not all.is_empty() else &""


## The type whose light belongs to an entry.
func kind(_entry: StringName) -> PokeType.Kind:
	return PokeType.Kind.NORMAL


## What an entry says on the lower screen.
func look(entry: StringName) -> EntryLook:
	if entry == BACK:
		return EntryLook.make(Say.text("ZURÜCK"), Lettering.MEDIUM)
	return EntryLook.make(title() if entry == NOTE else String(entry).to_upper(), Lettering.MEDIUM)


## What the upper screen shows for an entry.
func poster(entry: StringName) -> Poster:
	var show: Poster = Poster.new()
	show.kind = kind(entry)
	show.headline = title()
	return show


## The upper picture stays as it is while this stays the same. "" leaves the picture of the page before.
func upper_key(entry: StringName) -> String:
	return "" if entry == BACK else "%s %s" % [(get_script() as Script).get_global_name(), entry]


func upper(entry: StringName) -> PageView:
	return PosterUpper.new(poster(entry))


func lower(entry: StringName) -> PageView:
	return EntriesLower.new(self, entry)


## Number of the Pokémon that is heard when the page opens or when it is marked there, 0 for none.
func voice() -> int:
	return 0


## An entry was taken. BACK is done already.
func choose(_entry: StringName) -> void:
	pass


## Left or right on an entry with a value. Says whether it has one; otherwise the mark moves on.
func turn(_entry: StringName, _step: int) -> bool:
	return false


## A finger pulls sideways on an entry of the list or taps on it, `place` lies on the slanted plane. Says whether the entry
## has something that can be pulled.
func slide(_entry: StringName, _place: Vector2, _is_tap: bool) -> bool:
	return false


## The way back was asked for. Says whether the page has done something itself; otherwise it is closed.
func back() -> bool:
	return false


## A tap beside all entries, or the button for choosing on a page without any.
func tap() -> void:
	pass


## One entry of the list, drawn below the surfaces. `area` lies on the slanted plane.
func draw_cell(on: CanvasItem, entry: StringName, area: Rect2, view: EntriesLower) -> void:
	view.draw_row(on, look(entry), area, entry == marked)


## Something more on the lower screen, in front of everything. `area` of an entry: view.cell(entry).area
func draw_more(_on: CanvasItem, _view: EntriesLower) -> void:
	pass


## A picture that moves on its own, for PageView.living. It goes when the page goes.
func keep(picture: Control) -> Control:
	_kept.append(picture)
	return picture


## The rows with those of the list and without notes: everything that can be marked.
func all_rows() -> Array[Array]:
	var all: Array[Array] = []
	for row: Array in rows():
		if LIST in row:
			all.append_array(list.rows())
		else:
			var real: Array = row.filter(func(entry: StringName) -> bool: return not is_note(entry))
			if not real.is_empty():
				all.append(real)
	return all


## Where the stick arrives when it comes into this row from above or below, `side` is the column it was in.
func entry_in(row: Array, side: int) -> StringName:
	return row[mini(side, row.size() - 1)]


func has(entry: StringName) -> bool:
	return list != null and list.has(entry) or rows().any(func(row: Array) -> bool: return entry in row and entry != LIST and not is_note(entry))


## "Normal, Flug und Käfer": the main types of an arena.
static func grounds(types: Array[PokeType.Kind]) -> String:
	var titles: PackedStringArray = []
	for type: PokeType.Kind in types.slice(0, 3):
		titles.append(PokeType.title(type))
	return Say.text(" und ").join([", ".join(titles.slice(0, -1)), titles[-1]]) if titles.size() > 1 else titles[0]


static func is_note(entry: StringName) -> bool:
	return String(entry).begins_with(NOTE)


func _notification(what: int) -> void:
	if what == NOTIFICATION_PREDELETE:
		for picture: Control in _kept:
			if is_instance_valid(picture):
				picture.queue_free()
