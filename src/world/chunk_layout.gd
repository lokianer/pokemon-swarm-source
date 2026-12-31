class_name ChunkLayout
extends RefCounted
## Decides which piece of a ChunkBook lies where. Ways lead from one place to the next, brooks run from pond to pond, everything between is
## quiet. Over all of that go large fields and lakes that keep to no piece. Only the seed and the position count, so it does not matter which
## part is asked for first. What kind of land it is, LandStyle says.
##
## The start of the player is in the middle of a piece, so pieces are half a side beside the chunks of the generator.

const CELLS: int = ChunkBook.PLOTS * 2
const _WATERS: int = 5 # pieces per side of a square with one brook in it
const _ATTEMPTS: int = 8
const _BENDS: float = 0.35
const _DISTRICT: float = 0.11 # how fast the land gets denser or emptier, per piece
const _STRICT: float = 5.0 # how much a piece has to be as dense as the land around
const _HOMES: int = 4 # pieces per side of a square where some pieces are more common than others
const _CLEAR: float = 0.7 # share of the quiet pieces inside of a field that leave out their own ground
const _SHORE: int = 2 # plots around a lake where nothing is in the way
const _AROUND: Array[Vector2i] = [Vector2i.ZERO, Vector2i(-_SHORE, -_SHORE), Vector2i(0, -_SHORE), Vector2i(_SHORE, -_SHORE), Vector2i(-_SHORE, 0), Vector2i(_SHORE, 0), Vector2i(-_SHORE, _SHORE), Vector2i(0, _SHORE), Vector2i(_SHORE, _SHORE)]
const _BETWEEN: float = 3.0 # plots between a lake and the end of its square
const _BAY: float = 26.0 # plots from one bay to the next
const _BAYS: float = 0.4 # how crooked a shore is
const _CALM: float = 6.0 # plots around a place, a bridge and the start where lakes end
const _STARTS: float = 0.5 # share of the worlds that begin at a place
const _START: Rect2i = Rect2i(6, 9, 5, 5) # cells of the first piece that stay free
const _STEPS: Array[Vector2i] = [Vector2i.UP, Vector2i.RIGHT, Vector2i.DOWN, Vector2i.LEFT] # like ChunkBook.SIDES


## A piece at its place in the world.
class Spot:
	extends RefCounted
	var title: String
	var cells: Rect2i
	## Place in ArenaData.grounds for each plot.
	var floors: PackedByteArray = []
	## Name of the wall on each plot that has one, by its number in `floors`.
	var walls: Dictionary[int, StringName] = {}
	## Cells that are in the way, of a special place.
	var blocks: Array[Rect2i] = []
	## See TileBook.things, and the upper left cell of each footprint in the world.
	var things: Array[PackedInt32Array] = []
	var feet: Array[Vector2i] = []


var style: LandStyle

var _book: ChunkBook
var _tiles: TileBook
var _seed: int
var _grounds: Dictionary[String, int] = {}
var _closed: String = "~" # letters of the grounds that nobody can start on
var _pieces: Array[ChunkBook.Piece] = []
var _open: Dictionary[ChunkBook.Piece, bool] = {} # nothing is in the way of the start
var _fullness: Dictionary[String, float] = {} # of each piece among those of its kind, 0 to 1
var _solid: Dictionary[String, bool] = {} # letters of things
var _room: Dictionary[ChunkBook.Piece, Rect2i] = {} # how far a quiet piece can be moved, in plots
var _fields: Array[FastNoiseLite] = []
var _field_grounds: PackedInt32Array = []
var _lake: FastNoiseLite # null if there is none
var _lake_ground: int = 0
var _land: FastNoiseLite
## Pieces that a special place takes, and the cells that are in the way there, from its middle.
var places: Dictionary[Vector2i, Array] = {}:
	set(value):
		places = value
		for known: Dictionary in [_spots, _dry, _dry_lands, _is_lake, _shores]:
			known.clear()

