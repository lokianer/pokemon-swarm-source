class_name KeyBook
extends RefCounted
## Which key and which button of a gamepad belong to what, and how the player gives it another one. The usual ones stand in the input map
## of the project. Arrows, Enter, Esc, F1, the keypad, the stick and the d-pad always stay, so nobody can lock themselves out.

enum Where { ALWAYS, FIELD, CARDS }

const NOTHING: int = -1
## Triggers are axes, everything else on a gamepad has a number of its own. In the save they stand behind the buttons.
const TRIGGER: int = 100
const ORDER: Array[StringName] = [&"up", &"left", &"down", &"right", &"confirm", &"step_back", &"menu", &"view", &"map", &"card_1", &"card_2", &"card_3", &"redraw", &"lock"]
const TITLES: Dictionary[StringName, String] = {
	&"up": "HOCH", &"left": "LINKS", &"down": "RUNTER", &"right": "RECHTS", &"confirm": "AUSWÄHLEN", &"step_back": "ZURÜCK", &"menu": "MENÜ", &"view": "BILDSCHIRME",
	&"map": "KARTE", &"card_1": "KARTE 1", &"card_2": "KARTE 2", &"card_3": "KARTE 3", &"redraw": "NEU ZIEHEN", &"lock": "SPERREN",
}
const TEXTS: Dictionary[StringName, String] = {
	&"up": "Laufen und im Menü bewegen.", &"left": "Laufen und im Menü bewegen.", &"down": "Laufen und im Menü bewegen.", &"right": "Laufen und im Menü bewegen.",
	&"confirm": "Nimmt den markierten Eintrag.", &"step_back": "Eine Seite zurück.", &"menu": "Öffnet das Menü in der Runde.", &"view": "Wechselt zwischen ein und zwei Fenstern.",
	&"map": "Karte in der Runde: aus, klein, groß.", &"card_1": "Nimmt die erste Karte.", &"card_2": "Nimmt die zweite Karte.", &"card_3": "Nimmt die dritte Karte.",
	&"redraw": "Zieht neue Karten.", &"lock": "Sperrt eine Karte für die Runde.",
}
const KEY_NAMES: Dictionary[Key, String] = {
	KEY_SPACE: "LEERTASTE", KEY_BACKSPACE: "RÜCKTASTE", KEY_SHIFT: "UMSCHALT", KEY_CTRL: "STRG", KEY_ALT: "ALT", KEY_CAPSLOCK: "FESTSTELL", KEY_DELETE: "ENTF",
	KEY_INSERT: "EINFG", KEY_HOME: "POS1", KEY_END: "ENDE", KEY_PAGEUP: "BILD AUF", KEY_PAGEDOWN: "BILD AB", KEY_TAB: "TAB",
}
const _ACTIONS: Dictionary[StringName, Array] = {
	&"up": [&"move_up"], &"left": [&"move_left", &"card_left"], &"down": [&"move_down"], &"right": [&"move_right", &"card_right"], &"confirm": [&"confirm"],
	&"step_back": [&"menu_back"], &"menu": [&"pause"], &"view": [&"switch_arrangement"], &"map": [&"switch_map"], &"card_1": [&"card_1"], &"card_2": [&"card_2"],
	&"card_3": [&"card_3"], &"redraw": [&"card_redraw"], &"lock": [&"card_lock"],
}
const _WHERE: Dictionary[StringName, Where] = {
	&"map": Where.FIELD, &"card_1": Where.CARDS, &"card_2": Where.CARDS, &"card_3": Where.CARDS, &"redraw": Where.CARDS, &"lock": Where.CARDS,
}
const _FIXED_KEYS: Array[Key] = [KEY_LEFT, KEY_RIGHT, KEY_UP, KEY_DOWN, KEY_ENTER, KEY_KP_ENTER, KEY_ESCAPE, KEY_F1, KEY_KP_1, KEY_KP_2, KEY_KP_3, KEY_META, KEY_PRINT]
const _FIXED_BUTTONS: Array[JoyButton] = [JOY_BUTTON_DPAD_UP, JOY_BUTTON_DPAD_DOWN, JOY_BUTTON_DPAD_LEFT, JOY_BUTTON_DPAD_RIGHT, JOY_BUTTON_GUIDE]
const _BUTTON_NAMES: Dictionary[int, String] = {
	JOY_BUTTON_A: "A", JOY_BUTTON_B: "B", JOY_BUTTON_X: "X", JOY_BUTTON_Y: "Y", JOY_BUTTON_BACK: "SELECT", JOY_BUTTON_START: "START", JOY_BUTTON_LEFT_STICK: "L3",
	JOY_BUTTON_RIGHT_STICK: "R3", JOY_BUTTON_LEFT_SHOULDER: "LB", JOY_BUTTON_RIGHT_SHOULDER: "RB", TRIGGER + JOY_AXIS_TRIGGER_LEFT: "LT", TRIGGER + JOY_AXIS_TRIGGER_RIGHT: "RT",
}
const _PULLED: float = 0.6 # how far a trigger counts as pressed

## As in the project, read before anything is changed.
static var _usual_keys: Dictionary[StringName, int] = {}
static var _usual_buttons: Dictionary[StringName, int] = {}


## Only where somebody sits at a keyboard.
static func is_possible() -> bool:
	return OS.has_feature("pc")


static func key(settings: GameSettings, what: StringName) -> int:
	_read_usual()
	return settings.keys.get(what, _usual_keys[what])


static func button(settings: GameSettings, what: StringName) -> int:
	_read_usual()
	return settings.buttons.get(what, _usual_buttons[what])


