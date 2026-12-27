extends TestCase
## One wide window or screen: the round has all of it, everything else lies over it.

var _main: Main


func _begin(size: Vector2i = Vector2i(1280, 720)) -> void:
	_main = (load("res://src/main/main.tscn") as PackedScene).instantiate()
	tree.root.add_child(_main)
	await frames(3)
	tree.root.size = size
	_main.arrangement.show_mode(ScreenArrangement.Mode.ONE_SCREEN)
	tree.root.size = size
	await frames(4)
	_main.new_round(Setups.round_of(101))
	await frames(3)


func _end() -> void:
	_main.free()
	tree.root.size = Vector2i(960, 540)


func test_the_round_has_the_whole_window() -> void:
	await _begin()
	check(_main.arrangement.is_over(), "one wide window")
	equal(Vector2i(_main.arrangement.field.size), Vector2i(1280, 720), "all of it")
	_main.steering = Vector2.RIGHT
	await tree.create_timer(0.8).timeout
	check(not _main.arrangement.panel.visible, "nothing lies over the field")
	_main.menus.press_start()
	await frames(3)
	check(_main.arrangement.panel.visible and not _main.panel.visible, "the start menu does")
	check("Boss in" in _main.menus.flow.page().poster(&"resume").lines[-1], "it says when the boss comes")
	equal(_main.menus.upper.size.x + _main.menus.lower.size.x, float(_main.arrangement.field.pixels().x), "both parts fill the window")
	_main.menus.press_start()
	await _main.get_tree().create_timer(0.6).timeout
	check(_main.menus.is_in_round() and not _main.arrangement.panel.visible, "and it goes again")
	_end()


func test_the_corner_tells_about_the_leader() -> void:
	await _begin()
	var badge: LeaderBadge = _main._glass.badge
	_main.field.player.hurt(3)
	_main.field.gift_levels(2)
	_main.field.tell_experience()
	equal([badge.number, badge.level, badge.hp, badge.max_hp], [_main.field.sheet.species.hero, _main.field.progress.level, _main.field.player.hp, _main.field.player.max_hp], "as it is")
	check(badge.is_visible_in_tree(), "it is there")
	check(LeaderBadge.fits(100, 9999, 9999), "large numbers have room")
	_end()


func test_cards_come_over_the_field() -> void:
	await _begin()
	_main.steering = Vector2.RIGHT
	await frames(5)
	while not _main.field.round_data.gives_card(_main.field.progress.level):
		_main.field.progress.level += 1
	_main.field.hand.offer()
	await frames(3)
	check(_main.arrangement.panel.visible and _main.panel.visible, "the cards are there")
	check(not _main._glass.visible, "and no stick")
	_main.field.hand.choose(0)
	await frames(3)
	check(not _main.arrangement.panel.visible, "and gone when one is chosen")
	_end()


func test_a_finger_steers_anywhere() -> void:
	await _begin()
	var stick: TouchStick = _main._glass.stick
	var touch: InputEventScreenTouch = InputEventScreenTouch.new()
	touch.position = Vector2(80, 200)
	touch.pressed = true
	stick._gui_input(touch)
	var drag: InputEventScreenDrag = InputEventScreenDrag.new()
	drag.position = Vector2(115, 200)
	stick._gui_input(drag)
	check(_main._stick.x > 0.9, "to the right")
	await frames(3)
	check(_main.field.player.move.x > 0.0, "and the leader goes")
	check(_main._glass._pause.visible, "with a button for the menu")
	_main.menus.press_start()
	await frames(2)
	equal(_main._stick, Vector2.ZERO, "the menu lets go of it")
	_end()


func test_every_size_fits() -> void:
	for size: Vector2i in [Vector2i(1920, 1080), Vector2i(2400, 1080), Vector2i(1280, 960), Vector2i(1367, 771)]:
		var layout: ScreenPlan.Layout = ScreenPlan.over(size, Rect2i(40, 0, size.x - 40, size.y))
		check(layout.field.rect.encloses(layout.panel.rect), "inside: %s" % size)
		check(layout.field.rect.position.x >= 40, "beside the camera: %s" % size)
		equal(layout.field.rect.end, layout.panel.rect.end, "at the right edge: %s" % size)
		equal(layout.field.rect.size % layout.field.scale, Vector2i.ZERO, "whole pixels: %s" % size)
