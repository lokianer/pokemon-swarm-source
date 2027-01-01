class_name SpeciesGrid
extends MenuPage
## Many species walking in a grid and tabs above it: the collection, and the choice who leads. The mark runs through the grid
## without delay. The big picture above follows as soon as the mark rests, so nothing is unpacked for those it only passes.
##
## Marking a tab shows what is behind it, taking it leads into the grid. The buttons on the shoulders do both at once.

## Words at the right end of the last row: how many there are.
const COUNT: StringName = &"note_count"
const REST: float = 0.18 # seconds the mark has to stand still until the picture above follows

enum Light {
	FULL, ## In its own colours.
	DIM,
	SHAPE,
}


## What a cell shows. It is asked for when the cell is seen for the first time and kept until something changes.
class Face:
	extends RefCounted
	var record: SpeciesRecord
	var light: Light = Light.FULL
	var is_shiny: bool = false
	## A number or a level.
	var word: String = ""
	## The word matters more than the picture: it is bright and has a rim.
	var is_word_first: bool = false
	## Something waits here: a golden lamp.
	var is_lit: bool = false
	## The player wants it next.
	var is_pinned: bool = false
	## It has the heart of the player.
	var is_favorite: bool = false
	var has_crown: bool = false
	## It has done its three tasks: a golden frame.
	var is_mastered: bool = false
	## Of its Prestige.
	var stars: int = 0
	## How well it suits, 0 to 3 lamps. Negative for none.
	var fits: int = -1
	## Its cell has the colour of its type.
	var is_tinted: bool = false


## The size of the lower screen for which the mark was brought into view.
var placed_for: Vector2 = Vector2.ZERO

var _faces: Dictionary[StringName, Face] = {}
var _rested: float = INF # seconds since the mark has moved
var _last: StringName = &"" # the entry that was marked a frame ago
var _above: StringName = &"" # the one whose picture is on the upper screen
var _shoulder: int = 0 # the button that is held


func _init() -> void:
	list = MenuList.new()


# --- What the pages say

## The tabs above the grid, from left to right.
func tabs() -> Array[StringName]:
	return []


## A tab that does not lead anywhere yet.
func is_closed(_tab: StringName) -> bool:
	return false


## The tab that belongs to what can be seen at the moment.
func tab_in_view() -> StringName:
	return &""


## Shows what is behind a tab.
func turn_to(_tab: StringName) -> void:
	pass


## The first entry behind a tab.
func first_behind(_tab: StringName) -> StringName:
	return list.entries[0] if not list.entries.is_empty() else &""


## The least size of a cell.
func cell_size() -> Vector2:
	return Vector2(37, 38)


func make_face(_entry: StringName) -> Face:
	return Face.new()


## The big picture of an entry of the grid.
func portrait(_entry: StringName) -> PageView:
	return null


# --- What they have in common

## Place of the marked one as long as it can be seen, else of one in the middle.
func place_in_view() -> int:
	var seen: Vector2i = list.seen_rows() # with one more at each end
	var index: int = list.entries.find(marked)
	var row: int = floori(float(index) / list.columns)
	if index < 0 or row <= seen.x and list.offset > list.pitch * 0.5 or row >= seen.y and seen.y * list.columns + 1 < list.entries.size() - list.columns:
		index = clampi(floori((seen.x + seen.y + 1) * 0.5) * list.columns, 0, list.entries.size() - 1)
	return index


## Pulls the list until the first one behind a tab is in the first row that can be seen.
func pull_to(tab: StringName) -> void:
	list.follow(list.entries[-1]) # from below
	list.follow(first_behind(tab))


func fill(numbers: Array[int]) -> void:
	var all: Array[StringName] = []
	for number: int in numbers:
		all.append(StringName(str(number)))
	list.fill(all, floori((room.lower.x - 6.0) / cell_size().x), cell_size().y)
	_faces.clear()


func face(entry: StringName) -> Face:
	if not _faces.has(entry):
		_faces[entry] = make_face(entry)
	return _faces[entry]


func rows() -> Array[Array]:
	return [tabs(), [LIST], [BACK, COUNT]]


func heights() -> Array[float]:
	var top: float = 34.0 if room.is_joined else 40.0
	if tabs().size() > 4: # a narrow one has to be higher for the thumb
		top += 12.0
	return [top, room.lower.y - top - 50.0, 50.0]


func splits() -> Array[float]:
	return [0.5, 0.0, 0.46]


func first() -> StringName:
	return first_behind(tab_in_view())


func kind(entry: StringName) -> PokeType.Kind:
	return SpeciesBook.record(int(entry)).types[0] if list.has(entry) else super(entry)


func lower(entry: StringName) -> PageView:
	return GridLower.new(self, entry)


func upper_key(entry: StringName) -> String:
	return "%s %s" % [(get_script() as Script).get_global_name(), _to_show(entry)] if not entry in [BACK, &""] else ""


func upper(entry: StringName) -> PageView:
	_above = _to_show(entry)
	return portrait(_above) if list.has(_above) else super(_above)


## While the mark runs, the picture of the one it started from stays.
func _to_show(entry: StringName) -> StringName:
	return entry if not list.has(entry) or not list.has(_above) or _rested >= REST else _above


func step(delta: float) -> void:
	var before: float = _rested
	_rested = _rested + delta if marked == _last else 0.0
	if marked != _last and marked in tabs() and not is_closed(marked):
		turn_to(marked)
	_last = marked
	if _rested >= REST and before < REST and list.has(marked) and marked != _above:
		flow.change_picture()
	_read_shoulders()


## Above the grid it is the tab of what can be seen, and below a tab the first one behind it: the column means nothing there.
func entry_in(row: Array, side: int) -> StringName:
	if tab_in_view() in row:
		return tab_in_view()
	if marked in tabs() and first_behind(marked) in row:
		return first_behind(marked)
	return super(row, side)


## From a tab the way down leads to what it shows, wherever that is in the list.
func all_rows() -> Array[Array]:
	var all: Array[Array] = super()
	if not marked in tabs():
		return all
	var start: int = all.find_custom(func(row: Array) -> bool: return first_behind(marked) in row)
	return all.slice(0, 1) + all.slice(start) if start > 1 else all


func choose(entry: StringName) -> void:
	if entry in tabs() and not is_closed(entry):
		turn_to(entry)
		_last = entry
		flow.mark(first_behind(entry))


## L1 and R1, or page up and page down: the tab beside the one that is seen.
func _read_shoulders() -> void:
	var held: int = 0
	if Input.is_joy_button_pressed(0, JOY_BUTTON_LEFT_SHOULDER) or Input.is_key_pressed(KEY_PAGEUP):
		held = -1
	elif Input.is_joy_button_pressed(0, JOY_BUTTON_RIGHT_SHOULDER) or Input.is_key_pressed(KEY_PAGEDOWN):
		held = 1
	if held != 0 and _shoulder == 0:
		var place: int = tabs().find(tab_in_view()) + held
		if place >= 0 and place < tabs().size() and not is_closed(tabs()[place]):
			choose(tabs()[place])
	_shoulder = held
