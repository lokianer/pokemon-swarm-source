class_name LeaderBadge
extends PanelLayer
## The leader in the upper left corner of a single screen: its picture, level, health and experience.

const WIDE: float = 196.0 # pixels from the left edge
const _HIGH: float = 56.0 # at the left edge, on the plane
const _TILE: float = 62.0 # where the picture ends, on the plane
const _BEYOND: float = 80.0
const _FRAME: float = 64.0
const _LINE: float = 32.0 # base line of the words
const _COINS: float = 69.0 # base line
const _PLATE: float = 13.0
const _BAR: float = 36.0
const _POINTS: float = 47.0
const _LOW: float = 0.3 # share of the health from which on the number is red

var number: int = 0
var is_shiny: bool = false
var level: int = 1
var hp: int = 1
var max_hp: int = 1
## Those that can be spent now, -1 if nothing costs any.
var coins: int = -1
var points: float = 0.0 # share of the way to the next level

var _shown: float = 1.0


func show_species(species: SpeciesData) -> void:
	number = species.hero
	is_shiny = species.shiny
	queue_redraw()


func show_health(points_left: int, most: int) -> void:
	hp = points_left
	max_hp = most
	queue_redraw()


func show_coins(left: int) -> void:
	coins = left
	queue_redraw()


func show_experience(new_level: int, gained: int, needed: int) -> void:
	level = new_level
	points = clampf(float(gained) / needed, 0.0, 1.0)
	queue_redraw()


## Whether level and health have room beside each other.
static func fits(at_level: int, health: int, most: int) -> bool:
	var room: float = _end(_LINE) - _start(_LINE)
	return Lettering.width(Lettering.SMALL, Say.text("LV. %d") % at_level) + Lettering.width(Lettering.SMALL, "%d/%d" % [health, most]) + 8.0 <= room


func _process(delta: float) -> void:
	var share: float = float(hp) / max_hp
	if not is_equal_approx(_shown, share):
		_shown = move_toward(_shown, share, delta * maxf(0.6, absf(_shown - share) * 6.0))
		queue_redraw()


func _draw() -> void:
	var tile: Rect2 = Rect2(-_BEYOND, -_BEYOND, _BEYOND + _TILE, _BEYOND + _HIGH)
	var end: float = Slant.to_plane(Vector2(WIDE, 0)).x
	Slant.fill(self, Rect2(-_BEYOND, -_BEYOND, _BEYOND + end + 4.0, _BEYOND + _HIGH + 2.0), ramp[Ramp.MID])
	Slant.fill(self, Rect2(-_BEYOND, -_BEYOND, _BEYOND + end, _BEYOND + _HIGH), ramp[Ramp.INK])
	Slant.fill(self, tile, ramp[Ramp.DEEP])
	Slant.fill(self, Rect2(_TILE + 2.0, -_BEYOND, 2.0, _BEYOND + _HIGH), ramp[Ramp.MID])
	if number > 0:
		var picture: HeroPicture = HeroBook.picture(number, is_shiny)
		var middle: float = Slant.to_screen(_TILE, _HIGH * 0.5).x * 0.5
		var top: float = maxf(3.0, _HIGH - 4.0 - picture.body.size.y) - picture.body.position.y # the head is what counts
		Slant.picture(self, picture, Rect2(0, 0, _FRAME, _FRAME), Vector2(middle - picture.body.get_center().x, top), Slant.quad(tile))
	Lettering.write(self, Lettering.SMALL, Slant.to_screen(_start(_LINE), _LINE).floor(), Say.text("LV. %d") % level, ramp[Ramp.GLOW])
	var is_low: bool = float(hp) / max_hp <= _LOW
	Lettering.write_right(self, Lettering.SMALL, Slant.to_screen(_end(_LINE), _LINE).floor(), "%d/%d" % [hp, max_hp], Palette.health(0.1) if is_low else ramp[Ramp.LIGHT])
	if coins >= 0: # on a plate of their own below, the lines above are full
		var wide: float = CoinMark.width(coins) + 14.0
		var plate: Rect2 = Rect2(_end(_COINS) + 4.0 - wide, _HIGH + 2.0, wide, _PLATE)
		Slant.fill(self, plate.grow_individual(2.0, 0.0, 2.0, 2.0), ramp[Ramp.MID])
		Slant.fill(self, plate, ramp[Ramp.INK])
		CoinMark.write_right(self, Slant.to_screen(_end(_COINS) - 2.0, _COINS).floor(), coins)
	_draw_bar(_BAR, 8.0, _shown, Palette.health(_shown))
	_draw_bar(_POINTS, 4.0, points, ramp[Ramp.LIGHT])


func _draw_bar(v: float, high: float, share: float, color: Color) -> void:
	var area: Rect2 = Rect2(_start(v), v, _end(v) - _start(v), high)
	Slant.fill(self, area, ramp[Ramp.SHADE])
	Slant.fill(self, Rect2(area.position, Vector2(roundf(area.size.x * share), high)), color)
	if high > 4.0:
		Slant.fill(self, Rect2(area.position + Vector2(0, 1), Vector2(roundf(area.size.x * share), 2.0)), color.lightened(0.3))


static func _start(_v: float) -> float:
	return _TILE + 10.0


static func _end(_v: float) -> float:
	return Slant.to_plane(Vector2(WIDE, 0)).x - 8.0
