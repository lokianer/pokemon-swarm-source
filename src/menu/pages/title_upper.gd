class_name TitleUpper
extends PageView
## The title picture: big Pokémon take turns, each with the light of its type and its own shape as a poster behind it.
## The swarm comes from the back, and some of the little ones run right across the letters.

const _WIDE: Texture2D = preload("res://assets/menu/logo_wide.png")
const _TALL: Texture2D = preload("res://assets/menu/logo_tall.png")
## Half of the width of the beam.
const BEAM: float = 92.0
const _GLEAM_EVERY: float = 5.0
const _CLIMBERS: int = 9
const _CLIMB: float = 52.0 # pixels per second
const _LEDGE: float = 0.60 # share of the logo where they jump down
const _FALL: float = 74.0 # pixels until they are gone

## For each logo the height of its upper edge in every column of pixels.
static var _edges: Dictionary[Texture2D, PackedFloat32Array] = {}

## National number of the one that stands there.
var star: int = 6
var shiny: bool = false
## Middle of the beam of light, on the plane.
var beam: float = 0.0
var flock: PackedInt32Array = []
var _edge: PackedFloat32Array = []


func _init(new_star: int, new_shiny: bool, new_flock: PackedInt32Array, new_beam: float) -> void:
	star = new_star
	shiny = new_shiny
	kind = SpeciesBook.record(star).types[0]
	flock = new_flock
	beam = new_beam
	are_words_moving = true


## Where the big Pokémon stands on a screen of this size.
static func feet_on(screen: Vector2) -> Vector2:
	return Vector2(roundf(screen.x * 0.76), screen.y - 26.0) if screen.x >= 400.0 else Vector2(roundf(screen.x * 0.56), maxf(screen.y * 0.72, 186.0))


func _logo() -> Texture2D:
	return _WIDE if is_wide() else _TALL


func _logo_at() -> Vector2:
	var part: Vector2 = Vector2(_logo().get_width(), _logo().get_height() * 0.5)
	return Vector2(10, size.y - part.y - 6.0) if is_wide() else Vector2(roundf((size.x - part.x) * 0.5), size.y - part.y - 4.0)


func set_up() -> void:
	var texture: Texture2D = HeroBook.picture(star, shiny)
	var feet: Vector2 = feet_on(size)
	sheet.light(beam, BEAM, 2.0, 0.8)
	sheet.shade(texture, Vector2(size.x * 0.27, size.y * 0.36) if is_wide() else Vector2(size.x * 0.2, size.y * 0.34), 5.0, ramp[Ramp.SHADE])
	sheet.hero(texture, feet)
	sheet.swarm(flock, feet.y - 6.0, Color(ramp[Ramp.DEEP], 0.45), Color(ramp[Ramp.DEEP], 0.0))
	sheet.herd.form(Herd.Formation.STREAM, Rect2(beam - BEAM - 16.0 - size.y * Slant.LEAN, 0, BEAM * 2.0 + 32.0, size.y))
	_edge = _edge_of(_logo())


func step(_delta: float) -> void:
	sheet.gleam(fmod(age, _GLEAM_EVERY) * 420.0 - 260.0)


func draw_logo(on: CanvasItem) -> void:
	var logo: Texture2D = _logo()
	var part: Vector2 = Vector2(logo.get_width(), logo.get_height() * 0.5)
	on.draw_texture_rect_region(logo, Rect2(_logo_at(), part), Rect2(0, part.y, part.x, part.y))
	on.draw_texture_rect_region(logo, Rect2(_logo_at(), part), Rect2(0, 0, part.x, part.y))


func draw_words(on: CanvasItem) -> void:
	var long: float = _edge.size() * _LEDGE + _FALL + 30.0
	for i: int in _CLIMBERS:
		var way: float = fposmod(sheet.herd.pace * _CLIMB + i * long / _CLIMBERS + 11.0 * (i % 3), long) - 30.0
		var feet: Vector2 = _logo_at() + Vector2(way, _height(way) - absf(sin(way * 0.21)) * 3.0)
		Herd.paint(on, flock[i % flock.size()], 3, fposmod(way, 14.0) >= 7.0, feet)


## Where the feet are at this place of the logo. Before it and behind it they come and go in an arc.
func _height(way: float) -> float:
	if way < 6.0:
		return _edge[6] + pow(6.0 - way, 2.0) * 0.09
	var last: float = floorf(_edge.size() * _LEDGE)
	if way > last:
		return _edge[int(last)] + pow(way - last, 2.0) * 0.055 - (way - last) * 1.3
	var sum: float = 0.0
	for k: int in 9:
		sum += _edge[clampi(int(way) - 4 + k, 6, int(last))]
	return roundf(sum / 9.0)


static func _edge_of(logo: Texture2D) -> PackedFloat32Array:
	if not _edges.has(logo):
		var picture: Image = logo.get_image()
		var part: int = floori(picture.get_height() * 0.5)
		var raw: PackedFloat32Array = []
		for x: int in picture.get_width():
			var y: int = 0
			while y < part - 1 and picture.get_pixel(x, y).a < 0.5 and picture.get_pixel(x, y + part).a < 0.5:
				y += 1
			raw.append(y)
		var edge: PackedFloat32Array = []
		for x: int in raw.size(): # nobody falls into the gaps between two letters
			var highest: float = raw[x]
			for k: int in range(-6, 7):
				highest = minf(highest, raw[clampi(x + k, 0, raw.size() - 1)])
			edge.append(highest + 3.0)
		_edges[logo] = edge
	return _edges[logo]
