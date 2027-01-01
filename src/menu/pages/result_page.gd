class_name ResultPage
extends MenuPage
## What a round has brought, one thing after the other: the levels run into the nest, somebody new jumps out, eggs come
## closer. A tap or the button for choosing leads to the end at once, where everything stands together and the way goes on.
## A round that was lost or interrupted looks just as friendly.

const _MOST_NEW: int = 4 # that have a moment of their own
const _MOST_NOTES: int = 4 # on the lower screen
const _HINT: StringName = &"note_hint"
const _CALM: float = 0.4 # seconds in which a tap may still have been meant for what was there before


## One moment.
class Act:
	extends RefCounted
	var time: float
	var look: EntryLook ## On the lower screen.
	var view: Callable ## Makes the one for the upper screen.

	func _init(new_time: float, new_look: EntryLook, new_view: Callable) -> void:
		time = new_time
		look = new_look
		view = new_view


var reward: RoundReward
var result: RoundResult
var is_recovered: bool = false
## The next one to be shown at the end, after the marks of the nest.
var goal: Goal

var _acts: Array[Act] = []
var _act: int = 0
var _age: float = 0.0
var _golden: Array[bool] = []


## `round_result` is null if nobody knows it any more.
func _init(new_reward: RoundReward = null, round_result: RoundResult = null, was_interrupted: bool = false) -> void:
	reward = new_reward if new_reward else RoundReward.new()
	result = round_result
	is_recovered = was_interrupted


func read() -> void:
	goal = null
	for next: Goal in profile.goals():
		if goal == null and next.kind != Goal.Kind.CARD:
			goal = next
	if _acts.is_empty():
		for i: int in reward.marks:
			_golden.append(profile.nest.is_golden(maxi(0, profile.nest.open_marks - reward.marks + i)))
		_write()


func is_done() -> bool:
	return _act >= _acts.size()


func step(delta: float) -> void:
	_age += delta
	if not is_done() and _age >= _acts[_act].time:
		_show(_act + 1)


func _show(act: int) -> void:
	_act = act
	_age = 0.0
	flow.turn_over()


func tap() -> void:
	if not is_done() and (_act > 0 or _age > _CALM):
		_show(_acts.size())


func back() -> bool:
	var was_done: bool = is_done()
	tap()
	return not was_done


# --- What there is to show

func _write() -> void:
	_acts.append(Act.new(LevelsUpper.time_for(reward.levels) + 0.9, _note(Say.text("+%d LEVEL") % reward.levels, Say.text("für das Nest"), _leader()), _levels))
	for task: ResearchTask in reward.tasks:
		_acts.append(Act.new(1.9, _note(Say.text("AUFTRAG ERLEDIGT"), Say.text("+%d Level") % GrowthRules.values().research_levels, _leader()), _task.bind(task)))
	for number: int in reward.new_species.slice(0, _MOST_NEW):
		_acts.append(Act.new(1.7, _note(_title(number), Say.text("Neu"), number), _new.bind(number)))
	for number: int in reward.new_shinies.slice(0, 2):
		if not number in reward.new_species:
			_acts.append(Act.new(1.7, _note(_title(number), Say.text("Jetzt schillernd"), number), _new.bind(number)))
	for number: int in reward.mastery.keys().slice(0, 3):
		var is_mastered: bool = profile.is_mastered(number)
		_acts.append(Act.new(1.9, _note(_title(number), Say.text("Gemeistert") if is_mastered else Say.text("Aufgabe geschafft"), number), _mastery.bind(number)))
	for key: String in reward.ranks.keys().slice(0, 3):
		_acts.append(Act.new(1.9, _note(SpeciesBook.move(key).title.to_upper(), MoveMastery.title(reward.ranks[key] as MoveMastery.Rank), _leader()), _rank.bind(key)))
	for number: int in reward.bright_eggs.slice(0, 2):
		_acts.append(Act.new(1.7, _note(_title(number), Say.text("Shiny-Chance %s") % _best_chance(), number), _bright_egg.bind(number)))
	for id: int in reward.badges.slice(0, 2):
		var gym: GymBook.Gym = GymBook.find(id)
		_acts.append(Act.new(1.9, _note(Say.text("ORDEN"), Say.text("Von %s") % gym.title, gym.species), _badge.bind(gym)))
	if reward.hall:
		_acts.append(Act.new(2.6, _note(Say.text("RUHMESHALLE"), Say.text("Finale") if reward.hall.is_finale() else Say.text("Generation %d") % reward.hall.generation, reward.hall.leader), _hall))
	if reward.crowned > 0:
		_acts.append(Act.new(2.2, _note(_title(reward.crowned), Say.text("Hat eine Krone"), reward.crowned), _crown))
	for legend: LegendStep in reward.legends:
		if not legend.has_joined():
			_acts.append(Act.new(1.8, _note(_title(legend.number), Say.text("Verletzt"), legend.number), _legend.bind(legend)))
	var closer: Array[FamilyStep] = _closer()
	if not closer.is_empty():
		var ready: int = EggsUpper.new_eggs(closer)
		var note: EntryLook = _note(Say.text("EI BEREIT") if ready == 1 else Say.text("%d EIER BEREIT") % ready if ready > 1 else LocalText.many(closer.size(), Say.text("FAMILIE"), Say.text("FAMILIEN")), _title(closer[0].number).capitalize() if ready > 0 else Say.text("Näher am Ei"), closer[0].number)
		_acts.append(Act.new(2.6, note, func() -> PageView: return EggsUpper.new(closer)))
	if not _records().is_empty():
		_acts.append(Act.new(2.0, _note(Say.text("REKORD") if _records().size() == 1 else Say.text("%d REKORDE") % _records().size(), _records()[0].title(), _leader()), _best))
	if reward.opened_generation > 0:
		_acts.append(Act.new(2.6, _note(Say.text("GENERATION %d") % reward.opened_generation, Say.text("Freigeschaltet"), _first_of(reward.opened_generation)), _generation))


