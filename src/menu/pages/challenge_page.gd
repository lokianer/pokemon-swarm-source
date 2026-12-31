class_name ChallengePage
extends MenuPage
## Own challenges: put one together, enter the code of somebody else, or play one of the last ones again.

const _ENTRY: String = "code_"


func _init() -> void:
	list = MenuList.new()


func read() -> void:
	var all: Array[StringName] = []
	for entry: ChallengeBook.Entry in profile.challenges.entries:
		all.append(StringName(_ENTRY + entry.code))
	list.fill(all, 1, 42.0)


func title() -> String:
	return Say.text("HERAUSFORDERUNG")


func rows() -> Array[Array]:
	if list.entries.is_empty():
		return [[&"new"], [&"enter"], [BACK]]
	return [[&"new", &"enter"], [LIST], [BACK]]


func heights() -> Array[float]:
	if list.entries.is_empty():
		return [90.0, 90.0, 60.0]
	return [64.0, 160.0, 50.0]


func _played(entry: StringName) -> ChallengeBook.Entry:
	return profile.challenges.find(String(entry).trim_prefix(_ENTRY)) if list.has(entry) else null


func kind(entry: StringName) -> PokeType.Kind:
	return ArenaTable.find(_played(entry).challenge().arena).types[0] if _played(entry) else PokeType.Kind.FIGHTING


func look(entry: StringName) -> EntryLook:
	match entry:
		&"new":
			return EntryLook.make(Say.text("ERSTELLEN"), Lettering.MEDIUM, [Say.text("Eigene Regeln")], kind(entry))
		&"enter":
			return EntryLook.make(Say.text("CODE EINGEBEN"), Lettering.SMALL, [Say.text("Von Freunden")], kind(entry))
	var played: ChallengeBook.Entry = _played(entry)
	if played == null:
		return super(entry)
	var row: EntryLook = EntryLook.make(ArenaTable.find(played.challenge().arena).title.to_upper(), Lettering.SMALL, [best_text(played)], kind(entry))
	row.number = played.challenge().boss
	return row


## "Bestzeit 4:12"
static func best_text(played: ChallengeBook.Entry) -> String:
	if played.seconds == 0:
		return Say.text("Noch nicht geschafft")
	return (Say.text("Bestzeit %s") if played.challenge().is_race() else Say.text("Rekord %s")) % RoundResult.time_text(played.seconds)


func poster(entry: StringName) -> Poster:
	var played: ChallengeBook.Entry = _played(entry)
	if played:
		var show: Poster = about(played.challenge())
		show.lines.append(best_text(played))
		return show
	var plain: Poster = Poster.make(kind(entry), title(), Say.text("EIGENE RUNDE"), [Say.text("Wähle Arena, Boss und Regeln."), Say.text("Teile den Code mit Freunden.")], HeroBook.picture(68))
	if entry == &"enter":
		plain.headline = Say.text("CODE")
		plain.lines = [Say.text("12 Zeichen. Gleiche Welt,"), Say.text("gleiche Gegner, gleicher Boss.")]
	plain.flock = Flock.of(plain.kind, profile)
	return plain


## A challenge at a glance.
static func about(challenge: Challenge) -> Poster:
	var arena: ArenaTable.Arena = ArenaTable.find(challenge.arena)
	var show: Poster = Poster.make(arena.types[0], Say.text(Challenge.AIMS[challenge.aim]), arena.title.to_upper(), [boss_name(challenge)],
			HeroBook.picture(challenge.boss) if challenge.boss > 0 else null)
	var special: Array[String] = challenge.texts()
	if not special.is_empty():
		show.lines.append_array(Lettering.wrap(Lettering.TEXT, ", ".join(special), 200.0))
	return show


static func boss_name(challenge: Challenge) -> String:
	return Say.text("Boss: %s") % (SpeciesBook.record(challenge.boss).title if challenge.boss > 0 else Say.text("Überraschung"))


func choose(entry: StringName) -> void:
	match entry:
		&"new": flow.open(ChallengeBuildPage.new())
		&"enter": flow.open(CodePage.new())
		_: flow.open(ChallengeStartPage.new(_played(entry).challenge()))
