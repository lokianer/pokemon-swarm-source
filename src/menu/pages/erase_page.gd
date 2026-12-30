class_name ErasePage
extends MenuPage
## Asks before everything is deleted. The mark stands on the way back.


func title() -> String:
	return Say.text("LÖSCHEN")


func rows() -> Array[Array]:
	return [[NOTE], [&"keep"], [&"erase_now"]]


func heights() -> Array[float]:
	return [96.0, 84.0, 90.0]


func first() -> StringName:
	return &"keep"


func kind(entry: StringName) -> PokeType.Kind:
	return PokeType.Kind.DARK if entry != &"keep" else PokeType.Kind.STEEL


func look(entry: StringName) -> EntryLook:
	match entry:
		NOTE:
			return EntryLook.make(Say.text("ALLES LÖSCHEN?"), Lettering.LARGE, [Say.text("Kann nicht rückgängig gemacht werden.")])
		&"keep":
			return EntryLook.make(Say.text("BEHALTEN"), Lettering.LARGE, [Say.text("Zurück zu den Einstellungen")], kind(entry))
	return EntryLook.make(Say.text("LÖSCHEN"), Lettering.LARGE, [Say.text("Pokémon, Statistik und Einstellungen")], kind(entry))


func upper_key(_entry: StringName) -> String:
	return "erase"


func poster(_entry: StringName) -> Poster:
	return TransferPage.summary(profile, profile.has_run(), Say.text("SPIELSTAND"))


func choose(entry: StringName) -> void:
	if entry == &"keep":
		flow.back()
		return
	profile.erase()
	flow.open_title()
