class_name TouchButton
extends Button
## A button for every finger. Godot's own buttons only hear the first finger on the screen, and that one usually
## holds the stick. A mouse works too: the project settings turn it into a finger.

const _SLIP: float = 10.0 # pixels, further away it was not meant as a press

var _finger: int = -1
var _from: Vector2


func _init() -> void:
	button_mask = 0


func _gui_input(event: InputEvent) -> void:
	var touch: InputEventScreenTouch = event as InputEventScreenTouch
	var drag: InputEventScreenDrag = event as InputEventScreenDrag
	if touch or drag:
		accept_event() # otherwise the button of the engine hears the same finger and is pressed a second time
	if touch and touch.pressed and _finger < 0 and not disabled:
		_finger = touch.index
		_from = touch.position
		_look_pressed(true)
	elif touch and not touch.pressed and touch.index == _finger:
		_let_go()
		if not touch.canceled and Rect2(Vector2.ZERO, size).has_point(touch.position):
			pressed.emit()
	elif drag and drag.index == _finger and drag.position.distance_to(_from) > _SLIP and not Rect2(Vector2.ZERO, size).has_point(drag.position):
		_let_go()


func _notification(what: int) -> void:
	if what == NOTIFICATION_SCROLL_BEGIN or what == NOTIFICATION_VISIBILITY_CHANGED and not is_visible_in_tree():
		_let_go()


func _let_go() -> void:
	if _finger >= 0:
		_finger = -1
		_look_pressed(false)


func _look_pressed(down: bool) -> void:
	for look: StringName in [&"normal", &"hover"]:
		if down:
			add_theme_stylebox_override(look, get_theme_stylebox(&"pressed"))
		else:
			remove_theme_stylebox_override(look)