var _dry_lands: Dictionary[Vector2i, Array] = {} # see _dry_around()
var _dry: Dictionary[Vector2i, bool] = {} # pieces without a lake
var _sides: Dictionary[Vector2i, int] = {} # see way_at()
var _beds: Dictionary[Vector2i, Rect2] = {} # of the lakes, by their squares
var _shores: Dictionary[Vector2i, bool] = {} # likewise, see _is_shore()
var _is_lake: Dictionary[Vector2i, bool] = {} # plots that were asked for
var _fitting: Dictionary[Vector3i, Array] = {}
var _spots: Dictionary[Vector2i, Spot] = {}
var _chosen: Dictionary[Vector2i, ChunkBook.Piece] = {}
var _ways: Dictionary[Vector3i, Dictionary] = {} # sides of the pieces on the way from one place to the next
var _brooks: Dictionary[Vector2i, Dictionary] = {}


func _init(new_seed: int, arena: ArenaData, tiles: TileBook) -> void:
	_seed = hash(Vector2i(new_seed, String(arena.id).hash())) # else every arena would have the same ways
	_book = arena.chunks
	_tiles = tiles
	_book.read()
	for letter: String in _book.grounds:
		for i: int in arena.grounds.size():
			if arena.grounds[i].tiles == _book.grounds[letter]:
				_grounds[letter] = i
				if arena.grounds[i].way != GroundData.Way.FREE:
					_closed += letter
	for letter: String in _book.things:
		_solid[letter] = _is_solid(letter)
	var widths: Dictionary[String, int] = {}
	for letter: String in _book.things:
		widths[letter] = tiles.things[StringName(_book.things[letter][0])][0]
	for piece: ChunkBook.Piece in _book.pieces:
		for one: ChunkBook.Piece in [piece, piece.mirrored(widths)]:
			_pieces.append(one)
			_open[one] = _is_open(one)
			if one.kind == ChunkBook.Kind.QUIET:
				_room[one] = _room_of(one)
	_measure()
	style = LandStyle.of(arena.styles[_pick(Vector2i.ZERO, 70, arena.styles.size())])
	_land = _noise(71, 1.0 / _DISTRICT)
	for i: int in arena.grounds.size():
		if arena.grounds[i].tiles in arena.fields:
			_fields.append(_noise(72 + i, style.field_size))
			_field_grounds.append(i)
		if arena.grounds[i].tiles == arena.lake:
			_lake = _noise(90, _BAY)
			_lake_ground = i


## All pieces that touch these cells, from top to bottom.
func spots_in(area: Rect2i) -> Array[Spot]:
	var found: Array[Spot] = []
	var first: Vector2i = piece_at(area.position)
	var last: Vector2i = piece_at(area.end - Vector2i.ONE)
	for y: int in range(first.y, last.y + 1):
		for x: int in range(first.x, last.x + 1):
			var spot: Spot = spot_at(Vector2i(x, y))
			if not spot in found:
				found.append(spot)
	return found


static func piece_at(cell: Vector2i) -> Vector2i:
	return Vector2i(floori((cell.x + CELLS * 0.5) / CELLS), floori((cell.y + CELLS * 0.5) / CELLS))


func spot_at(at: Vector2i) -> Spot:
	if _spots.has(at):
		return _spots[at]
	if places.has(at):
		_spots[at] = _lay_place(at)
		return _spots[at]
	var block: Vector2i = Vector2i(at.x >> 1, at.y >> 1)
	var spot: Spot
	if _is_big(block):
		spot = _lay(_choose(block, Vector3i(0, 0, ChunkBook.Kind.BIG), 31), block * 2, 0, 0)
		for i: int in 4:
			_spots[block * 2 + Vector2i(i & 1, i >> 1)] = spot
		return spot
	spot = _lay(_piece_for(at), at, way_at(at), brook_at(at))
	_spots[at] = spot
	return spot


# --- which piece -------------------------------------------------------------------------------------------------

## Whether this piece is a part of a larger one.
func is_big(at: Vector2i) -> bool:
	return _is_big(Vector2i(at.x >> 1, at.y >> 1))


