class_name ChunkLayout
extends RefCounted
## Decides which piece of a ChunkBook lies where. Ways lead from one place to the next, brooks run from pond to pond, everything between is
## quiet. Only the seed and the position count, so it does not matter which part is asked for first.
##
## The start of the player is in the middle of a piece, so pieces are half a side beside the chunks of the generator.

const CELLS: int = ChunkBook.PLOTS * 2
const _REGION: int = 5 # pieces per side of a square with one place in it
const _LINKS: float = 0.8 # share of neighbouring places with a way between them
const _BROOKS: float = 0.6 # share of the regions with a brook
const _LONGEST: int = 5 # pieces of a brook
const _ATTEMPTS: int = 8
const _BENDS: float = 0.35
const _BIG: float = 0.6 # share of the free squares of 2 x 2 pieces with a big one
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
	## See TileBook.things, and the upper left cell of each footprint in the world.
	var things: Array[PackedInt32Array] = []
	var feet: Array[Vector2i] = []


var _book: ChunkBook
var _tiles: TileBook
var _seed: int
var _grounds: Dictionary[String, int] = {}
var _closed: String = "~" # letters of the grounds that nobody can start on
var _pieces: Array[ChunkBook.Piece] = []
var _open: Dictionary[ChunkBook.Piece, bool] = {} # nothing is in the way of the start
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
	var widths: Dictionary[String, int] = {}
	for letter: String in _book.things:
		widths[letter] = tiles.things[StringName(_book.things[letter][0])][0]
	for piece: ChunkBook.Piece in _book.pieces:
		for one: ChunkBook.Piece in [piece, piece.mirrored(widths)]:
			_pieces.append(one)
			_open[one] = _is_open(one)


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

func _is_big(block: Vector2i) -> bool:
	if block == Vector2i.ZERO or _chance(block, 30) >= _BIG:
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
	var sum: float = 0.0
	for piece: ChunkBook.Piece in fitting:
		sum += piece.weight
	var luck: float = _chance(at, salt) * sum
	var chosen: ChunkBook.Piece = fitting[-1]
	for piece: ChunkBook.Piece in fitting:
		luck -= piece.weight
		if luck < 0.0:
			chosen = piece
			break
	_chosen[key] = chosen
	return chosen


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
	for y: int in piece.side:
		for x: int in piece.side:
			var letter: String = piece.floors[y][x]
			var side: int = ChunkBook.side_of(letter)
			if side >= 0:
				letter = "." if not sides >> side & 1 else "p" if side < 4 else "~"
				if letter != ".":
					taken[Vector2i(x, y)] = true
			if _book.walls.has(letter):
				spot.walls[spot.floors.size()] = _book.walls[letter]
				letter = "."
			spot.floors.append(_grounds[letter])
	for y: int in piece.things.size():
		for x: int in piece.things[y].length():
			if piece.things[y][x] == ".":
				continue
			var names: PackedStringArray = _book.things[piece.things[y][x]]
			var title: String = names[_pick(corner + Vector2i(x, y), 41, names.size())]
			if title == "-":
				continue
			var thing: PackedInt32Array = _tiles.things[StringName(title)]
			var is_free: bool = true
			for i: int in thing[0] * thing[1]:
				is_free = is_free and not taken.has(Vector2i((x + i % thing[0]) >> 1, (y + floori(float(i) / thing[0])) >> 1))
			if is_free:
				spot.things.append(thing)
				spot.feet.append(corner + Vector2i(x, y))
	return spot


# --- ways and brooks ---------------------------------------------------------------------------------------------

static func _region_of(at: Vector2i) -> Vector2i:
	return Vector2i(floori(float(at.x) / _REGION), floori(float(at.y) / _REGION))


func _place_of(region: Vector2i) -> Vector2i:
	if region == Vector2i.ZERO and _chance(region, 11) < _STARTS:
		return Vector2i.ZERO
	return region * _REGION + Vector2i(_pick(region, 12, _REGION), _pick(region, 13, _REGION))


## The sides by which a way leaves this piece.
func way_at(at: Vector2i) -> int:
	var region: Vector2i = _region_of(at)
	var sides: int = 0
	for axis: int in 2:
		sides |= _way_from(region, axis).get(at, 0)
		sides |= _way_from(region - [Vector2i.RIGHT, Vector2i.DOWN][axis], axis).get(at, 0)
	return sides


## The way from the place of a region to the next one, `axis` 0 to the right, 1 downwards. It bends twice at most.
func _way_from(region: Vector2i, axis: int) -> Dictionary:
	var key: Vector3i = Vector3i(region.x, region.y, axis)
	if _ways.has(key):
		return _ways[key]
	var way: Dictionary[Vector2i, int] = {}
	if _chance(region, 14 + axis) < _LINKS:
		var at: Vector2i = _place_of(region)
		var to: Vector2i = _place_of(region + [Vector2i.RIGHT, Vector2i.DOWN][axis])
		var bend: int = at[axis] + _pick(region, 16 + axis, to[axis] - at[axis] + 1)
		for goal: Vector2i in [Vector2i(bend, at.y) if axis == 0 else Vector2i(at.x, bend), Vector2i(bend, to.y) if axis == 0 else Vector2i(to.x, bend), to]:
			while at != goal:
				var side: int = _STEPS.find((goal - at).sign())
				way[at] = way.get(at, 0) | 1 << side
				at += _STEPS[side]
				way[at] = way.get(at, 0) | 1 << (side + 2) % 4
	_ways[key] = way
	return way


## The sides by which a brook leaves this piece.
func brook_at(at: Vector2i) -> int:
	var region: Vector2i = _region_of(at)
	if not _brooks.has(region):
		_brooks[region] = _find_brook(region) if _chance(region, 18) < _BROOKS else {}
	return _brooks[region].get(at, 0)


## Of several tries the one with the most bridges, then the longest. A brook stays inside of its region.
func _find_brook(region: Vector2i) -> Dictionary:
	var best: Dictionary[Vector2i, int] = {}
	var best_score: int = 0
	var inside: Rect2i = Rect2i(region * _REGION, Vector2i(_REGION, _REGION))
	for attempt: int in _ATTEMPTS:
		var luck: Vector2i = region * _ATTEMPTS + Vector2i(attempt, 0)
		var at: Vector2i = inside.position + Vector2i(_pick(luck, 19, _REGION), _pick(luck, 20, _REGION))
		var side: int = _pick(luck, 21, 4)
		var course: Array[Vector2i] = [at]
		for i: int in _LONGEST - 1:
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
