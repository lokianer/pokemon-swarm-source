class_name GridLower
extends EntriesLower
## The lower screen of a grid of species. Surfaces, pictures and words are each drawn in one go, so that forty of them cost
## hardly more than one, and only those that can be seen. The light of the marked one glides over the whole screen.

const _TURN: float = 13.0 # how quickly the light becomes that of another type
const _HOP: float = 0.32 # seconds in the air
const _WAVE: float = 0.05 # seconds from one to the next while everybody greets
const _NARROW: float = 64.0 # tabs below this width have nothing but a word in the middle
const _LEVEL_AT: float = 40.0 # cells from this width on have the word beside the picture
const _LARGE_FROM: float = 60.0 # cells from this size on show it twice as large

var grid: SpeciesGrid

var _goal: PackedColorArray
var _tab: StringName = &""


func _init(new_page: SpeciesGrid, new_marked: StringName) -> void:
	grid = new_page
	super(new_page, new_marked)
	_goal = Ramp.of(kind)
	_tab = grid.tab_in_view()


## Only here the list learns how high it is, so whoever is marked may still lie below its edge.
func _lay_out() -> void:
	super()
	if grid.placed_for != size:
		grid.placed_for = size
		page.list.follow(marked, true)


func show_mark(entry: StringName) -> bool:
	if not super(entry):
		return false
	kind = page.kind(entry)
	_goal = Ramp.of(kind)
	wake()
	return true


func step(delta: float) -> void:
	super(delta)
	if ramp != _goal:
		for i: int in ramp.size():
			ramp[i] = ramp[i].lerp(_goal[i], 1.0 - exp(-_TURN * delta))
		if ramp[Ramp.GLOW].is_equal_approx(_goal[Ramp.GLOW]) and ramp[Ramp.MID].is_equal_approx(_goal[Ramp.MID]):
			ramp = _goal.duplicate()
		wake()
	if grid.tab_in_view() != _tab: # the thumb has pulled another generation here
		_tab = grid.tab_in_view()
		cells.clear()
		_lay_out()
		wake()


# --- The tabs

func _is_tab(entry: StringName) -> bool:
	return entry in grid.tabs()


func _is_narrow(one: Cell) -> bool:
	return _is_tab(one.entry) and size.x / grid.tabs().size() < _NARROW


func _add_cell(entry: StringName, area: Rect2) -> void:
	super(entry, area)
	var one: Cell = cells[-1]
	if not _is_narrow(one):
		return
	var seen: Rect2 = Rect2(Vector2.INF, Vector2.ZERO)
	for corner: Vector2 in Geometry2D.intersect_polygons(one.outline, [Vector2.ZERO, Vector2(size.x, 0), size, Vector2(0, size.y)] as PackedVector2Array)[0]:
		seen = seen.expand(corner) if seen.position.is_finite() else Rect2(corner, Vector2.ZERO)
	var middle: float = seen.get_center().y # and between both edges at this height, because they lean
	var across: float = (maxf(0.0, area.position.x - middle * Slant.LEAN) + minf(size.x, area.end.x - middle * Slant.LEAN)) * 0.5
	one.title_at = Vector2(across - Lettering.width(one.font, one.look.title) * 0.5, middle + Lettering.CAPITAL[one.font] * 0.5).round()


func draw_surfaces(on: CanvasItem) -> void:
	super(on)
	for one: Cell in cells:
		if not _is_tab(one.entry):
			continue
		if one.entry == marked and _is_narrow(one):
			Slant.fill(on, one.area, ramp[Ramp.MID])
		elif one.entry == _tab and one.entry != marked: # open towards the grid
			Slant.fill(on, one.area.grow_individual(0, 0, 0, _GAP), ramp[Ramp.DEEP])
			Slant.fill(on, Rect2(one.area.position.x, one.area.end.y + _GAP - 3.0, one.area.size.x, 3.0), ramp[Ramp.LIGHT])


