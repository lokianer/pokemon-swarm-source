class_name LayerPainter
extends RefCounted
## Paints one layer of an arena into a plan. The same place always gets the same paint, whatever piece is asked for.

const _APART: int = 2 # plots between solid layers, so that nobody has to squeeze through
const _NARROWEST: float = 0.5 # a quarter of the plots that a band needs at least
const _BREAKS: float = 22.0 # plots from one gap in a band to the next, more or less

var _layer: LayerData
var _ground: int = 0
var _wall: int = 0
var _solid: bool = false
var _allowed: PackedByteArray = [] # for each ground: may be painted over
var _others: Array[LayerPainter] = [] # walls that were there before
var _seed: int
var _salt: int
var _square: int # plots from one place to the next
var _least: Vector2i # in plots
var _most: Vector2i
var _noise: FastNoiseLite
var _limit: int = 0 # noise above that is painted
var _soft: int = 0 # so close to the limit the neighbours count
var _breaks: FastNoiseLite # where a band runs out, below _break_limit there is nothing of it
var _break_limit: int = 0
var _parts: Dictionary[Vector2i, Array] = {} # rectangles that belong to a place


## `wall` is the number of the wall in the plan or zero, `walls` the painters of earlier walls.
func _init(layer: LayerData, number: int, arena: ArenaData, wall: int, walls: Array[LayerPainter], world_seed: int) -> void:
	_layer = layer
	_ground = maxi(0, arena.grounds.find(layer.ground))
	_wall = wall
	_others = walls
	_solid = wall > 0 or arena.grounds[_ground].way != GroundData.Way.FREE
	_seed = world_seed
	_salt = hash(layer.field) if layer.field else number + 1
	_square = maxi(2, layer.spacing >> 1)
	_least = Vector2i(maxi(1, layer.least.x >> 1), maxi(1, layer.least.y >> 1))
	_most = Vector2i(maxi(_least.x, layer.most.x >> 1), maxi(_least.y, layer.most.y >> 1))
	for ground: GroundData in arena.grounds:
		_allowed.append(1 if layer.on.is_empty() or ground in layer.on else 0)
	if layer.shape <= LayerData.Shape.LINES:
		_prepare_noise()


## Whether one of the rectangles of this layer comes into another one.
func touches(rect: Rect2i) -> bool:
	if _layer.shape <= LayerData.Shape.LINES:
		return false
	var last: Vector2i = _place_of(rect.end) + Vector2i.ONE
	for y: int in range(_place_of(rect.position).y - 1, last.y + 1):
		for x: int in range(_place_of(rect.position).x - 1, last.x + 1):
			for part: Rect2i in _parts_of(Vector2i(x, y)):
				if part.intersects(rect):
					return true
	return false


func paint(plan: GroundPlan) -> void:
	match _layer.shape:
		LayerData.Shape.PATCHES:
			_paint_patches(plan)
		LayerData.Shape.BANDS:
			_paint_bands(plan)
		LayerData.Shape.LINES:
			_paint_lines(plan)
		_:
			_paint_parts(plan)


# --- from noise --------------------------------------------------------------------------------------------------

func _prepare_noise() -> void:
	_noise = FastNoiseLite.new()
	_noise.noise_type = FastNoiseLite.TYPE_SIMPLEX_SMOOTH
	_noise.fractal_type = FastNoiseLite.FRACTAL_NONE
	_noise.seed = hash(Vector2i(_seed, _salt)) & 0x7FFFFFFF
	if _layer.shape == LayerData.Shape.PATCHES:
		_limit = _limit_for(_noise, 1.0 - clampf(_layer.share * lerpf(0.75, 1.25, _chance(0, 0, 1)), 0.0, 1.0)) # every world is a bit different
	_noise.frequency = 1.0 / _square
	if _layer.shape != LayerData.Shape.PATCHES:
		var by: float = 0.0 if _layer.shape == LayerData.Shape.LINES else _square * 0.5 # paths lead through the start, bands pass by
		_limit = clampi(roundi((_noise.get_noise_2d(by, by) * 0.5 + 0.5) * 255.0), 60, 195)
	_soft = clampi(floori(700.0 / _square), 16, 70)
	if _layer.shape == LayerData.Shape.BANDS and _layer.bend > 0.0:
		_breaks = _noise.duplicate()
		_breaks.seed = hash(Vector3i(_seed, _salt, 3)) & 0x7FFFFFFF
		_break_limit = _limit_for(_breaks, _layer.bend)
		_breaks.frequency = 1.0 / _BREAKS


