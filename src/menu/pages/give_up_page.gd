class_name GiveUpPage
extends MenuPage
## Asks once. Everything but the extra levels of this stage is kept, so it is a way home like any other.


func title() -> String:
	return Say.text("RUNDE BEENDEN")


func rows() -> Array[Array]:
	return [[NOTE], [&"keep_on"], [&"give_up_now"]]


func heights() -> Array[float]:
	return [96.0, 84.0, 90.0]


func kind(entry: StringName) -> PokeType.Kind:
	return PokeType.Kind.DARK if entry != &"keep_on" else RoundPosters.light(field)


func look(entry: StringName) -> EntryLook:
	match entry:
		NOTE:
			return EntryLook.make(Say.text("RUNDE BEENDEN?"), Lettering.LARGE, [Say.text("Level und besiegte Gegner zählen.")])
		&"keep_on":
			return EntryLook.make(Say.text("WEITERSPIELEN"), Lettering.MEDIUM, [Say.text("Zurück zur Runde mit %s") % RoundPosters.leader(field).title], kind(entry), RoundPosters.picture(field))
	return EntryLook.make(Say.text("RUNDE BEENDEN"), Lettering.MEDIUM, [Say.text("Ohne Bonus für diese Etappe")], kind(entry))


func upper_key(entry: StringName) -> String:
	return "StartPage " + ("give_up" if entry == &"give_up_now" else "resume")


func poster(entry: StringName) -> Poster:
	return RoundPosters.give_up(field) if entry == &"give_up_now" else RoundPosters.pause(field)


func choose(entry: StringName) -> void:
	if entry == &"keep_on":
		flow.back_to_round()
	else:
		flow.give_up()
