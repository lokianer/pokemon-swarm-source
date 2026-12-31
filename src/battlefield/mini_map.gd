class_name MiniMap
extends Control
## A small or a large map. The ground around the leader, as far as it has been seen in this stage, and everything that is worth a walk. A cell of the
## world is one pixel or two. Balls that are farther away lie at the edge, in their direction.

enum Mode { OFF, SMALL, LARGE }

const _SIZES: Array[Vector2] = [Vector2.ZERO, Vector2(84, 60), Vector2(204, 148)]
const _EDGE: float = 6.0 # pixels from the corner of the screen

const _EVERY: float = 0.1 # seconds between two pictures
const _INSIDE: float = 5.0 # pixels between the edge and a ball
const _UNSEEN: Color = Color(0.06, 0.08, 0.14, 0.72)
const _FRAME: Color = Color("e8ecf4")
const _DARK: Color = Color("161a28")
const _RED: Color = Color("f0484a")
const _HERE: Color = Color("ffe14a")
const _WATER: Color = Color("4a90d8")
const _THING: float = 0.42 # so much darker is what stands in the way
const _SAMPLE: int = 5 # pixels between two that are looked at for the colour of a ground

var mode: Mode = Mode.OFF:
	set(value):
		mode = value
		visible = mode != Mode.OFF
		offset_left = -_SIZES[mode].x - _EDGE
		offset_top = -_SIZES[mode].y - _EDGE
		_wait = 0.0
var world: World
var middle: Vector2
## Where balls lie, and the colours of other things by their places.
var balls: Array[Vector2] = []
var others: Dictionary[Vector2, Color] = {}
## The special places, dark ones have nothing more to give.
var places: Dictionary[Vector2, Color] = {}
## It also shows where nobody has been.
var knows_all: bool = false

var _known: Dictionary[Vector2i, ImageTexture] = {} # chunks that have been seen
var _colours: PackedColorArray = [] # of the grounds
var _of: WorldGenerator # the world that they belong to
var _wait: float = 0.0


func _init() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	clip_contents = true
	visible = false


## On the map, from its upper left corner, for a place in the world. What lies outside comes to the edge.
func place_for(at: Vector2) -> Vector2:
	var there: Vector2 = size * 0.5 + (at - middle) / World.CELL * _times()
	return there.clamp(Vector2.ONE * _INSIDE, size - Vector2.ONE * _INSIDE).round()


func _times() -> float:
	return 2.0 if mode == Mode.LARGE else 1.0


func _process(delta: float) -> void:
	_wait -= delta
	if _wait <= 0.0 and world and world.generator and is_visible_in_tree():
		_wait = _EVERY
		look_around()
		queue_redraw()


## Remembers what is loaded now. All of it in the first moment, then there is hardly ever more than one new chunk.
func look_around() -> void:
	if _of != world.generator:
		_of = world.generator
		_known = {}
		_colours = _ground_colours(world.arena)
	for coords: Vector2i in world.chunks():
		if not _known.has(coords):
			_known[coords] = ImageTexture.create_from_image(_picture(world.chunk_flags(coords), world.chunk_plots(coords)))
	if knows_all:
		_look_afar()


## One chunk at a time that nobody has seen, the closest first.
func _look_afar() -> void:
	var here: Vector2i = Vector2i((middle / World.CELL / WorldGenerator.CHUNK).floor())
	var reach: Vector2i = Vector2i((size / _times() / WorldGenerator.CHUNK * 0.5).ceil())
	for ring: int in range(1, maxi(reach.x, reach.y) + 1):
		for y: int in range(-mini(ring, reach.y), mini(ring, reach.y) + 1):
			for x: int in range(-mini(ring, reach.x), mini(ring, reach.x) + 1):
				var coords: Vector2i = here + Vector2i(x, y)
				if maxi(absi(x), absi(y)) == ring and not _known.has(coords):
					var chunk: WorldGenerator.Chunk = world.generator.build(coords)
					_known[coords] = ImageTexture.create_from_image(_picture(chunk.flags, chunk.plots))
					return


func knows(coords: Vector2i) -> bool:
	return _known.has(coords)


func _picture(flags: PackedByteArray, plots: PackedByteArray) -> Image:
	var side: int = WorldGenerator.CHUNK
	var image: Image = Image.create_empty(side, side, false, Image.FORMAT_RGB8)
	for y: int in side:
		for x: int in side:
			var flag: int = flags[y * side + x]
			var color: Color = _colours[plots[(y >> 1) * 8 + (x >> 1)]]
			image.set_pixel(x, y, _WATER if flag & WorldGenerator.WET else color.darkened(_THING) if flag & WorldGenerator.SOLID else color)
	return image


