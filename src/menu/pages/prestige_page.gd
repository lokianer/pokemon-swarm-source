class_name PrestigePage
extends MenuPage
## Asks once before the golden frame is given away for a star.

var _number: int


func _init(number: int = 1) -> void:
	_number = number


func title() -> String:
	return Say.text("PRESTIGE")


func rows() -> Array[Array]:
	return [[NOTE], [&"take"], [BACK]]


func heights() -> Array[float]:
	return [110.0, 84.0, 76.0]


func first() -> StringName:
	return BACK


func kind(entry: StringName) -> PokeType.Kind:
	return PokeType.Kind.NORMAL if entry == BACK else PokeType.Kind.ELECTRIC


func look(entry: StringName) -> EntryLook:
	match entry:
		NOTE:
			var note: EntryLook = EntryLook.make(Say.text("STERN HOLEN?"), Lettering.LARGE)
			note.text = Say.text("Der goldene Rahmen geht weg. Die drei Aufgaben beginnen neu und werden schwerer.") if profile.entry(_number).stars < Mastery.HARDEST else Say.text("Der goldene Rahmen geht weg. Die drei Aufgaben beginnen neu.")
			return note
		&"take":
			return EntryLook.make(Say.text("STERN HOLEN"), Lettering.MEDIUM, [Say.text("+%d %% KP und Angriff") % roundi(Prestige.BONUS * 100.0)], kind(entry), HeroBook.picture(_number, profile.is_shiny(_number)))
	return super(entry)


func upper_key(_entry: StringName) -> String:
	return "PrestigePage %d" % _number


func poster(_entry: StringName) -> Poster:
	var stars: int = profile.entry(_number).stars
	var show: Poster = Poster.make(SpeciesBook.record(_number).types[0], Say.text("PRESTIGE"), SpeciesUpper.capitals(profile.entry(_number).title()),
			[Say.text("Sterne: %d von %d") % [stars, Prestige.MOST]], HeroBook.picture(_number, profile.is_shiny(_number)))
	show.flock = Flock.of(show.kind, profile)
	return show


func choose(entry: StringName) -> void:
	if entry == &"take" and profile.take_star(_number):
		flow.back()
