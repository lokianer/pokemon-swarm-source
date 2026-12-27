class_name ShinyGlow
extends Node2D
## The light around a shiny Pokémon in a round: gold on the ground and rays behind it, stars before it. Wild ones shine more than
## the player's own, so that nobody misses them in a crowd.

const _GOLD: Color = Color("ffd94a")
const _STAR: Color = Color("fffbe0")
const _RAYS: int = 8
const _TURN: float = 0.7 # radians per second
const _PULSE: float = 3.2

var is_wild: bool = true

var _age: float = 0.0
var _middle: float = 12.0 # pixels above the ground
var _wide: float = 14.0 # half of what it covers
var _stars: Node2D = Node2D.new()


func _init() -> void:
	_stars.draw.connect(_draw_stars)


## Puts it on somebody: the light behind all of its pictures, the stars before them.
func put_on(walker: Walker) -> void:
	walker.add_child(self)
	walker.move_child(self, 0)
	walker.add_child(_stars)


func shine(kind: SpeciesData) -> void:
	_middle = kind.middle
	_wide = maxf(14.0, kind.radius * 1.5)
	visible = true
	_stars.visible = true


func go_out() -> void:
	visible = false
	_stars.visible = false


func _process(delta: float) -> void:
	if is_visible_in_tree():
		_age += delta
		queue_redraw()
		_stars.queue_redraw()


func _draw() -> void:
	var pulse: float = 0.5 + 0.5 * sin(_age * _PULSE)
	draw_set_transform(Vector2.ZERO, 0.0, Vector2(1.0, 0.5))
	draw_circle(Vector2.ZERO, _wide + 3.0 + 2.0 * pulse, Color(_GOLD, 0.28 if is_wild else 0.2))
	if is_wild:
		draw_arc(Vector2.ZERO, _wide + 5.0 + 4.0 * pulse, 0.0, TAU, 28, Color(_GOLD, 0.85 - 0.35 * pulse), 2.0)
	draw_set_transform(Vector2.ZERO)
	if not is_wild:
		return
	var from: Vector2 = Vector2(0, -_middle)
	for i: int in _RAYS:
		var way: Vector2 = Vector2.from_angle(_age * _TURN + TAU * i / _RAYS)
		var long: float = _wide + (16.0 if i % 2 == 0 else 10.0) + 3.0 * pulse
		draw_colored_polygon([from, from + way.rotated(0.13) * long, from + way.rotated(-0.13) * long], Color(_GOLD, 0.38))


func _draw_stars() -> void:
	var area: Rect2 = Rect2(-_wide - 4.0, -_middle * 2.0 - 6.0, _wide * 2.0 + 8.0, _middle * 2.0 + 6.0)
	Sparkle.paint(_stars, area, 9 if is_wild else 5, _age, 5.0 if is_wild else 3.0, _STAR)