func _is_big(block: Vector2i) -> bool:
	if block == Vector2i.ZERO or _chance(block, 30) >= style.big:
		return false
	for i: int in 4:
		var at: Vector2i = block * 2 + Vector2i(i & 1, i >> 1)
		if way_at(at) != 0 or brook_at(at) != 0:
			return false
	return true


func _piece_for(at: Vector2i) -> ChunkBook.Piece:
	var way: int = way_at(at)
	var water: int = brook_at(at)
	var kind: ChunkBook.Kind = ChunkBook.Kind.QUIET
	if water != 0:
		kind = ChunkBook.Kind.WATER
	elif way != 0:
		kind = ChunkBook.Kind.PLACE if _place_of(_region_of(at)) == at else ChunkBook.Kind.WAY
	return _choose(at, Vector3i(way, water, kind), 32)


## Never the same as beside it or above it: every second piece is free to choose, the others look at their neighbours.
func _choose(at: Vector2i, wanted: Vector3i, salt: int) -> ChunkBook.Piece:
	var key: Vector2i = at * 2 + Vector2i(1 if salt == 31 else 0, 0)
	if _chosen.has(key):
		return _chosen[key]
	var fitting: Array = _that_fit(wanted)
	if (at.x + at.y) & 1:
		var others: Array[String] = []
		for step: Vector2i in _STEPS:
			if salt == 31:
				if _is_big(at + step):
					others.append(_choose(at + step, wanted, salt).title)
			else:
				others.append(_piece_for(at + step).title)
		var rest: Array = fitting.filter(func(piece: ChunkBook.Piece) -> bool: return not piece.title in others)
		fitting = rest if not rest.is_empty() else fitting
	if salt != 31 and at == Vector2i.ZERO:
		var open: Array = fitting.filter(func(piece: ChunkBook.Piece) -> bool: return _open[piece])
		fitting = open if not open.is_empty() else fitting
	var weights: PackedFloat32Array = []
	var sum: float = 0.0
	var middle: Vector2i = at * 2 if salt == 31 else at
	for piece: ChunkBook.Piece in fitting:
		weights.append(_weight_of(piece, middle))
		sum += weights[-1]
	var luck: float = _chance(at, salt) * sum
	var chosen: ChunkBook.Piece = fitting[-1]
	for i: int in fitting.size():
		luck -= weights[i]
		if luck < 0.0:
			chosen = fitting[i]
			break
	_chosen[key] = chosen
	return chosen


## Some parts of the land are dense and others empty, and each has pieces that are at home there.
func _weight_of(piece: ChunkBook.Piece, at: Vector2i) -> float:
	var home: Vector2i = Vector2i(floori(float(at.x) / _HOMES), floori(float(at.y) / _HOMES))
	var weight: float = piece.weight * (0.45 + _chance(home, piece.title.hash() & 0xFFFF) ** 3 * 2.5)
	if piece.kind == ChunkBook.Kind.QUIET or piece.kind == ChunkBook.Kind.BIG:
		var wanted: float = clampf(style.density + _land.get_noise_2d(at.x, at.y) * 2.0 * style.contrast, 0.0, 1.0)
		weight *= exp(-_STRICT * absf(_fullness[piece.title] - wanted))
	return weight


## How full each piece is compared to the others of its kind.
func _measure() -> void:
	for kind: ChunkBook.Kind in [ChunkBook.Kind.QUIET, ChunkBook.Kind.BIG] as Array[ChunkBook.Kind]:
		var all: Array = _book.pieces.filter(func(piece: ChunkBook.Piece) -> bool: return piece.kind == kind)
		var full: Dictionary[String, int] = {}
		for piece: ChunkBook.Piece in all:
			var sum: int = 0
			for row: String in piece.floors:
				sum += row.length() - row.count(".")
			for row: String in piece.things:
				for letter: String in row:
					if letter != ".":
						sum += 3 if _is_solid(letter) else 0
			full[piece.title] = sum
		all.sort_custom(func(a: ChunkBook.Piece, b: ChunkBook.Piece) -> bool: return full[a.title] < full[b.title] or full[a.title] == full[b.title] and a.title < b.title)
		for i: int in all.size():
			_fullness[(all[i] as ChunkBook.Piece).title] = i / maxf(1.0, all.size() - 1.0)


