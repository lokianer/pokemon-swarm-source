class_name WindowScreen
extends SecondScreen
## The second screen on a PC: a window of its own.

var _window: Window
var _panel: PixelScreen


func is_available() -> bool:
	return DisplayServer.has_feature(DisplayServer.FEATURE_SUBWINDOWS) or DisplayServer.get_name() == "headless"


func open(panel: PixelScreen, at: ScreenPlan.Place) -> void:
	_panel = panel
	_window = Window.new()
	_window.title = Say.text("Pokémon Swarm: Bedienfeld")
	_window.initial_position = Window.WINDOW_INITIAL_POSITION_ABSOLUTE
	_window.position = at.rect.position
	_window.size = at.rect.size
	_window.min_size = ScreenPlan.PANEL
	_window.close_requested.connect(closed.emit)
	_window.size_changed.connect(_fit)
	add_child(_window)
	_window.add_child(panel)
	if DisplayServer.get_name() != "headless": # waiting for both windows would halve the frame rate
		DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED, _window.get_window_id())
	_fit()


func close() -> void:
	_window.remove_child(_panel)
	_window.queue_free()
	_window = null


func _fit() -> void:
	if _window and _panel.get_parent() == _window:
		_panel.place(ScreenPlan.whole(_window.size, ScreenPlan.PANEL))
