class_name HitMarks
extends RefCounted
## Shows where somebody has been hit. In a thick crowd only some hits get the whole picture and the others a small spark, so
## that the Pokémon stay visible.

const _MOST: int = 48
const _MOST_LARGE: int = 14
const _APART: float = 22.0 # pixels between two whole pictures that begin together
const _TOGETHER: float = 0.12 # seconds
const _SMALL: float = 0.2 # seconds a spark stays


class Mark:
	extends RefCounted
	var at: Vector2
	var picture: EffectPicture
	var time: float = 0.0
	var until: float = 0.3
	var mirrored: bool = false
	var large: bool = false


var _marks: Array[Mark] = []
var _spare: Array[Mark] = []
var _number: int = 0


## `calm`: only a spark, for what hits again and again.
func add(at: Vector2, look: TypeLook, way: Vector2, wait: float = 0.0, calm: bool = false) -> void:
	if _marks.size() >= _MOST:
		return
	var large: int = 0
	var free: bool = not calm
	for other: Mark in _marks:
		if other.large:
			large += 1
			free = free and (absf(other.time + wait) > _TOGETHER or other.at.distance_squared_to(at) > _APART * _APART)
	_number += 1
	var mark: Mark = _spare.pop_back() if not _spare.is_empty() else Mark.new()
	mark.large = free and large < _MOST_LARGE
	mark.picture = look.hit if mark.large else look.trail
	mark.at = at if mark.large else at + Vector2(AttackPaint.swing(_number), AttackPaint.swing(_number, 1)) * 6.0
	mark.time = -wait
	mark.until = maxf(0.12, mark.picture.duration()) if mark.large else _SMALL
	mark.mirrored = way.x < 0.0
	_marks.append(mark)


func step(delta: float) -> void:
	for i: int in range(_marks.size() - 1, -1, -1):
		_marks[i].time += delta
		if _marks[i].time >= _marks[i].until:
			_spare.append(_marks[i])
			_marks.remove_at(i)


func is_empty() -> bool:
	return _marks.is_empty()


func clear() -> void:
	_spare.append_array(_marks)
	_marks.clear()


func paint(canvas: CanvasItem) -> void:
	for mark: Mark in _marks:
		if mark.time < 0.0:
			continue
		var first: int = 0 if mark.large else mark.picture.frames - ceili(mark.picture.frames * 0.5) # sparks only get smaller
		mark.picture.paint(canvas, mark.at, first + floori(mark.time / mark.until * (mark.picture.frames - first)), Color.WHITE, mark.mirrored)