func _is_solid(letter: String) -> bool:
	for title: String in _book.things[letter]:
		if title != "-":
			var thing: PackedInt32Array = _tiles.things[StringName(title)]
			for i: int in range(4, thing.size(), 2):
				if thing[i] != 0:
					return true
	return false


## From the farthest to the upper left to the farthest to the lower right. A plot stays free on every side.
func _room_of(piece: ChunkBook.Piece) -> Rect2i:
	var used: Rect2i = Rect2i()
	for y: int in piece.floors.size():
		for x: int in piece.floors[y].length():
			if piece.floors[y][x] != ".":
				used = used.merge(Rect2i(x, y, 1, 1)) if used.has_area() else Rect2i(x, y, 1, 1)
	for y: int in piece.things.size():
		for x: int in piece.things[y].length():
			if piece.things[y][x] != "." and _is_solid(piece.things[y][x]):
				var thing: PackedInt32Array = _tiles.things[StringName(_book.things[piece.things[y][x]][0])]
				var from: Vector2i = Vector2i(x >> 1, y >> 1)
				var area: Rect2i = Rect2i(from, Vector2i((x + thing[0] - 1) >> 1, (y + thing[1] - 1) >> 1) - from + Vector2i.ONE)
				used = used.merge(area) if used.has_area() else area
	var most: Vector2i = Vector2i.ONE * (ChunkBook.PLOTS - 1)
	var least: Vector2i = -(used.position - Vector2i.ONE).max(Vector2i.ZERO)
	return Rect2i(least, (most - used.end).max(Vector2i.ZERO) - least)


func _that_fit(wanted: Vector3i) -> Array:
	if not _fitting.has(wanted):
		var fitting: Array = _pieces.filter(func(piece: ChunkBook.Piece) -> bool: return piece.kind == wanted.z and wanted.x in piece.paths and wanted.y in piece.waters)
		if fitting.is_empty():
			push_error("no piece of kind %d for the ways %d and the water %d" % [wanted.z, wanted.x, wanted.y])
			fitting = _pieces.slice(0, 1)
		_fitting[wanted] = fitting
	return _fitting[wanted]


func _is_open(piece: ChunkBook.Piece) -> bool:
	if piece.side != ChunkBook.PLOTS:
		return false
	for y: int in piece.things.size():
		for x: int in piece.things[y].length():
			var names: PackedStringArray = _book.things.get(piece.things[y][x], PackedStringArray())
			if not names.is_empty():
				var thing: PackedInt32Array = _tiles.things[StringName(names[0])]
				if _START.intersects(Rect2i(x, y, thing[0], thing[1])):
					return false
	for y: int in piece.floors.size():
		for x: int in piece.floors[y].length():
			if (_closed.contains(piece.floors[y][x]) or _book.walls.has(piece.floors[y][x]) or ChunkBook.side_of(piece.floors[y][x]) >= 4) and _START.intersects(Rect2i(x * 2, y * 2, 2, 2)):
				return false
	return true


# --- what lies there ---------------------------------------------------------------------------------------------