func draw_words(on: CanvasItem) -> void:
	super(on)
	for one: Cell in cells:
		if one.entry == _tab and one.entry != marked:
			Lettering.write(on, one.font, one.title_at, one.look.title, ramp[Ramp.LIGHT])
		if _is_tab(one.entry) and grid.is_closed(one.entry):
			var wide: float = Lettering.width(one.font, one.look.title)
			var at: Vector2 = one.title_at + Vector2(wide + 7.0, -9.0 - wide * Slant.RISE) if not _is_narrow(one) else one.title_at + Vector2(0, -20.0)
			_draw_lock(on, at.round(), ramp[Ramp.GLOW] if one.entry == marked else ramp[Ramp.LIGHT].lerp(ramp[Ramp.INK], 0.35))


func _draw_lock(on: CanvasItem, at: Vector2, color: Color) -> void:
	on.draw_rect(Rect2(at + Vector2(0, 4), Vector2(9, 7)), color)
	on.draw_rect(Rect2(at + Vector2(2, 0), Vector2(5, 1)), color)
	on.draw_rect(Rect2(at + Vector2(1, 1), Vector2(2, 3)), color)
	on.draw_rect(Rect2(at + Vector2(6, 1), Vector2(2, 3)), color)


# --- The grid

func draw_list(on: CanvasItem) -> void:
	var list: MenuList = page.list
	var is_tinted: bool = not list.entries.is_empty() and grid.face(list.entries[0]).is_tinted
	Slant.fill(on, _list_area, ramp[Ramp.SHADE] if not is_tinted else ramp[Ramp.INK])
	var rows: Vector2i = list.seen_rows()
	var here: int = -1
	var areas: Dictionary[int, Rect2] = {}
	for i: int in range(rows.x * list.columns, mini(list.entries.size(), (rows.y + 1) * list.columns)):
		areas[i] = list.area_at(i).grow_individual(0, 0, -2, -2)
		if list.entries[i] == marked:
			here = i
		else:
			_draw_cell(on, areas[i], grid.face(list.entries[i]))
	var is_roomy: bool = not areas.is_empty() and areas.values()[0].size.x > _LEVEL_AT + 8.0
	for shiny: bool in [false, true]: # all from the same texture after each other
		for i: int in areas:
			if grid.face(list.entries[i]).is_shiny == shiny and i != here:
				_draw_walker(on, i, areas[i], is_roomy)
	for i: int in areas:
		if i != here:
			_draw_word(on, areas[i], grid.face(list.entries[i]), is_roomy)
	for i: int in areas:
		if i != here:
			_draw_signs(on, i, areas[i], grid.face(list.entries[i]), is_roomy)
	if here >= 0:
		_draw_marked(on, here, areas[here], is_roomy)
	_draw_place(on)


func _draw_cell(on: CanvasItem, area: Rect2, face: SpeciesGrid.Face) -> void:
	Slant.fill(on, area, ramp[Ramp.INK] if not face.is_tinted else _own(face)[Ramp.SHADE])
	if face.is_pinned or face.is_lit:
		Slant.fill(on, area, _gold[Ramp.INK].lerp(_gold[Ramp.DEEP], 0.35 + 0.25 * sin(sheet.herd.pace * 2.4)))
	if face.is_mastered:
		_draw_frame(on, area)


## Of gold, for those who have done their three tasks.
func _draw_frame(on: CanvasItem, area: Rect2) -> void:
	for side: Rect2 in [Rect2(area.position, Vector2(area.size.x, 2)), Rect2(area.position.x, area.end.y - 2.0, area.size.x, 2), Rect2(area.position, Vector2(2, area.size.y)), Rect2(area.end.x - 2.0, area.position.y, 2, area.size.y)] as Array[Rect2]:
		Slant.fill(on, side, _gold[Ramp.LIGHT])


## The light of its own type.
func _own(face: SpeciesGrid.Face) -> PackedColorArray:
	return Ramp.of(face.record.types[0])


