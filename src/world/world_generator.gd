class_name WorldGenerator
extends RefCounted
## Makes an endless world out of the description of an arena. Only the seed and the position count, so neighbouring
## chunks fit together no matter in which order they are made.
##
## Grounds and walls fill whole plots of 2 x 2 cells. That way there is a tile for every edge and corner. What stands
## around stays inside its square of 8 x 8 or 16 x 16 cells, so no chunk has to know the things of its neighbours.
## An arena with a ChunkBook is put together from drawn pieces instead, see ChunkLayout.


## Cells per side of a chunk.
const CHUNK: int = 16
## Flags of a cell.
const SOLID: int = 1
const WET: int = 2

const _PLOTS: int = 8 # plots per side of a chunk
const _MARGIN: int = 4 # plots looked at on every side of the chunk, a layer needs three of them
const _WIDTH: int = _PLOTS + 2 * _MARGIN
const _THING: int = 256 # where the second and the third number of a cell are, see Chunk.cells
const _ABOVE: int = 512
const _START: int = 7 # cells around the start without anything solid
const _FIRST_PLOT: Vector2i = Vector2i(0, 1) # where the player starts
const _FIRST_CELLS: Rect2i = Rect2i(-2, 1, 5, 5) # around the player, even a landmark leaves them free
const _BARE_STARTS: float = 0.15 # share of the worlds without a landmark at the start
const _OWN_STARTS: float = 0.5 # share of the other ones that begin at ArenaData.start
const _TALLEST: int = 8 # rows above the footprint of a thing
const _ATTEMPTS: int = 4 # places looked at for a growth before the best one is taken
const _START_ATTEMPTS: int = 12 # places looked at for the landmark of the start
## Places of a group, for every number of things up to five.
const _GROUPS: Array[Array] = [
	[[Vector2i(0, 0)]],
	[[Vector2i(0, 0), Vector2i(1, 0)], [Vector2i(0, 0), Vector2i(0, 1)], [Vector2i(0, 0), Vector2i(1, 1)], [Vector2i(1, 0), Vector2i(0, 1)]],
	[[Vector2i(0, 0), Vector2i(1, 0), Vector2i(0, 1)], [Vector2i(0, 0), Vector2i(1, 0), Vector2i(1, 1)], [Vector2i(1, 0), Vector2i(0, 1), Vector2i(1, 1)], [Vector2i(0, 0), Vector2i(0, 1), Vector2i(1, 1)]],
	[[Vector2i(0, 0), Vector2i(1, 0), Vector2i(0, 1), Vector2i(1, 1)], [Vector2i(0, 0), Vector2i(1, 0), Vector2i(1, 1), Vector2i(2, 1)], [Vector2i(1, 0), Vector2i(0, 1), Vector2i(1, 1), Vector2i(2, 1)], [Vector2i(0, 0), Vector2i(0, 1), Vector2i(1, 1), Vector2i(1, 2)]],
	[[Vector2i(1, 0), Vector2i(0, 1), Vector2i(1, 1), Vector2i(2, 1), Vector2i(1, 2)], [Vector2i(0, 0), Vector2i(1, 0), Vector2i(1, 1), Vector2i(2, 1), Vector2i(2, 2)], [Vector2i(0, 0), Vector2i(1, 0), Vector2i(2, 0), Vector2i(0, 1), Vector2i(1, 1)]],
]


## The finished pictures of 16 x 16 cells, row by row.
class Chunk:
	extends RefCounted
	## Three numbers for each cell, first all first ones, then the second and the third:
	## ground | edge << 16, second edge | thing << 16, what covers a Pokémon.
	var cells: PackedInt32Array = []
	var flags: PackedByteArray = []
	## Ground of each plot, as place in ArenaData.grounds.
	var plots: PackedByteArray = []


## A landmark at its place in the world.
class Stamp:
	extends RefCounted
	var landmark: LandmarkData
	var plots: Rect2i
	var cells: Rect2i

	func _init(new_landmark: LandmarkData, corner: Vector2i) -> void:
		landmark = new_landmark
		cells = Rect2i(corner * 2, landmark.size())
		plots = Rect2i(corner, Vector2i(cells.size.x >> 1, cells.size.y >> 1))