func _lay(piece: ChunkBook.Piece, at: Vector2i, way: int, water: int) -> Spot:
	var spot: Spot = Spot.new()
	var corner: Vector2i = at * CELLS - Vector2i(CELLS >> 1, CELLS >> 1)
	spot.title = piece.title
	spot.cells = Rect2i(corner, Vector2i(piece.side, piece.side) * 2)
	var taken: Dictionary[Vector2i, bool] = {} # plots of a way or a brook that not every piece has
	var sides: int = way | water << 4
	var moved: Vector2i = Vector2i.ZERO
	if piece.kind == ChunkBook.Kind.QUIET and at != Vector2i.ZERO:
		moved = _room[piece].position + Vector2i(_pick(at, 33, _room[piece].size.x + 1), _pick(at, 34, _room[piece].size.y + 1))
	var plot: Vector2i = Vector2i(corner.x >> 1, corner.y >> 1)
	var has_lake: bool = _has_lake(Rect2i(plot, Vector2i.ONE * piece.side).grow(_SHORE))
	var is_clear: bool = (piece.kind == ChunkBook.Kind.QUIET and _chance(at, 35) < _CLEAR
			and _field_at(plot + Vector2i.ONE * (ChunkBook.PLOTS >> 1)) != _grounds["."])
	for y: int in piece.side:
		for x: int in piece.side:
			var from: Vector2i = Vector2i(x, y) - moved
			var letter: String = piece.floors[from.y][from.x] if mini(from.x, from.y) >= 0 and maxi(from.x, from.y) < piece.side else "."
			var side: int = ChunkBook.side_of(letter)
			if is_clear and not _book.walls.has(letter):
				letter = "."
			if side >= 0:
				letter = "." if not sides >> side & 1 else "p" if side < 4 else "~"
				if letter != ".":
					taken[Vector2i(x, y)] = true
			var is_way: bool = way != 0 and _is_way(letter)
			var here: Vector2i = plot + Vector2i(x, y)
			if not is_way and has_lake and (_is_lake_at(here) or (_book.walls.has(letter) or _closed.contains(letter)) and _is_shore(here)):
				if _is_lake_at(here) and not _is_beside_way(piece, way, x, y):
					spot.floors.append(_lake_ground)
					taken[Vector2i(x, y)] = true
					continue
				letter = "."
			if _book.walls.has(letter):
				spot.walls[spot.floors.size()] = _book.walls[letter]
				letter = "."
			spot.floors.append(_grounds[letter] if letter != "." else _field_at(here))
	for y: int in piece.things.size():
		for x: int in piece.things[y].length():
			if piece.things[y][x] == ".":
				continue
			var names: PackedStringArray = _book.things[piece.things[y][x]]
			var title: String = names[_pick(corner + Vector2i(x, y), 41, names.size())]
			if title == "-":
				continue
			var thing: PackedInt32Array = _tiles.things[StringName(title)]
			var is_solid: bool = _solid[piece.things[y][x]]
			if is_clear and piece.floors[y >> 1][x >> 1] != ".": # reeds without their pond
				continue
			var foot: Vector2i = Vector2i(x, y) + moved * 2
			if not is_solid and thing[0] * thing[1] == 1: # flowers and the like have no room of their own
				foot = Vector2i(posmod(foot.x, piece.side * 2), posmod(foot.y, piece.side * 2))
			var is_free: bool = foot.x >= 0 and foot.y >= 0 and foot.x + thing[0] <= piece.side * 2 and foot.y + thing[1] <= piece.side * 2
			for i: int in thing[0] * thing[1]:
				var under: Vector2i = Vector2i((foot.x + i % thing[0]) >> 1, (foot.y + floori(float(i) / thing[0])) >> 1)
				is_free = is_free and not taken.has(under) and not (is_solid and has_lake and _is_shore(plot + under))
			if is_free:
				spot.things.append(thing)
				spot.feet.append(corner + foot)
	return spot


## An open square with the way that leads there, and room around it.
func _lay_place(at: Vector2i) -> Spot:
	var spot: Spot = Spot.new()
	var corner: Vector2i = at * CELLS - Vector2i(CELLS >> 1, CELLS >> 1)
	var plot: Vector2i = Vector2i(corner.x >> 1, corner.y >> 1)
	var paving: int = _grounds["p"] if _grounds.has("p") and not _closed.contains("p") else _grounds["."]
	var way: int = way_at(at)
	spot.cells = Rect2i(corner, Vector2i(CELLS, CELLS))
	for y: int in ChunkBook.PLOTS:
		for x: int in ChunkBook.PLOTS:
			var is_paved: bool = x > 0 and x < 7 and y > 1 and y < 7 and not (x in [1, 6] and y in [2, 6])
			for side: int in 4: # up, right, down, left
				var from_side: int = [y, 7 - x, 7 - y, x][side]
				is_paved = is_paved or way >> side & 1 and from_side < 4 and (x if side & 1 == 0 else y) in [3, 4]
			spot.floors.append(paving if is_paved else _field_at(plot + Vector2i(x, y)))
	for one: Rect2i in places[at]:
		spot.blocks.append(Rect2i(one.position + at * CELLS, one.size))
	return spot