## As long as there are only a few of them, everybody is twice as large.
func _times(area: Rect2) -> float:
	return 2.0 if minf(area.size.x, area.size.y) >= _LARGE_FROM else 1.0


## Where its feet are.
func _feet(area: Rect2, is_roomy: bool) -> Vector2:
	return Slant.to_screen(area.position.x + (area.size.x * 0.5 if not is_roomy else 21.0 * _times(area)), area.end.y - 5.0)


func _draw_walker(on: CanvasItem, i: int, area: Rect2, is_roomy: bool, light: PackedColorArray = ramp) -> void:
	var face: SpeciesGrid.Face = grid.face(page.list.entries[i])
	if not WalkingSheets.has(face.record.generation, face.is_shiny):
		return
	var is_here: bool = page.list.entries[i] == marked
	var cover: Color = Color(0, 0, 0, 0)
	if face.light == SpeciesGrid.Light.SHAPE:
		cover = light[Ramp.DEEP] if not is_here else light[Ramp.INK]
	elif face.light == SpeciesGrid.Light.DIM:
		cover = Color(light[Ramp.INK], 0.62 if not is_here else 0.45)
	var since: float = age - 0.12 - _WAVE * (i % page.list.columns + floorf(area.position.y / page.list.pitch)) # everybody greets once, along the slant
	if is_here:
		since = mark_age
	var up: float = roundf(sin(PI * since / _HOP) * (9.0 if is_here else 5.0)) if since > 0.0 and since < _HOP and face.light == SpeciesGrid.Light.FULL else 0.0
	var walks: bool = face.light == SpeciesGrid.Light.FULL and fposmod(age * (3.4 if is_here else 1.9) + i * 0.37, 1.0) > 0.5
	var feet: Vector2 = _feet(area, is_roomy) - Vector2(0, up)
	var times: float = _times(area)
	if times == 1.0:
		Herd.paint(on, face.record.number, 0, walks, feet, cover, face.is_shiny)
		return
	var strip: AtlasTexture = face.record.picture(face.is_shiny)
	var frame: Vector2 = Vector2(face.record.side, face.record.side)
	var corner: Vector2 = (feet - Vector2(frame.x * 0.5, frame.y - 2.0) * times).floor() # no transform: the list is cut off by the place of its points
	on.draw_texture_rect_region(strip.atlas, Rect2(corner, frame * times), Rect2(strip.region.position + Vector2(frame.x if walks else 0.0, 0), frame), cover)


func _draw_word(on: CanvasItem, area: Rect2, face: SpeciesGrid.Face, is_roomy: bool, is_here: bool = false) -> void:
	if face.word == "":
		return
	if is_roomy:
		Lettering.write_right(on, Lettering.SMALL, Slant.to_screen(area.end.x - 5.0, area.end.y - 6.0).floor(), face.word, _own(face)[Ramp.GLOW] if is_here else _own(face)[Ramp.LIGHT])
	else:
		var at: Vector2 = Slant.to_screen(area.position.x + 3.0, area.end.y - 3.0).floor()
		at.x = maxf(at.x, 2.0)
		if face.is_word_first:
			for way: Vector2 in [Vector2.LEFT, Vector2.RIGHT, Vector2.UP, Vector2.DOWN, Vector2.ONE] as Array[Vector2]:
				Lettering.write(on, Lettering.FINE, at + way, face.word, ramp[Ramp.INK])
			Lettering.write(on, Lettering.FINE, at, face.word, ramp[Ramp.GLOW])
			return
		Lettering.write(on, Lettering.FINE, at, face.word, _own(face)[Ramp.GLOW] if is_here else ramp[Ramp.LIGHT].lerp(ramp[Ramp.INK], 0.25))


