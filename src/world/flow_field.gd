class_name FlowField
extends RefCounted
## Shows enemies the way around trees and ponds: distances to the player, spread out cell by cell. From their cell they walk
## straight to the furthest place on that way that they can see.
## The work is split over several calls, until then the last finished field counts.

const _CHUNKS: int = 3 # per side, the player is in the middle one
const _WIDTH: int = _CHUNKS * WorldGenerator.CHUNK + 2 # with a blocked rim
const _PER_CALL: int = 700 # cells
const _LOOKS: int = 24 # cells from which somebody looks around in one call
const _FURTHEST: int = 24 # cells
const _BODY: Vector2 = Vector2(0.36, 0.3) # half of it with a little room, in cells

var _origin: Vector2i # cell in the top left, inside the rim
var _start: int = 0 # where the player is
var _distance: PackedInt32Array = []
var _targets: PackedInt32Array = [] # where to go from each cell, 0: nobody has looked yet
var _looks_left: int = 0
var _blocked_by: int

var _next_origin: Vector2i
var _next_center: Vector2i = Vector2i.MAX
var _next_distance: PackedInt32Array = []
var _blocked: PackedByteArray = []
var _queue: PackedInt32Array = []
var _head: int = 0
var _tail: int = 0


## `blocked_by`: what those cannot cross who ask for the way.
func _init(blocked_by: int) -> void:
	_blocked_by = blocked_by


func update(player: Vector2, world: World) -> void:
	var cell: Vector2i = Vector2i((player / World.CELL).floor())
	if _head >= _tail and cell != _next_center:
		_begin(cell, world)
	_spread(_PER_CALL)
	_looks_left = _LOOKS


## Whether a body from corner to corner touches nothing that blocks it. False also if this place is not known here.
func is_open(first: Vector2, last: Vector2, blocked_by: int) -> bool:
	var left: int = floori(first.x * 0.0625) - _next_origin.x
	var top: int = floori(first.y * 0.0625) - _next_origin.y
	var right: int = floori(last.x * 0.0625) - _next_origin.x
	var bottom: int = floori(last.y * 0.0625) - _next_origin.y
	if left < 0 or top < 0 or right >= _WIDTH - 2 or bottom >= _WIDTH - 2 or _blocked.is_empty():
		return false
	var row: int = (top + 1) * _WIDTH + 1
	if _blocked[row + left] & blocked_by or (right != left and _blocked[row + right] & blocked_by):
		return false
	if bottom == top:
		return true
	row += _WIDTH
	return not (_blocked[row + left] & blocked_by or (right != left and _blocked[row + right] & blocked_by))


## Whether nobody can walk from there to the player: an island or a closed yard. False if this place is not known here.
func is_cut_off(point: Vector2) -> bool:
	var at: Vector2i = Vector2i(floori(point.x * 0.0625), floori(point.y * 0.0625)) - _origin
	if at.x < 0 or at.y < 0 or at.x >= _WIDTH - 2 or at.y >= _WIDTH - 2 or _distance.is_empty():
		return false
	return _distance[(at.y + 1) * _WIDTH + at.x + 1] < 0


## Unit vector to walk along from a point. Zero: nothing known or nothing in the way, go straight.
func direction(point: Vector2) -> Vector2:
	var at: Vector2i = Vector2i(floori(point.x * 0.0625), floori(point.y * 0.0625)) - _origin
	if at.x < 0 or at.y < 0 or at.x >= _WIDTH - 2 or at.y >= _WIDTH - 2 or _distance.is_empty():
		return Vector2.ZERO
	var i: int = (at.y + 1) * _WIDTH + at.x + 1
	if _distance[i] <= 0:
		return Vector2.ZERO
	var target: int = _targets[i]
	if target == 0:
		if _looks_left <= 0: # the others look around in the next moments and go from cell to cell until then
			return (_middle_of(_next(i)) - point).normalized()
		_looks_left -= 1
		target = _look_from(i)
		_targets[i] = target
	if _distance[target] == 0:
		return Vector2.ZERO
	return (_middle_of(target) - point).normalized()


## The furthest cell on the way to the player that can be reached in a straight line.
func _look_from(i: int) -> int:
	if _is_straight(i, _start):
		return _start
	var best: int = _next(i)
	var cell: int = best
	for step: int in _FURTHEST:
		cell = _next(cell)
		if not _is_straight(i, cell):
			break
		best = cell
	return best