## Things or decorations to choose from on one ground.
class Choice:
	extends RefCounted
	var limits: PackedFloat32Array = [] ## summed up weights
	var growths: Array[GrowthData] = []


var arena: ArenaData
var world_seed: int

var _book: TileBook
var _painters: Array[LayerPainter] = []
var _has_barriers: bool = false # some ground is water or a hole
var _layout: ChunkLayout # null if the arena has no pieces
var _plan: GroundPlan = GroundPlan.new(_WIDTH)
var _stamps: Dictionary[Vector2i, Stamp] = {}
var _mirrored: Dictionary[LandmarkData, LandmarkData] = {}

# for each ground
var _patterns: Array[PackedInt32Array] = []
var _rarer: PackedInt32Array = [] # number of rarer pictures
var _variety: PackedInt32Array = [] # of 65536
var _ground_flags: PackedByteArray = []
var _edges: Array[PackedInt32Array] = [] # upper ground * number of grounds + lower ground
var _small: Array[Choice] = []
var _large: Array[Choice] = []
var _sprinkles: Array[PackedInt32Array] = [] # limit of 65536, number of the decoration, and so on

# for each wall, 0 is none
var _walls: Array[PackedInt32Array] = [PackedInt32Array()]
var _fronts: PackedInt32Array = [0] # rows
var _tips: Array[PackedInt32Array] = [PackedInt32Array()]
var _wall_names: Array[StringName] = [&""]

var _drifts: Array[FastNoiseLite] = [] # for each decoration, null if it is evenly spread
var _drift_limits: PackedInt32Array = []
var _drift_values: Array[PackedByteArray] = [] # in the chunk that is being made

# the chunk that is being made
var _cells: PackedInt32Array = []
var _flags: PackedByteArray = []
var _room: PackedByteArray = [] # 0: nothing may stand on the cell, 1: near another ground, 2: far from every edge and wall
var _feet: PackedInt32Array = [] # cells right below a wall


func _init(new_seed: int, new_arena: ArenaData, book: TileBook) -> void:
	world_seed = new_seed
	arena = new_arena
	_book = book
	_read_grounds()
	_read_growths()
	_read_decorations()
	if arena.chunks:
		_layout = ChunkLayout.new(new_seed, arena, book)
		return
	var walls: Array[LayerPainter] = []
	for i: int in arena.layers.size():
		var layer: LayerData = arena.layers[i]
		var wall: int = _wall_number(layer.wall) if layer.wall else 0
		if _chance(i, 0, 61) >= layer.chance:
			continue
		var painter: LayerPainter = LayerPainter.new(layer, i, arena, wall, walls.duplicate(), world_seed)
		_painters.append(painter)
		if wall > 0:
			walls.append(painter)


## Season that belongs to a seed, 0 to 3 from spring on, so that a seed always gives the same world.
static func season_of(new_seed: int) -> int:
	return absi(hash(Vector2i(new_seed, 77))) % 4


## The piece the player starts on, empty without a ChunkBook.
func first_piece() -> String:
	return _layout.spot_at(Vector2i.ZERO).title if _layout else ""


## The special places, see ChunkLayout.places.
func set_places(blocks: Dictionary[Vector2i, Array]) -> void:
	if _layout:
		_layout.places = blocks


## Whether a special place can take this piece: no brook, no lake, not a part of a larger one. `on_way`: a way has to lead there.
func suits_a_place(piece: Vector2i, on_way: bool) -> bool:
	if _layout == null or piece == Vector2i.ZERO or _layout.brook_at(piece) != 0 or _layout.is_big(piece) or on_way and _layout.way_at(piece) == 0:
		return false
	return [Vector2i.ZERO, Vector2i(-4, -4), Vector2i(3, -4), Vector2i(-4, 3), Vector2i(3, 3)].all(func(aside: Vector2i) -> bool: return not _layout.is_lake(piece * ChunkBook.PLOTS + aside))


## Whether a large lake or chasm covers this place. It does not have to be made for that.
func is_lake(at: Vector2) -> bool:
	return _layout != null and _layout.is_lake(Vector2i(floori(at.x / 32.0), floori(at.y / 32.0)))


## The landmark at the start of this world, null if it begins in the open.
func first_landmark() -> Stamp:
	return _stamp(Vector2i.ZERO)