# --- fields and lakes --------------------------------------------------------------------------------------------

## `wide` is roughly from one height to the next.
func _noise(salt: int, wide: float) -> FastNoiseLite:
	var noise: FastNoiseLite = FastNoiseLite.new()
	noise.noise_type = FastNoiseLite.TYPE_SIMPLEX_SMOOTH
	noise.seed = hash(Vector2i(_seed, salt))
	noise.frequency = 1.0 / wide
	noise.fractal_octaves = 2
	noise.fractal_gain = 0.35
	return noise


## The ground where no piece has one of its own: the lowest or that of a field.
func _field_at(plot: Vector2i) -> int:
	var at: Vector2i = _squared(plot)
	var best: int = _grounds["."]
	var most: float = style.field_from
	for i: int in _fields.size():
		var height: float = _fields[i].get_noise_2d(at.x, at.y) - 0.05 * (_fields.size() - 1)
		if height > most:
			most = height
			best = _field_grounds[i]
	return best


func _squared(plot: Vector2i) -> Vector2i:
	return Vector2i(floori(float(plot.x) / style.square), floori(float(plot.y) / style.square)) * style.square


## There is one lake at most in each square of the land, and never one that touches the next: so nobody is ever locked in between them.
## They end before places, bridges and the start.
func _is_lake_at(plot: Vector2i) -> bool:
	if _is_lake.has(plot):
		return _is_lake[plot]
	var at: Vector2i = _squared(plot)
	if at != plot and _is_lake.has(at):
		_is_lake[plot] = _is_lake[at]
		return _is_lake[at]
	var height: float = _lake_height(at)
	if height > 0.0:
		for area: Rect2i in _dry_around(piece_at(at * 2)):
			height -= maxf(0.0, 1.0 - Vector2(at - at.clamp(area.position, area.end)).length() / _CALM)
	_is_lake[at] = height > 0.0
	_is_lake[plot] = height > 0.0
	return height > 0.0


## Whether a lake could reach into these plots.
func _has_lake(area: Rect2i) -> bool:
	if _lake == null:
		return false
	for y: int in range(floori(float(area.position.y) / style.lake_size), floori(float(area.end.y) / style.lake_size) + 1):
		for x: int in range(floori(float(area.position.x) / style.lake_size), floori(float(area.end.x) / style.lake_size) + 1):
			if _bed_of(Vector2i(x, y)).intersects(Rect2(area)):
				return true
	return false


## The most that the lake of a square can cover, empty if it has none.
func _bed_of(square: Vector2i) -> Rect2:
	if not _beds.has(square):
		var bed: Rect2 = Rect2()
		if _chance(square, 91) < style.lakes:
			var most: float = style.lake_size * 0.5 - _BETWEEN
			var half: Vector2 = Vector2(lerpf(0.55, 1.0, _chance(square, 92)), lerpf(0.55, 1.0, _chance(square, 93))) * most
			var aside: Vector2 = (Vector2.ONE * most - half) * Vector2(_chance(square, 94) * 2.0 - 1.0, _chance(square, 95) * 2.0 - 1.0)
			bed = Rect2(Vector2(square * style.lake_size) + Vector2.ONE * style.lake_size * 0.5 + aside - half, half * 2.0)
		_beds[square] = bed
	return _beds[square]


## 1 in the middle of a lake, 0 at its shore.
func _lake_height(at: Vector2i) -> float:
	var bed: Rect2 = _bed_of(Vector2i(floori(float(at.x) / style.lake_size), floori(float(at.y) / style.lake_size)))
	if not bed.has_point(at):
		return 0.0
	var far: float = ((Vector2(at) - bed.get_center()) / (bed.size * 0.5)).length()
	return 1.0 - far * (1.0 + _BAYS) + _lake.get_noise_2d(at.x, at.y) * _BAYS if far < 1.0 else 0.0


