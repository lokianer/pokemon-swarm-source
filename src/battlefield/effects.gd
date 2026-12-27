class_name Effects
extends Node2D
## Short sequences of pictures that play once and are gone. Where many of the same would begin together in one place, for
## example when a whole crowd is defeated, only some of them are shown.

const _SPARKLE: Texture2D = preload("res://assets/effects/sparkle.png")
const _MOST: int = 36
const _APART: float = 15.0 # pixels between two of the same that begin together
const _TOGETHER: float = 0.12 # seconds


class Sequence:
	extends RefCounted
	var picture: Texture2D
	var frames: int = 1
	var at: Vector2
	var time: float = 0.0
	## Pictures per second.
	var speed: float = 20.0
	var mirrored: bool = false
	var size: int = 1


var _playing: Array[Sequence] = []
var _spare: Array[Sequence] = []


## `picture` holds `frames` pictures in a row.
func play(picture: Texture2D, frames: int, at: Vector2, speed: float = 20.0, mirrored: bool = false, size: int = 1) -> void:
	if _playing.size() >= _MOST:
		return
	for other: Sequence in _playing:
		if other.picture == picture and other.time < _TOGETHER and other.at.distance_squared_to(at) < _APART * _APART * size:
			return
	var sequence: Sequence = _spare.pop_back() if not _spare.is_empty() else Sequence.new()
	sequence.picture = picture
	sequence.frames = frames
	sequence.at = at
	sequence.time = 0.0
	sequence.speed = speed
	sequence.mirrored = mirrored
	sequence.size = size
	_playing.append(sequence)
	queue_redraw()


## A ring of sparkles.
func sparkle(at: Vector2, count: int, radius: float, speed: float = 9.0) -> void:
	for i: int in count:
		play(_SPARKLE, 5, at + Vector2.from_angle(TAU * i / count) * radius, speed)


func _process(delta: float) -> void:
	if _playing.is_empty():
		return
	for i: int in range(_playing.size() - 1, -1, -1):
		_playing[i].time += delta
		if _playing[i].time * _playing[i].speed >= _playing[i].frames:
			_spare.append(_playing[i])
			_playing.remove_at(i)
	queue_redraw()


func _draw() -> void:
	for sequence: Sequence in _playing:
		var cell: Vector2 = Vector2(sequence.picture.get_width() / float(sequence.frames), sequence.picture.get_height())
		var shown: Vector2 = cell * sequence.size
		var part: Rect2 = Rect2(Vector2(floorf(sequence.time * sequence.speed) * cell.x, 0), cell)
		draw_texture_rect_region(sequence.picture, Rect2((sequence.at - shown * 0.5).round(), Vector2(-shown.x if sequence.mirrored else shown.x, shown.y)), part)
