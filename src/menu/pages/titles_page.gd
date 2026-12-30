class_name TitlesPage
extends MenuPage
## All titles, those that have been earned first.

const NONE: StringName = &"none"

var _counts: Dictionary[StringName, int] = {}


func _init() -> void:
	list = MenuList.new()


func read() -> void:
	var earned: Array[StringName] = [NONE]
	var others: Array[StringName] = []
	for id: StringName in TitleBook.all():
		_counts[id] = TitleBook.count(id, profile)
		if _is_earned(id):
			earned.append(id)
		else:
			others.append(id)
	list.fill(earned + others, 1, 42.0)


func title() -> String:
	return Say.text("TITEL")


func rows() -> Array[Array]:
	return [[LIST], [BACK]]


func heights() -> Array[float]:
	return [214.0, 56.0]


func first() -> StringName:
	return profile.trainer.title if profile.title() else NONE


func _is_earned(entry: StringName) -> bool:
	return entry == NONE or _counts[entry] >= TitleBook.goal(entry)


func kind(entry: StringName) -> PokeType.Kind:
	if entry == BACK or entry == NONE:
		return PokeType.Kind.NORMAL
	return TitleBook.type_of(entry) as PokeType.Kind if TitleBook.type_of(entry) >= 0 else PokeType.Kind.ELECTRIC


func look(entry: StringName) -> EntryLook:
	if entry == BACK:
		return super(entry)
	if entry == NONE:
		var none: EntryLook = EntryLook.make(Say.text("KEIN TITEL"), Lettering.SMALL, [], kind(entry))
		if profile.title() == "":
			none.facts.append(Say.text("Ausgewählt"))
		return none
	var row: EntryLook = EntryLook.make(TitleBook.text(entry).to_upper(), Lettering.SMALL, [], kind(entry))
	row.is_pale = not _is_earned(entry)
	row.facts.append(_progress(entry) if row.is_pale else Say.text("Ausgewählt") if profile.trainer.title == entry else Say.text("Verdient"))
	return row


func _progress(entry: StringName) -> String:
	return Say.text("%s von %s") % [LocalText.count(_counts[entry]), LocalText.count(TitleBook.goal(entry))]


func upper_key(entry: StringName) -> String:
	return super(entry) + " " + profile.trainer.title


func poster(entry: StringName) -> Poster:
	if entry == BACK or entry == NONE:
		return TrainerPage.portrait(profile)
	var show: Poster = Poster.make(kind(entry), Say.text("TITEL"), TitleBook.text(entry).to_upper(), [TitleBook.task(entry), _progress(entry)], TrainerPicture.hero(profile.trainer))
	show.share = float(_counts[entry]) / TitleBook.goal(entry)
	show.flock = Flock.of(show.kind, profile)
	return show


func choose(entry: StringName) -> void:
	if _is_earned(entry):
		profile.choose_title(&"" if entry == NONE else entry)
		flow.refresh()
		flow.change_picture()
