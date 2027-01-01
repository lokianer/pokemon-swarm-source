class_name PosterUpper
extends PageView
## The upper screen for a marked entry: a big Pokémon in the light of its type, the swarm around it, and on a dark surface
## in the corner the most important fact. The surface is only as large as the words need; the swarm runs past below it.

const _ECHOES: Array[Vector2] = [Vector2(5, 8), Vector2(18, 4), Vector2(27, 2)] # distance and width of the edges around it

const _TRAINER: float = 22.0 # height of the surface the trainer stands on

var poster: Poster
## Its numbers move on their own instead of arriving once.
var is_running: bool = false


func _init(new_poster: Poster) -> void:
	poster = new_poster
	kind = poster.kind
	living = poster.living
	shows_field = poster.over_field
	are_words_moving = poster.asleep or poster.icon != null


func _feet() -> Vector2:
	if is_wide():
		return Vector2(roundf(size.x * 0.735), size.y - 12.0)
	return Vector2(size.x - 72.0, size.y - 10.0) if is_small() else Vector2(roundf(size.x * 0.62), size.y - 8.0)


func _times() -> int:
	return 2 if is_small() else 3


func set_up() -> void:
	var feet: Vector2 = _feet()
	var middle: Vector2 = feet - Vector2(0, 31.0 * _times())
	if not poster.over_field and not poster.living:
		sheet.light(Slant.to_plane(middle).x, 104.0 if is_wide() else 84.0, 1.0 if poster.asleep else 2.0, 0.25)
		if poster.hero:
			sheet.shade(poster.shadow_of if poster.shadow_of else poster.hero, middle + Vector2(-38, -14), 1.67 * _times(), ramp[Ramp.SHADE] if poster.asleep else ramp[Ramp.DEEP])
	if poster.hero:
		sheet.hero(poster.hero, feet, _times(), Vector2(46, -4), 0.35 if poster.asleep else 1.0)
		if poster.is_secret:
			sheet.hero_shape(ramp[Ramp.INK])
	sheet.herd.form(poster.formation, Rect2(Vector2.ZERO, size))
	if poster.formation == Herd.Formation.GONE or poster.flock.is_empty():
		return
	var floor_at: float = _corner().y
	var field: Rect2 = Rect2(0, minf(floor_at + 20.0, size.y - 70.0), size.x, 0)
	field.size.y = size.y + 4.0 - field.position.y
	match poster.formation:
		Herd.Formation.RING:
			field = Rect2(feet - Vector2(44.7, 20.7) * _times(), Vector2(89.4, 28.0) * _times())
		Herd.Formation.GRID:
			field = Rect2(size.x * 0.40, 30, size.x * 0.62, size.y - 34.0) if is_wide() else Rect2(0, size.y * 0.42, size.x, size.y * 0.58)
		Herd.Formation.SLEEP:
			field = Rect2(0, size.y - 74.0, size.x, 78.0)
	sheet.swarm(poster.flock, feet.y - 5.0, Color(ramp[Ramp.DEEP], 0.5), Color(ramp[Ramp.DEEP], 0.0))
	sheet.swarm_unknown(poster.unknown, ramp[Ramp.INK])
	sheet.herd.form(poster.formation, field, feet - Vector2(0, 20))


## Lower right corner of the dark surface, on the plane.
func _corner() -> Vector2:
	var low: float = _first_line().y + poster.lines.size() * _pitch() - _pitch() + (20.0 if poster.share >= 0.0 else 0.0) + (19.0 if has_marks() else 0.0)
	low += poster.facts.size() * _fact_pitch() + (4.0 if poster.facts else 0.0)
	low += maxf(0.0, poster.values.size() * _value_pitch() - 12.0) + maxf(0.0, poster.slots.size() * 46.0 - 14.0)
	if is_wide():
		var words: float = Slant.to_plane(_title_at()).x + Lettering.width(Lettering.MEDIUM, poster.kicker) + 14.0
		if poster.category >= 0:
			words += 10.0 + MoveTag.width(poster.category as MoveRecord.Category)
		if poster.facts:
			words = maxf(words, Slant.to_plane(Vector2(_title_at().x + _fact_long(), low)).x + 14.0)
		return Vector2(roundf(maxf(size.x * 0.52, words)), roundf(low + 22.0))
	return Vector2(size.x + size.y * Slant.LEAN + 200.0, roundf(low + 26.0))


func _fact_pitch() -> float:
	return 19.0 if is_wide() else 15.0


## From the left end of a row to where how much it is begins: close to the words, because every line rises.
func _fact_beside() -> float:
	var beside: float = 0.0
	for fact: PackedStringArray in poster.facts:
		beside = maxf(beside, Lettering.width(Lettering.TEXT, fact[0]))
	return beside + 12.0


func _fact_long() -> float:
	var long: float = 0.0
	for fact: PackedStringArray in poster.facts:
		long = maxf(long, Lettering.width(Lettering.SMALL, fact[1]))
	return minf(long + _fact_beside(), size.x - 28.0)