## The value that the noise stays below in this share of the world.
func _limit_for(noise: FastNoiseLite, share: float) -> int:
	noise.frequency = 0.7 # far apart, so that every value comes as often as in the whole world
	var values: PackedByteArray = noise.get_image(64, 64, false, false, false).get_data()
	values.sort()
	return values[clampi(roundi(values.size() * share), 0, values.size() - 1)]


func _values(plan: GroundPlan) -> PackedByteArray:
	_noise.offset = Vector3(plan.corner.x, plan.corner.y, 0.0)
	return _noise.get_image(plan.width, plan.width, false, false, false).get_data()


## Everything above the limit. What would be only one plot wide falls away, gaps of one plot are closed.
func _paint_patches(plan: GroundPlan) -> void:
	var v: PackedByteArray = _values(plan)
	var w: int = plan.width
	for y: int in range(1, w - 1):
		for i: int in range(y * w + 1, y * w + w - 1):
			var here: int = v[i]
			if here < _limit - _soft:
				continue
			if here < _limit + _soft:
				var above: bool = here > _limit
				var up: bool = v[i - w] > _limit == above
				var down: bool = v[i + w] > _limit == above
				var left: bool = v[i - 1] > _limit == above
				var right: bool = v[i + 1] > _limit == above
				var broad: bool = (up and left and v[i - w - 1] > _limit == above or up and right and v[i - w + 1] > _limit == above
						or down and left and v[i + w - 1] > _limit == above or down and right and v[i + w + 1] > _limit == above)
				if broad != above:
					continue
			_put(plan, i % w, y)


## Strips along the line where the noise has a certain value. A band that breaks off gets narrower towards its end.
func _paint_bands(plan: GroundPlan) -> void:
	var v: PackedByteArray = _values(plan)
	var gaps: PackedByteArray = []
	if _breaks:
		_breaks.offset = _noise.offset
		gaps = _breaks.get_image(plan.width, plan.width, false, false, false).get_data()
	var w: int = plan.width
	var reach: float = lerpf(_least.x, _most.x, _chance(0, 0, 2)) * 0.25
	for y: int in range(1, w - 1):
		for i: int in range(y * w + 1, y * w + w - 1):
			var across: int = absi(v[i + 1] - v[i - 1])
			var along: int = absi(v[i + w] - v[i - w])
			var here: float = reach
			if _breaks:
				here = minf(reach, (gaps[i] - _break_limit) * 0.04)
				if here < _NARROWEST:
					continue
			if absi(v[i] - _limit) < (maxi(across, along) + 0.5 * mini(across, along)) * here:
				_put(plan, i % w, y)


func _paint_lines(plan: GroundPlan) -> void:
	var v: PackedByteArray = _values(plan)
	var w: int = plan.width
	var line: PackedByteArray = []
	line.resize(w * w)
	for y: int in w - 1:
		for i: int in range(y * w, y * w + w - 1):
			var side: bool = v[i] > _limit
			if v[i + 1] > _limit != side or v[i + w] > _limit != side:
				line[i] = 1
	for y: int in range(1, w - 1):
		for i: int in range(y * w + 1, y * w + w - 1):
			if line[i] == 1 or line[i - 1] + line[i - w] >= (2 if _least.x < 2 else 1) or (_least.x > 1 and line[i - w - 1] == 1):
				_put(plan, i % w, y)


# --- from rectangles ---------------------------------------------------------------------------------------------

