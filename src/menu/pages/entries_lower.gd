class_name EntriesLower
extends PageView
## The lower screen: every entry is a slanted surface for the thumb and says what matters about it. The marked one opens
## and lets the light and the swarm through, on a brighter ground and in a frame. Above them stands which page this is.

const _GAP: float = 4.0
const _BEYOND: float = 70.0 # surfaces at the edge reach that far over it
const _PAD: float = 13.0
const LINE: float = 14.0 # from one fact to the next
const _PICTURE: float = 64.0
const _HEAD: float = 34.0 # where the first surface begins: above it stands where the player is
const _HEAD_LINE: float = 11.0 # from there up to the base line of these words
const _ARROW: float = 16.0 # room for the sign between two pages
const _FRAME: float = 3.0 # around the marked entry
const _SIDEWAYS: float = 5.0 # pixels until a finger pulls a slider
const _AIR: float = 8.0 # above and below the words together
static var _gold: PackedColorArray = Ramp.of(PokeType.Kind.ELECTRIC)
const _SMALLER: Dictionary[FontFile, FontFile] = {Lettering.LARGE: Lettering.MEDIUM, Lettering.MEDIUM: Lettering.SMALL}


class Cell:
	extends RefCounted
	var entry: StringName
	var look: EntryLook
	var area: Rect2 ## On the slanted plane.
	var outline: PackedVector2Array
	var font: FontFile ## That of its look, or a smaller one if there is little room.
	var title_at: Vector2 ## Left end of the base line.
	var edge: float ## Where the dark part of an open surface ends, on the plane.
	var picture_at: Vector2
	var first_fact: float ## From the base line of the title to that of the first fact.
	var facts: Array[String] = [] ## The lines below the title: one for each fact, or all in one where it is low.


var page: MenuPage
var marked: StringName
var cells: Array[Cell] = []
## Seconds since the mark is there.
var mark_age: float = 0.0

var _list_area: Rect2 # on the plane, empty if there is no list
var _held: StringName = &"" # entry of the list under the finger
var _way: Vector2 = Vector2.ZERO # of the finger since then
var _is_sliding: bool = false
var _is_on_list: bool = false # a finger


func _init(new_page: MenuPage, new_marked: StringName) -> void:
	page = new_page
	marked = new_marked
	size = page.room.lower
	is_joined = page.room.is_joined
	are_surfaces_moving = true
	kind = page.kind(marked)
	_lay_out()


func set_up() -> void:
	var open: Cell = cell(marked)
	if open == null:
		sheet.herd.form(Herd.Formation.GONE, Rect2())
		return
	var seen: Rect2 = _seen(open.outline)
	sheet.light((open.edge + minf(open.area.end.x, size.x + seen.get_center().y * Slant.LEAN)) * 0.5, 70.0, 2.0, 0.0)
	sheet.swarm(open.look.flock if open.look.flock else Flock.of(kind, page.profile), 9999.0, Color(ramp[Ramp.DEEP], 0.55), Color(ramp[Ramp.DEEP], 0.0))
	var from: float = maxf(seen.position.x, open.edge - seen.end.y * Slant.LEAN)
	sheet.herd.form(Herd.Formation.THROUGH, Rect2(from, seen.position.y, maxf(8.0, seen.end.x - from), seen.size.y))


func step(delta: float) -> void:
	mark_age += delta
	if page.list:
		page.list.step(delta)


func outlines() -> Dictionary[StringName, PackedVector2Array]:
	var all: Dictionary[StringName, PackedVector2Array] = {}
	for one: Cell in cells:
		if not MenuPage.is_note(one.entry):
			all[one.entry] = one.outline
	return all


func list_edges() -> Vector2:
	return Vector2(_list_area.position.y, _list_area.end.y) if page.list else Vector2.ZERO


func entry_at(at: Vector2) -> StringName:
	var found: StringName = super(at)
	return page.list.entry_at(at) if found == &"" and page.list else found


