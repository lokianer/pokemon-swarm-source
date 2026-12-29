class_name SectionUpper
extends SpeciesUpper
## A part of the page of one species: something about it on a wide dark surface. Where there is room the big picture steps aside
## for it, elsewhere it is a large shape behind the words.

## Seconds from one line to the next while they arrive.
const PACE: float = 0.05

const _EDGE: float = 0.80 # where the surface ends, as a share of the width
const _TILE: float = 54.0 # height of a row of tiles


## A large number with a word below it.
class Fact:
	extends RefCounted
	var value: int
	var word: String
	## Written instead of the number, if it is not just an amount.
	var text: String

	func _init(new_value: int, new_word: String, new_text: String = "") -> void:
		value = new_value
		word = new_word
		text = new_text


func _init(profile: Profile, number: int, shiny: bool, title: String) -> void:
	super(profile, number, [], shiny)
	poster.kicker = title


func _feet() -> Vector2:
	return Vector2(size.x - 82.0, size.y - 12.0) if is_wide() else super()


func set_up() -> void:
	sheet.herd.form(Herd.Formation.GONE, Rect2())
	if not is_wide():
		return
	var middle: Vector2 = _feet() - Vector2(0, 31.0 * _times())
	sheet.light(Slant.to_plane(middle).x, 84.0, 2.0, 0.25)
	sheet.shade(poster.hero, middle + Vector2(-30, -14), 1.67 * _times(), ramp[Ramp.DEEP])
	sheet.hero(poster.hero, _feet(), _times())
	if poster.is_secret:
		sheet.hero_shape(ramp[Ramp.INK])


## Right edge of what can be written at this height.
func edge(y: float) -> float:
	return size.x * _EDGE - y * Slant.LEAN - 10.0 if is_wide() else size.x - 8.0


## Base line of the first line below the name.
func top() -> float:
	return _headline_line() + (26.0 if is_wide() else 20.0)


func draw_surfaces(on: CanvasItem) -> void:
	if not is_wide():
		Slant.fill(on, Rect2(-300, -300, 1200, 1500), ramp[Ramp.INK])
		Slant.picture(on, poster.hero, Rect2(0, 0, 64, 64), Vector2(size.x - 210.0, size.y - 236.0),
				[Vector2.ZERO, Vector2(size.x, 0), size, Vector2(0, size.y)], ramp[Ramp.INK].lerp(ramp[Ramp.SHADE], 0.55), 4.0)
		return
	var right: float = size.x * _EDGE - 60.0 * (1.0 - arrival(0.0, 0.3))
	Slant.fill(on, Rect2(-300, -300, right + 300.0, 900), ramp[Ramp.INK])
	for echo: Vector2 in _ECHOES:
		Slant.fill(on, Rect2(right + echo.x, -300, echo.y, 900), ramp[Ramp.INK])


func draw_words(on: CanvasItem) -> void:
	var at: Vector2 = _title_at()
	Lettering.write(on, Lettering.MEDIUM if is_wide() else Lettering.SMALL, at, poster.kicker, ramp[Ramp.LIGHT], Color(0, 0, 0, 0), 1, arrival(0.0, 0.2))
	Lettering.write(on, _headline_font(), Vector2(at.x, _headline_line()), poster.headline, ramp[Ramp.GLOW], ramp[Ramp.MID], 3 if _headline_font() == Lettering.HUGE else 2)
	_draw_sign(on)
	if is_shiny and is_wide():
		_draw_sparkles(on)
	draw_section(on)


func draw_section(_on: CanvasItem) -> void:
	pass


## Numbers on tiles, two beside each other. Returns the base line of the first line of text below them.
func draw_tiles(on: CanvasItem, facts: Array[Fact]) -> float:
	var left: float = _title_at().x
	var above: float = top() - 12.0
	var skew: float = roundf((above + _TILE) * Slant.LEAN)
	var half: float = roundf((edge(above + _TILE) + 4.0) * 0.5)
	for i: int in facts.size():
		var is_first: bool = i % 2 == 0
		var place: Rect2 = Rect2((0.0 if is_first else half) + skew + 2.0, above + floorf(i * 0.5) * _TILE, half - 4.0, _TILE - 6.0)
		if is_first and i == facts.size() - 1:
			place.size.x += half
		if is_first: # it goes on beyond the edge of the screen
			place = place.grow_individual(200, 0, 0, 0)
		place.position.x += roundf(30.0 * (1.0 - arrival(0.03 + PACE * i, 0.32)))
		Slant.fill(on, place, ramp[Ramp.SHADE])
		Slant.fill(on, Rect2(place.position.x, place.end.y, place.size.x, 2.0), ramp[Ramp.MID])
		var at: Vector2 = Slant.to_screen(place.position.x + 9.0, place.position.y + 29.0)
		var below: Vector2 = Slant.to_screen(place.position.x + 6.0, place.end.y - 5.0)
		if is_first:
			at = Vector2(left + 2.0, place.position.y + 29.0 - left * Slant.RISE)
			below = Vector2(left, place.end.y - 5.0 - left * Slant.RISE)
		var number: String = facts[i].text if facts[i].text else LocalText.count(roundi(facts[i].value * arrival(0.05 + PACE * i, 0.6)))
		var whole: String = facts[i].text if facts[i].text else LocalText.count(facts[i].value)
		var font: FontFile = Lettering.LARGE if Lettering.width(Lettering.LARGE, whole) <= (half if is_first else edge(at.y) + 4.0) - at.x or i == facts.size() - 1 and is_first else Lettering.MEDIUM
		Lettering.write(on, font, at.round(), number, ramp[Ramp.GLOW], ramp[Ramp.MID], 2)
		Lettering.write(on, Lettering.TEXT, below.round(), facts[i].word, ramp[Ramp.LIGHT])
	return above + ceilf(facts.size() * 0.5) * _TILE + 16.0


## Sentences below everything else. Returns the base line of the next one.
func draw_sentences(on: CanvasItem, from: float, all: Array[String]) -> float:
	var line: Vector2 = Vector2(_title_at().x, from)
	for sentence: String in all:
		for words: String in Lettering.wrap(Lettering.TEXT, sentence, edge(line.y + 14.0) - line.x):
			Lettering.write(on, Lettering.TEXT, line, words, Ramp.pale(ramp), Color(0, 0, 0, 0), 1, arrival(0.1, 0.3))
			line.y += 15.0
	return line.y