func _paint_parts(plan: GroundPlan) -> void:
	var first: Vector2i = _place_of(plan.corner) - Vector2i.ONE
	var last: Vector2i = _place_of(plan.corner + Vector2i(plan.width, plan.width)) + Vector2i.ONE
	for y: int in range(first.y, last.y + 1):
		for x: int in range(first.x, last.x + 1):
			for part: Rect2i in _parts_of(Vector2i(x, y)):
				var area: Rect2i = plan.inside(part)
				for py: int in range(area.position.y, area.end.y):
					for px: int in range(area.position.x, area.end.x):
						_put(plan, px, py)


func _place_of(plot: Vector2i) -> Vector2i:
	return Vector2i(floori(float(plot.x) / _square), floori(float(plot.y) / _square))


func _parts_of(place: Vector2i) -> Array[Rect2i]:
	if _parts.has(place):
		return _parts[place]
	var parts: Array[Rect2i] = []
	var used: bool = _chance(place.x, place.y, 3) < _layer.share
	match _layer.shape:
		LayerData.Shape.WALLS:
			if used and posmod(place.x + place.y, 2) == 0: # so every room has two walls at most
				_add_wall(place, parts)
		LayerData.Shape.MOUNDS:
			if used:
				_add_mound(place, parts)
		LayerData.Shape.ROOMS:
			if used:
				var size: Vector2i = _size(place).min(Vector2i(_square, _square))
				parts.append(Rect2i(place * _square + Vector2i((_square - size.x + 1) >> 1, (_square - size.y + 1) >> 1), size))
		LayerData.Shape.STREETS:
			var wide: int = _least.x
			if used:
				parts.append(Rect2i(place * _square, Vector2i(wide, _square + wide)))
			if _chance(place.x, place.y, 4) < _layer.share:
				parts.append(Rect2i(place * _square, Vector2i(_square + wide, wide)))
		LayerData.Shape.ISLANDS:
			if used or place == Vector2i.ZERO:
				_add_island(place, parts)
		LayerData.Shape.BRIDGES:
			if used:
				_add_bridge(_middle(place), _middle(place + Vector2i.RIGHT), true, parts)
			if _chance(place.x, place.y, 4) < _layer.share:
				_add_bridge(_middle(place), _middle(place + Vector2i.DOWN), false, parts)
	_parts[place] = parts
	return parts


## Walls start at every second crossing of a net and lead towards one of the next crossings. least.y is the thickness
## of a wall that runs up and down, most.y of one that runs sideways.
func _add_wall(place: Vector2i, parts: Array[Rect2i]) -> void:
	var from: Vector2i = place * _square
	var length: int = mini(_least.x + _pick(place, 5, _most.x - _least.x + 1), _square + 1)
	var way: int = _pick(place, 6, 4)
	var pieces: int = 1
	if _layer.bend > 0.0 and length >= 6 and _chance(place.x, place.y, 7) < _layer.bend:
		pieces = 2 if length < 9 else 3
	var shift: int = 0
	var done: int = 0
	for piece: int in pieces:
		var start: int = maxi(0, done - 1) # one plot over the last piece, so that they hold together
		done += floori(float(length - done) / (pieces - piece))
		if way < 2: # to the right, to the left
			parts.append(Rect2i(from.x + (start if way == 0 else _least.y - done), from.y + shift, done - start, _most.y))
		else: # down, up
			parts.append(Rect2i(from.x + shift, from.y + (start if way == 2 else _most.y - done), _least.y, done - start))
		shift += 1 if _pick(place, 8 + piece, 2) == 0 else -1