func marks_at_once(entry: StringName) -> bool:
	return page.list == null or not page.list.has(entry)


## Within the list the mark moves without a cut.
func show_mark(entry: StringName) -> bool:
	if page.list == null or not page.list.has(entry) or not page.list.has(marked):
		return false
	marked = entry
	mark_age = 0.0
	return true


func touched(at: Vector2) -> void:
	_is_on_list = page.list != null and page.list.entry_at(at) != &""
	_held = page.list.entry_at(at) if _is_on_list else &""
	_is_sliding = false
	_way = Vector2.ZERO
	if _is_on_list:
		page.list.hold()


## Up and down pulls the list, sideways the slider of an entry. What came first counts until the finger is lifted.
func dragged(at: Vector2, way: Vector2) -> bool:
	if not _is_on_list:
		return false
	_way += way
	if _is_sliding or not page.list.is_pulling() and absf(_way.x) > _SIDEWAYS and absf(_way.x) > absf(_way.y) * 1.5:
		_is_sliding = page.slide(_held, Slant.to_plane(at), false)
		if _is_sliding:
			return true
	return page.list.pull(way.y + way.x * Slant.RISE)


func pressed(at: Vector2) -> bool:
	return _held != &"" and page.slide(_held, Slant.to_plane(at), true)


func lifted() -> void:
	if _is_on_list:
		page.list.let_go()
	_is_on_list = false


func draw_surfaces(on: CanvasItem) -> void:
	var wide: float = size.x + size.y * Slant.LEAN + _BEYOND * 2.0
	Slant.fill(on, Rect2(-_BEYOND, -_BEYOND, wide, _HEAD + _BEYOND), ramp[Ramp.SHADE])
	Slant.fill(on, Rect2(-_BEYOND, _HEAD - _GAP, wide, _GAP), ramp[Ramp.MID])
	for one: Cell in cells:
		if one.entry != marked:
			Slant.fill(on, one.area.grow(_GAP), ramp[Ramp.DEEP])
	_draw_pulses(on)
	for one: Cell in cells:
		if one.entry != marked:
			on.draw_colored_polygon(one.outline, ramp[Ramp.INK] if not one.look.glows else _gold[Ramp.INK].lerp(_gold[Ramp.DEEP], 0.45 + 0.35 * sin(sheet.herd.pace * 2.4)))
			if one.look.picture:
				Slant.picture(on, one.look.picture, _frame(one.look.picture), one.picture_at, one.outline, ramp[Ramp.SHADE], one.look.times)
			continue
		var opening: float = one.edge + (1.0 - arrival(0.0, 0.22)) * -40.0
		Slant.fill(on, Rect2(one.area.position, Vector2(opening - one.area.position.x, one.area.size.y)), ramp[Ramp.DEEP])
		Slant.fill(on, Rect2(opening + 4.0, one.area.position.y, 6.0, one.area.size.y), ramp[Ramp.DEEP])
		Slant.fill(on, Rect2(opening + 14.0, one.area.position.y, 3.0, one.area.size.y), ramp[Ramp.DEEP])
		if one.look.picture:
			var from: Vector2 = Vector2(30, -2) * (1.0 - arrival(0.0, 0.3))
			var frame: Rect2 = _frame(one.look.picture)
			if age > 0.12 and age < 0.5 and one.look.picture.get_width() >= _PICTURE * 2.0: # its second picture: it is glad
				frame.position.x = _PICTURE
			Slant.picture(on, one.look.picture, frame, one.picture_at + from + Vector2(4, 2), one.outline, ramp[Ramp.INK], one.look.times)
			Slant.picture(on, one.look.picture, frame, one.picture_at + from, one.outline, ramp[Ramp.INK] if one.look.is_secret else Color(0, 0, 0, 0), one.look.times)
		draw_frame(on, one.area, ramp[Ramp.LIGHT])


