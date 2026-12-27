class_name ScreenArrangement
extends Control
## The only place that knows about screens and windows. Everybody else just has a battlefield and a control panel.

signal mode_changed(mode: Mode)

enum Mode { ONE_SCREEN, TWO_SCREENS }

const _LOOK_AGAIN: float = 0.5 # seconds

var mode: Mode = Mode.ONE_SCREEN

## One window on a PC is wide like a handheld or upright like a phone.
var upright: bool = false:
	set(value):
		if upright != value:
			upright = value
			if mode == Mode.ONE_SCREEN and is_node_ready():
				_move_window(ScreenPlan.one_window(_usable(), _title_bar(), upright))

var _free: Rect2i # what nothing covered when the places were given out

@onready var field: PixelScreen = $Field
@onready var panel: PixelScreen = $Panel
@onready var _second: SecondScreen = $AndroidScreen if AndroidScreen.has_extension() else $WindowScreen


func _ready() -> void:
	resized.connect(_fit)
	_second.closed.connect(show_mode.bind(Mode.ONE_SCREEN))
	_second.appeared.connect(show_mode.bind(Mode.TWO_SCREENS))
	_fit()
	if OS.has_feature("mobile"):
		var timer: Timer = Timer.new()
		timer.wait_time = _LOOK_AGAIN
		timer.autostart = true
		timer.process_mode = Node.PROCESS_MODE_ALWAYS
		timer.timeout.connect(_look_again)
		add_child(timer)


## Android tells late where the camera is, and turning the phone upside down changes that without changing the size.
func _look_again() -> void:
	if mode == Mode.ONE_SCREEN and _safe(Vector2i(size)) != _free:
		_fit()


## Two screens if there are two, else one.
func show_mode(wanted: Mode) -> void:
	var next: Mode = wanted if _second.is_available() else Mode.ONE_SCREEN
	var usable: Rect2i = _usable()
	var bar: int = _title_bar()
	if mode == Mode.TWO_SCREENS and next == Mode.ONE_SCREEN:
		_second.close()
		add_child(panel)
		panel.show()
	if next == Mode.TWO_SCREENS:
		var plan: ScreenPlan.Layout = ScreenPlan.two_windows(usable, bar)
		_move_window(plan.field.rect)
		if mode == Mode.ONE_SCREEN:
			panel.show()
			remove_child(panel)
			_second.open(panel, plan.panel)
	else:
		_move_window(ScreenPlan.one_window(usable, bar, upright))
	mode = next
	_fit()
	mode_changed.emit(mode)


## The panel lies over the field instead of beside it.
func is_over() -> bool:
	return mode == Mode.ONE_SCREEN and size.x > size.y


## So many game pixels of the field lie under the panel when it is there.
func covered() -> float:
	return panel.size.x / panel.pixel_scale() if is_over() else 0.0


func switch_mode() -> void:
	show_mode(Mode.ONE_SCREEN if mode == Mode.TWO_SCREENS else Mode.TWO_SCREENS)


func _fit() -> void:
	var room: Vector2i = Vector2i(size)
	if room.x < 1 or room.y < 1:
		return
	_free = _safe(room)
	if mode == Mode.TWO_SCREENS:
		field.place(ScreenPlan.whole(room, ScreenPlan.FIELD))
	else:
		var layout: ScreenPlan.Layout = ScreenPlan.over(room, _free) if is_over() else ScreenPlan.split(room, _free)
		field.place(layout.field)
		panel.place(layout.panel)


## The part of a phone that neither the camera nor anything else covers, in the pixels of this node.
func _safe(room: Vector2i) -> Rect2i:
	if not OS.has_feature("mobile"):
		return Rect2i()
	var window: Vector2 = Vector2(get_window().size)
	var area: Rect2 = Rect2(DisplayServer.get_display_safe_area())
	var factor: Vector2 = Vector2(room) / window
	return Rect2i(area.position * factor, area.size * factor)


## Only on a PC. On a phone the system decides.
func _move_window(rect: Rect2i) -> void:
	if OS.has_feature("mobile"):
		return
	get_window().mode = Window.MODE_WINDOWED
	get_window().size = rect.size
	get_window().position = rect.position


func _usable() -> Rect2i:
	if DisplayServer.get_name() == "headless":
		return Rect2i(0, 0, 2560, 1392)
	return DisplayServer.screen_get_usable_rect(get_window().current_screen)


func _title_bar() -> int:
	if DisplayServer.get_name() == "headless":
		return 32
	return maxi(0, get_window().get_size_with_decorations().y - get_window().size.y)