## Whether a large lake covers this plot.
func is_lake(plot: Vector2i) -> bool:
	return _lake != null and _is_lake_at(plot)


## The plots of this piece and those beside it that no lake covers.
func _dry_around(middle: Vector2i) -> Array[Rect2i]:
	if not _dry_lands.has(middle):
		var found: Array[Rect2i] = []
		for i: int in 9:
			var piece: Vector2i = middle + Vector2i(i % 3 - 1, floori(i / 3.0) - 1)
			if _stays_dry(piece):
				found.append(Rect2i(piece * ChunkBook.PLOTS - Vector2i.ONE * (ChunkBook.PLOTS >> 1), Vector2i.ONE * (ChunkBook.PLOTS - 1)))
		_dry_lands[middle] = found
	return _dry_lands[middle]


func _stays_dry(piece: Vector2i) -> bool:
	if not _dry.has(piece):
		var way: int = way_at(piece)
		_dry[piece] = piece == Vector2i.ZERO or places.has(piece) or way != 0 and (brook_at(piece) != 0 or _place_of(_region_of(piece)) == piece)
	return _dry[piece]


func _is_shore(plot: Vector2i) -> bool:
	if not _shores.has(plot):
		_shores[plot] = _AROUND.any(func(aside: Vector2i) -> bool: return _is_lake_at(plot + aside))
	return _shores[plot]


func _is_way(letter: String) -> bool:
	return letter == "p" or letter == "=" or ChunkBook.side_of(letter) in [0, 1, 2, 3]


## A way through a lake is a dam that is a plot wider on both sides.
func _is_beside_way(piece: ChunkBook.Piece, way: int, x: int, y: int) -> bool:
	if way == 0:
		return false
	for row: int in range(maxi(0, y - 1), mini(piece.side, y + 2)):
		for column: int in range(maxi(0, x - 1), mini(piece.side, x + 2)):
			var letter: String = piece.floors[row][column]
			var side: int = ChunkBook.side_of(letter)
			if letter == "p" or letter == "=" or side in [0, 1, 2, 3] and way >> side & 1:
				return true
	return false


# --- ways and brooks ---------------------------------------------------------------------------------------------

func _region_of(at: Vector2i) -> Vector2i:
	return Vector2i(floori(float(at.x) / style.region), floori(float(at.y) / style.region))


func _place_of(region: Vector2i) -> Vector2i:
	if region == Vector2i.ZERO and _chance(region, 11) < _STARTS:
		return Vector2i.ZERO
	return region * style.region + Vector2i(_pick(region, 12, style.region), _pick(region, 13, style.region))


## The sides by which a way leaves this piece.
func way_at(at: Vector2i) -> int:
	if _sides.has(at):
		return _sides[at]
	var region: Vector2i = _region_of(at)
	var sides: int = 0
	for axis: int in 2:
		sides |= _way_from(region, axis).get(at, 0)
		sides |= _way_from(region - [Vector2i.RIGHT, Vector2i.DOWN][axis], axis).get(at, 0)
	_sides[at] = sides
	return sides


## The way from the place of a region to the next one, `axis` 0 to the right, 1 downwards. It never turns back.
func _way_from(region: Vector2i, axis: int) -> Dictionary:
	var key: Vector3i = Vector3i(region.x, region.y, axis)
	if _ways.has(key):
		return _ways[key]
	var way: Dictionary[Vector2i, int] = {}
	if _chance(region, 14 + axis) < style.links:
		var at: Vector2i = _place_of(region)
		var to: Vector2i = _place_of(region + [Vector2i.RIGHT, Vector2i.DOWN][axis])
		var bend: int = at[axis] + _pick(region, 16 + axis, to[axis] - at[axis] + 1)
		var goals: Array[Vector2i] = [Vector2i(bend, at.y) if axis == 0 else Vector2i(at.x, bend), Vector2i(bend, to.y) if axis == 0 else Vector2i(to.x, bend), to]
		if style.winding > 0.0:
			goals = _winding(at, to, region * 4 + Vector2i(axis, 0))
		for goal: Vector2i in goals:
			while at != goal:
				var side: int = _STEPS.find((goal - at).sign())
				way[at] = way.get(at, 0) | 1 << side
				at += _STEPS[side]
				way[at] = way.get(at, 0) | 1 << (side + 2) % 4
	_ways[key] = way
	return way


