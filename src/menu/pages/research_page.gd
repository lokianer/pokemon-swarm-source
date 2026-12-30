class_name ResearchPage
extends MenuPage
## The three tasks of the professor for this week. Choosing one leads to an arena where it can be done.


func title() -> String:
	return Say.text("PROFESSOR")


func rows() -> Array[Array]:
	return [[&"task_0"], [&"task_1"], [&"task_2"], [BACK]]


func heights() -> Array[float]:
	return [72.0, 72.0, 72.0, 50.0]


func _task(entry: StringName) -> ResearchTask:
	return profile.research().tasks[int(String(entry).get_slice("_", 1))] if String(entry).begins_with("task_") else null


func kind(entry: StringName) -> PokeType.Kind:
	var task: ResearchTask = _task(entry)
	if task and task.has_type():
		return task.type
	return PokeType.Kind.PSYCHIC if task else PokeType.Kind.NORMAL


func look(entry: StringName) -> EntryLook:
	var task: ResearchTask = _task(entry)
	if task == null:
		return super(entry)
	return EntryLook.make(task.short_text().to_upper(), Lettering.MEDIUM, [task.progress_text()], kind(entry), HeroBook.picture(_hero(task)), task.share())


## Somebody of the type, one that is there if possible.
func _hero(task: ResearchTask) -> int:
	if task.has_type():
		for number: int in profile.owned():
			if task.type in SpeciesBook.record(number).types:
				return number
		for number: int in SpeciesBook.numbers_up_to(profile.open_generation()):
			if task.type in SpeciesBook.record(number).types:
				return number
	return 143 if task.kind == ResearchTask.Kind.BOSSES else 18 if task.kind == ResearchTask.Kind.ARENAS else 65


func poster(entry: StringName) -> Poster:
	var task: ResearchTask = _task(entry)
	if task == null:
		return super(entry)
	var show: Poster = Poster.make(kind(entry), Say.text("AUFTRAG DER WOCHE"), task.progress_text().to_upper(), Lettering.wrap(Lettering.TEXT, task.text() + ".", 200.0), HeroBook.picture(_hero(task)))
	var days: int = Research.days_left(roundi(profile.clock.call() as float))
	show.lines.append(Say.text("Belohnung: %d Level für das Nest") % GrowthRules.values().research_levels)
	show.lines.append(LocalText.many(days, Say.text("Tag übrig"), Say.text("Tage übrig")))
	show.share = task.share()
	show.flock = Flock.of(show.kind, profile)
	return show


func choose(entry: StringName) -> void:
	var task: ResearchTask = _task(entry)
	if task == null:
		return
	if not task.has_type():
		flow.open(ArenasPage.new())
		return
	if task.kind == ResearchTask.Kind.LEAD:
		for number: int in profile.owned():
			if task.type in SpeciesBook.record(number).types:
				flow.open(DeparturePage.new(_arena_for(number), number))
				return
	for arena: ArenaTable.Arena in ArenaTable.open_in(profile.open_generation()):
		if arena.types[0] == task.type:
			flow.open(DeparturePage.new(arena.id))
			return
	flow.open(ArenasPage.new())


## Where this one has it easiest among those that are on offer.
func _arena_for(number: int) -> StringName:
	var best: StringName = profile.offers()[0].arena
	var most: float = 0.0
	for offer: ArenaOffer in profile.offers():
		var worth: float = profile.matchup(number, offer.arena)
		if worth > most:
			most = worth
			best = offer.arena
	return best
