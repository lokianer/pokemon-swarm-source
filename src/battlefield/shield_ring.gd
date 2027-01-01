class_name ShieldRing
extends Node2D
## A ring around the leader that shows how much of its shield is left.

const _RADIUS: float = 15.0
const _LIGHT: Color = Color("a8f0ffc0")

var _shown: float = 0.0 # share of the whole shield


func show_share(share: float, at: Vector2) -> void:
	position = at
	if absf(share - _shown) > 0.02 or share <= 0.0 and _shown > 0.0:
		_shown = maxf(0.0, share)
		queue_redraw()


func _draw() -> void:
	if _shown > 0.0:
		draw_arc(Vector2.ZERO, _RADIUS, -PI * 0.5, -PI * 0.5 + TAU * _shown, 32, _LIGHT, 2.0)
