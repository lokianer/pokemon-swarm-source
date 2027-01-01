extends TestCase
## The player gives other keys and buttons to what the game can do.


func test_another_key_works_at_once() -> void:
	var settings: GameSettings = GameSettings.new()
	KeyBook.give(settings, &"view", _key(KEY_F9))
	KeyBook.apply(settings)
	check(InputMap.event_is_action(_key(KEY_F9), "switch_arrangement"), "the new one")
	check(not InputMap.event_is_action(_key(KEY_TAB), "switch_arrangement"), "the usual one not any more")
	check(InputMap.event_is_action(_key(KEY_F1), "switch_arrangement"), "the one that always stays")
	check(InputMap.event_is_action(_button(JOY_BUTTON_BACK), "switch_arrangement"), "and the gamepad as before")
	KeyBook.give(settings, &"left", _key(KEY_J))
	KeyBook.apply(settings)
	for action: StringName in [&"move_left", &"card_left"]:
		check(InputMap.event_is_action(_key(KEY_J), action) and InputMap.event_is_action(_key(KEY_LEFT), action), "both of them: %s" % action)
	_as_usual()
	check(InputMap.event_is_action(_key(KEY_TAB), "switch_arrangement") and not InputMap.event_is_action(_key(KEY_F9), "switch_arrangement"), "and back again")


func test_two_change_places() -> void:
	var settings: GameSettings = GameSettings.new()
	KeyBook.give(settings, &"map", _key(KEY_TAB))
	equal([KeyBook.key(settings, &"map"), KeyBook.key(settings, &"view")], [KEY_TAB, KEY_M], "nobody is left without a key")
	KeyBook.give(settings, &"map", _key(KEY_M))
	check(settings.keys.is_empty(), "nothing is kept of what is as usual")
	KeyBook.give(settings, &"map", _key(KEY_R))
	equal([KeyBook.key(settings, &"map"), KeyBook.key(settings, &"redraw")], [KEY_R, KEY_R], "one works in the field, the other one with the cards")
	KeyBook.give(settings, &"lock", _button(JOY_BUTTON_A))
	equal([&"lock", &"map", &"confirm"].map(func(what: StringName) -> int: return KeyBook.button(settings, what)), [JOY_BUTTON_A, JOY_BUTTON_A, JOY_BUTTON_Y], "the button for choosing never gets lost")


func test_some_always_stay() -> void:
	check(not KeyBook.is_free(_key(KEY_ESCAPE), &"view") and not KeyBook.is_free(_key(KEY_LEFT), &"view"), "Esc and the arrows")
	check(not KeyBook.is_free(_button(JOY_BUTTON_DPAD_UP), &"view"), "the d-pad")
	check(not KeyBook.is_free(_button(JOY_BUTTON_X), &"up"), "directions are for the stick")
	var trigger: InputEventJoypadMotion = InputEventJoypadMotion.new()
	trigger.axis = JOY_AXIS_TRIGGER_RIGHT
	trigger.axis_value = 1.0
	check(KeyBook.is_free(trigger, &"view"), "a trigger can be taken")
	var settings: GameSettings = GameSettings.new()
	KeyBook.give(settings, &"view", trigger)
	KeyBook.apply(settings)
	check(InputMap.event_is_action(trigger, "switch_arrangement"), "and works")
	_as_usual()


func test_every_entry_waits() -> void:
	var flow: MenuFlow = MenuFlow.new(Profiles.evenings())
	flow.open(KeysPage.new())
	var page: KeysPage = flow.page()
	for what: StringName in KeyBook.ORDER:
		flow.choose_entry(what)
		check(flow.page() == page and page.listens() and flow.marked() == what, "%s waits for a key" % what)
		page.back()


func test_it_is_saved() -> void:
	var settings: GameSettings = GameSettings.new()
	KeyBook.give(settings, &"view", _key(KEY_F9))
	KeyBook.give(settings, &"view", _button(JOY_BUTTON_RIGHT_STICK))
	var again: GameSettings = GameSettings.new()
	again.restore(JSON.parse_string(JSON.stringify(settings.to_table())) as Dictionary)
	equal([again.keys, again.buttons], [settings.keys, settings.buttons], "as it was")
	again.restore({ "keys": { "nonsense": 5, "view": "x" }, "buttons": 3 })
	check(again.keys.is_empty() and again.buttons.is_empty(), "a broken save has the usual ones")


func test_the_page_waits_for_a_key() -> void:
	var main: Main = (load("res://src/main/main.tscn") as PackedScene).instantiate()
	main.profile = Profiles.evenings()
	tree.root.add_child(main)
	while not main.menus.lower.view is TitleLower:
		await tree.process_frame
	var flow: MenuFlow = main.menus.flow
	flow.open(KeysPage.new())
	var page: KeysPage = flow.page()
	flow.choose_entry(&"view")
	check(page.listens(), "it waits")
	_press(main, _key(KEY_UP))
	await tree.process_frame
	check(page.listens() and flow.marked() == &"view", "an arrow is refused and does not move the mark")
	var before: ScreenArrangement.Mode = main.arrangement.mode
	_press(main, _key(KEY_F9))
	for i: int in 4:
		await tree.process_frame
	equal(KeyBook.key(main.profile.settings, &"view"), KEY_F9, "taken")
	equal(main.arrangement.mode, before, "but not used at the same moment")
	check(not page.listens() and flow.page() == page, "and the page goes on as usual")
	flow.choose_entry(&"map")
	_press(main, _key(KEY_ESCAPE))
	for i: int in 4:
		await tree.process_frame
	check(flow.page() == page and not page.listens(), "Esc only stops the waiting")
	equal(KeyBook.key(main.profile.settings, &"map"), KEY_M, "and nothing has changed")
	flow.choose_entry(&"reset")
	check(main.profile.settings.keys.is_empty(), "all as usual")
	for code: Key in [KEY_UP, KEY_F9, KEY_ESCAPE]:
		var released: InputEventKey = _key(code)
		released.pressed = false
		Input.parse_input_event(released)
	main.queue_free()
	_as_usual()


## Without a screen nobody hands it on to the nodes.
func _press(main: Main, event: InputEvent) -> void:
	Input.parse_input_event(event)
	if DisplayServer.get_name() == "headless":
		main.menus._input(event)


func _as_usual() -> void:
	KeyBook.apply(GameSettings.new())


func _key(code: Key) -> InputEventKey:
	var event: InputEventKey = InputEventKey.new()
	event.physical_keycode = code
	event.pressed = true
	return event


func _button(number: JoyButton) -> InputEventJoypadButton:
	var event: InputEventJoypadButton = InputEventJoypadButton.new()
	event.button_index = number
	event.pressed = true
	return event