static func chunk_of(cell: Vector2i) -> Vector2i:
	return Vector2i(floori(float(cell.x) / CHUNK), floori(float(cell.y) / CHUNK))


func build(chunk: Vector2i) -> Chunk:
	_plan.begin(chunk * _PLOTS - Vector2i(_MARGIN, _MARGIN))
	var near: Array[Stamp] = []
	var spots: Array[ChunkLayout.Spot] = []
	if _layout:
		spots = _layout.spots_in(Rect2i(_plan.corner * 2, Vector2i(_WIDTH, _WIDTH) * 2))
		for spot: ChunkLayout.Spot in spots:
			_lay_spot(spot)
	else:
		near = _stamps_in(Rect2i(_plan.corner * 2, Vector2i(_WIDTH, _WIDTH) * 2).grow_individual(0, 0, 0, _TALLEST))
	for stamp: Stamp in near:
		_keep(stamp)
	for painter: LayerPainter in _painters:
		painter.paint(_plan)
	if _has_barriers and not _layout:
		_plan.widen(_ground_flags)
	for stamp: Stamp in near:
		_lay_floor(stamp)
	var result: Chunk = Chunk.new()
	_cells = result.cells
	_flags = result.flags
	_cells.resize(CHUNK * CHUNK * 3)
	_flags.resize(CHUNK * CHUNK)
	_room.resize(CHUNK * CHUNK)
	_room.fill(0)
	_feet.clear()
	result.plots.resize(_PLOTS * _PLOTS)
	for i: int in _drifts.size():
		if _drifts[i]:
			_drifts[i].offset = Vector3(chunk.x * CHUNK, chunk.y * CHUNK, 0.0)
			_drift_values[i] = _drifts[i].get_image(CHUNK, CHUNK, false, false, false).get_data()
	for y: int in _PLOTS:
		for x: int in _PLOTS:
			result.plots[y * _PLOTS + x] = _plan.ground[(y + _MARGIN) * _WIDTH + x + _MARGIN]
			_fill_plot(chunk, x, y)
	if not _layout:
		_grow(chunk)
	_decorate_walls(chunk)
	for stamp: Stamp in near:
		_set_things(stamp, chunk)
	for spot: ChunkLayout.Spot in spots:
		for i: int in spot.things.size():
			_set_thing(spot.things[i], spot.feet[i] - chunk * CHUNK)
		for block: Rect2i in spot.blocks:
			var here: Rect2i = block.intersection(Rect2i(chunk * CHUNK, Vector2i(CHUNK, CHUNK)))
			for y: int in range(here.position.y, here.end.y):
				for x: int in range(here.position.x, here.end.x):
					_flags[posmod(y, CHUNK) * CHUNK + posmod(x, CHUNK)] |= SOLID
	return result


# --- what the arena has ------------------------------------------------------------------------------------------

func _read_grounds() -> void:
	var count: int = arena.grounds.size()
	_edges.resize(count * count)
	for i: int in count:
		var ground: GroundData = arena.grounds[i]
		var tiles: PackedInt32Array = _book.grounds[ground.tiles]
		_patterns.append(tiles)
		_rarer.append(floori(tiles.size() / 16.0) - 1)
		_variety.append(roundi(ground.variety * 65536.0) if tiles.size() > 16 else 0)
		_ground_flags.append([0, WET, SOLID][ground.way])
		_has_barriers = _has_barriers or ground.way != GroundData.Way.FREE
		for lower: int in i:
			var exact: StringName = "%s>%s" % [ground.tiles, arena.grounds[lower].tiles]
			_edges[i * count + lower] = _book.edges[exact if _book.edges.has(exact) else ground.tiles]


func _read_growths() -> void:
	for ground: GroundData in arena.grounds:
		var small: Choice = Choice.new()
		var large: Choice = Choice.new()
		for growth: GrowthData in arena.growths:
			if ground in growth.on or (growth.on.is_empty() and ground.way == GroundData.Way.FREE):
				var choice: Choice = large if growth.large else small
				choice.growths.append(growth)
				choice.limits.append(growth.weight + (choice.limits[-1] if choice.limits else 0.0))
		_small.append(small)
		_large.append(large)


