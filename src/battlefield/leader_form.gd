class_name LeaderForm
extends RefCounted
## The other form of the leader, for example a mega form: finding its stone, changing into it and back.

const _PUFF: Texture2D = preload("res://assets/effects/hit.png")

## That the leader can take, null without its card or its stone.
var form: SpeciesForm
## Seconds since it has changed.
var clock: float = 0.0

var _field: Battlefield


func _init(field: Battlefield) -> void:
	_field = field


## Once the species of the leader is known.
func restore(data: Dictionary) -> void:
	form = SpeciesForm.find(SaveFile.take_text(data, "form"))
	clock = SaveFile.take_float(data, "form_clock")
	var is_changed: bool = SaveFile.take_bool(data, "is_changed")
	if form and form.number != _field.sheet.species.number:
		form = null
	if form:
		wear(is_changed)


## Only a leader that is ready for a mega form finds a stone, and only one in a round.
func can_find_stone() -> bool:
	return not (form or _field.sheet.is_young or _field.sheet.level < _field.round_data.form_level or _field.pickups.has(Pickups.Kind.STONE) or SpeciesForm.with_stone(_field.sheet.species.number).is_empty())


## Of two forms chance decides.
func leave_stone(at: Vector2) -> void:
	var forms: Array[SpeciesForm] = SpeciesForm.with_stone(_field.sheet.species.number)
	var found: SpeciesForm = forms[_field.dice.randi_range(0, forms.size() - 1)]
	_field.pickups.leave(at + Vector2(0, 14), Pickups.Kind.STONE, SpeciesForm.all().find(found))
	_field.say(Say.text("Fund: %s") % found.stone.title)


## A mega form lasts for a while, then the leader has to wait until it comes back.
func step(delta: float) -> void:
	if form == null or form.lasting:
		return
	clock += delta
	var is_changed: bool = _field.sheet.species.form != null
	if clock >= (_field.round_data.mega_time if is_changed else _field.round_data.mega_pause):
		change(not is_changed)


func change(into: bool) -> void:
	clock = 0.0
	wear(into)
	_field.player.show_species(_field.sheet.species)
	_field.player.walk(Vector2.ZERO)
	_field.player.set_max_hp(_field.sheet.max_hp())
	_field.species_changed.emit(_field.sheet.species)
	if not into:
		_field.effects.play(_PUFF, 5, _field.player.middle(), 14.0)
		return
	_field.hud.flash()
	_field.marks.spread(_field.player.position, 70.0, PokeType.COLORS[_field.sheet.species.types[0]], 0.6, 7.0)
	_field.effects.sparkle(_field.player.middle(), 8, 22.0)
	_field.say("%s!" % form.title)


func wear(into: bool) -> void:
	_field.sheet.species = SpeciesData.leader_as(form, _field.setup.shiny) if into else SpeciesData.leader(_field.sheet.species.number, _field.setup.shiny)
	_field.sheet.power = _field.round_data.mega_power if into and not form.lasting else 1.0