## A line along the inner edge of a surface. Where the surface goes beyond the screen it runs along the edge of the screen.
func draw_frame(on: CanvasItem, area: Rect2, color: Color) -> void:
	for part: PackedVector2Array in Geometry2D.intersect_polygons(Slant.quad(area), [Vector2.ZERO, Vector2(size.x, 0), size, Vector2(0, size.y)] as PackedVector2Array):
		for line: PackedVector2Array in Geometry2D.offset_polygon(part, -_FRAME * 0.5, Geometry2D.JOIN_MITER):
			line.append(line[0])
			on.draw_polyline(line, color, _FRAME)


## How long the words at the head of a screen of this width can be. They rise, so they end at its upper edge.
static func room_for_head(wide: float) -> float:
	return minf(wide - _PAD * 2.0, (_head_at().y - Lettering.CAPITAL[Lettering.SMALL] - 1.0) / Slant.RISE)


## The usual typeface is narrower, for the longest names of arenas.
static func head_font(text: String, wide: float) -> FontFile:
	return Lettering.SMALL if Lettering.width(Lettering.SMALL, text) <= room_for_head(wide) else Lettering.TEXT


static func _head_at() -> Vector2:
	return Vector2(_PAD, _HEAD - _HEAD_LINE - _PAD * Slant.RISE).floor()


## Which page this is, and which one the way back leads to if there is room for it.
func _draw_head(on: CanvasItem) -> void:
	var trail: PackedStringArray = page.flow.trail() if page.flow else PackedStringArray([page.title()])
	if trail.is_empty():
		return
	var here: String = trail[-1]
	var before: String = trail[-2] if trail.size() > 1 else ""
	var at: Vector2 = _head_at()
	if before and Lettering.width(Lettering.SMALL, before + here) + _ARROW <= room_for_head(size.x):
		var end: float = Lettering.write(on, Lettering.SMALL, at, before, ramp[Ramp.LIGHT].lerp(ramp[Ramp.SHADE], 0.35))
		var tip: Vector2 = Vector2(end + _ARROW * 0.5 + 2.0, at.y - (end - at.x) * Slant.RISE - 5.0).floor()
		on.draw_polyline([tip + Vector2(-3, -4), tip + Vector2(1, 0), tip + Vector2(-3, 4)] as PackedVector2Array, ramp[Ramp.LIGHT], 2.0)
		at = Vector2(end + _ARROW, at.y - (end + _ARROW - at.x) * Slant.RISE).floor()
	Lettering.write(on, head_font(here, size.x), at, here, ramp[Ramp.GLOW])


## Light runs along the gaps between the surfaces, faster after a choice.
func _draw_pulses(on: CanvasItem) -> void:
	for i: int in cells.size():
		var area: Rect2 = cells[i].area
		var long: float = size.x + size.y * Slant.LEAN + 160.0
		var at: float = fposmod(sheet.herd.pace * (70.0 + 24.0 * (i % 3)) + i * 137.0, long) - 80.0
		var line: Rect2 = Rect2(at, area.end.y, 80.0, _GAP)
		if area.end.y < size.y and (area.position.x <= 0.0 or at > area.position.x):
			Slant.fill(on, line, ramp[Ramp.MID])
			Slant.fill(on, Rect2(at + 52.0, area.end.y + 1.0, 28.0, _GAP - 2.0), ramp[Ramp.LIGHT])


func draw_list(on: CanvasItem) -> void:
	Slant.fill(on, _list_area, ramp[Ramp.SHADE])
	var rows: Vector2i = page.list.seen_rows()
	for i: int in range(rows.x * page.list.columns, mini(page.list.entries.size(), (rows.y + 1) * page.list.columns)):
		page.draw_cell(on, page.list.entries[i], page.list.area_at(i), self)
	if page.list.most() > 0.0:
		var top: float = maxf(0.0, _list_area.position.y - size.x * Slant.RISE) # along the edge of the screen, and that is upright
		var part: Vector2 = (page.list.shown() * (_list_area.end.y - size.x * Slant.RISE - top)).round()
		on.draw_rect(Rect2(size.x - 4.0, top + part.x, 4.0, part.y), ramp[Ramp.INK])
		on.draw_rect(Rect2(size.x - 3.0, top + part.x + 1.0, 3.0, part.y - 2.0), ramp[Ramp.LIGHT])


