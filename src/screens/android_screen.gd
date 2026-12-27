class_name AndroidScreen
extends SecondScreen
## The second display of a handheld such as the AYN Thor, through the extension in addons/android_second_screen.
## The panel is drawn into its own picture, out of sight; the extension shows that picture there and sends the
## fingers back.

const _EXTENSION: String = "DualScreenAndroid"
const _SHARED_TEXTURE: int = 1 # the extension draws our texture itself, nothing is copied
const _DOWN: int = 0
const _UP: int = 1
const _LOOK_EVERY: float = 1.0 # seconds between two looks whether the display is still there

var _extension: Object
var _panel: PixelScreen
var _texture: int = 0
var _fingers: Dictionary[int, Vector2] = {}
var _away: bool = false
var _wait: float = 0.0


## True on a device whose build contains the extension, with or without a second display.
static func has_extension() -> bool:
	return Engine.has_singleton(_EXTENSION)


func _ready() -> void:
	set_process(has_extension())
	if has_extension():
		_extension = Engine.get_singleton(_EXTENSION)
		_extension.connect("second_touch", _on_touch)
		RenderingServer.frame_post_draw.connect(_hand_over)


func _exit_tree() -> void:
	if _panel and is_instance_valid(_extension): # when the app ends, the extension may be gone first
		_extension.call("close")


func _process(delta: float) -> void:
	_wait += delta
	if _wait >= _LOOK_EVERY and not _away:
		_wait = 0.0
		if _panel and not is_available():
			closed.emit()
		elif not _panel and is_available():
			appeared.emit()


func _notification(what: int) -> void:
	if what == NOTIFICATION_APPLICATION_PAUSED:
		_away = true
		if _panel:
			_extension.call("close")
	elif what == NOTIFICATION_APPLICATION_RESUMED:
		_away = false
		if _panel:
			_show()


func is_available() -> bool:
	return has_extension() and int(Engine.get_singleton(_EXTENSION).call("secondDisplayId")) >= 0


func open(panel: PixelScreen, _at: ScreenPlan.Place) -> void:
	_panel = panel
	add_child(panel)
	panel.hide()
	panel.viewport.render_target_update_mode = SubViewport.UPDATE_ALWAYS # hiding the container has stopped it
	panel.place(ScreenPlan.Place.new(Rect2i(Vector2i.ZERO, ScreenPlan.PANEL), 1))
	_show()


func close() -> void:
	_extension.call("close")
	remove_child(_panel)
	_panel.show()
	_panel = null
	_fingers.clear()


func _show() -> void:
	_texture = 0
	_extension.call("open", ScreenPlan.PANEL.x, ScreenPlan.PANEL.y, _SHARED_TEXTURE)
	_extension.call("setContinuous", true)


## Tells the extension the texture as soon as it exists, and again whenever Godot makes a new one.
func _hand_over() -> void:
	if not _panel:
		return
	var texture: int = RenderingServer.texture_get_native_handle(RenderingServer.viewport_get_texture(_panel.viewport.get_viewport_rid()))
	if texture != 0 and texture != _texture:
		_texture = texture
		_extension.call("setTexture", texture, true) # OpenGL stores pictures upside down


## A finger on the second display, in game pixels. The first one also counts as a mouse, like everywhere in Godot,
## because lists only scroll with a mouse.
func _on_touch(action: int, finger: int, x: float, y: float) -> void:
	if not _panel:
		return
	var at: Vector2 = Vector2(x, y)
	var way: Vector2 = at - _fingers.get(finger, at)
	if action == _DOWN or action == _UP:
		if finger == 0:
			var click: InputEventMouseButton = InputEventMouseButton.new()
			click.button_index = MOUSE_BUTTON_LEFT
			click.pressed = action == _DOWN
			_push_as_mouse(click, at)
		var touch: InputEventScreenTouch = InputEventScreenTouch.new()
		touch.index = finger
		touch.position = at
		touch.pressed = action == _DOWN
		_panel.viewport.push_input(touch, true)
	else:
		if finger == 0:
			var motion: InputEventMouseMotion = InputEventMouseMotion.new()
			motion.relative = way
			_push_as_mouse(motion, at)
		var drag: InputEventScreenDrag = InputEventScreenDrag.new()
		drag.index = finger
		drag.position = at
		drag.relative = way
		_panel.viewport.push_input(drag, true)
	if action == _UP:
		_fingers.erase(finger)
	else:
		_fingers[finger] = at


func _push_as_mouse(event: InputEventMouse, at: Vector2) -> void:
	event.device = InputEvent.DEVICE_ID_EMULATION
	event.position = at
	event.global_position = at
	event.button_mask = MOUSE_BUTTON_MASK_LEFT
	_panel.viewport.push_input(event, true)
