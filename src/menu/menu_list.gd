class_name MenuList
extends RefCounted
## Many entries on the lower screen in rows and columns, longer than the screen: 1025 Pokémon as well as eight sliders. The
## thumb pulls it, the mark of the stick takes it along, and only what can be seen is drawn. Belongs to a MenuPage, so it
## stays where it is while the views of the page change. Everything here is measured on the slanted plane, see slant.gd.

const _SLIP: float = 7.0 # pixels until a finger pulls instead of tapping
const _CALM: float = 4.2 # how quickly a push dies away
const _HASTE: float = 14.0 # how quickly the list follows the mark
const _MARGIN: float = 10.0 # above and below the marked row

var entries: Array[StringName] = []
var columns: int = 1
## Height of a row.
var pitch: float = 44.0
## Room above the first row, it moves along.
var head: float = 0.0
## How far the list has been pushed up.
var offset: float = 0.0

var _places: Dictionary[StringName, int] = {}
var _wide: float = 310.0
var _top: float = 0.0
var _high: float = 200.0
var _pulled: float = 0.0 # by the finger that lies on it
var _is_held: bool = false
var _speed: float = 0.0
var _goal: float = NAN


## Other entries: the list begins anew.
func fill(all: Array[StringName], in_columns: int = 1, row_height: float = 44.0, room_above: float = 0.0) -> void:
	var is_known: bool = all == entries and in_columns == columns and row_height == pitch
	entries = all
	columns = maxi(1, in_columns)
	pitch = row_height
	head = room_above
	if is_known:
		return
	_places.clear()
	for i: int in entries.size():
		_places[entries[i]] = i
	offset = 0.0
	_speed = 0.0
	_goal = NAN


func has(entry: StringName) -> bool:
	return _places.has(entry)


## The one before or behind it, itself at both ends of the list.
func neighbour(entry: StringName, step_: int) -> StringName:
	return entries[clampi(_places[entry] + step_, 0, entries.size() - 1)]


## The entries row by row, for the stick.
func rows() -> Array[Array]:
	var all: Array[Array] = []
	for first: int in range(0, entries.size(), columns):
		all.append(entries.slice(first, first + columns))
	return all


## Where it lies: width of the screen, upper and lower edge on the plane.
func fit(wide: float, top: float, bottom: float) -> void:
	_wide = wide
	_top = maxf(top, wide * Slant.RISE) + 2.0 # the right end of the first row has to be seen, too
	_high = bottom - _top
	offset = clampf(offset, 0.0, most())


## The largest offset.
func most() -> float:
	return maxf(0.0, head + ceilf(float(entries.size()) / columns) * pitch - _high)


## First and last row that can be seen.
func seen_rows() -> Vector2i:
	var last: int = ceili(float(entries.size()) / columns) - 1
	return Vector2i(clampi(floori((offset - head) / pitch) - 1, 0, maxi(0, last)), mini(last, floori((offset - head + _high) / pitch) + 1))


## The surface of an entry on the plane.
func area_of(entry: StringName) -> Rect2:
	return area_at(_places.get(entry, 0) as int)


func area_at(index: int) -> Rect2:
	var top: float = _top + head - offset + floorf(float(index) / columns) * pitch
	var column: int = index % columns
	var left: float = _edge(column, top)
	return Rect2(left, top, _edge(column + 1, top) - left, pitch)


func entry_at(at: Vector2) -> StringName:
	var place: Vector2 = Slant.to_plane(at)
	if place.y < _top - _wide * Slant.RISE or place.y >= _top + _high:
		return &""
	var row: int = floori((place.y - _top - head + offset) / pitch)
	if row < 0:
		return &""
	for index: int in range(row * columns, mini(entries.size(), (row + 1) * columns)):
		var area: Rect2 = area_at(index)
		if place.x >= area.position.x and place.x < area.end.x:
			return entries[index]
	return &""


## The mark is there: the list moves until the whole row can be seen.
func follow(entry: StringName, at_once: bool = false) -> void:
	if not has(entry):
		return
	var top: float = head + floorf(float(_places[entry]) / columns) * pitch
	var goal: float = clampf(offset if is_nan(_goal) else _goal, top + pitch + _MARGIN - _high, maxf(0.0, top - _MARGIN))
	if _places[entry] < columns:
		goal = 0.0
	goal = clampf(goal, 0.0, most())
	_speed = 0.0
	_goal = goal
	if at_once:
		offset = goal
		_goal = NAN


func hold() -> void:
	_is_held = true
	_pulled = 0.0
	_speed = 0.0
	_goal = NAN


## Says whether the finger has moved far enough to pull.
func pull(way: float) -> bool:
	var was_pulling: bool = is_pulling()
	_pulled += absf(way)
	if not is_pulling():
		return false
	if was_pulling:
		var beyond: bool = offset - way < 0.0 or offset - way > most()
		offset -= way * (0.35 if beyond else 1.0)
		_speed = lerpf(_speed, -way * 60.0, 0.5)
	return true


func is_pulling() -> bool:
	return _pulled > _SLIP


func let_go() -> void:
	_is_held = false
	if not is_pulling():
		_speed = 0.0
	_pulled = 0.0


func step(delta: float) -> void:
	if _is_held:
		_speed = lerpf(_speed, 0.0, minf(1.0, delta * 8.0))
		return
	if not is_nan(_goal):
		offset = lerpf(offset, _goal, minf(1.0, delta * _HASTE))
		if absf(offset - _goal) < 0.5:
			offset = _goal
			_goal = NAN
		return
	offset += _speed * delta
	_speed *= exp(-_CALM * delta)
	if absf(_speed) < 4.0:
		_speed = 0.0
	var inside: float = clampf(offset, 0.0, most())
	if offset != inside:
		_speed = 0.0
		offset = lerpf(offset, inside, minf(1.0, delta * _HASTE))
		if absf(offset - inside) < 0.5:
			offset = inside


## Which part of the whole list can be seen: where it begins and how much it is, 0 to 1.
func shown() -> Vector2:
	var whole: float = maxf(_high, _high + most())
	return Vector2(clampf(offset / whole, 0.0, 1.0), _high / whole)


## Upright columns although every row leans: the edge of a column in the middle of the row that begins at this height.
func _edge(column: int, top: float) -> float:
	var x: float = _wide * column / columns
	return x + (top + pitch * 0.5 - x * Slant.RISE) * Slant.LEAN
