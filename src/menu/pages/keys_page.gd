class_name KeysPage
extends MenuPage
## Gives another key or another button of the gamepad to what the game can do. Choose an entry, then press the new one. It works at once and
## is saved when the page is left.

const _PATIENCE: float = 6.0 # seconds until it stops waiting, for somebody with only a gamepad
const _LINE: float = 190.0

var _wanted: StringName = &"" # the entry that waits for a key
var _left: float = 0.0
var _note: String = ""
var _heard_at: int = -10


func _init() -> void:
	list = MenuList.new()


func read() -> void:
	list.fill(KeyBook.ORDER, 1, 34.0)


func title() -> String:
	return Say.text("TASTEN")


func rows() -> Array[Array]:
	return [[LIST], [BACK, &"reset"]]


func heights() -> Array[float]:
	return [220.0, 50.0]


func kind(entry: StringName) -> PokeType.Kind:
	return PokeType.Kind.ELECTRIC if entry == _wanted and _wanted else PokeType.Kind.STEEL


func look(entry: StringName) -> EntryLook:
	if entry == &"reset":
		return EntryLook.make(Say.text("STANDARD"), Lettering.MEDIUM, [], PokeType.Kind.STEEL)
	return super(entry)


func closed() -> void:
	profile.save()


## While it waits, and for the moment after it, nothing that is pressed does what it usually does.
func listens() -> bool:
	return _wanted != &"" or Engine.get_process_frames() - _heard_at < 2


func hear(event: InputEvent) -> bool:
	if _wanted == &"":
		return false
	var number: int = KeyBook.number_of(event)
	if number == KeyBook.NOTHING:
		return false
	_heard_at = Engine.get_process_frames()
	if event is InputEventKey and number == KEY_ESCAPE:
		_stop("")
	elif KeyBook.is_free(event, _wanted):
		KeyBook.give(profile.settings, _wanted, event)
		_stop("")
	else:
		_note = Say.text("Fest belegt. Nimm eine andere.")
		flow.change_picture()
	return true


func step(delta: float) -> void:
	if _wanted == &"":
		return
	_left -= delta
	if _left <= 0.0 or marked != _wanted:
		_stop("")


func choose(entry: StringName) -> void:
	if entry == &"reset":
		KeyBook.reset(profile.settings)
		_stop(Say.text("Alle Tasten wie am Anfang."))
		return
	_wanted = entry
	_left = _PATIENCE
	_note = ""
	flow.change_picture()


func back() -> bool:
	if _wanted == &"":
		return false
	_stop("")
	return true


func _stop(note: String) -> void:
	_wanted = &""
	_note = note
	flow.change_picture()


# --- Looks

func _names(entry: StringName) -> String:
	var held: String = KeyBook.key_name(KeyBook.key(profile.settings, entry))
	return "%s / %s" % [held, KeyBook.button_name(KeyBook.button(profile.settings, entry))] if KeyBook.button_can_change(entry) else held


func draw_cell(on: CanvasItem, entry: StringName, area: Rect2, view: EntriesLower) -> void:
	var here: bool = entry == marked
	var light: PackedColorArray = Ramp.of(kind(entry)) if here else view.ramp
	Slant.fill(on, area.grow_individual(0, 0, 0, -2), light[Ramp.DEEP] if here else light[Ramp.INK])
	if here:
		view.draw_frame(on, area.grow_individual(0, 0, 0, -2), light[Ramp.LIGHT])
	var line: float = area.position.y + 21.0
	var word: Color = light[Ramp.GLOW] if here else Ramp.pale(view.ramp)
	Lettering.write(on, Lettering.SMALL, Slant.to_screen(area.position.x + 14.0, line).floor(), Say.text(KeyBook.TITLES[entry]), word)
	Lettering.write_right(on, Lettering.SMALL, Slant.to_screen(area.end.x - 20.0, line).floor(), "..." if entry == _wanted else _names(entry), light[Ramp.LIGHT] if here else word)


func upper_key(entry: StringName) -> String:
	return "" if entry == BACK and not _note else "keys %s %s %s %s %s" % [entry, _wanted, _note, profile.settings.keys, profile.settings.buttons]


func poster(entry: StringName) -> Poster:
	var lines: Array[String] = []
	var head: String = Say.text("TASTEN")
	if KeyBook.TITLES.has(entry):
		head = Say.text("TASTE DRÜCKEN") if entry == _wanted else KeyBook.key_name(KeyBook.key(profile.settings, entry))
		lines = Lettering.wrap(Lettering.TEXT, Say.text(KeyBook.TEXTS[entry]), _LINE)
		if entry == _wanted:
			lines.assign([Say.text("Tastatur oder Gamepad") if KeyBook.button_can_change(entry) else Say.text("Tastatur"), Say.text("Esc: abbrechen")])
		elif KeyBook.button_can_change(entry):
			lines.append(Say.text("Gamepad: %s") % KeyBook.button_name(KeyBook.button(profile.settings, entry)))
	else:
		lines = Lettering.wrap(Lettering.TEXT, Say.text("Setzt alle Tasten zurück."), _LINE)
	if _note:
		lines.append(_note)
	return Poster.make(kind(entry), Say.text(KeyBook.TITLES[entry]) if KeyBook.TITLES.has(entry) else title(), head, lines, HeroBook.picture(137))
