class_name PlacesPage
extends MenuPage
## In the start menu: the places the leader has, taken or free. What is in the marked one is told above.


## Entry for a place. Those that are free cannot be marked.
static func place(sort: String, i: int, taken: int) -> StringName:
	return StringName("%s%s_%d" % ["" if i < taken else NOTE + "_", sort, i])


static func number_of(entry: StringName) -> int:
	return int(String(entry).get_slice("_", String(entry).get_slice_count("_") - 1))


func nothing_yet(text: String) -> EntryLook:
	var empty: EntryLook = EntryLook.make(Say.text("FREI"), Lettering.MEDIUM, [text], RoundPosters.light(field))
	empty.is_pale = true
	return empty


func kind(_entry: StringName) -> PokeType.Kind:
	return RoundPosters.light(field)
