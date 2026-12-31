class_name LeaderRow
extends PanelLayer
## The leader at the top of the lower screen: its picture, name, level, health and experience.

const _PICTURE: float = 88.0 # where its surface ends on the plane
const _WORDS: float = 13.0 # pixels between its surface and the words
const _NAME: float = 42.0 # base line on the plane
const _BAR: float = 49.0
const _POINTS: float = 61.0
const _HIGH: float = 8.0
const _FRAME: float = 64.0
const _GLAD: float = 1.2 # seconds after a new level
const _SMALL_GAP: float = 7.0

var title: String = ""
var _short: String = ""
## For HeroBook.picture().
var number: int = 0
var shiny: bool = false
var nickname: String = ""
var level: int = 1
var hp: int = 1
var max_hp: int = 1
## Those that can be spent now, -1 if nothing costs any.
var coins: int = -1
var points: float = 0.0 # share of the way to the next level

var _shown_hp: float = 1.0
var _shown_points: float = 0.0
var _glad: float = 0.0


## The words of the upper line: which letters the name gets, and what is said about the health.
class Words:
	extends RefCounted
	var font: FontFile
	var health: String
	var title: String = ""
	var fits: bool
	var has_coins: bool = false


## `short` is taken where the whole name has no room: Fukano for Hisui-Fukano. The picture shows which one it is.
static func words_for(name_: String, short: String, at_level: int, health: int, most: int, on: PanelPlan, coins_left: int = -1) -> Words:
	var words: Words = Words.new()
	var room: float = on.size.x - 8.0 - Slant.to_screen(edge_of(on) + _WORDS, _NAME).x
	if coins_left >= 0: # they go before the name gets hard to read
		words.health = "%d/%d" % [health, most]
		var rest: float = room - 3.0 * _SMALL_GAP - Lettering.width(Lettering.SMALL, Say.text("LV. %d") % at_level) - Lettering.width(Lettering.SMALL, words.health) - CoinMark.width(coins_left)
		for font: FontFile in [Lettering.MEDIUM, Lettering.SMALL]:
			for written: String in [name_, short]:
				words.font = font
				words.title = written.to_upper()
				words.has_coins = Lettering.width(font, words.title) <= rest and not Lettering.has_gaps(font, words.title)
				if words.has_coins:
					words.fits = true
					return words
	for written: String in [name_, short]:
		words.title = written.to_upper()
		for full: bool in [true, false]:
			words.health = "%d/%d" % [health, most] if full else str(health)
			var others: float = 2.0 * _SMALL_GAP + Lettering.width(Lettering.SMALL, Say.text("LV. %d") % at_level) + Lettering.width(Lettering.SMALL, words.health)
			for font: FontFile in [Lettering.MEDIUM, Lettering.SMALL, Lettering.FINE]:
				words.font = font
				words.fits = Lettering.width(font, words.title) + others <= room and not Lettering.has_gaps(font, words.title)
				if words.fits:
					return words
	return words


static func fits(name_: String, short: String, at_level: int, health: int, most: int, on: PanelPlan) -> bool:
	return words_for(name_, short, at_level, health, most, on).fits


## Without the region, and for a mega form the usual name.
static func short_for(species: int) -> String:
	return SpeciesBook.record(SpeciesBook.record(species).national).title


func show_species(species: SpeciesData) -> void:
	title = nickname if nickname else species.title
	_short = nickname if nickname else short_for(species.number)
	number = species.hero
	shiny = species.shiny
	_glad = _GLAD
	queue_redraw()


func show_health(points_left: int, most: int) -> void:
	hp = points_left
	max_hp = most
	queue_redraw()


func show_coins(left: int) -> void:
	coins = left
	queue_redraw()


func show_experience(new_level: int, share: float) -> void:
	if new_level > level:
		_glad = _GLAD
	if new_level != level:
		_shown_points = 0.0
	level = new_level
	points = share
	queue_redraw()