## What somebody has pressed can be given away: not a direction, not one of those that always stay.
static func is_free(event: InputEvent, what: StringName) -> bool:
	var number: int = number_of(event)
	if event is InputEventKey:
		return number != KEY_NONE and number not in _FIXED_KEYS
	return number != NOTHING and number not in _FIXED_BUTTONS and button_can_change(what)


## The directions have the stick and the d-pad. The numbers of the cards have no button, and need none.
static func button_can_change(what: StringName) -> bool:
	_read_usual()
	return _usual_buttons[what] != NOTHING


## A key or button that was just pressed, NOTHING for everything else.
static func number_of(event: InputEvent) -> int:
	if event is InputEventKey and event.is_pressed() and not event.is_echo():
		return (event as InputEventKey).physical_keycode
	if event is InputEventJoypadButton and event.is_pressed():
		return (event as InputEventJoypadButton).button_index
	var motion: InputEventJoypadMotion = event as InputEventJoypadMotion
	if motion and motion.axis in [JOY_AXIS_TRIGGER_LEFT, JOY_AXIS_TRIGGER_RIGHT] and motion.axis_value > _PULLED:
		return TRIGGER + motion.axis
	return NOTHING


## Gives it this key or button. If something else has it at the same time, the two change places, so nothing is ever left without one.
static func give(settings: GameSettings, what: StringName, event: InputEvent) -> void:
	var is_key: bool = event is InputEventKey
	var now: Dictionary[StringName, int] = {}
	for other: StringName in ORDER:
		now[other] = key(settings, other) if is_key else button(settings, other)
	var next: int = number_of(event)
	var old: int = now[what]
	if next == old:
		return
	var is_taken: bool = ORDER.any(func(other: StringName) -> bool: return other != what and now[other] == next and _meet(other, what))
	for other: StringName in ORDER if is_taken else [what] as Array[StringName]:
		if now[other] == next:
			now[other] = old
		elif now[other] == old:
			now[other] = next
	var usual: Dictionary[StringName, int] = _usual_keys if is_key else _usual_buttons
	var changed: Dictionary[StringName, int] = {}
	for other: StringName in ORDER:
		if now[other] != usual[other]:
			changed[other] = now[other]
	if is_key:
		settings.keys = changed
	else:
		settings.buttons = changed


static func reset(settings: GameSettings) -> void:
	settings.keys = {}
	settings.buttons = {}


## Writes everything into the input map, where the game reads it.
static func apply(settings: GameSettings) -> void:
	_read_usual()
	for what: StringName in ORDER:
		for action: StringName in _ACTIONS[what]:
			_put(action, key(settings, what), true)
			_put(action, button(settings, what), false)


static func key_name(code: int) -> String:
	var here: int = KEY_NONE if DisplayServer.get_name() == "headless" else DisplayServer.keyboard_get_keycode_from_physical(code as Key) # as it is printed on this keyboard
	var shown: Key = (here if here != KEY_NONE else code) as Key
	if KEY_NAMES.has(shown):
		return Say.text(KEY_NAMES[shown])
	var letter: String = OS.get_keycode_string(shown)
	var sign_: String = char(shown) if shown < KEY_SPECIAL else letter
	return sign_ if not Lettering.has_gaps(Lettering.SMALL, sign_) else letter


static func button_name(number: int) -> String:
	return "-" if number == NOTHING else _BUTTON_NAMES.get(number, "%d" % number)


static func _meet(one: StringName, other: StringName) -> bool:
	var here: Where = _WHERE.get(one, Where.ALWAYS)
	var there: Where = _WHERE.get(other, Where.ALWAYS)
	return here == there or here == Where.ALWAYS or there == Where.ALWAYS


## Only the one that can change is another one, the others of the action stay.
static func _put(action: StringName, number: int, is_key: bool) -> void:
	var is_there: bool = false
	for event: InputEvent in InputMap.action_get_events(action):
		if (event is InputEventKey) != is_key or not _can_change(event):
			continue
		if _number(event) == number:
			is_there = true
		else:
			InputMap.action_erase_event(action, event)
	if not is_there and number != NOTHING:
		InputMap.action_add_event(action, _event(number, is_key))


static func _can_change(event: InputEvent) -> bool:
	var number: int = _number(event)
	return number != NOTHING and (number not in _FIXED_KEYS if event is InputEventKey else number not in _FIXED_BUTTONS)


static func _number(event: InputEvent) -> int:
	if event is InputEventKey:
		return (event as InputEventKey).physical_keycode
	if event is InputEventJoypadButton:
		return (event as InputEventJoypadButton).button_index
	var motion: InputEventJoypadMotion = event as InputEventJoypadMotion
	return TRIGGER + motion.axis if motion and motion.axis in [JOY_AXIS_TRIGGER_LEFT, JOY_AXIS_TRIGGER_RIGHT] else NOTHING


static func _event(number: int, is_key: bool) -> InputEvent:
	if is_key:
		var pressed: InputEventKey = InputEventKey.new()
		pressed.physical_keycode = number as Key
		pressed.device = -1
		return pressed
	if number >= TRIGGER:
		var pulled: InputEventJoypadMotion = InputEventJoypadMotion.new()
		pulled.axis = (number - TRIGGER) as JoyAxis
		pulled.axis_value = 1.0
		pulled.device = -1
		return pulled
	var pushed: InputEventJoypadButton = InputEventJoypadButton.new()
	pushed.button_index = number as JoyButton
	pushed.device = -1
	return pushed


static func _read_usual() -> void:
	if not _usual_keys.is_empty():
		return
	for what: StringName in ORDER:
		_usual_keys[what] = NOTHING
		_usual_buttons[what] = NOTHING
		for event: InputEvent in InputMap.action_get_events(_ACTIONS[what][0] as StringName):
			if _can_change(event):
				(_usual_keys if event is InputEventKey else _usual_buttons)[what] = _number(event)
