class_name LeaguePage
extends DeparturePage
## The Elite Four of a generation and the champion. Whoever has all badges of the generation can go there, the others see how many are missing.

var _league: int = 0
var _is_free: bool = false


func read() -> void:
	if _league == 0:
		_league = profile.open_leagues()[-1] if not profile.open_leagues().is_empty() else profile.open_generation()
	_is_free = _league in profile.open_leagues()
	setup = profile.league_setup(_league, leader, grade)
	arena = setup.stage.arena
	leader = setup.leader
	_best = profile.best_leader(arena)
	_seed = setup.world_seed


func title() -> String:
	return Say.text("TOP VIER")


func rows() -> Array[Array]:
	return [[&"go" if _is_free else NOTE], [&"leader"], [&"league", &"grade"], [BACK]]


func first() -> StringName:
	return &"go" if _is_free else &"league"


func look(entry: StringName) -> EntryLook:
	match entry:
		NOTE:
			return EntryLook.make(Say.text("GESPERRT"), Lettering.LARGE, [Say.text("Orden: %d von %d") % [_badges(), GymBook.EACH]], kind(entry))
		&"go":
			return EntryLook.make(Say.text("START"), Lettering.LARGE, [Say.text(RoundMode.TEXTS[RoundMode.Kind.LEAGUE])], kind(entry), HeroBook.picture(LeagueBook.champion(_league).species))
		&"league":
			return EntryLook.make(Say.text("GENERATION %d") % _league, Lettering.SMALL, [Say.text("Champ: %s") % LeagueBook.champion(_league).title], kind(entry))
	return super(entry)


func _badges() -> int:
	return GymBook.of(_league).filter(func(gym: GymBook.Gym) -> bool: return gym.id in profile.badges()).size()


func upper_key(entry: StringName) -> String:
	return "league %d %s %s" % [_league, super(entry), entry == &"leader"]


func poster(entry: StringName) -> Poster:
	if entry == &"leader":
		return super(entry)
	var names: PackedStringArray = []
	for member: LeagueBook.Member in LeagueBook.of(_league):
		names.append(member.title)
	var champion: LeagueBook.Member = LeagueBook.champion(_league)
	var show: Poster = Poster.make(champion.type, Say.text("TOP VIER"), Say.text("GENERATION %d") % _league,
			Lettering.wrap(Lettering.TEXT, ", ".join(names.slice(0, -1)), 200.0), HeroBook.picture(champion.species))
	show.lines.append(Say.text("Champ: %s") % champion.title)
	if not _is_free:
		show.lines.append(Say.text("Dafür brauchst du alle %d Orden.") % GymBook.EACH)
	return show


func _turn_on(entry: StringName) -> void:
	if entry != &"league":
		super(entry)
		return
	_league = _league % profile.open_generation() + 1
	flow.refresh()
	flow.change_picture()
