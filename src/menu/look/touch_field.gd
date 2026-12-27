class_name TouchField
extends Control
## Hears the fingers on a screen of the menus: one at a time, but any of them. Godot's own buttons only hear the first one,
## and that may still lie on the stick. A mouse works too: the project settings turn it into a finger.

signal touched(at: Vector2)
signal dragged(at: Vector2, way: Vector2)
signal lifted(at: Vector2)
## The system took the finger away: that was no tap.
signal lost

var _finger: int = -1


func _gui_input(event: InputEvent) -> void:
	var touch: InputEventScreenTouch = event as InputEventScreenTouch
	var drag: InputEventScreenDrag = event as InputEventScreenDrag
	if touch and touch.pressed and _finger < 0:
		_finger = touch.index
		touched.emit(touch.position)
	elif touch and not touch.pressed and touch.index == _finger:
		_finger = -1
		if touch.canceled:
			lost.emit()
		else:
			lifted.emit(touch.position)
	elif drag and drag.index == _finger:
		dragged.emit(drag.position, drag.relative)


func _notification(what: int) -> void:
	if what == NOTIFICATION_VISIBILITY_CHANGED and not is_visible_in_tree() and _finger >= 0:
		_finger = -1
		lost.emit()