func _note(title_text: String, fact: String, number: int) -> EntryLook:
	return EntryLook.make(title_text, Lettering.LARGE, [fact], SpeciesBook.record(number).types[0], GoalPosters.picture(profile, number))


func _title(number: int) -> String:
	return SpeciesBook.record(number).title.to_upper()


## In its last form.
func _leader() -> int:
	return result.leader_stages[-1] if result != null and not result.leader_stages.is_empty() else GoalPosters.partner(profile)


## Without those whose egg was ready before.
func _closer() -> Array[FamilyStep]:
	return reward.families.filter(func(family: FamilyStep) -> bool: return family.before < family.price)


## Those that broke an older one.
func _records() -> Array[PlayerRecord]:
	return reward.records.filter(func(record: PlayerRecord) -> bool: return record.before > 0)


func _first_of(generation: int) -> int:
	return SpeciesBook.last_of(generation - 1) + 1


func _start(number: int, kicker: String) -> Poster:
	var show: Poster = Poster.make(SpeciesBook.record(number).types[0], kicker, _title(number), [], GoalPosters.picture(profile, number))
	show.flock = Flock.of(show.kind, profile)
	return show


func _kicker() -> String:
	return Say.text("LETZTE RUNDE") if is_recovered else Say.text("ERGEBNIS")


func _levels() -> PageView:
	var show: Poster = _start(_leader(), _kicker())
	show.formation = Herd.Formation.STAMPEDE
	show.lines = [Say.text("Level für das Nest")]
	if reward.bonus > 0:
		show.lines.append(Say.text("%d davon für %s") % [reward.bonus, LocalText.many(result.stages, Say.text("Boss"), Say.text("Bosse")) if result != null else Say.text("Bosse")])
	if reward.research > 0:
		show.lines.append(Say.text("%d davon vom Professor") % reward.research)
	if reward.coins > 0:
		show.lines.append(Say.text("+%d Münzen") % reward.coins)
	return LevelsUpper.new(show, reward, _golden)


func _task(task: ResearchTask) -> PageView:
	var show: Poster = _start(_leader(), Say.text("PROFESSOR"))
	show.headline = Say.text("ERLEDIGT")
	show.lines = Lettering.wrap(Lettering.TEXT, task.text() + ".", 200.0)
	show.formation = Herd.Formation.RING
	return PosterUpper.new(show)


func _new(number: int) -> PageView:
	var show: Poster = _start(number, Say.text("NEU") if number in reward.new_species else Say.text("SCHILLERND"))
	show.formation = Herd.Formation.RING
	show.lines = [LocalText.types(SpeciesBook.record(number).types, Say.text("und")), profile.entry(number).origin_text()]
	return PosterUpper.new(show)


func _mastery(number: int) -> PageView:
	var show: Poster = _start(number, Say.text("GEMEISTERT") if profile.is_mastered(number) else Say.text("AUFGABE GESCHAFFT"))
	show.formation = Herd.Formation.RING
	for task: Mastery.Task in reward.mastery[number]:
		show.lines.append_array(Lettering.wrap(Lettering.TEXT, Mastery.text(task, profile.entry(number).stars) + ".", 200.0))
	if profile.is_mastered(number):
		show.lines.append_array(Lettering.wrap(Lettering.TEXT, Say.text("Goldener Rahmen im Pokédex."), 200.0))
	return PosterUpper.new(show)


func _rank(key: String) -> PageView:
	var rank: MoveMastery.Rank = reward.ranks[key] as MoveMastery.Rank
	var show: Poster = MoveRankPage.portrait(profile, key)
	show.formation = Herd.Formation.RING
	if rank == MoveMastery.Rank.SILVER:
		show.lines.append(Say.text("Zweite Farbe freigeschaltet"))
	return PosterUpper.new(show)


