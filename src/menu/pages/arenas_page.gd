class_name ArenasPage
extends WorldPage
## Where to go next: three arenas that are worth it, or any other one. At a rest it is the way on, with what the running
## round has brought so far.

var offers: Array[ArenaOffer] = []
## The running round at a rest, else null.
var so_far: RoundResult
## The last fight of the running round, null if it is too early for it.
var finale: StageSetup
## Who leads for sure, 0 to take the recommended one.
var leader: int = 0


func _init(running: RoundResult = null, wanted_leader: int = 0) -> void:
	so_far = running
	leader = wanted_leader


func read() -> void:
	super()
	offers = profile.offers(so_far)
	finale = profile.finale(so_far)


func title() -> String:
	return Say.text("ARENEN")


func rows() -> Array[Array]:
	var all: Array[Array] = [[&"0"], [&"1"], [&"2"]]
	if so_far == null:
		all.append([&"all", &"league"])
	all.append([&"challenge", BACK] if so_far == null else [&"finale", BACK] if finale else [BACK])
	return all


func heights() -> Array[float]:
	var all: Array[float] = [70.0, 70.0, 70.0, 54.0]
	if so_far == null:
		all.append(60.0)
	return all


func splits() -> Array[float]:
	return [1.0, 1.0, 1.0, 0.5 if so_far == null else 0.6 if finale else 1.0, 0.6]


func _offer(entry: StringName) -> ArenaOffer:
	return offers[int(entry)] if String(entry).is_valid_int() else null


func arena_of(entry: StringName) -> StringName:
	return _offer(entry).arena if _offer(entry) else finale.arena if entry == &"finale" else &""


func stage_of(arena: StringName) -> StageSetup:
	for offer: ArenaOffer in offers:
		if offer.arena == arena:
			return offer.stage
	return super(arena)


func kind(entry: StringName) -> PokeType.Kind:
	return _offer(entry).types[0] if _offer(entry) else PokeType.Kind.DRAGON if entry == &"league" else PokeType.Kind.PSYCHIC if entry == &"finale" else PokeType.Kind.FIGHTING if entry == &"challenge" else PokeType.Kind.NORMAL


func look(entry: StringName) -> EntryLook:
	if entry == &"all":
		return EntryLook.make(Say.text("ALLE ARENEN"), Lettering.SMALL, [Say.text("%d verfügbar") % profile.arenas().size()], kind(entry))
	if entry == &"league":
		return EntryLook.make(Say.text("TOP VIER"), Lettering.SMALL, [_league_text()], kind(entry))
	if entry == &"challenge":
		return EntryLook.make(Say.text("HERAUSFORDERUNG"), Lettering.SMALL, [], kind(entry))
	if entry == &"finale":
		return EntryLook.make(Say.text("FINALE"), Lettering.MEDIUM, [_finale_boss()], kind(entry), HeroBook.picture(finale.boss))
	if entry == BACK:
		return super(entry)
	var offer: ArenaOffer = _offer(entry)
	var place: EntryLook = EntryLook.make(offer.title.to_upper(), Lettering.MEDIUM, [], kind(entry), HeroBook.picture(offer.stage.boss))
	place.text = offer.sentence
	place.is_secret = true
	return place


func poster(entry: StringName) -> Poster:
	if entry == &"all":
		var all: Poster = Poster.make(kind(entry), Say.text("AUSWAHL"), Say.text("%d ARENEN") % profile.arenas().size(), [Say.text("Pokémon und Boss"), Say.text("je nach Arena.")])
		all.flock = Flock.everybody(profile)
		all.formation = Herd.Formation.GRID
		return all
	if entry == &"league":
		var league: Poster = Poster.make(kind(entry), Say.text("TOP VIER"), Say.text("RUHMESHALLE"), [_league_text(), Say.text("Vier Kämpfe und der Champ, ohne Rast.")], HeroBook.picture(149))
		league.formation = Herd.Formation.STAMPEDE
		return league
	if entry == &"challenge":
		var own: Poster = Poster.make(kind(entry), Say.text("HERAUSFORDERUNG"), Say.text("EIGENE RUNDE"), [Say.text("Wähle Arena, Boss und Regeln."), Say.text("Teile den Code mit Freunden.")], HeroBook.picture(68))
		own.formation = Herd.Formation.STAMPEDE
		return own
	if entry == &"finale":
		var last: Poster = Poster.make(kind(entry), Say.text("LETZTE ETAPPE"), Say.text("FINALE"),
				[Say.text("%s, ohne Wellen.") % _finale_boss(), Say.text("Ein Sieg beendet die Runde"), Say.text("und bringt eine Krone.")], HeroBook.picture(finale.boss))
		last.formation = Herd.Formation.RING
		return last
	var show: Poster = about(_offer(entry).arena, grounds(_offer(entry).types).to_upper())
	show.lines = Lettering.wrap(Lettering.TEXT, _offer(entry).sentence, 200.0)
	return show


func _finale_boss() -> String:
	return Say.text("Gegen %s") % SpeciesBook.record(finale.boss).title


func _league_text() -> String:
	var open: int = profile.open_leagues().size()
	return Say.text("%d verfügbar") % open if open > 0 else Say.text("8 Orden nötig")


func choose(entry: StringName) -> void:
	if entry == &"all":
		flow.open(AllArenasPage.new(leader))
	elif entry == &"league":
		flow.open(LeaguePage.new(&"", leader))
	elif entry == &"challenge":
		flow.open(ChallengePage.new())
	elif entry == &"finale":
		flow.go_on(finale)
	elif so_far != null:
		flow.go_on(_offer(entry).stage)
	else:
		var offer: ArenaOffer = _offer(entry)
		var next: DeparturePage = DeparturePage.new(offer.arena, leader if leader > 0 else offer.leader, offer.number)
		next.take_over(offer.arena, world(offer.arena))
		flow.open(next)
