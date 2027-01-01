class_name DaysPage
extends MenuPage
## The copies of the save of the last days. Choosing one shows what is in it and asks before it takes the place of the present save.

var _copies: Dictionary[StringName, SaveTransfer] = {}


func _init() -> void:
	list = MenuList.new()


func read() -> void:
	_copies.clear()
	for day: int in profile.kept_days():
		var copy: SaveTransfer = profile.kept_day(day)
		if copy.problem == SaveTransfer.Problem.NONE:
			_copies[StringName(str(day))] = copy
	list.fill(_copies.keys(), 1, 50.0)


func title() -> String:
	return Say.text("SICHERUNGEN")


func rows() -> Array[Array]:
	return [[LIST], [BACK]]


func heights() -> Array[float]:
	return [214.0, 56.0]


func kind(_entry: StringName) -> PokeType.Kind:
	return PokeType.Kind.STEEL


func look(entry: StringName) -> EntryLook:
	if not _copies.has(entry):
		return super(entry)
	var then: Profile = _copies[entry].preview()
	return EntryLook.make(LocalText.day_of(String(entry).to_int()).to_upper(), Lettering.MEDIUM,
			["%s, %s" % [Say.text("%d Pokémon") % then.owned().size(), LocalText.many(then.numbers.rounds, Say.text("Runde"), Say.text("Runden"))]], kind(entry))


func upper_key(entry: StringName) -> String:
	return "day " + (entry if _copies.has(entry) else &"")


func poster(entry: StringName) -> Poster:
	if not _copies.has(entry):
		return TransferPage.summary(profile, profile.has_run(), Say.text("SPIELSTAND"))
	return TransferPage.summary(_copies[entry].preview(), _copies[entry].has_run(), LocalText.day_of(String(entry).to_int()).to_upper())


func choose(entry: StringName) -> void:
	if _copies.has(entry):
		flow.open(ImportPage.new(_copies[entry], LocalText.day_of(String(entry).to_int()).to_upper()))