## The corners of a way that turns now and then.
func _winding(at: Vector2i, to: Vector2i, luck: Vector2i) -> Array[Vector2i]:
	var goals: Array[Vector2i] = []
	var axis: int = _pick(luck, 60, 2)
	while at != to:
		if at[axis] == to[axis] or at[1 - axis] != to[1 - axis] and _chance(at * 8 + luck, 61) < style.winding:
			axis = 1 - axis
		if at[axis] != to[axis]:
			at[axis] += signi(to[axis] - at[axis])
			goals.append(at)
	return goals


## The sides by which a brook leaves this piece.
func brook_at(at: Vector2i) -> int:
	var region: Vector2i = Vector2i(floori(float(at.x) / _WATERS), floori(float(at.y) / _WATERS))
	if not _brooks.has(region):
		_brooks[region] = _find_brook(region) if _chance(region, 18) < style.brooks else {}
	return _brooks[region].get(at, 0)


## Of several tries the one with the most bridges, then the longest. A brook stays inside of its square.
func _find_brook(region: Vector2i) -> Dictionary:
	var best: Dictionary[Vector2i, int] = {}
	var best_score: int = 0
	var inside: Rect2i = Rect2i(region * _WATERS, Vector2i(_WATERS, _WATERS))
	for attempt: int in _ATTEMPTS:
		var luck: Vector2i = region * _ATTEMPTS + Vector2i(attempt, 0)
		var at: Vector2i = inside.position + Vector2i(_pick(luck, 19, _WATERS), _pick(luck, 20, _WATERS))
		var side: int = _pick(luck, 21, 4)
		var course: Array[Vector2i] = [at]
		for i: int in style.brook_length - 1:
			if _chance(luck, 22 + i) < _BENDS:
				side = (side + (1 if _chance(luck, 42 + i) < 0.5 else 3)) % 4
			at += _STEPS[side]
			if not inside.has_point(at) or at in course:
				break
			course.append(at)
		var brook: Dictionary[Vector2i, int] = _brook_along(course)
		var score: int = brook.size()
		for one: Vector2i in brook:
			score += 10 if way_at(one) != 0 else 0
		if score > best_score:
			best = brook
			best_score = score
	return best


## As much of the course as fits: it begins and ends beside the ways, and crosses them only at a right angle.
func _brook_along(course: Array[Vector2i]) -> Dictionary[Vector2i, int]:
	var good: int = 0
	for i: int in course.size():
		var way: int = way_at(course[i])
		if course[i] == Vector2i.ZERO:
			break
		if way == 0:
			good = i + 1
			continue
		if i == 0 or i == course.size() - 1:
			break
		var step: Vector2i = course[i] - course[i - 1]
		if course[i + 1] - course[i] != step or way != (5 if step.y == 0 else 10) or _place_of(_region_of(course[i])) == course[i]:
			break
	var brook: Dictionary[Vector2i, int] = {}
	for i: int in range(1, good):
		var side: int = _STEPS.find(course[i] - course[i - 1])
		brook[course[i - 1]] = brook.get(course[i - 1], 0) | 1 << side
		brook[course[i]] = 1 << (side + 2) % 4
	return brook


# --- chance ------------------------------------------------------------------------------------------------------

func _chance(at: Vector2i, salt: int) -> float:
	return (hash(Vector4i(at.x, at.y, salt + 1000, _seed)) & 0xFFFFFF) / 16777216.0


func _pick(at: Vector2i, salt: int, count: int) -> int:
	return floori(_chance(at, salt) * maxi(1, count))
