class_name RestPage
extends MenuPage
## After a boss: everything is safe, and there are two ways that are equally large, home and on. The camp stands above.

const _LONG_EVENING: int = 40 * 60 # seconds from which going home is marked
const _MANY: int = 3 # rounds, the same
const _CALM: float = 0.5 # seconds in which a button may still have been meant for the fight

var so_far: RoundResult
## Rounds that were played one after the other on this evening, with this one.
var in_a_row: int = 1
var next: ArenaOffer
## The next stage can be the last one.
var has_finale: bool = false

var _camp: Camp
var _age: float = 0.0


func _init(running: RoundResult = null, rounds_in_a_row: int = 1) -> void:
	so_far = running if running else RoundResult.new()
	in_a_row = rounds_in_a_row


func read() -> void:
	next = profile.offers(so_far)[0]
	has_finale = profile.finale(so_far) != null


func step(delta: float) -> void:
	_age += delta


func title() -> String:
	return Say.text("RAST")


func rows() -> Array[Array]:
	return [[NOTE], [&"home", &"on"], [&"put_aside"]]


func heights() -> Array[float]:
	return [96.0, 108.0, 66.0]


func splits() -> Array[float]:
	return [1.0, 0.5, 1.0]


func first() -> StringName:
	return &"home" if so_far.seconds >= _LONG_EVENING or in_a_row >= _MANY else &"on"


func kind(entry: StringName) -> PokeType.Kind:
	return PokeType.Kind.FIRE if entry != &"on" else ArenaBook.find(next.arena).main_type


## Levels for the nest if it ends here.
func levels() -> int:
	return GrowthRules.values().levels_of(so_far).x


func _marks() -> int:
	return floori(float(profile.nest.levels + levels()) / GrowthRules.values().mark_levels)


func look(entry: StringName) -> EntryLook:
	match entry:
		NOTE:
			var each: int = GrowthRules.values().mark_levels
			var safe: EntryLook = EntryLook.make(Say.text("+%d LEVEL") % levels(), Lettering.LARGE, [Say.text("für das Nest")], kind(entry), null,
					float((profile.nest.levels + levels()) % each) / each)
			safe.facts.append(Say.text("Füllt %s im Nest") % (Say.text("1 Marke") if _marks() == 1 else Say.text("%d Marken") % _marks()) if _marks() > 0 else Say.text("%s besiegt") % LocalText.count(so_far.defeated))
			return safe
		&"put_aside":
			return EntryLook.make(Say.text("INS HAUPTMENÜ"), Lettering.SMALL, [Say.text("Die Runde wird gespeichert")], kind(entry))
		&"home":
			return EntryLook.make(Say.text("FERTIG"), Lettering.MEDIUM, [Say.text("Mit vollem Bonus")], kind(entry), GoalPosters.egg(profile))
	var on: EntryLook = EntryLook.make(Say.text("WEITER"), Lettering.MEDIUM, [Say.text("Oder zum Finale") if has_finale else Say.text("Etappe %d") % (so_far.stages + 1)], kind(entry), HeroBook.picture(next.stage.boss))
	on.is_secret = true
	return on


func upper_key(_entry: StringName) -> String:
	return "rest"


## The leader at the fire, and whoever has helped around it.
func upper(entry: StringName) -> PageView:
	if _camp == null:
		_camp = keep(Camp.make()) as Camp
	return RestUpper.new(poster(entry), _camp, Camp.guests(so_far, Camp.helpers_on(flow.field), profile), profile)


## The words stand in the upper left corner, the camp keeps the rest.
func poster(entry: StringName) -> Poster:
	var number: int = so_far.leader_stages[-1] if not so_far.leader_stages.is_empty() else GoalPosters.partner(profile)
	var show: Poster = Poster.make(kind(entry), Say.text("ETAPPE %d GESCHAFFT") % so_far.stages, Say.text("RAST"),
			[Say.text("50 % der KP geheilt."), Say.text("%s gespielt") % RoundResult.time_text(so_far.seconds)], GoalPosters.picture(profile, number))
	show.kind = PokeType.Kind.FIRE
	show.flock = Flock.of(show.kind, profile)
	show.formation = Herd.Formation.SLEEP
	return show


func choose(entry: StringName) -> void:
	if _age < _CALM:
		return
	if entry == &"home":
		flow.go_home()
	elif entry == &"put_aside":
		flow.put_aside()
	else:
		flow.open(ArenasPage.new(so_far))


## There is no way back into a fight that is over.
func back() -> bool:
	flow.mark(&"home")
	return true