## The usual row of a list: words on the dark, and the marked one opens at the right end.
func draw_row(on: CanvasItem, look: EntryLook, area: Rect2, is_marked: bool) -> void:
	var light: PackedColorArray = Ramp.of(look.kind) if is_marked else ramp
	var right: float = area.end.x - 14.0
	Slant.fill(on, area.grow_individual(0, 0, 0, -2), light[Ramp.DEEP] if is_marked else light[Ramp.INK])
	if look.number > 0:
		right -= 40.0
		if is_marked:
			var opening: float = lerpf(area.end.x, right, _come(0.2))
			Slant.fill(on, Rect2(opening - 4.0, area.position.y, 300.0, area.size.y - 2.0), light[Ramp.MID])
			Slant.fill(on, Rect2(opening - 12.0, area.position.y, 4.0, area.size.y - 2.0), light[Ramp.MID])
		var feet: Vector2 = Slant.to_screen(right + 20.0, area.end.y - 8.0)
		Herd.paint(on, look.number, 0, is_marked and fposmod(mark_age * 4.0, 2.0) >= 1.0, feet,
				Color(0, 0, 0, 0) if is_marked else Color(ramp[Ramp.INK], 0.35 if not look.is_pale else 1.0), look.shiny)
		right -= 16.0
	var color: Color = light[Ramp.GLOW] if is_marked else Ramp.pale(ramp) if not look.is_pale else ramp[Ramp.LIGHT].lerp(ramp[Ramp.INK], 0.5)
	var line: float = area.position.y + (area.size.y - 2.0) * 0.5 + (5.0 if look.facts.is_empty() else -2.0)
	Lettering.write(on, look.font, Slant.to_screen(area.position.x + 12.0 + look.indent, line).floor(), look.title, color, light[Ramp.MID] if is_marked else Color(0, 0, 0, 0))
	if not look.facts.is_empty():
		Lettering.write(on, Lettering.TEXT, Slant.to_screen(area.position.x + 13.0 + look.indent, line + 15.0).floor(), ", ".join(look.facts),
				light[Ramp.LIGHT].lerp(light[Ramp.GLOW], 0.5) if is_marked else color.lerp(ramp[Ramp.INK], 0.25))
	if look.value:
		Lettering.write_right(on, Lettering.SMALL, Slant.to_screen(right, area.position.y + (area.size.y - 2.0) * 0.5 + 4.0).floor(), look.value, light[Ramp.LIGHT] if is_marked else color)
	if is_marked:
		draw_frame(on, area.grow_individual(0, 0, 0, -2), light[Ramp.LIGHT])


## Like arrival(), for something that the mark has started.
func _come(time: float) -> float:
	return 1.0 - pow(1.0 - clampf(mark_age / time, 0.0, 1.0), 3.0)


func draw_words(on: CanvasItem) -> void:
	_draw_head(on)
	for one: Cell in cells:
		var here: bool = one.entry == marked
		var quiet: Color = _gold[Ramp.LIGHT] if one.look.glows else Ramp.pale(ramp) if not one.look.is_pale else ramp[Ramp.LIGHT].lerp(ramp[Ramp.INK], 0.5)
		Lettering.write(on, one.font, one.title_at, one.look.title, ramp[Ramp.GLOW] if here else quiet, ramp[Ramp.MID] if here else Color(0, 0, 0, 0), 1 if one.font != Lettering.LARGE else 2)
		var at: Vector2 = one.title_at + Vector2(1.0, one.first_fact)
		for fact: String in one.facts:
			Lettering.write(on, Lettering.TEXT, at, fact, ramp[Ramp.LIGHT].lerp(ramp[Ramp.GLOW], 0.5) if here else Ramp.pale(ramp).lerp(ramp[Ramp.INK], 0.22))
			at.y += LINE
		if one.look.share >= 0.0:
			draw_bar(on, at + Vector2(0, -7.0), 66.0, one.look.share, here)
	page.draw_more(on, self)


