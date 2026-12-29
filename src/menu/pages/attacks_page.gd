class_name AttacksPage
extends PlacesPage
## In the start menu: the attacks of the leader and those of its helpers. What the marked one does and has done is told above.


func title() -> String:
	return Say.text("ATTACKEN")


func rows() -> Array[Array]:
	var own: int = field.attacks.slots.size()
	var helping: int = field.helpers.present.size()
	return [
		[place("attack", 0, own), place("attack", 1, own)],
		[place("attack", 2, own), place("attack", 3, own)],
		[place("helper", 0, helping), place("helper", 1, helping)],
		[place("helper", 2, helping), BACK] if helping > field.round_data.most_helpers else [BACK], # from a round that was saved before 1.1.3
	]


func _slot(entry: StringName) -> AttackSlot:
	if String(entry).begins_with("attack"):
		return field.attacks.slots[number_of(entry)]
	return field.helpers.present[number_of(entry)].slot if String(entry).begins_with("helper") else null


func kind(entry: StringName) -> PokeType.Kind:
	return _slot(entry).attack.type if _slot(entry) else super(entry)


func look(entry: StringName) -> EntryLook:
	if is_note(entry):
		return nothing_yet(Say.text("Platz für eine Attacke") if "attack" in entry else Say.text("Platz für einen Helfer"))
	var slot: AttackSlot = _slot(entry)
	if slot == null:
		return super(entry)
	var full: float = float(slot.level) / slot.attack.levels.size()
	if slot.helper:
		return EntryLook.make(slot.helper.title.to_upper(), Lettering.MEDIUM, [slot.attack.title], kind(entry), HeroBook.picture(slot.helper.number, slot.helper.shiny), full)
	return EntryLook.make(slot.attack.title.to_upper(), Lettering.MEDIUM, [Say.text("Stufe %d") % slot.level], kind(entry), slot.attack.icon, full)


func upper_key(entry: StringName) -> String:
	return "StartPage attacks %s" % entry if _slot(entry) else "StartPage attacks"


func poster(entry: StringName) -> Poster:
	return RoundPosters.attack(field, _slot(entry)) if _slot(entry) else RoundPosters.attacks(field)