func _read_decorations() -> void:
	for ground: GroundData in arena.grounds:
		var limits: PackedInt32Array = []
		var sum: float = 0.0
		for i: int in arena.decorations.size():
			var decoration: DecorationData = arena.decorations[i]
			if not decoration.at_walls and (ground in decoration.on or (decoration.on.is_empty() and ground.way == GroundData.Way.FREE)):
				sum += decoration.share / (decoration.drifts if decoration.drifts > 0.0 else 1.0)
				limits.append_array([mini(roundi(sum * 65536.0), 65535), i])
		_sprinkles.append(limits)
	for i: int in arena.decorations.size():
		var share: float = arena.decorations[i].drifts
		var noise: FastNoiseLite = null
		var limit: int = 0
		if share > 0.0:
			noise = FastNoiseLite.new()
			noise.noise_type = FastNoiseLite.TYPE_SIMPLEX_SMOOTH
			noise.fractal_type = FastNoiseLite.FRACTAL_NONE
			noise.seed = hash(Vector3i(world_seed, i, 71)) & 0x7FFFFFFF
			noise.frequency = 0.7
			var values: PackedByteArray = noise.get_image(48, 48, false, false, false).get_data()
			values.sort()
			limit = values[clampi(roundi(values.size() * (1.0 - share)), 0, values.size() - 1)]
			noise.frequency = 0.09
		_drifts.append(noise)
		_drift_limits.append(limit)
		_drift_values.append(PackedByteArray())


func _wall_number(title: StringName) -> int:
	var number: int = _wall_names.find(title)
	if number < 0:
		number = _walls.size()
		_wall_names.append(title)
		_walls.append(_book.walls[title])
		_fronts.append(floori((_book.walls[title].size() - 80) / 8.0))
		_tips.append(_book.tips.get(title, PackedInt32Array()))
	return number


# --- landmarks ---------------------------------------------------------------------------------------------------

func _stamps_in(area: Rect2i) -> Array[Stamp]:
	var found: Array[Stamp] = []
	var side: float = arena.landmark_square
	for y: int in range(floori(area.position.y / side + 0.5) - 1, floori(area.end.y / side + 0.5) + 2):
		for x: int in range(floori(area.position.x / side + 0.5) - 1, floori(area.end.x / side + 0.5) + 2):
			var stamp: Stamp = _stamp(Vector2i(x, y))
			if stamp and stamp.cells.grow(2).intersects(area):
				found.append(stamp)
	return found


## Every square holds one landmark by chance or nothing.
func _stamp(square: Vector2i) -> Stamp:
	if _stamps.has(square):
		return _stamps[square]
	var stamp: Stamp = null
	if square == Vector2i.ZERO:
		stamp = _first_stamp()
	elif not arena.landmarks.is_empty() and _chance(square.x, square.y, 21) < arena.landmark_share:
		var chosen: LandmarkData = _choose_landmark(square)
		var side: int = arena.landmark_square >> 1 # from here on in plots
		var room: Vector2i = Vector2i(side - 3, side - 3) - Vector2i(chosen.size().x >> 1, chosen.size().y >> 1)
		stamp = Stamp.new(chosen, square * side - Vector2i(side >> 1, side >> 1) + Vector2i(1 + _pick(square.x, square.y, 23, room.x), 1 + _pick(square.x, square.y, 24, room.y)))
	_stamps[square] = stamp
	return stamp


## The landmark near the player at the start, or null. Each world has another one or at least another place for it.
func _first_stamp() -> Stamp:
	var own: bool = arena.start != null and (arena.landmarks.is_empty() or _chance(0, 0, 25) < _OWN_STARTS)
	if _chance(0, 0, 21) < _BARE_STARTS or not (own or arena.landmarks):
		return null
	var landmark: LandmarkData = _turned(arena.start, Vector2i.ZERO) if own else _choose_landmark(Vector2i.ZERO)
	var size: Vector2i = Vector2i(landmark.size().x >> 1, landmark.size().y >> 1)
	var most: int = (arena.landmark_square >> 2) - 2 # so far the square reaches from the middle
	for attempt: int in _START_ATTEMPTS:
		var inside: Vector2i = Vector2i((size.x >> 1) + _pick(attempt, 0, 26, 7) - 3, size.y - _pick(attempt, 0, 27, 4)) # where the player stands in it
		var corner: Vector2i = (_FIRST_PLOT - inside).clamp(Vector2i(-most, -most), Vector2i(most, most) - size)
		var stamp: Stamp = Stamp.new(landmark, corner)
		if _leaves_room(stamp):
			return stamp
	return null


