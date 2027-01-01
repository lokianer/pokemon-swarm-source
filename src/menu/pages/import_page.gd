class_name ImportPage
extends MenuPage
## Shows what is in the chosen file or the copy of a day, and asks before it takes the place of the present save.

var transfer: SaveTransfer
## The day of the copy, "" for a file.
var day: String = ""

var _has_failed: bool = false


func _init(from_file: SaveTransfer = null, from_day: String = "") -> void:
	transfer = from_file
	day = from_day


func read() -> void:
	if transfer == null:
		transfer = SaveTransfer.unpack(profile.to_transfer())


func title() -> String:
	return day if day else Say.text("IMPORTIEREN")


func rows() -> Array[Array]:
	return [[NOTE], [&"take"], [BACK]]


func first() -> StringName:
	return BACK if not profile.needs_first_choice() else &"take"


func kind(_entry: StringName) -> PokeType.Kind:
	return PokeType.Kind.STEEL


func look(entry: StringName) -> EntryLook:
	match entry:
		NOTE:
			var now: String = Say.text("Jetzt: %d Pokémon, %s") % [profile.owned().size(), LocalText.many(profile.numbers.rounds, Say.text("Runde"), Say.text("Runden"))]
			return EntryLook.make(Say.text("ERSETZEN?"), Lettering.LARGE, [(Say.text("Hat nicht geklappt.") if day else Say.text("Import fehlgeschlagen.")) if _has_failed else now])
		&"take":
			return EntryLook.make(Say.text("ZURÜCKHOLEN") if day else Say.text("IMPORTIEREN"), Lettering.LARGE, [Say.text("Ersetzt den aktuellen Spielstand")], kind(entry))
	return super(entry)


func upper_key(_entry: StringName) -> String:
	return "import"


func poster(_entry: StringName) -> Poster:
	return TransferPage.summary(transfer.preview(), transfer.has_run(), day if day else Say.text("DATEI"))


func choose(entry: StringName) -> void:
	if entry != &"take":
		return
	_has_failed = profile.take_over(transfer) != OK
	if _has_failed:
		flow.refresh()
	else:
		flow.open_main()
