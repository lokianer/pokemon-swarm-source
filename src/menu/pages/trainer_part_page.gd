class_name TrainerPartPage
extends MenuPage
## Everything to choose from for one part of the trainer, as pictures. The marked one is tried on above. What costs coins asks once more.

const _COLUMNS: int = 4
const _PITCH: float = 68.0

var part: TrainerBook.Part

var _asked: StringName = &"" # pressed once, the next time it is bought


func _init(new_part: TrainerBook.Part = TrainerBook.Part.HEAD) -> void:
	part = new_part
	list = MenuList.new()


func read() -> void:
	list.fill(TrainerBook.ids(part), _COLUMNS, _PITCH)


func step(_delta: float) -> void:
	if marked != _asked:
		_asked = &""


func title() -> String:
	return Say.text(TrainerBook.PART_TITLES[part])


func rows() -> Array[Array]:
	return [[LIST], [BACK]]


func heights() -> Array[float]:
	return [214.0, 56.0]


func first() -> StringName:
	return profile.trainer.worn(part)


func kind(entry: StringName) -> PokeType.Kind:
	return PokeType.Kind.NORMAL if entry == BACK else PokeType.Kind.FLYING


func _state(choice: TrainerBook.Choice) -> String:
	if _is_worn(choice.id):
		return Say.text("Ausgewählt")
	if profile.trainer.owns(part, choice.id):
		return Say.text("Gekauft") if choice.price > 0 else ""
	var price: int = profile.trainer.price(part, choice.id)
	return LocalText.many(price, Say.text("Münze"), Say.text("Münzen")) if price > 0 else Say.text("Kostenlos")


func _is_worn(id: StringName) -> bool:
	return profile.trainer.worn(part) == id and profile.trainer.owns(part, id)


func look(entry: StringName) -> EntryLook:
	if entry == BACK:
		return super(entry)
	var choice: TrainerBook.Choice = TrainerBook.choice(part, entry)
	var state: String = _state(choice)
	var row: EntryLook = EntryLook.make(choice.title.to_upper(), Lettering.SMALL, [], kind(entry))
	if state:
		row.facts.append(state)
	row.is_pale = not profile.purse.can_pay(profile.trainer.price(part, entry))
	return row


## Hair is shown without a hat on it.
func _trying(id: StringName) -> TrainerLook:
	var shown: TrainerLook = profile.trainer.trying(part, id)
	return shown.trying(TrainerBook.Part.HEAD, TrainerBook.NONE) if part in [TrainerBook.Part.STYLE, TrainerBook.Part.HAIR] else shown


func draw_cell(on: CanvasItem, entry: StringName, area: Rect2, view: EntriesLower) -> void:
	var light: PackedColorArray = view.ramp
	var is_marked: bool = entry == marked
	var inner: Rect2 = area.grow_individual(-1, 0, -1, -2)
	Slant.fill(on, inner, light[Ramp.MID] if is_marked else light[Ramp.DEEP] if _is_worn(entry) else light[Ramp.INK])
	var feet: Vector2 = Slant.to_screen(area.get_center().x, area.end.y - 14.0)
	on.draw_texture_rect(TrainerPicture.small(_trying(entry)), Rect2((feet - Vector2(32, 61)).floor(), Vector2(64, 64)), false, Color(0, 0, 0, 0))
	var price: int = profile.trainer.price(part, entry)
	if price > 0:
		var color: Color = light[Ramp.GLOW] if is_marked else light[Ramp.LIGHT] if profile.purse.can_pay(price) else light[Ramp.LIGHT].lerp(light[Ramp.INK], 0.5)
		Lettering.write(on, Lettering.FINE, Slant.to_screen(area.get_center().x - 10.0, area.end.y - 5.0).floor(), LocalText.count(price), color, light[Ramp.INK])
	if is_marked or _is_worn(entry):
		view.draw_frame(on, inner, light[Ramp.GLOW] if is_marked else light[Ramp.LIGHT])


func upper_key(entry: StringName) -> String:
	return super(entry) + " %d %s %s" % [part, _asked, profile.trainer.key()]


func poster(entry: StringName) -> Poster:
	if entry == BACK:
		return TrainerPage.portrait(profile)
	var choice: TrainerBook.Choice = TrainerBook.choice(part, entry)
	var show: Poster = Poster.make(kind(entry), title(), choice.title.to_upper(), [], TrainerPicture.hero(_trying(entry)))
	show.flock = Flock.of(show.kind, profile)
	var state: String = _state(choice)
	if state:
		show.lines.append(state)
	if not profile.trainer.owns(part, entry):
		var price: int = profile.trainer.price(part, entry)
		if price == 0:
			show.lines.append(Say.text("Jede weitere kostet Münzen"))
		else:
			show.lines.append(Say.text("Du hast %s") % LocalText.count(profile.purse.coins))
		if _asked == entry:
			show.lines.append(Say.text("Nochmal drücken zum Kaufen") if price > 0 else Say.text("Nochmal drücken zum Wählen"))
		elif not profile.purse.can_pay(price):
			show.lines.append(Say.text("Zu wenig Münzen"))
	return show


func choose(entry: StringName) -> void:
	if not profile.trainer.owns(part, entry):
		if not profile.purse.can_pay(profile.trainer.price(part, entry)):
			return
		if _asked != entry:
			_asked = entry
			flow.change_picture()
			return
	_asked = &""
	if profile.dress(part, entry):
		flow.refresh()
		flow.change_picture()
