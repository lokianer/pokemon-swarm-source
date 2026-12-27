extends TestCase
## The stick for the thumb: the same way of the finger on every size.


func _pulled(large: float, way: Vector2) -> Vector2:
	var stick: TouchStick = TouchStick.new()
	stick.large = large
	var told: Array[Vector2] = [Vector2.ZERO]
	stick.moved.connect(func(direction: Vector2) -> void: told[0] = direction)
	var touch: InputEventScreenTouch = InputEventScreenTouch.new()
	touch.pressed = true
	touch.position = Vector2(100, 100)
	stick._gui_input(touch)
	var drag: InputEventScreenDrag = InputEventScreenDrag.new()
	drag.position = touch.position + way
	stick._gui_input(drag)
	stick.free()
	return told[0]


func test_a_larger_stick_needs_a_longer_way() -> void:
	var way: Vector2 = Vector2(14, 0)
	var small: float = _pulled(GameSettings.SMALLEST_STICK, way).x
	var usual: float = _pulled(1.0, way).x
	var large: float = _pulled(GameSettings.LARGEST_STICK, way).x
	check(small > usual and usual > large, "the same way: %.2f on the smallest, %.2f, %.2f on the largest" % [small, usual, large])
	near(large, usual / GameSettings.LARGEST_STICK, "exactly as much less as it is larger", 0.01)


func test_every_size_reaches_full_speed_and_stands_still() -> void:
	for size: float in [GameSettings.SMALLEST_STICK, 1.0, GameSettings.LARGEST_STICK]:
		near(_pulled(size, Vector2(0, 80)).length(), 1.0, "full speed at %.1f" % size)
		equal(_pulled(size, Vector2(3, 0)), Vector2.ZERO, "a finger that only lies there does not walk at %.1f" % size)