## The neighbour that is one step closer. Of two it takes the one on the longer side, so that the way stays close to a straight line.
func _next(i: int) -> int:
	var here: int = _distance[i]
	if here <= 0:
		return i
	var x: int = _start % _WIDTH - i % _WIDTH
	var y: int = floori(_start / float(_WIDTH)) - floori(i / float(_WIDTH))
	var beside: int = 1 if x > 0 else -1
	var below: int = _WIDTH if y > 0 else -_WIDTH
	for step: int in ([beside, below, -below, -beside] if absi(x) > absi(y) else [below, beside, -beside, -below]) as Array[int]:
		if _distance[i + step] == here - 1:
			return i + step
	return i


## Whether a body can walk from the middle of one cell to that of the other without touching anything.
func _is_straight(from: int, to: int) -> bool:
	var x: float = from % _WIDTH + 0.5
	var y: float = floorf(from / float(_WIDTH)) + 0.5
	var far: Vector2 = Vector2(to % _WIDTH + 0.5 - x, floorf(to / float(_WIDTH)) + 0.5 - y)
	var count: int = ceili(maxf(absf(far.x), absf(far.y)) * 2.0)
	for k: int in range(1, count):
		var right: float = x + far.x * k / count
		var down: float = y + far.y * k / count
		var upper: int = int(down - _BODY.y) * _WIDTH
		var lower: int = int(down + _BODY.y) * _WIDTH
		var left: int = int(right - _BODY.x)
		var other: int = int(right + _BODY.x)
		if _distance[upper + left] < 0 or _distance[lower + other] < 0 or _distance[upper + other] < 0 or _distance[lower + left] < 0:
			return false
	return true


func _middle_of(i: int) -> Vector2:
	return Vector2((_origin.x + i % _WIDTH - 1) * 16.0 + 8.0, (_origin.y + floori(i / float(_WIDTH)) - 1) * 16.0 + 8.0)


func _begin(cell: Vector2i, world: World) -> void:
	_next_center = cell
	var first: Vector2i = WorldGenerator.chunk_of(cell) - Vector2i.ONE
	_next_origin = first * WorldGenerator.CHUNK
	_blocked = PackedByteArray()
	var rim: PackedByteArray = []
	rim.resize(_WIDTH)
	rim.fill(WorldGenerator.SOLID)
	var unknown: PackedByteArray = []
	unknown.resize(WorldGenerator.CHUNK)
	_blocked.append_array(rim)
	for cy: int in _CHUNKS:
		var row: Array[PackedByteArray] = []
		for cx: int in _CHUNKS:
			row.append(world.chunk_flags(first + Vector2i(cx, cy)))
		for y: int in WorldGenerator.CHUNK:
			_blocked.append(WorldGenerator.SOLID)
			for flags: PackedByteArray in row:
				_blocked.append_array(flags.slice(y * WorldGenerator.CHUNK, (y + 1) * WorldGenerator.CHUNK) if flags else unknown)
			_blocked.append(WorldGenerator.SOLID)
	_blocked.append_array(rim)
	_next_distance.resize(_WIDTH * _WIDTH)
	_next_distance.fill(-1)
	_queue.resize(_WIDTH * _WIDTH)
	var start: int = (cell.y - _next_origin.y + 1) * _WIDTH + cell.x - _next_origin.x + 1
	_next_distance[start] = 0
	_queue[0] = start
	_head = 0
	_tail = 1


func _spread(cells: int) -> void:
	if _head >= _tail:
		return
	var last: int = _head + cells
	while _head < _tail and _head < last:
		var i: int = _queue[_head]
		_head += 1
		var far: int = _next_distance[i] + 1
		if _next_distance[i - 1] < 0 and not _blocked[i - 1] & _blocked_by:
			_next_distance[i - 1] = far
			_queue[_tail] = i - 1
			_tail += 1
		if _next_distance[i + 1] < 0 and not _blocked[i + 1] & _blocked_by:
			_next_distance[i + 1] = far
			_queue[_tail] = i + 1
			_tail += 1
		if _next_distance[i - _WIDTH] < 0 and not _blocked[i - _WIDTH] & _blocked_by:
			_next_distance[i - _WIDTH] = far
			_queue[_tail] = i - _WIDTH
			_tail += 1
		if _next_distance[i + _WIDTH] < 0 and not _blocked[i + _WIDTH] & _blocked_by:
			_next_distance[i + _WIDTH] = far
			_queue[_tail] = i + _WIDTH
			_tail += 1
	if _head >= _tail:
		_distance = _next_distance.duplicate()
		_origin = _next_origin
		_start = _queue[0]
		_targets.resize(_WIDTH * _WIDTH)
		_targets.fill(0)