func has_marks() -> bool:
	return not poster.marks.is_empty()


func _pitch() -> float:
	return 17.0 if is_wide() else 14.0


func _value_pitch() -> float:
	return 31.0 if is_wide() else 26.0


## Length of the bars.
func _long() -> float:
	return minf(180.0, size.x - 152.0) if is_small() else 180.0


func _title_at() -> Vector2:
	return Vector2(16, 34) if is_wide() else Vector2(12, 26)


func _headline_font() -> FontFile:
	return Lettering.HUGE if Lettering.width(Lettering.HUGE, poster.headline) < (218.0 if is_wide() else size.x - 34.0) else Lettering.LARGE


## Left end of the first line of text below the headline.
func _first_line() -> Vector2:
	var at: Vector2 = _title_at()
	if poster.headline:
		at.y = _headline_line()
	return at + Vector2(0, 22.0 if is_wide() else 20.0)


## Base line of the headline.
func _headline_line() -> float:
	return _title_at().y + Lettering.CAPITAL[_headline_font()] + (10.0 if is_wide() else 7.0)


func draw_surfaces(on: CanvasItem) -> void:
	var corner: Vector2 = _corner() - Vector2(70, 34) * (1.0 - arrival(0.0, 0.3))
	const FAR: float = 300.0
	Slant.fill(on, Rect2(-FAR, -FAR, corner.x + FAR, corner.y + FAR), ramp[Ramp.INK])
	for echo: Vector2 in _ECHOES:
		var inner: Vector2 = corner + Vector2(echo.x, echo.x)
		Slant.fill(on, Rect2(inner.x, -FAR, echo.y, inner.y + echo.y + FAR), ramp[Ramp.INK])
		Slant.fill(on, Rect2(-FAR, inner.y, inner.x + FAR, echo.y), ramp[Ramp.INK])

	if poster.trainer:
		var long: float = 46.0 + (Lettering.width(Lettering.SMALL, poster.trainer_title) + 14.0 if poster.trainer_title else 0.0)
		Slant.fill(on, Rect2(-FAR, size.y - _TRAINER, FAR + size.y * Slant.LEAN + long, FAR), ramp[Ramp.INK])


func draw_words(on: CanvasItem) -> void:
	var at: Vector2 = _title_at()
	var small: FontFile = Lettering.MEDIUM if is_wide() else Lettering.SMALL
	Lettering.write(on, small, at, poster.kicker, ramp[Ramp.LIGHT], Color(0, 0, 0, 0), 1, arrival(0.0, 0.2))
	if poster.category >= 0:
		MoveTag.paint_behind(on, at + Vector2(0, -1), Lettering.width(small, poster.kicker) + 10.0, poster.category as MoveRecord.Category)
	if poster.headline:
		var font: FontFile = _headline_font()
		var base: Vector2 = Vector2(at.x - 8.0 * (1.0 - arrival(0.04, 0.25)), _headline_line())
		Lettering.write(on, font, base, poster.headline, ramp[Ramp.GLOW], ramp[Ramp.MID], 3 if font == Lettering.HUGE else 2, arrival(0.02, 0.25))
	if poster.trainer:
		var body: Rect2 = poster.trainer.body
		on.draw_texture_rect_region(poster.trainer, Rect2((Vector2(26.0, size.y - 5.0) - Vector2(body.get_center().x, body.end.y)).round(), Vector2(64, 64)), Rect2(0, 0, 64, 64), Color(0, 0, 0, 0))
		Lettering.write(on, Lettering.SMALL, Vector2(48.0, size.y - 8.0), poster.trainer_title, ramp[Ramp.LIGHT])
	at = _first_line()
	for line: String in poster.lines:
		Lettering.write(on, Lettering.TEXT, at, line, Ramp.pale(ramp), Color(0, 0, 0, 0), 1, arrival(0.08, 0.3))
		at.y += _pitch()
	if poster.share >= 0.0:
		draw_bar(on, at + Vector2(0, -6.0), _long() - 8.0, poster.share * (1.0 if is_running else arrival(0.1, 0.55)))
		at.y += 18.0
	if has_marks() and age > lit_at(0):
		var beside: Vector2 = at + Vector2(poster.marks.size() * 25.0 + 6.0, 6.0 - poster.marks.size() * 25.0 * Slant.RISE)
		Lettering.write(on, Lettering.TEXT, beside.round(), Say.text("Marke voll") if poster.marks.size() == 1 else Say.text("Marken voll"), Ramp.pale(ramp))
	for i: int in poster.marks.size():
		_draw_mark(on, at + Vector2(i * 25.0, -4.0 - i * 25.0 * Slant.RISE), poster.marks[i], 1.0 - clampf((age - lit_at(i)) / 0.35, 0.0, 1.0))
	if poster.facts:
		at.y += 4.0
	for i: int in poster.facts.size():
		var long: float = _fact_long() * arrival(0.04 + 0.04 * i, 0.3)
		Slant.fill(on, Rect2(Slant.to_plane(at + Vector2(0, 4.0)), Vector2(long, 1.0)), ramp[Ramp.SHADE])
		Lettering.write(on, Lettering.TEXT, at, poster.facts[i][0], ramp[Ramp.LIGHT])
		Lettering.write(on, Lettering.SMALL, (at + Vector2(_fact_beside(), -_fact_beside() * Slant.RISE)).round(), poster.facts[i][1], ramp[Ramp.GLOW])
		at.y += _fact_pitch()
	for value: Poster.Value in poster.values:
		_draw_value(on, value, at)
		at.y += _value_pitch()
	for slot: Poster.Slot in poster.slots:
		_draw_slot(on, slot, at)
		at.y += 46.0
	if poster.icon:
		var place: Vector2 = _feet() + Vector2(-40, -18) * _times() + Vector2(-60.0 * (1.0 - arrival(0.1, 0.3)), sin(age * 2.6) * 3.0)
		var large: Vector2 = poster.icon.get_size() * 2.0
		on.draw_texture_rect(poster.icon, Rect2((place - large * 0.5).round(), large), false, Color(0, 0, 0, 0))
	if poster.asleep and not poster.over_field:
		for i: int in 3: # it snores
			var way: float = fposmod(age * 0.32 + i / 3.0, 1.0)
			var from: Vector2 = _feet() + Vector2(-11, -43) * _times()
			Lettering.write(on, [Lettering.SMALL, Lettering.MEDIUM, Lettering.LARGE][floori(way * 3.0)],
					(from + Vector2(-64.0 * way + sin(way * 9.0) * 5.0, -13.0 * _times() * way)).round(), "Z", ramp[Ramp.LIGHT] if way < 0.8 else ramp[Ramp.MID], ramp[Ramp.INK], 1)


