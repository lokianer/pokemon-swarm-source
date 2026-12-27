class_name Sparkle
extends RefCounted
## The gleam of a shiny one: small stars with four points that light up one after the other, each time at another place.

const _PERIOD: float = 1.9 # seconds from one star to the next at the same turn
const _LIT: float = 0.45 # share of that time in which it can be seen


## `time` is in seconds and `large` how far the points reach. Everything is opaque.
static func paint(on: CanvasItem, area: Rect2, count: int, time: float, large: float, color: Color) -> void:
	for i: int in count:
		var turn: float = time / _PERIOD + i * 0.618
		var share: float = (turn - floorf(turn)) / _LIT
		if share >= 1.0:
			continue
		var luck: float = floorf(turn) * 7.0 + i * 31.0
		var at: Vector2 = (area.position + Vector2(_chance(luck + 0.37), _chance(luck + 5.11)) * area.size).floor()
		var long: float = roundf(sin(share * PI) * large)
		on.draw_rect(Rect2(at.x - long, at.y, long * 2.0 + 1.0, 1.0), color)
		on.draw_rect(Rect2(at.x, at.y - long, 1.0, long * 2.0 + 1.0), color)
		if long >= 3.0:
			on.draw_rect(Rect2(at - Vector2.ONE, Vector2(3, 3)), color)


static func _chance(n: float) -> float:
	return fposmod(sin(n * 91.345) * 4745.545, 1.0)
