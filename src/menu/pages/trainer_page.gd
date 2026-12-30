class_name TrainerPage
extends MenuPage
## The trainer of the player with every part that can be changed, and the title.

const TITLE: StringName = &"title"


func _init() -> void:
	list = MenuList.new()


func read() -> void:
	var all: Array[StringName] = []
	for part: String in TrainerBook.KEYS:
		all.append(StringName(part))
	all.append(TITLE)
	list.fill(all, 1, 42.0)


func title() -> String:
	return Say.text("TRAINER")


func rows() -> Array[Array]:
	return [[LIST], [BACK]]


func heights() -> Array[float]:
	return [214.0, 56.0]


func kind(entry: StringName) -> PokeType.Kind:
	return PokeType.Kind.NORMAL if entry == BACK else PokeType.Kind.ELECTRIC if entry == TITLE else PokeType.Kind.FLYING


func look(entry: StringName) -> EntryLook:
	if entry == BACK:
		return super(entry)
	if entry == TITLE:
		return EntryLook.make(Say.text("TITEL"), Lettering.SMALL, [profile.title() if profile.title() else Say.text("Keiner")], kind(entry))
	var part: TrainerBook.Part = TrainerBook.KEYS.find(String(entry)) as TrainerBook.Part
	return EntryLook.make(Say.text(TrainerBook.PART_TITLES[part]), Lettering.SMALL, [TrainerBook.choice(part, profile.trainer.worn(part)).title], kind(entry))


func upper_key(_entry: StringName) -> String:
	return "trainer " + profile.trainer.key()


func poster(_entry: StringName) -> Poster:
	return portrait(profile)


## The trainer as it is now.
static func portrait(of: Profile) -> Poster:
	var show: Poster = Poster.make(PokeType.Kind.FLYING, Say.text("TRAINER"), of.title().to_upper(), [coins_text(of), Say.text("%d von %d Extras") % [of.trainer.count_things(), TrainerBook.count_things()], Say.text("Trainer-ID %s") % of.trainer_id()], TrainerPicture.hero(of.trainer))
	show.flock = Flock.of(show.kind, of)
	return show


static func coins_text(of: Profile) -> String:
	return LocalText.many(of.purse.coins, Say.text("Münze"), Say.text("Münzen"))


func choose(entry: StringName) -> void:
	if entry == TITLE:
		flow.open(TitlesPage.new())
	else:
		flow.open(TrainerPartPage.new(TrainerBook.KEYS.find(String(entry)) as TrainerBook.Part))
