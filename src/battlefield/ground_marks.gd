class_name GroundMarks
extends Node2D
## Rings that spread over the ground. Everything here is seen from above at an angle, so circles are a little flat.

## Height of a circle on the ground compared with its width.
const FLATNESS: float = 0.75


class Ring:
	extends RefCounted
	var at: Vector2
	var radius: float = 60.0
	var time: float = 0.0
	var duration: float = 0.4
	var color: Color = Color.WHITE
	var width: float = 5.0


var _rings: Array[Ring] = []


func spread(at: Vector2, radius: float, color: Color, duration: float = 0.4, width: float = 5.0) -> void:
	var ring: Ring = Ring.new()
	ring.at = at
	ring.radius = radius
	ring.color = color
	ring.duration = duration
	ring.width = width
	_rings.append(ring)
	queue_redraw()


func clear() -> void:
	_rings.clear()
	queue_redraw()


func step(delta: float) -> void:
	if _rings.is_empty():
		return
	for i: int in range(_rings.size() - 1, -1, -1):
		_rings[i].time += delta
		if _rings[i].time >= _rings[i].duration:
			_rings.remove_at(i)
	queue_redraw()


func _draw() -> void:
	for ring: Ring in _rings:
		var share: float = ring.time / ring.duration
		var grown: float = 1.0 - pow(1.0 - share, 2.0) # quick at first
		var left: float = 1.0 - share
		draw_set_transform(ring.at, 0.0, Vector2(1.0, FLATNESS))
		draw_circle(Vector2.ZERO, ring.radius * grown, Color(ring.color, 0.16 * left))
		draw_arc(Vector2.ZERO, ring.radius * grown, 0.0, TAU, 56, Color(ring.color, 0.9 * left), maxf(1.0, ring.width * left))
	draw_set_transform(Vector2.ZERO)