func _choose_landmark(square: Vector2i) -> LandmarkData:
	var weights: float = 0.0
	for landmark: LandmarkData in arena.landmarks:
		weights += landmark.weight
	var luck: float = _chance(square.x, square.y, 22) * weights
	for landmark: LandmarkData in arena.landmarks:
		luck -= landmark.weight
		if luck < 0.0:
			return _turned(landmark, square)
	return _turned(arena.landmarks[-1], square)


## Every second landmark is mirrored.
func _turned(landmark: LandmarkData, square: Vector2i) -> LandmarkData:
	if _chance(square.x, square.y, 28) < 0.5:
		return landmark
	if not _mirrored.has(landmark):
		_mirrored[landmark] = landmark.mirrored(_book)
	return _mirrored[landmark]


## Whether nothing of the landmark is in the way of the player at the start.
func _leaves_room(stamp: Stamp) -> bool:
	var landmark: LandmarkData = stamp.landmark
	for y: int in landmark.floor_plan.size():
		for x: int in landmark.floor_plan[y].length():
			var letter: String = landmark.floor_plan[y][x]
			var solid: bool = landmark.wall_signs.has(letter) or landmark.floor_signs.has(letter) and landmark.floor_signs[letter].way != GroundData.Way.FREE
			if solid and _FIRST_CELLS.intersects(Rect2i(stamp.cells.position + Vector2i(x, y) * 2, Vector2i(2, 2))):
				return false
	for y: int in landmark.thing_plan.size():
		for x: int in landmark.thing_plan[y].length():
			if not landmark.thing_signs.has(landmark.thing_plan[y][x]):
				continue
			var thing: PackedInt32Array = _book.things[landmark.thing_signs[landmark.thing_plan[y][x]]]
			for i: int in thing[0] * thing[1]:
				if thing[4 + (thing[0] * thing[2] + i) * 2] & SOLID and _FIRST_CELLS.has_point(stamp.cells.position + Vector2i(x + i % thing[0], y + floori(float(i) / thing[0]))):
					return false
	return true


func _keep(stamp: Stamp) -> void:
	var around: Rect2i = _plan.inside(stamp.plots.grow(1))
	var inside: Rect2i = _plan.inside(stamp.plots)
	var floor_plan: PackedStringArray = stamp.landmark.floor_plan
	for y: int in range(around.position.y, around.end.y):
		for x: int in range(around.position.x, around.end.x):
			var at: Vector2i = Vector2i(x, y) + _plan.corner - stamp.plots.position
			var own: bool = inside.has_point(Vector2i(x, y)) and (floor_plan.is_empty() or floor_plan[at.y][at.x] != ".")
			_plan.kept[y * _WIDTH + x] = GroundPlan.Kept.INSIDE if own else GroundPlan.Kept.AROUND


func _lay_floor(stamp: Stamp) -> void:
	var landmark: LandmarkData = stamp.landmark
	if landmark.floor_plan.is_empty():
		return
	var first: Vector2i = stamp.plots.position - _plan.corner
	var area: Rect2i = _plan.inside(stamp.plots)
	for y: int in range(area.position.y, area.end.y):
		var row: String = landmark.floor_plan[y - first.y]
		for x: int in range(area.position.x, area.end.x):
			var letter: String = row[x - first.x]
			if landmark.wall_signs.has(letter):
				_plan.wall[y * _WIDTH + x] = _wall_number(landmark.wall_signs[letter])
			if landmark.floor_signs.has(letter):
				_plan.ground[y * _WIDTH + x] = arena.grounds.find(landmark.floor_signs[letter])


func _lay_spot(spot: ChunkLayout.Spot) -> void:
	var first: Vector2i = Vector2i(spot.cells.position.x >> 1, spot.cells.position.y >> 1)
	var side: int = spot.cells.size.x >> 1
	var area: Rect2i = _plan.inside(Rect2i(first, Vector2i(side, side)))
	first -= _plan.corner
	for y: int in range(area.position.y, area.end.y):
		for x: int in range(area.position.x, area.end.x):
			var plot: int = (y - first.y) * side + x - first.x
			_plan.ground[y * _WIDTH + x] = spot.floors[plot]
			if spot.walls.has(plot):
				_plan.wall[y * _WIDTH + x] = _wall_number(spot.walls[plot])