## A bar on the plane, `at` is its upper left corner on the screen.
func draw_bar(on: CanvasItem, at: Vector2, long: float, share: float, here: bool) -> void:
	var corner: Vector2 = Slant.to_plane(at)
	Slant.fill(on, Rect2(corner, Vector2(long, 4.0)), ramp[Ramp.DEEP] if here else ramp[Ramp.SHADE])
	Slant.fill(on, Rect2(corner, Vector2(roundf(long * share * (arrival(0.05, 0.5) if here else 1.0)), 4.0)), ramp[Ramp.LIGHT] if here else ramp[Ramp.LIGHT].lerp(ramp[Ramp.INK], 0.35))


## The surface of an entry or a note, null for one in the list.
func cell(entry: StringName) -> Cell:
	for one: Cell in cells:
		if one.entry == entry:
			return one
	return null


## The first picture of a sheet, or a small icon as a whole.
func _frame(texture: Texture2D) -> Rect2:
	return Rect2(Vector2.ZERO, texture.get_size().min(Vector2(_PICTURE, _PICTURE)))


## The part of a surface that is on the screen, as a box.
func _seen(outline: PackedVector2Array) -> Rect2:
	var box: Rect2 = Rect2(outline[0], Vector2.ZERO)
	for corner: Vector2 in outline:
		box = box.expand(corner)
	return box.intersection(Rect2(Vector2.ZERO, size))


func _lay_out() -> void:
	var rows: Array[Array] = page.rows()
	var heights: Array[float] = page.heights().duplicate()
	while heights.size() < rows.size():
		heights.append(1.0)
	var total: float = 0.0
	for height: float in heights:
		total += height
	var start: float = _HEAD - size.x * Slant.RISE * 0.5
	var y: float = start
	for i: int in rows.size():
		var row: Array = rows[i]
		var next: float = y + heights[i] / total * (size.y - start)
		var top: float = _HEAD if i == 0 else y + size.x * Slant.RISE * 0.5 + _GAP * 0.5
		var bottom: float = size.y + _BEYOND if i == rows.size() - 1 else next + size.x * Slant.RISE * 0.5 - _GAP * 0.5
		if MenuPage.LIST in row:
			_list_area = Rect2(-_BEYOND, top, size.x + size.y * Slant.LEAN + _BEYOND * 2.0, bottom - top)
			page.list.fit(size.x, top, minf(bottom, size.y))
			y = next
			continue
		var left: float = -_BEYOND
		for column: int in row.size():
			var right: float = size.x + size.y * Slant.LEAN + _BEYOND
			if column < row.size() - 1:
				var share: float = float(column + 1) / row.size()
				if row.size() == 2 and i < page.splits().size():
					share = page.splits()[i]
					if size.x < 300.0: # little room: closer to the middle
						share = lerpf(share, 0.5, 0.6)
				elif page.cut(i, column) > 0.0:
					share = page.cut(i, column)
				right = size.x * share + (y + next) * 0.5 * Slant.LEAN - _GAP * 0.5
			_add_cell(row[column] as StringName, Rect2(left, top, right - left, bottom - top))
			left = right + _GAP
		y = next


