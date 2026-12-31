class_name ChallengeBuildPage
extends MenuPage
## Puts a challenge together. Every setting is an entry, long lists have a page of their own.

var challenge: Challenge


func read() -> void:
	if challenge == null:
		challenge = profile.new_challenge(profile.arenas()[0])


func title() -> String:
	return Say.text("ERSTELLEN")


func rows() -> Array[Array]:
	return [[&"arena", &"boss"], [&"aim", &"grade"], [&"rules", &"type"], [&"done", BACK]]


func heights() -> Array[float]:
	return [64.0, 64.0, 64.0, 60.0]


func kind(_entry: StringName) -> PokeType.Kind:
	return ArenaTable.find(challenge.arena).types[0]


func look(entry: StringName) -> EntryLook:
	match entry:
		&"arena":
			return EntryLook.make(Say.text("ARENA"), Lettering.SMALL, [ArenaTable.find(challenge.arena).title], kind(entry))
		&"boss":
			return EntryLook.make(Say.text("BOSS"), Lettering.SMALL, [SpeciesBook.record(challenge.boss).title if challenge.boss > 0 else Say.text("Überraschung")], kind(entry))
		&"aim":
			return EntryLook.make(Say.text("ZIEL"), Lettering.SMALL, [Say.text(Challenge.AIMS[challenge.aim]).capitalize()], kind(entry))
		&"grade":
			return EntryLook.make(Say.text(RoundMode.GRADES[challenge.grade]), Lettering.SMALL, [Say.text("Schwierigkeit")], kind(entry))
		&"rules":
			return EntryLook.make(Say.text("REGELN"), Lettering.SMALL, [Say.text("%d aktiv") % challenge.rules.size()], kind(entry))
		&"type":
			return EntryLook.make(Say.text("TYP"), Lettering.SMALL, [PokeType.title(challenge.type as PokeType.Kind) if challenge.type >= 0 else Say.text("Alle erlaubt")], kind(entry))
		&"done":
			return EntryLook.make(Say.text("FERTIG"), Lettering.MEDIUM, [], kind(entry))
	return super(entry)


func upper_key(_entry: StringName) -> String:
	return "build " + challenge.code()


func poster(_entry: StringName) -> Poster:
	return ChallengePage.about(challenge)


func choose(entry: StringName) -> void:
	match entry:
		&"arena": _pick(ChallengePickPage.What.ARENA, func(value: int) -> void: challenge.arena = Challenge.ARENAS[value])
		&"boss": _pick(ChallengePickPage.What.BOSS, func(value: int) -> void: challenge.boss = value)
		&"type": _pick(ChallengePickPage.What.TYPE, func(value: int) -> void: challenge.type = value)
		&"rules": flow.open(ChallengeRulesPage.new(challenge))
		&"done": flow.open(ChallengeStartPage.new(challenge.copy()))
		&"aim":
			challenge.aim = (challenge.aim + 1) % Challenge.Aim.size() as Challenge.Aim
			_show()
		&"grade":
			challenge.grade = (challenge.grade + 1) % RoundMode.GRADES.size()
			_show()


func _pick(what: ChallengePickPage.What, take: Callable) -> void:
	var page: ChallengePickPage = ChallengePickPage.new(what)
	page.picked.connect(take)
	flow.open(page)


func _show() -> void:
	flow.refresh()
	flow.change_picture()