func _bright_egg(number: int) -> PageView:
	var show: Poster = _start(number, Say.text("NÄCHSTES EI"))
	show.lines = [Say.text("Shiny-Chance %s.") % _best_chance()]
	return PosterUpper.new(show)


func _best_chance() -> String:
	return LocalText.percent(GrowthRules.values().highest_shiny_chance)


func _badge(gym: GymBook.Gym) -> PageView:
	var show: Poster = _start(gym.species, Say.text("ARENALEITER BESIEGT"))
	show.headline = gym.title.to_upper()
	show.formation = Herd.Formation.RING
	show.lines = [Say.text("Orden vom Typ %s") % PokeType.title(gym.type), Say.text("+1 % Schaden für alle Attacken")]
	return PosterUpper.new(show)


func _hall() -> PageView:
	var show: Poster = _start(reward.hall.leader, Say.text("TOP VIER BESIEGT"))
	show.headline = Say.text("RUHMESHALLE")
	if reward.hall.is_finale():
		show.kicker = Say.text("FINALE GEWONNEN")
	show.formation = Herd.Formation.RING
	if reward.hall.is_finale():
		show.lines = [Say.text("%s, Level %d") % [reward.hall.title(), reward.hall.level],
				Say.text("%s besiegt in %s") % [SpeciesBook.record(reward.hall.boss).title, RoundResult.time_text(reward.hall.seconds)]]
		show.lines.append_array(Lettering.wrap(Lettering.TEXT, reward.hall.moves_text(), 200.0))
		return PosterUpper.new(show)
	show.lines = [Say.text("%s, Level %d") % [reward.hall.title(), reward.hall.level],
			Say.text("Champ %s besiegt in %s") % [LeagueBook.champion(reward.hall.generation).title, RoundResult.time_text(reward.hall.seconds)]]
	return PosterUpper.new(show)


func _crown() -> PageView:
	var show: Poster = _start(reward.crowned, Say.text("KRONE"))
	show.formation = Herd.Formation.RING
	show.lines = [Say.text("Steht ab jetzt im Pokédex.")]
	return PosterUpper.new(show)


func _legend(legend: LegendStep) -> PageView:
	var show: Poster = _start(legend.number, Say.text("LEGENDÄRER BOSS"))
	show.lines = [Say.text("Noch %s KP") % LocalText.percent(legend.after), Say.text("Bleibt bis zum nächsten Kampf.")]
	show.share = legend.after
	return PosterUpper.new(show)


func _best() -> PageView:
	var show: Poster = _start(_leader(), Say.text("NEUER REKORD"))
	show.formation = Herd.Formation.RING
	show.headline = _records()[0].value_text().to_upper()
	for record: PlayerRecord in _records().slice(0, 4):
		show.lines.append(Say.text("%s%s, vorher %s") % [record.title(), " " + record.value_text() if record != _records()[0] else "", record.before_text()])
	return PosterUpper.new(show)


func _generation() -> PageView:
	var show: Poster = _start(_first_of(reward.opened_generation), Say.text("FREIGESCHALTET"))
	show.is_secret = true
	show.headline = Say.text("GENERATION %d") % reward.opened_generation
	show.lines = [Say.text("%d neue Pokémon") % SpeciesBook.of_generation(reward.opened_generation).size()]
	show.formation = Herd.Formation.PARADE
	show.flock = Flock.everybody(profile)
	show.unknown = show.flock
	return PosterUpper.new(show)


## Everything together.
func _sum() -> Poster:
	var show: Poster = _start(_leader(), _kicker())
	show.headline = Say.text("+%d LEVEL") % reward.levels
	show.formation = Herd.Formation.STAMPEDE
	if result != null:
		show.lines.append(Say.text("%s besiegt in %s") % [LocalText.count(result.defeated), RoundResult.time_text(result.seconds)])
	if reward.is_best_try:
		show.lines.append(Say.text("Bisher bester Versuch"))
	elif reward.is_best_of_day:
		show.lines.append(Say.text("Neuer Tagesrekord"))
	elif reward.place > 0:
		show.lines.append(Say.text("Platz %d der Rekordliste") % reward.place)
	if not reward.new_species.is_empty():
		show.lines.append(_names(Say.text("Neu: "), reward.new_species))
	var closer: Array[FamilyStep] = _closer()
	var ready: Array[int] = []
	for family: FamilyStep in closer:
		if family.is_new_egg():
			ready.append(family.number)
	if not ready.is_empty():
		show.lines.append(_names(Say.text("Ei bereit: "), ready))
	elif not closer.is_empty():
		show.lines.append(Say.text("%s näher am Ei") % LocalText.many(closer.size(), Say.text("Familie"), Say.text("Familien")))
	for record: PlayerRecord in _records().slice(0, 1):
		show.lines.append(Say.text("Rekord: %s %s") % [record.title(), record.value_text()])
	show.share = float((reward.levels_before + reward.levels) % GrowthRules.values().mark_levels) / GrowthRules.values().mark_levels
	show.marks = _golden
	return show


