extends TestCase
## Two screens on Android, without a device: a stand-in plays the extension.


## Behaves like the singleton of the extension.
class Extension:
	extends Object
	signal second_touch(action: int, index: int, x: float, y: float)
	var display: int = 2
	var opened: Vector2i = Vector2i.ZERO
	var closed_times: int = 0

	func secondDisplayId() -> int:
		return display

	func open(width: int, height: int, _transport: int) -> void:
		opened = Vector2i(width, height)

	func close() -> void:
		opened = Vector2i.ZERO
		closed_times += 1

	func setTexture(_id: int, _flip: bool) -> void:
		pass

	func setContinuous(_on: bool) -> void:
		pass


var _extension: Extension


func _start_main(display: int) -> Main:
	_extension = Extension.new()
	_extension.display = display
	Engine.register_singleton("DualScreenAndroid", _extension)
	var main: Main = (load("res://src/main/main.tscn") as PackedScene).instantiate()
	tree.root.add_child(main)
	return main


func _stop(main: Main) -> void:
	main.free()
	Engine.unregister_singleton("DualScreenAndroid")
	_extension.free()


func _touch(action: int, index: int, at: Vector2) -> void:
	_extension.second_touch.emit(action, index, at.x, at.y)


func test_the_panel_goes_to_the_second_display() -> void:
	var main: Main = _start_main(2)
	await frames(3)
	equal(main.arrangement.mode, ScreenArrangement.Mode.TWO_SCREENS, "two displays, two screens")
	equal(_extension.opened, ScreenPlan.PANEL, "the second display gets the panel in game pixels")
	equal(main.arrangement.panel.viewport.size, ScreenPlan.PANEL, "the panel is drawn at that size")
	check(not main.arrangement.panel.visible, "it is not on the main screen")
	equal(main.arrangement.panel.viewport.render_target_update_mode, SubViewport.UPDATE_ALWAYS, "it is drawn all the same")
	_stop(main)


func test_one_display_shows_both() -> void:
	var main: Main = _start_main(-1)
	await frames(3)
	check(not (main.arrangement.get_node("AndroidScreen") as SecondScreen).is_available(), "there is no second display")
	equal(_extension.opened, Vector2i.ZERO, "nothing is opened")
	_stop(main)


func test_fingers_on_the_second_display_steer_and_press() -> void:
	var main: Main = _start_main(2)
	await frames(3)
	main.new_round(Setups.round_of(101))
	var directions: Array[Vector2] = []
	main.panel.stick_moved.connect(func(direction: Vector2) -> void: directions.append(direction))
	_touch(0, 0, Vector2(155, 180))
	_touch(2, 0, Vector2(190, 180))
	check(not directions.is_empty() and directions[-1].x > 0.9, "the thumb steers to the right, got %s" % [directions])
	await frames(5)
	equal(main.field.state, Battlefield.State.RUNNING, "that starts the round")
	var middle: Vector2 = main.panel.plan.middle_of(main.panel.plan.pause)
	_touch(0, 1, middle)
	_touch(1, 1, middle)
	equal(main.field.state, Battlefield.State.PAUSED, "a second finger presses a button while the first one steers")
	_stop(main)


func test_the_second_display_closes_while_the_game_is_away() -> void:
	var main: Main = _start_main(2)
	await frames(3)
	main.arrangement.propagate_notification(Node.NOTIFICATION_APPLICATION_PAUSED)
	equal(_extension.opened, Vector2i.ZERO, "nothing stays on the second display")
	main.arrangement.propagate_notification(Node.NOTIFICATION_APPLICATION_RESUMED)
	equal(_extension.opened, ScreenPlan.PANEL, "it is back afterwards")
	_stop(main)


## Neither the camera of a phone nor its round corners cover anything.
func test_the_camera_covers_nothing() -> void:
	for case: Array in [[Vector2i(1080, 2400), Rect2i(0, 120, 1080, 2280)], [Vector2i(2400, 1080), Rect2i(120, 0, 2280, 1080)], [Vector2i(1440, 3120), Rect2i(0, 160, 1440, 2900)]]:
		var layout: ScreenPlan.Layout = ScreenPlan.split(case[0] as Vector2i, case[1] as Rect2i)
		check((case[1] as Rect2i).encloses(layout.field.rect) and (case[1] as Rect2i).encloses(layout.panel.rect), "inside: %s" % [case])
		check(not layout.field.rect.intersects(layout.panel.rect), "beside each other: %s" % [case])
		check(layout.field.scale >= 3, "large enough: %s" % [case])
