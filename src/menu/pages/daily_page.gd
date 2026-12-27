class_name DailyPage
extends DeparturePage
## The round of the day: arena and world are given, only who leads can be chosen. The longest round of the day is kept.


func read() -> void:
	setup = profile.daily_setup(leader)
	arena = setup.stage.arena
	leader = setup.leader
	_best = profile.best_leader(arena)
	_seed = setup.world_seed


func title() -> String:
	return Say.text("TAGESRUNDE")


func rows() -> Array[Array]:
	return [[&"go"], [&"leader"], [BACK]]


func heights() -> Array[float]:
	return [96.0, 68.0, 50.0]


func upper_key(entry: StringName) -> String:
	return "daily " + super(entry)


func poster(entry: StringName) -> Poster:
	var show: Poster = super(entry)
	show.kicker = Say.text("TAGESRUNDE")
	show.headline = record_text(profile)
	show.lines = [LocalText.day(roundi(profile.clock.call() as float)), Say.text("Ohne Rast. Die Zeit zählt.")]
	return show


## "REKORD 12:34"
static func record_text(of: Profile) -> String:
	var best: BestRun = of.best_today()
	return Say.text("REKORD %s") % RoundResult.time_text(best.seconds) if best else Say.text("KEIN REKORD")