func _set_things(stamp: Stamp, chunk: Vector2i) -> void:
	var first: Vector2i = stamp.cells.position - chunk * CHUNK
	var plan: PackedStringArray = stamp.landmark.thing_plan
	for y: int in range(maxi(0, -4 - first.y), mini(plan.size(), CHUNK + _TALLEST - first.y)):
		var row: String = plan[y]
		for x: int in range(maxi(0, -8 - first.x), mini(row.length(), CHUNK - first.x)):
			if row[x] != ".":
				_set_thing(_book.things[stamp.landmark.thing_signs[row[x]]], first + Vector2i(x, y))


# --- ground ------------------------------------------------------------------------------------------------------

func _fill_plot(chunk: Vector2i, x: int, y: int) -> void:
	var ground: PackedByteArray = _plan.ground
	var wall: PackedByteArray = _plan.wall
	var i: int = (y + _MARGIN) * _WIDTH + x + _MARGIN
	var g: int = ground[i]
	var flat: bool = (ground[i - 1] == g and ground[i + 1] == g and ground[i - _WIDTH] == g and ground[i + _WIDTH] == g
			and ground[i - _WIDTH - 1] == g and ground[i - _WIDTH + 1] == g and ground[i + _WIDTH - 1] == g and ground[i + _WIDTH + 1] == g)
	var walled: bool = (wall[i] | wall[i - 1] | wall[i + 1] | wall[i - _WIDTH] | wall[i + _WIDTH]
			| wall[i - _WIDTH - 1] | wall[i - _WIDTH + 1] | wall[i + _WIDTH - 1] | wall[i + _WIDTH + 1]) != 0
	var open: bool = _plan.kept[i] != GroundPlan.Kept.INSIDE and wall[i] == 0
	var flags: int = SOLID if wall[i] != 0 else _ground_flags[g]
	var pattern: PackedInt32Array = _patterns[g]
	var variety: int = _variety[g]
	var sprinkles: PackedInt32Array = _sprinkles[g]
	for cy: int in 2:
		for cx: int in 2:
			var row: int = y * 2 + cy
			var column: int = x * 2 + cx
			var k: int = row * CHUNK + column
			var n: int = (row & 3) * 4 + (column & 3)
			_flags[k] = flags
			if open and not walled:
				_room[k] = 2 if flat else 1
			if flat:
				var luck: int = hash(Vector3i(chunk.x * CHUNK + column, chunk.y * CHUNK + row, world_seed))
				_cells[k] = pattern[n + 16 * (1 + (luck >> 20) % _rarer[g])] if luck & 0xFFFF < variety else pattern[n]
				if open and sprinkles and (luck >> 14) & 0xFFFF < sprinkles[-2]:
					_sprinkle(k, (luck >> 14) & 0xFFFF, sprinkles, luck)
			else:
				_blend(k, i, n, cx * 2 - 1, (cy * 2 - 1) * _WIDTH)
			if walled:
				_raise_wall(k, i, n, cx * 2 - 1, cy)


## Where grounds meet: the lowest one is drawn whole, each higher one with its edge on top. A cell only looks at the
## three plots around the corner it lies at. The numbers of the states are explained in TileBook.
func _blend(k: int, i: int, n: int, side: int, up: int) -> void:
	var ground: PackedByteArray = _plan.ground
	var count: int = arena.grounds.size()
	var here: int = ground[i]
	var beside: int = ground[i + side]
	var above: int = ground[i + up]
	var across: int = ground[i + side + up]
	var lower: int = mini(mini(here, beside), mini(above, across))
	var first: int = 0
	var second: int = 0
	_cells[k] = _patterns[lower][n]
	for upper: int in range(lower + 1, maxi(here, mini(across, mini(beside, above))) + 1):
		if upper != here and upper != beside and upper != above and upper != across:
			continue
		var state: int = 3
		if here < upper:
			state = 6
		elif beside < upper:
			state = 0 if above < upper else 2 if across < upper else 5
		elif above < upper:
			state = 1 if across < upper else 4
		var tile: int = _edges[upper * count + lower][state * 16 + n]
		if second != 0: # four grounds meet: the lowest edge is left out
			first = second
			second = tile
		elif first != 0:
			second = tile
		else:
			first = tile
		lower = upper
	_cells[k] |= first << 16
	_cells[k + _THING] = second


