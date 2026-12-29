class_name FlowField
extends RefCounted
## Shows enemies the way around trees and ponds: distances to the player, spread out cell by cell.
## The work is split over several calls, until then the last finished field counts.

const _CHUNKS: int = 3 # per side, the player is in the middle one
const _WIDTH: int = _CHUNKS * WorldGenerator.CHUNK + 2 # with a blocked rim
const _PER_CALL: int = 700 # cells

var _origin: Vector2i # cell in the top left, inside the rim
var _center: Vector2i
var _distance: PackedInt32Array = []

var _next_origin: Vector2i
var _next_center: Vector2i = Vector2i.MAX
var _next_distance: PackedInt32Array = []
var _blocked: PackedByteArray = []
var _queue: PackedInt32Array = []
var _head: int = 0
var _tail: int = 0


func update(player: Vector2, world: World) -> void:
	var cell: Vector2i = Vector2i((player / World.CELL).floor())
	if _head >= _tail and cell != _next_center:
		_begin(cell, world)
	_spread(_PER_CALL)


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
	var cell: Vector2i = Vector2i(floori(point.x * 0.0625), floori(point.y * 0.0625))
	var at: Vector2i = cell - _origin
	if at.x < 0 or at.y < 0 or at.x >= _WIDTH - 2 or at.y >= _WIDTH - 2 or _distance.is_empty():
		return Vector2.ZERO
	var i: int = (at.y + 1) * _WIDTH + at.x + 1
	var here: int = _distance[i]
	if here < 0 or here == absi(cell.x - _center.x) + absi(cell.y - _center.y):
		return Vector2.ZERO
	var way: Vector2 = Vector2.ZERO
	if _distance[i - 1] == here - 1:
		way.x -= 1.0
	elif _distance[i + 1] == here - 1:
		way.x += 1.0
	if _distance[i - _WIDTH] == here - 1:
		way.y -= 1.0
	elif _distance[i + _WIDTH] == here - 1:
		way.y += 1.0
	return way.normalized()


func _begin(cell: Vector2i, world: World) -> void:
	_next_center = cell
	var first: Vector2i = WorldGenerator.chunk_of(cell) - Vector2i.ONE
	_next_origin = first * WorldGenerator.CHUNK
	_blocked = PackedByteArray()
	var rim: PackedByteArray = []
	rim.resize(_WIDTH)
	rim.fill(1)
	var unknown: PackedByteArray = []
	unknown.resize(WorldGenerator.CHUNK)
	_blocked.append_array(rim)
	for cy: int in _CHUNKS:
		var row: Array[PackedByteArray] = []
		for cx: int in _CHUNKS:
			row.append(world.chunk_flags(first + Vector2i(cx, cy)))
		for y: int in WorldGenerator.CHUNK:
			_blocked.append(1)
			for flags: PackedByteArray in row:
				_blocked.append_array(flags.slice(y * WorldGenerator.CHUNK, (y + 1) * WorldGenerator.CHUNK) if flags else unknown)
			_blocked.append(1)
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
		if _next_distance[i - 1] < 0 and _blocked[i - 1] == 0:
			_next_distance[i - 1] = far
			_queue[_tail] = i - 1
			_tail += 1
		if _next_distance[i + 1] < 0 and _blocked[i + 1] == 0:
			_next_distance[i + 1] = far
			_queue[_tail] = i + 1
			_tail += 1
		if _next_distance[i - _WIDTH] < 0 and _blocked[i - _WIDTH] == 0:
			_next_distance[i - _WIDTH] = far
			_queue[_tail] = i - _WIDTH
			_tail += 1
		if _next_distance[i + _WIDTH] < 0 and _blocked[i + _WIDTH] == 0:
			_next_distance[i + _WIDTH] = far
			_queue[_tail] = i + _WIDTH
			_tail += 1
	if _head >= _tail:
		_distance = _next_distance.duplicate()
		_origin = _next_origin
		_center = _next_center
