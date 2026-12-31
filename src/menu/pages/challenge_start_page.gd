class_name ChallengeStartPage
extends DeparturePage
## The last look before a challenge: everything is given, only who leads can be chosen. Here the code can be copied.

var challenge: Challenge

var _is_copied: bool = false


func _init(given: Challenge = null) -> void:
	super()
	challenge = given


func read() -> void:
	if challenge == null:
		challenge = profile.new_challenge(profile.arenas()[0])
	arena = challenge.arena
	_best = profile.best_for(challenge)
	if leader == 0 or not challenge.allows(leader):
		leader = _best
	setup = profile.challenge_setup(challenge, leader)
	leader = setup.leader
	_seed = setup.world_seed


func _is_playable() -> bool:
	return _best > 0


func title() -> String:
	return Say.text("HERAUSFORDERUNG")


func rows() -> Array[Array]:
	if not _is_playable():
		return [[NOTE], [&"copy"], [BACK]]
	return [[&"go"], [&"leader"], [&"copy"], [BACK]]


func heights() -> Array[float]:
	if not _is_playable():
		return [96.0, 60.0, 50.0]
	return [96.0, 68.0, 60.0, 50.0]


func look(entry: StringName) -> EntryLook:
	match entry:
		NOTE:
			return EntryLook.make(Say.text("GESPERRT"), Lettering.LARGE, [Say.text("Dir fehlt ein Pokémon vom Typ %s") % PokeType.title(challenge.type as PokeType.Kind)], kind(entry))
		&"go":
			return EntryLook.make(Say.text("START"), Lettering.LARGE, [Say.text(Challenge.AIM_TEXTS[challenge.aim]), ChallengePage.boss_name(challenge)], kind(entry), HeroBook.picture(setup.stage.boss) if challenge.boss > 0 else null)
		&"copy":
			return EntryLook.make(challenge.code(), Lettering.MEDIUM, [Say.text("Code kopiert") if _is_copied else Say.text("Code kopieren")], kind(entry))
	return super(entry)


func upper_key(entry: StringName) -> String:
	return "challenge %s %s" % [challenge.code(), entry == &"leader"] + (" %d" % leader if entry == &"leader" else "")


func poster(entry: StringName) -> Poster:
	if entry == &"leader":
		return super(entry)
	var show: Poster = ChallengePage.about(challenge)
	var played: ChallengeBook.Entry = profile.challenges.find(challenge.code())
	if played:
		show.lines.append(ChallengePage.best_text(played))
	return show


func choose(entry: StringName) -> void:
	match entry:
		&"copy":
			if DisplayServer.has_feature(DisplayServer.FEATURE_CLIPBOARD):
				DisplayServer.clipboard_set(challenge.code())
				_is_copied = true
			flow.refresh()
		&"leader":
			var choice: PokemonPage = PokemonPage.new(arena)
			choice.only_type = challenge.type
			choice.picked.connect(func(number: int) -> void: leader = number)
			flow.open(choice)
		_:
			super(entry)