## A piece of a wall, or what belongs to a wall next to this place.
func _raise_wall(k: int, i: int, n: int, side: int, cy: int) -> void:
	var wall: PackedByteArray = _plan.wall
	var here: int = wall[i]
	if here == 0:
		if cy == 1 and _tips[wall[i + _WIDTH]]:
			_cells[k + _ABOVE] = _tips[wall[i + _WIDTH]][n & 3]
		elif cy == 0 and wall[i - _WIDTH] != 0:
			_feet.append(k)
		return
	var tiles: PackedInt32Array = _walls[here]
	var row: int = cy + _fronts[here] - 2 if wall[i + _WIDTH] == 0 else -1
	var up: int = (cy * 2 - 1) * _WIDTH
	var tile: int = 0
	if row >= 0:
		var piece: int = 4 + (n & 3)
		if wall[i + side] == 0:
			piece = 0 if side < 0 else 1
		elif wall[i + side + _WIDTH] != 0: # the neighbour goes on downwards
			piece = 2 if side < 0 else 3
		tile = tiles[80 + row * 8 + piece]
	elif wall[i + side] == 0:
		tile = tiles[(16 if wall[i + up] == 0 else 48) + n]
	elif wall[i + up] == 0:
		tile = tiles[32 + n]
	else:
		tile = tiles[(64 if wall[i + side + up] == 0 else 0) + n]
	_cells[k + _THING] = _cells[k + _THING] & 0xFFFF | tile << 16


# --- things ------------------------------------------------------------------------------------------------------

func _sprinkle(k: int, luck: int, sprinkles: PackedInt32Array, more_luck: int) -> void:
	for j: int in range(0, sprinkles.size(), 2):
		if luck >= sprinkles[j]:
			continue
		var number: int = sprinkles[j + 1]
		if not _drifts[number] or _drift_values[number][k] > _drift_limits[number]:
			var things: Array[StringName] = arena.decorations[number].things
			_set_thing(_book.things[things[(more_luck >> 5) % things.size()]], Vector2i(k & 15, k >> 4))
		return


func _decorate_walls(chunk: Vector2i) -> void:
	for k: int in _feet:
		if _flags[k] != 0 or _cells[k + _THING] >> 16 != 0:
			continue
		var ground: int = _plan.ground[((k >> 5) + _MARGIN) * _WIDTH + ((k & 15) >> 1) + _MARGIN]
		var cell: Vector2i = chunk * CHUNK + Vector2i(k & 15, k >> 4)
		for i: int in arena.decorations.size():
			var decoration: DecorationData = arena.decorations[i]
			if decoration.at_walls and (decoration.on.is_empty() or arena.grounds[ground] in decoration.on) and _chance(cell.x, cell.y, 80 + i) < decoration.share:
				_set_thing(_book.things[decoration.things[_pick(cell.x, cell.y, 90 + i, decoration.things.size())]], Vector2i(k & 15, k >> 4))
				break


func _grow(chunk: Vector2i) -> void:
	if _chance(chunk.x, chunk.y, 51) < arena.large_share and _plant(chunk, Vector2i.ZERO, CHUNK, _large):
		return
	for y: int in 2:
		for x: int in 2:
			var square: Vector2i = chunk * 2 + Vector2i(x, y)
			if _chance(square.x, square.y, 52) < arena.growth_share:
				_plant(square, Vector2i(x, y) * 8, 8, _small)


