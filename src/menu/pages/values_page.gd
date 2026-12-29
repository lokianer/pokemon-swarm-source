class_name ValuesPage
extends PlacesPage
## In the start menu: the values of the own Pokémon and the items it carries.


func title() -> String:
	return Say.text("WERTE")


func rows() -> Array[Array]:
	var taken: int = field.carried().size()
	var last: Array[StringName] = [place("item", 4, taken)]
	if taken > field.round_data.item_slots: # a mega stone comes on top
		last.append(place("item", 5, taken))
	return [[&"values"], [place("item", 0, taken), place("item", 1, taken)], [place("item", 2, taken), place("item", 3, taken)], last, [BACK]]


func heights() -> Array[float]:
	return [54.0, 56.0, 56.0, 56.0, 48.0]


func _item(entry: StringName) -> StatUpgrade:
	return field.carried().keys()[number_of(entry)] as StatUpgrade if String(entry).begins_with("item") else null


func look(entry: StringName) -> EntryLook:
	if is_note(entry):
		return nothing_yet(Say.text("Platz für ein Item"))
	if entry == &"values":
		return EntryLook.make(RoundPosters.leader(field).title.to_upper(), Lettering.LARGE, [Say.text("Level %d") % field.progress.shown()], kind(entry),
				RoundPosters.picture(field), float(field.player.hp) / field.player.max_hp)
	var item: StatUpgrade = _item(entry)
	if item == null:
		return super(entry)
	var level: int = field.carried()[item]
	var full: EntryLook = EntryLook.make(item.title.to_upper(), Lettering.MEDIUM, [Say.text("Stufe %d") % level], kind(entry), item.icon,
			float(level) / item.most_levels if item.most_levels > 0 else -1.0)
	full.times = 2.0
	return full


func upper_key(entry: StringName) -> String:
	return "StartPage item %s" % entry if _item(entry) else "StartPage values"


func poster(entry: StringName) -> Poster:
	return RoundPosters.item(field, _item(entry)) if _item(entry) else RoundPosters.values(field)
