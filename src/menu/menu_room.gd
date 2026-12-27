class_name MenuRoom
extends RefCounted
## How much room the two screens of the menus have and how they lie to each other, in game pixels.

var upper: Vector2 = Vector2(ScreenPlan.FIELD)
var lower: Vector2 = Vector2(ScreenPlan.PANEL)
## Top left corner of the lower one, seen from the one of the upper one. A cut runs through both on this plane.
var lower_at: Vector2 = Vector2(85, 286)
## Both are on one display and lie directly below each other.
var is_joined: bool = false


## Upright or on two displays the lower one is really below, on a wide display it is beside the other one.
func is_below() -> bool:
	return lower_at.y > 1.0
