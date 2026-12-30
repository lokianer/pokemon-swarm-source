class_name NewsPage
extends MenuPage
## What is new. Opens once over the main menu when the game has been updated.

var _news: Array[PackedStringArray] = News.of(News.version())


func title() -> String:
	return Say.text("NEU")


func rows() -> Array[Array]:
	var all: Array[Array] = []
	for i: int in _news.size():
		all.append([_note(i)])
	all.append([&"fine", &"all"])
	return all


func heights() -> Array[float]:
	var all: Array[float] = []
	all.resize(_news.size())
	all.fill(50.0)
	all.append(54.0)
	return all


func first() -> StringName:
	return &"fine"


func kind(entry: StringName) -> PokeType.Kind:
	return PokeType.Kind.ELECTRIC if entry != &"all" else PokeType.Kind.STEEL


func look(entry: StringName) -> EntryLook:
	match entry:
		&"fine":
			return EntryLook.make(Say.text("WEITER"), Lettering.MEDIUM, [], kind(entry))
		&"all":
			return EntryLook.make(Say.text("ALLES LESEN"), Lettering.MEDIUM, [Say.text("Im Browser")], kind(entry))
	for i: int in _news.size():
		if entry == _note(i):
			return EntryLook.make(_news[i][0], Lettering.SMALL, [_news[i][1]], kind(entry))
	return super(entry)


func upper_key(_entry: StringName) -> String:
	return "news"


func poster(_entry: StringName) -> Poster:
	var show: Poster = Poster.make(PokeType.Kind.ELECTRIC, Say.text("NEU IN"), News.version(), [], HeroBook.picture(25))
	show.flock = Flock.of(show.kind, profile)
	return show


func choose(entry: StringName) -> void:
	if entry == &"all":
		WebPage.open(UpdateCheck.PAGE)
	else:
		flow.back()


static func _note(i: int) -> StringName:
	return NOTE if i == 0 else StringName("%s_%d" % [NOTE, i + 1])