## What makes it special, in the upper right corner.
func _draw_signs(on: CanvasItem, i: int, area: Rect2, face: SpeciesGrid.Face, is_roomy: bool) -> void:
	if face.is_shiny:
		Sparkle.paint(on, Rect2(Slant.to_screen(area.position.x + 14.0, area.position.y + 8.0), Vector2(20, 20)), 2, age + i * 0.73, 3.0, _gold[Ramp.GLOW])
	_draw_prestige(on, area, face)
	if face.is_lit or face.is_pinned:
		Slant.fill(on, Rect2(area.end.x - 10.0, area.position.y + 3.0, 7.0, 4.0), _gold[Ramp.LIGHT])
	if face.is_favorite:
		RankMark.heart(on, Slant.to_screen(area.position.x + 8.0, area.position.y + 9.0).round())
	if face.has_crown:
		var feet: Vector2 = _feet(area, is_roomy) # right above it, although the cell leans
		RankMark.crown(on, Vector2(feet.x, area.position.y + 6.0 - feet.x * Slant.RISE).round())
	for k: int in face.fits if face.fits > 0 else 0:
		Slant.fill(on, Rect2(area.end.x - 11.0 - k * 7.0, area.position.y + 5.0, 5.0, 4.0), _own(face)[Ramp.LIGHT])


## Its stars down the right edge, below the mark in that corner. When they are too many for that, one and their number.
func _draw_prestige(on: CanvasItem, area: Rect2, face: SpeciesGrid.Face) -> void:
	var top: float = area.position.y + (13.0 if face.is_lit or face.is_pinned or face.fits > 0 else 7.0)
	var is_counted: bool = face.stars > (4 if top > area.position.y + 7.0 else 5)
	if not is_counted:
		for k: int in face.stars:
			RankMark.small_star(on, Slant.to_screen(area.end.x - 6.0, top + k * 6.0).round(), _gold[Ramp.LIGHT], _gold[Ramp.INK])
		return
	var end: Vector2 = Slant.to_screen(area.end.x - 3.0, top + 3.0).round()
	Lettering.write_right(on, Lettering.FINE, end + Vector2.ONE, str(face.stars), _gold[Ramp.INK])
	Lettering.write_right(on, Lettering.FINE, end, str(face.stars), _gold[Ramp.LIGHT])
	RankMark.small_star(on, Slant.to_screen(area.end.x - 7.0 - Lettering.width(Lettering.FINE, str(face.stars)), top).round(), _gold[Ramp.LIGHT], _gold[Ramp.INK])


## The marked one comes forward: its cell opens in the light of its type.
func _draw_marked(on: CanvasItem, i: int, area: Rect2, is_roomy: bool) -> void:
	var face: SpeciesGrid.Face = grid.face(page.list.entries[i])
	var light: PackedColorArray = _own(face)
	var open: float = roundf(3.0 * _come(0.18))
	Slant.fill(on, area.grow(open + 2.0), light[Ramp.INK])
	Slant.fill(on, area.grow(open), light[Ramp.GLOW] if not face.is_mastered else _gold[Ramp.LIGHT])
	Slant.fill(on, area.grow_individual(open - 1.0, open - 1.0, open - 1.0, open - 3.0), light[Ramp.MID])
	Slant.fill(on, Rect2(area.position.x + area.size.x * 0.62, area.position.y - open + 1.0, 4.0, area.size.y + open * 2.0 - 4.0), light[Ramp.DEEP])
	_draw_walker(on, i, area, is_roomy, light)
	_draw_word(on, area, face, is_roomy, true)
	_draw_signs(on, i, area, face, is_roomy)


## Along the right edge: which part of the list this is.
func _draw_place(on: CanvasItem) -> void:
	if page.list.most() <= 0.0:
		return
	var top: float = maxf(0.0, _list_area.position.y - size.x * Slant.RISE)
	var part: Vector2 = (page.list.shown() * (_list_area.end.y - size.x * Slant.RISE - top)).round()
	part.y = maxf(part.y, 12.0)
	on.draw_rect(Rect2(size.x - 4.0, top + part.x, 4.0, part.y), ramp[Ramp.INK])
	on.draw_rect(Rect2(size.x - 3.0, top + part.x + 1.0, 3.0, part.y - 2.0), ramp[Ramp.LIGHT])