## Seconds until a mark lights up.
func lit_at(place: int) -> float:
	return 0.5 + place * 0.12 if place < poster.marks.size() else INF


## `flash` is 1 when it has just become full.
func _draw_mark(on: CanvasItem, at: Vector2, is_golden: bool, flash: float) -> void:
	if flash >= 1.0:
		return
	var light: PackedColorArray = Ramp.of(PokeType.Kind.ELECTRIC) if is_golden else ramp
	var area: Rect2 = Rect2(Slant.to_plane(at), Vector2(20, 13))
	Slant.fill(on, area.grow(roundf(flash * 7.0)), light[Ramp.MID])
	Slant.fill(on, area, light[Ramp.LIGHT].lerp(light[Ramp.GLOW], flash))
	Slant.fill(on, area.grow_individual(-3, -3, -3, -7), light[Ramp.GLOW])


func _draw_value(on: CanvasItem, value: Poster.Value, at: Vector2) -> void:
	Lettering.write(on, Lettering.TEXT, at, value.title, Ramp.pale(ramp))
	Lettering.write_right(on, Lettering.SMALL, at + Vector2(_long(), -15.0), value.text.to_upper(), ramp[Ramp.GLOW])
	draw_bar(on, at + Vector2(0, 5.0), _long(), clampf(value.share, 0.0, 1.0) * arrival(0.1, 0.55))


## The icon is cut off by its slanted window, it is never drawn smaller.
func _draw_slot(on: CanvasItem, slot: Poster.Slot, at: Vector2) -> void:
	var light: PackedColorArray = Ramp.of(slot.type)
	var window: Rect2 = Rect2(Slant.to_plane(at + Vector2(0, -15)), Vector2(38, 38))
	Slant.fill(on, window, light[Ramp.DEEP])
	if slot.icon:
		var used: Rect2 = Sheet.body(slot.icon)
		var middle: Vector2 = Slant.to_screen(window.get_center().x, window.get_center().y)
		Slant.picture(on, slot.icon, Rect2(Vector2.ZERO, slot.icon.get_size()), (middle - used.get_center()).round(), Slant.quad(window))
	Lettering.write(on, Lettering.MEDIUM, at + Vector2(46, 2), slot.title.to_upper(), ramp[Ramp.GLOW])
	for i: int in slot.most:
		Slant.fill(on, Rect2(Slant.to_plane(at + Vector2(44, 9)) + Vector2(i * 12.0, 0), Vector2(9, 5)), light[Ramp.LIGHT] if i < slot.level else light[Ramp.DEEP])
	Lettering.write(on, Lettering.TEXT, at + Vector2(52.0 + slot.most * 12.0, 17), slot.text, Ramp.pale(ramp))
	MoveTag.paint_behind(on, at + Vector2(52.0 + slot.most * 12.0, 17), Lettering.width(Lettering.TEXT, slot.text) + 8.0, slot.category)


## A bar that lies on the plane, `at` is its upper left corner on the screen.
func draw_bar(on: CanvasItem, at: Vector2, long: float, share: float) -> void:
	var corner: Vector2 = Slant.to_plane(at)
	Slant.fill(on, Rect2(corner, Vector2(long, 6.0)), ramp[Ramp.DEEP])
	Slant.fill(on, Rect2(corner, Vector2(roundf(long * share), 6.0)), ramp[Ramp.LIGHT])
