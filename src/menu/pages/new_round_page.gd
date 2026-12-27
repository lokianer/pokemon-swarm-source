class_name NewRoundPage
extends MenuPage
## A round waits to go on and another one is about to begin. There is only room for one, so this asks first.

var setup: RoundSetup


func _init(wanted: RoundSetup = null) -> void:
	setup = wanted


func read() -> void:
	if setup == null:
		setup = profile.setup_for(GoalPosters.partner(profile), profile.offers()[0].arena)


func title() -> String:
	return Say.text("NEUE RUNDE")


func rows() -> Array[Array]:
	return [[NOTE], [&"continue"], [&"new"], [BACK]]


func heights() -> Array[float]:
	return [74.0, 80.0, 66.0, 50.0]


func first() -> StringName:
	return &"continue"


func kind(entry: StringName) -> PokeType.Kind:
	return PokeType.Kind.DARK if entry == &"new" else SavedRound.light(profile)


func look(entry: StringName) -> EntryLook:
	match entry:
		NOTE:
			return EntryLook.make(Say.text("NEUE RUNDE?"), Lettering.LARGE, [Say.text("Die gespeicherte Runde wird gelöscht.")])
		&"continue":
			return SavedRound.look(profile)
		&"new":
			return EntryLook.make(Say.text("NEU STARTEN"), Lettering.MEDIUM, [Say.text("Gespeicherte Runde löschen")], kind(entry))
	return super(entry)


func upper_key(_entry: StringName) -> String:
	return "saved round"


func poster(_entry: StringName) -> Poster:
	return SavedRound.poster(profile)


func choose(entry: StringName) -> void:
	if entry == &"continue":
		flow.go_on_with_saved()
	elif entry == &"new":
		profile.drop_run()
		flow.play(setup)