## Puts one growth somewhere into a square. One cell stays free on every side, two between neighbours.
func _plant(square: Vector2i, corner: Vector2i, side: int, choices: Array[Choice]) -> bool:
	var middle: Vector2i = corner + Vector2i(side >> 1, side >> 1)
	var choice: Choice = choices[_plan.ground[((middle.y >> 1) + _MARGIN) * _WIDTH + (middle.x >> 1) + _MARGIN]]
	if choice.growths.is_empty():
		return false
	var growth: GrowthData = choice.growths[choice.limits.bsearch(_chance(square.x, square.y, 53) * choice.limits[-1])]
	var count: int = growth.least + _pick(square.x, square.y, 54, growth.most - growth.least + 1)
	var places: Array = [Vector2i.ZERO]
	match growth.form:
		GrowthData.Form.GROUP:
			var groups: Array = _GROUPS[clampi(count, 1, _GROUPS.size()) - 1]
			places = groups[_pick(square.x, square.y, 55, groups.size())]
		GrowthData.Form.ROW:
			places = range(count).map(func(i: int) -> Vector2i: return Vector2i(i, 0))
		GrowthData.Form.COLUMN:
			places = range(count).map(func(i: int) -> Vector2i: return Vector2i(0, i))
		GrowthData.Form.FIELD:
			var rows: int = growth.least + _pick(square.x, square.y, 55, growth.most - growth.least + 1)
			places = range(count * rows).map(func(i: int) -> Vector2i: return Vector2i(i % count, floori(float(i) / count)))
	var first: PackedInt32Array = _book.things[growth.things[0]]
	var step: Vector2i = Vector2i(first[0], first[1]) + growth.gap
	var size: Vector2i = Vector2i(first[0], first[1] + first[2])
	var extent: Vector2i = Vector2i.ZERO
	places = places.filter(func(place: Vector2i) -> bool: return place.x * step.x + size.x <= side - 2 and place.y * step.y + size.y <= side - 2)
	var things: Array[PackedInt32Array] = []
	for place: Vector2i in places:
		extent = extent.max(place * step + size)
		things.append(_book.things[growth.things[_pick(square.x * 8 + place.x, square.y * 8 + place.y, 58, growth.things.size())]])
	var best: int = 0
	var best_at: Vector2i
	for attempt: int in _ATTEMPTS:
		var at: Vector2i = corner + Vector2i(1, 1 + first[2]) + Vector2i(_pick(square.x, square.y, 60 + attempt, side - 1 - extent.x), _pick(square.x, square.y, 70 + attempt, side - 1 - extent.y))
		var fitting: int = 0
		for i: int in places.size():
			if _has_room(things[i], at + (places[i] as Vector2i) * step, square * side - corner):
				fitting += 1
		if fitting > best:
			best = fitting
			best_at = at
		if best == places.size():
			break
	for i: int in places.size() if best > 0 else 0:
		var foot: Vector2i = best_at + (places[i] as Vector2i) * step
		if _has_room(things[i], foot, square * side - corner):
			_set_thing(things[i], foot)
	return true


## Whether a thing can stand there, and nothing solid right at the start.
func _has_room(thing: PackedInt32Array, foot: Vector2i, chunk_cell: Vector2i) -> bool:
	var j: int = 4 + thing[0] * thing[2] * 2
	for y: int in range(foot.y, foot.y + thing[1]):
		for x: int in range(foot.x, foot.x + thing[0]):
			if _room[y * CHUNK + x] < (2 if thing[j] & SOLID else 1):
				return false
			j += 2
	var from_start: Vector2i = (chunk_cell + foot + Vector2i(0, -3)).abs()
	return maxi(from_start.x, from_start.y) >= _START


## `foot`: upper left cell of the footprint. Parts outside of the chunk are left out.
func _set_thing(thing: PackedInt32Array, foot: Vector2i) -> void:
	var j: int = 3
	for y: int in range(foot.y - thing[2], foot.y + thing[1]):
		for x: int in range(foot.x, foot.x + thing[0]):
			if x >= 0 and y >= 0 and x < CHUNK and y < CHUNK:
				var k: int = y * CHUNK + x
				var tile: int = thing[j]
				if tile & 0xFFFF:
					_cells[k + _THING] = _cells[k + _THING] & 0xFFFF | (tile & 0xFFFF) << 16
				if tile >> 16:
					_cells[k + _ABOVE] = tile >> 16
				_flags[k] |= thing[j + 1]
			j += 2


# --- chance ------------------------------------------------------------------------------------------------------

## The same number between 0 and 1 for the same place, always.
func _chance(x: int, y: int, salt: int) -> float:
	return (hash(Vector4i(x, y, salt, world_seed)) & 0xFFFFFF) / 16777216.0


func _pick(x: int, y: int, salt: int, count: int) -> int:
	return floori(_chance(x, y, salt) * maxi(1, count))