func _add_mound(place: Vector2i, parts: Array[Rect2i]) -> void:
	var size: Vector2i = _size(place).min(Vector2i(_square - 2, _square - 2))
	var at: Vector2i = place * _square + Vector2i(1 + _pick(place, 5, _square - 1 - size.x), 1 + _pick(place, 6, _square - 1 - size.y))
	for other: LayerPainter in _others:
		if other.touches(Rect2i(at, size).grow(_APART)):
			return
	if size.x < 3 or size.y < 3 or _chance(place.x, place.y, 7) >= _layer.bend:
		parts.append(Rect2i(at, size))
		return
	var cut: Vector2i = Vector2i(1 + _pick(place, 8, size.x - 2), 1 + _pick(place, 9, size.y - 2)) # the missing corner
	var right: bool = _pick(place, 10, 2) == 1
	var below: bool = _pick(place, 11, 2) == 1
	parts.append(Rect2i(at.x, at.y + (0 if below else cut.y), size.x, size.y - cut.y))
	parts.append(Rect2i(at.x + (0 if right else cut.x), at.y, size.x - cut.x, size.y))


func _add_island(place: Vector2i, parts: Array[Rect2i]) -> void:
	var middle: Vector2i = _middle(place)
	var size: Vector2 = Vector2(_size(place)) * 0.5
	var turns: Vector3 = Vector3(_chance(place.x, place.y, 8), _chance(place.x, place.y, 9), _chance(place.x, place.y, 10)) * TAU
	var most: Vector2i = Vector2i((size * (1.0 + _layer.bend * 0.6)).ceil())
	for y: int in range(-most.y, most.y + 1):
		var from: int = 0
		var length: int = 0
		for x: int in range(-most.x, most.x + 1):
			var at: Vector2 = Vector2(x + 0.5, y + 0.5) / size
			var angle: float = at.angle()
			var edge: float = 1.0 + _layer.bend * (0.3 * sin(angle * 2.0 + turns.x) + 0.2 * sin(angle * 3.0 + turns.y) + 0.1 * sin(angle * 5.0 + turns.z))
			if at.length() < edge:
				if length == 0:
					from = x
				length = x - from + 1
		if length > 1:
			parts.append(Rect2i(middle.x + from, middle.y + y, length, 1))


## First along one side, then along the other.
func _add_bridge(from: Vector2i, to: Vector2i, sideways: bool, parts: Array[Rect2i]) -> void:
	var wide: Vector2i = Vector2i(_least.x, _least.x)
	var bow: Vector2i = Vector2i(to.x, from.y) if sideways else Vector2i(from.x, to.y)
	for way: Array in [[from, bow], [bow, to]]:
		var a: Vector2i = way[0]
		var b: Vector2i = way[1]
		parts.append(Rect2i(a.min(b), (a - b).abs() + wide))


## Middle of the island that belongs to a place.
func _middle(place: Vector2i) -> Vector2i:
	if place == Vector2i.ZERO:
		return Vector2i.ZERO
	var free: int = maxi(1, _square >> 1)
	return place * _square + Vector2i(_pick(place, 12, free), _pick(place, 13, free)) - Vector2i(free >> 1, free >> 1)


func _size(place: Vector2i) -> Vector2i:
	return _least + Vector2i(_pick(place, 14, _most.x - _least.x + 1), _pick(place, 15, _most.y - _least.y + 1))


# --- one plot ----------------------------------------------------------------------------------------------------

func _put(plan: GroundPlan, x: int, y: int) -> void:
	var i: int = y * plan.width + x
	if _allowed[plan.ground[i]] == 0 or plan.kept[i] == GroundPlan.Kept.INSIDE:
		return
	if _solid:
		if plan.kept[i] != 0 or plan.wall[i] != 0 or plan.is_start(x, y):
			return
		if _wall == 0 and plan.is_wall_near(x, y, _APART):
			return
	if _wall > 0:
		plan.wall[i] = _wall
	elif plan.wall[i] == 0 or not _solid:
		plan.ground[i] = _ground


## The same number between 0 and 1 for the same place, always.
func _chance(x: int, y: int, salt: int) -> float:
	return (hash(Vector4i(x, y, _salt + salt * 7919, _seed)) & 0xFFFFFF) / 16777216.0


func _pick(place: Vector2i, salt: int, count: int) -> int:
	return floori(_chance(place.x, place.y, salt) * maxi(1, count))
