class_name TransferPage
extends MenuPage
## Takes the save to another device: writes it into a file, or reads one. The device shows its own window for choosing the file.

const _FILE: String = "pokemon-swarm.json"

## The page that waits for the window of the device. Nothing else would keep it alive meanwhile.
static var _waiting: TransferPage

var _note: String = ""


func title() -> String:
	return Say.text("SPIELSTAND")


func rows() -> Array[Array]:
	if profile.needs_first_choice():
		return [[&"import"], [BACK]]
	return [[&"export"], [&"import"], [BACK]]


func kind(_entry: StringName) -> PokeType.Kind:
	return PokeType.Kind.STEEL


func look(entry: StringName) -> EntryLook:
	match entry:
		&"export":
			return EntryLook.make(Say.text("EXPORTIEREN"), Lettering.LARGE, [Say.text("Als Datei speichern")], kind(entry))
		&"import":
			return EntryLook.make(Say.text("IMPORTIEREN"), Lettering.LARGE, [Say.text("Aus einer Datei laden")], kind(entry))
	return super(entry)


func upper_key(_entry: StringName) -> String:
	return "transfer " + _note


func poster(entry: StringName) -> Poster:
	var show: Poster = summary(profile, profile.has_run(), Say.text("SPIELSTAND")) if not profile.needs_first_choice() else Poster.make(kind(entry),
			Say.text("SPIELSTAND"), Say.text("IMPORTIEREN"), [], HeroBook.picture(137))
	if _note:
		show.lines.append(_note)
	return show


## What is in a save, at a glance.
static func summary(of: Profile, with_run: bool, kicker: String) -> Poster:
	var lines: Array[String] = [Say.text("%s gespielt") % LocalText.many(of.numbers.rounds, Say.text("Runde"), Say.text("Runden")),
			Say.text("Spielzeit %s") % LocalText.duration(of.numbers.seconds)]
	if with_run:
		lines.append(Say.text("Mit gespeicherter Runde"))
	var show: Poster = Poster.make(PokeType.Kind.STEEL, kicker, Say.text("%d POKÉMON") % of.owned().size(), lines, HeroBook.picture(of.partner()))
	show.flock = Flock.of(show.kind, of)
	return show


func choose(entry: StringName) -> void:
	if not DisplayServer.has_feature(DisplayServer.FEATURE_NATIVE_DIALOG_FILE):
		_tell(Say.text("Auf diesem Gerät nicht möglich."))
		return
	var saving: bool = entry == &"export"
	var filters: PackedStringArray = PackedStringArray() if OS.has_feature("android") else PackedStringArray(["*.json;JSON"]) # Android would hide files whose kind it does not know
	_waiting = self
	var error: Error = DisplayServer.file_dialog_show(Say.text("SPIELSTAND"), OS.get_system_dir(OS.SYSTEM_DIR_DOCUMENTS), _FILE if saving else "", false,
			DisplayServer.FILE_DIALOG_MODE_SAVE_FILE if saving else DisplayServer.FILE_DIALOG_MODE_OPEN_FILE, filters, _on_answered.bind(saving))
	if error != OK:
		_waiting = null
		_tell(Say.text("Auf diesem Gerät nicht möglich."))


static func _on_answered(was_chosen: bool, paths: PackedStringArray, _filter: int, saving: bool) -> void:
	var page: TransferPage = _waiting
	_waiting = null
	if not was_chosen or paths.is_empty() or page == null or page.flow == null or page.flow.page() != page:
		return
	if saving:
		page.write_to(paths[0])
	else:
		page.read_from(paths[0])


func write_to(path: String) -> void:
	_tell(Say.text("Exportiert.") if SaveTransfer.write_file(path, profile) == OK else Say.text("Export fehlgeschlagen."))


func read_from(path: String) -> void:
	var transfer: SaveTransfer = SaveTransfer.read_file(path)
	match transfer.problem:
		SaveTransfer.Problem.NONE: flow.open(ImportPage.new(transfer))
		SaveTransfer.Problem.NEWER: _tell(Say.text("Datei ist aus einer neueren Version."))
		_: _tell(Say.text("Kein gültiger Spielstand."))


func _tell(note: String) -> void:
	_note = note
	flow.refresh()