func _process(delta: float) -> void:
	_glad = maxf(0.0, _glad - delta)
	var health: float = float(hp) / max_hp
	if not is_equal_approx(_shown_hp, health) or not is_equal_approx(_shown_points, points) or _glad > 0.0:
		_shown_hp = move_toward(_shown_hp, health, delta * maxf(0.6, absf(_shown_hp - health) * 6.0))
		_shown_points = move_toward(_shown_points, points, delta * maxf(0.6, absf(_shown_points - points) * 6.0))
		queue_redraw()


## Where the picture ends, on the plane.
static func edge_of(on: PanelPlan) -> float:
	return _PICTURE if not on.is_narrow() else _PICTURE - 14.0


func _draw() -> void:
	var edge: float = edge_of(plan)
	var area: Rect2 = plan.leader
	Slant.fill(self, area, ramp[Ramp.INK])
	var window: Rect2 = Rect2(area.position, Vector2(edge - area.position.x, area.size.y))
	Slant.fill(self, window, ramp[Ramp.MID])
	Slant.fill(self, Rect2(edge + 4.0, area.position.y, 3.0, area.size.y), ramp[Ramp.MID])
	if number > 0:
		var picture: HeroPicture = HeroBook.picture(number, shiny)
		var frame: float = _FRAME if _glad > 0.0 and fmod(_glad, 0.4) > 0.2 else 0.0
		var middle: float = Slant.to_screen(edge, area.end.y * 0.5).x * 0.5 + 2.0
		var at: Vector2 = Vector2(middle - picture.body.get_center().x, area.end.y - middle * Slant.RISE - picture.body.end.y + 2.0).floor()
		Slant.picture(self, picture, Rect2(frame, 0.0, _FRAME, _FRAME), at + Vector2(3, 1), Slant.quad(window), ramp[Ramp.INK])
		Slant.picture(self, picture, Rect2(frame, 0.0, _FRAME, _FRAME), at, Slant.quad(window))
	var words: Words = words_for(title, _short, level, hp, max_hp, plan, coins)
	var from: float = edge + _WORDS
	var end: float = plan.right(_NAME) - 8.0
	var x: float = Lettering.write(self, words.font, Slant.to_screen(from, _NAME).floor(), words.title, ramp[Ramp.GLOW], ramp[Ramp.MID])
	var level_at: Vector2 = Vector2(x + _SMALL_GAP, _NAME - (x + _SMALL_GAP) * Slant.RISE)
	Lettering.write(self, Lettering.SMALL, level_at.floor(), Say.text("LV. %d") % level, ramp[Ramp.LIGHT])
	Lettering.write_right(self, Lettering.SMALL, Slant.to_screen(end, _NAME).floor(), words.health, Ramp.pale(ramp))
	if words.has_coins:
		var at_right: float = Slant.to_screen(end, _NAME).x - Lettering.width(Lettering.SMALL, words.health) - _SMALL_GAP
		CoinMark.write_right(self, Vector2(at_right, _NAME - at_right * Slant.RISE).floor(), coins)
	_draw_bar(Rect2(from + 2.0, _BAR, plan.right(_BAR) - 10.0 - from, _HIGH), _shown_hp, Palette.health(_shown_hp))
	_draw_bar(Rect2(from + 6.0, _POINTS, plan.right(_POINTS) - 14.0 - from, 3.0), _shown_points, ramp[Ramp.LIGHT])


func _draw_bar(area: Rect2, share: float, color: Color) -> void:
	Slant.fill(self, area, ramp[Ramp.SHADE])
	var filled: Rect2 = Rect2(area.position, Vector2(roundf(area.size.x * share), area.size.y))
	Slant.fill(self, filled, color.darkened(0.12))
	if area.size.y > 4.0:
		Slant.fill(self, Rect2(filled.position + Vector2(0, 1), Vector2(filled.size.x, 2.0)), color.lightened(0.3))