## As many as fit into a line.
func _names(before: String, numbers: Array[int]) -> String:
	var names: PackedStringArray = []
	for number: int in numbers:
		names.append(SpeciesBook.record(number).title)
	var most: int = names.size()
	while most > 1 and Lettering.width(Lettering.TEXT, before + ", ".join(names.slice(0, most)) + " + 99") > 210.0:
		most -= 1
	return before + ", ".join(names.slice(0, most)) + (" + %d" % (names.size() - most) if most < names.size() else "")


# --- The page

func title() -> String:
	return Say.text("ERGEBNIS")


func rows() -> Array[Array]:
	var all: Array[Array] = []
	if not is_done():
		for i: int in range(maxi(0, _act - _MOST_NOTES + 1), _act + 1):
			all.append([StringName("note_%d" % i)])
		all.append([_HINT])
		return all
	if profile.nest.open_marks > 0 and not profile.nest.choices().is_empty():
		all.append([&"nest"])
	if goal != null and profile.starters().is_empty(): # else the main menu asks for one first
		all.append([&"go"])
	var small: Array[StringName] = []
	if HistoryUpper.has_enough(result):
		small.append(&"history")
	small.append(&"menu")
	all.append(small)
	return all


## The newest one is the largest.
func heights() -> Array[float]:
	var all: Array[float] = []
	for row: Array in rows():
		all.append(1.0 if row[0] != StringName("note_%d" % _act) else 1.9)
	all[-1] = 0.6
	return all


func kind(entry: StringName) -> PokeType.Kind:
	if not is_done():
		return _acts[_act].look.kind
	if entry == &"nest":
		return PokeType.Kind.ELECTRIC
	return GoalPosters.light(profile, goal) if entry == &"go" and _code().is_empty() else SpeciesBook.record(_leader()).types[0]


func look(entry: StringName) -> EntryLook:
	if entry == _HINT:
		return EntryLook.make(Say.text("ÜBERSPRINGEN"), Lettering.SMALL, [Say.text("Tippen") if OS.has_feature("mobile") else Say.text("Tippen oder Leertaste")])
	if is_note(entry):
		var act: int = int(String(entry).get_slice("_", 1))
		var note: EntryLook = _acts[act].look
		if act == 0 and _act == 0: # the number is still running above
			return EntryLook.make(Say.text("NEST"), Lettering.LARGE, [Say.text("Level werden gutgeschrieben")], note.kind, note.picture)
		note.font = Lettering.LARGE if act == _act else Lettering.MEDIUM
		return note
	match entry:
		&"nest":
			var marks: EntryLook = EntryLook.make(Say.text("ZUM NEST"), Lettering.LARGE,
					[Say.text("1 Marke bereit") if profile.nest.open_marks == 1 else Say.text("%d Marken bereit") % profile.nest.open_marks], kind(entry), GoalPosters.egg(profile))
			marks.glows = true
			return marks
		&"history":
			return EntryLook.make(Say.text("VERLAUF"), Lettering.MEDIUM, [], kind(entry))
		&"go":
			if _code():
				return EntryLook.make(Say.text("NOCH EINMAL"), Lettering.LARGE, [Say.text("Code %s") % _code()], kind(entry), HeroBook.picture(_leader()))
			return GoalPosters.look(profile, goal)
	return EntryLook.make(Say.text("HAUPTMENÜ"), Lettering.MEDIUM, [], kind(entry))


## Of the challenge that was just played, empty after any other round.
func _code() -> String:
	return result.challenge if result else ""


func upper_key(entry: StringName) -> String:
	return "result %d %s" % [_act, "history" if entry == &"history" else ""]


func upper(entry: StringName) -> PageView:
	if entry == &"history" and is_done():
		return HistoryUpper.new(profile, result)
	return PosterUpper.new(_sum()) if is_done() else _acts[_act].view.call() as PageView


## The newest note is open.
func lower(entry: StringName) -> PageView:
	return super(entry if is_done() else StringName("note_%d" % _act))


func choose(entry: StringName) -> void:
	if _age < _CALM:
		return
	match entry:
		&"nest": flow.replace(NestPage.new())
		&"go":
			if _code():
				var again: ChallengeStartPage = ChallengeStartPage.new(Challenge.read(_code()))
				again.leader = result.leader_stages[0]
				flow.replace(again)
			else:
				flow.play(profile.setup_for(goal.leader, goal.arena, goal.number))
		&"menu": flow.back()