## Each ground as its tiles look from far away.
static func _ground_colours(arena: ArenaData) -> PackedColorArray:
	var book: TileBook = load(arena.tiles) as TileBook
	var sheet: Image = book.sheets[0].get_image()
	if sheet and sheet.is_compressed():
		sheet.decompress()
	var found: PackedColorArray = []
	for ground: GroundData in arena.grounds:
		var sum: Vector3 = Vector3.ZERO
		var count: int = 0
		for tile: int in book.grounds[ground.tiles].slice(0, 4) if sheet else PackedInt32Array():
			var corner: Vector2i = Vector2i(tile % TileBook.COLUMNS, floori(float(tile) / TileBook.COLUMNS)) * World.CELL
			for y: int in range(1, World.CELL, _SAMPLE):
				for x: int in range(1, World.CELL, _SAMPLE):
					var color: Color = sheet.get_pixel(corner.x + x, corner.y + y)
					sum += Vector3(color.r, color.g, color.b)
					count += 1
		sum = sum / count if count > 0 else Vector3(0.45, 0.65, 0.4)
		var middle_colour: Color = Color(sum.x, sum.y, sum.z)
		if arena.light and arena.light.hue > 0.0:
			middle_colour.h = fposmod(middle_colour.h + arena.light.hue, 1.0)
		found.append(middle_colour)
	return found


func _draw() -> void:
	draw_rect(Rect2(Vector2.ZERO, size), _UNSEEN)
	var side: float = WorldGenerator.CHUNK * _times()
	var corner: Vector2 = (middle / World.CELL * _times() - size * 0.5).round()
	var first: Vector2i = Vector2i((corner / side).floor())
	var last: Vector2i = Vector2i(((corner + size) / side).floor())
	for y: int in range(first.y, last.y + 1):
		for x: int in range(first.x, last.x + 1):
			var picture: ImageTexture = _known.get(Vector2i(x, y))
			if picture:
				draw_texture_rect(picture, Rect2(Vector2(x, y) * side - corner, Vector2.ONE * side), false)
	for at: Vector2 in others:
		_dot(place_for(at), others[at])
	for at: Vector2 in places:
		_house(place_for(at), places[at])
	for at: Vector2 in balls:
		_ball(place_for(at))
	_dot((size * 0.5).round(), _HERE)
	draw_rect(Rect2(Vector2(0.5, 0.5), size - Vector2.ONE), _DARK, false, 1.0)
	draw_rect(Rect2(Vector2(1.5, 1.5), size - Vector2.ONE * 3.0), _FRAME, false, 1.0)


func _dot(at: Vector2, color: Color) -> void:
	draw_rect(Rect2(at - Vector2(2, 2), Vector2(5, 5)), _DARK)
	draw_rect(Rect2(at - Vector2(1, 1), Vector2(3, 3)), color)


func _house(at: Vector2, color: Color) -> void:
	for y: int in 9:
		var half: int = mini(y, 4) if y < 5 else 4
		draw_rect(Rect2(at + Vector2(-half, y - 5), Vector2(half * 2 + 1, 1)), _DARK)
	for y: int in range(1, 4):
		draw_rect(Rect2(at + Vector2(1 - y, y - 5 + 1), Vector2(y * 2 - 1, 1)), color)
	draw_rect(Rect2(at + Vector2(-3, 0), Vector2(7, 3)), color)
	draw_rect(Rect2(at + Vector2(0, 1), Vector2(1, 2)), _DARK)


func _ball(at: Vector2) -> void:
	draw_rect(Rect2(at + Vector2(-2, -3), Vector2(5, 7)), _DARK)
	draw_rect(Rect2(at + Vector2(-3, -2), Vector2(7, 5)), _DARK)
	draw_rect(Rect2(at + Vector2(-1, -2), Vector2(3, 1)), _RED)
	draw_rect(Rect2(at + Vector2(-2, -1), Vector2(5, 1)), _RED)
	draw_rect(Rect2(at + Vector2(-2, 1), Vector2(5, 1)), Color.WHITE)
	draw_rect(Rect2(at + Vector2(-1, 2), Vector2(3, 1)), Color.WHITE)
	draw_rect(Rect2(at, Vector2.ONE), Color.WHITE)