func _add_cell(entry: StringName, area: Rect2) -> void:
	var one: Cell = Cell.new()
	one.entry = entry
	one.look = page.look(entry)
	if not MenuPage.is_note(entry): # whole sentences stand on the large side, here one only chooses
		one.look.text = ""
	one.area = area
	one.outline = Slant.quad(area)
	one.font = one.look.font
	one.facts = one.look.facts
	var place: Rect2 = _fit(one)
	while _SMALLER.has(one.font) and not _is_fitting(one, place):
		one.font = _SMALLER[one.font]
		one.facts = one.look.facts
		place = _fit(one)
	while _block(one) + _AIR > place.size.y and not one.facts.is_empty():
		one.facts = one.facts.slice(0, -1)
	for i: int in one.facts.size():
		while Lettering.width(Lettering.TEXT, one.facts[i]) > place.size.x and ", " in one.facts[i]: # what stands last can be left out
			one.facts = one.facts.duplicate()
			one.facts[i] = one.facts[i].left(one.facts[i].rfind(", "))
	one.title_at = Vector2(place.position.x, place.get_center().y - _block(one) * 0.5 + Lettering.CAPITAL[one.font] + 1.0).round()
	one.edge = Slant.to_plane(one.title_at).x + Lettering.width(one.font, one.look.title)
	for i: int in one.facts.size():
		one.edge = maxf(one.edge, Slant.to_plane(one.title_at + Vector2(1.0, one.first_fact + i * LINE)).x + Lettering.width(Lettering.TEXT, one.facts[i]))
	one.edge = roundf(one.edge + 8.0)
	cells.append(one)
	if one.look.picture:
		_place_picture(one, place.position.y, place.end.y)


## Where its words can stand, on the screen. The facts are broken into lines or put together so that they fit in there.
func _fit(one: Cell) -> Rect2:
	one.first_fact = 18.0 if one.font == Lettering.LARGE else 16.0
	var climb: float = Lettering.width(one.font, one.look.title) * Slant.RISE # the end of the title is that much higher
	var x: float = _PAD
	var top: float = 0.0
	var bottom: float = 0.0
	for i: int in 2: # the left edge leans, so where it begins depends on the height
		top = maxf(climb, one.area.position.y - (x + 30.0) * Slant.RISE)
		bottom = minf(size.y, one.area.end.y - (x + 30.0) * Slant.RISE)
		if one.area.position.x > 0.0:
			x = one.area.position.x - (top + bottom) * 0.5 * Slant.LEAN + _PAD
	var wide: float = minf(size.x, one.area.end.x - bottom * Slant.LEAN) - x - 4.0
	if one.look.text:
		for share: float in [0.62, 0.8, 0.97]: # room for the picture, if there is any
			one.facts = Lettering.wrap(Lettering.TEXT, one.look.text, wide * share)
			if _block(one) + _AIR <= bottom - top:
				break
	elif _block(one) + _AIR > bottom - top and one.facts.size() > 1:
		var together: String = ", ".join(one.facts)
		one.facts = [together if Lettering.width(Lettering.TEXT, together) <= wide else one.facts[0]]
	return Rect2(x, top, wide, bottom - top)


func _is_fitting(one: Cell, place: Rect2) -> bool:
	return _block(one) + _AIR <= place.size.y and Lettering.width(one.font, one.look.title) <= place.size.x


## Height of the title, its facts and the bar.
func _block(one: Cell) -> float:
	return Lettering.CAPITAL[one.font] + (one.first_fact - LINE + one.facts.size() * LINE if one.facts else 0.0) + (6.0 if one.look.share >= 0.0 else 0.0)


## To the right of the words. Where there is little room it is cut off by the right edge of the surface, never by them.
func _place_picture(one: Cell, top: float, bottom: float) -> void:
	var used: Rect2 = Sheet.body(one.look.picture)
	used = Rect2(used.position * one.look.times, used.size * one.look.times)
	var is_icon: bool = one.look.picture.get_width() < _PICTURE
	var across: float = (top + bottom) * 0.5
	var right: float = minf(size.x, one.area.end.x - across * Slant.LEAN)
	var words: float = one.edge - across * Slant.LEAN
	var x: float = maxf(right - used.size.x - 9.0, words + 1.0)
	var upper: float = maxf(0.0, one.area.position.y - (x + used.size.x * 0.5) * Slant.RISE)
	var under: float = minf(size.y, one.area.end.y - (x + used.size.x * 0.5) * Slant.RISE)
	one.picture_at = (Vector2(x, maxf((upper + under - used.size.y) * 0.5, under - used.size.y - 5.0 if not is_icon else 0.0) + 1.0) - used.position).round()
