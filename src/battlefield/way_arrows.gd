class_name WayArrows
extends Control
## Arrows at the edge of the screen to every Pokémon of a gang that is out of sight. They blink shortly before it goes.

const _EDGE: float = 20.0 # pixels from the edge to the middle of an arrow
const _TOP: float = 34.0 # the corners up there belong to others
const _RED: Color = Color("e8413c")
const _DARK: Color = Color("2a0d12")
const _WORD: Color = Color("fff1e4")
const _BLINK: float = 0.24 # seconds

## What can be seen, in the coordinates of the battlefield.
var view: Rect2
var targets: Array[Enemy] = []
var letter: String = ""
var is_urgent: bool = false

var _time: float = 0.0
var _is_empty: bool = true


## Where the arrow stands for somebody at this place, and Vector2.INF if it can be seen.
func place_for(at: Vector2) -> Vector2:
	if view.has_point(at):
		return Vector2.INF
	var on_screen: Vector2 = (at - view.position) / view.size * size
	return on_screen.clamp(Vector2(_EDGE, _TOP), size - Vector2.ONE * _EDGE).round()


func _process(delta: float) -> void:
	_time += delta
	if not (targets.is_empty() and _is_empty):
		queue_redraw()
	_is_empty = targets.is_empty()


func _draw() -> void:
	if is_urgent and fmod(_time, _BLINK * 2.0) > _BLINK * 1.4:
		return
	for target: Enemy in targets:
		var at: Vector2 = place_for(target.middle()) if target.alive else Vector2.INF
		if at == Vector2.INF:
			continue
		var way: Vector2 = ((target.middle() - view.position) / view.size * size - at).normalized()
		for layer: int in 2: # a dark edge below
			var more: float = 2.0 if layer == 0 else 0.0
			var color: Color = _DARK if layer == 0 else _RED
			draw_colored_polygon([at + way * (17.0 + more * 1.5), at + way.orthogonal() * (8.0 + more) + way * 5.0, at - way.orthogonal() * (8.0 + more) + way * 5.0], color)
			draw_circle(at, 9.0 + more, color)
		Lettering.write_centered(self, Lettering.SMALL, at + Vector2(0, 5), letter, _WORD, _DARK)
