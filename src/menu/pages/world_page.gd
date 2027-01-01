class_name WorldPage
extends MenuPage
## A page about arenas: the upper screen shows the world of the marked one, exactly the one the next round begins in.

const _MOST: int = 3 # worlds that are kept

## Seconds the mark has to rest on an arena until its world opens. Until then there is only the light of its type.
var patience: float = 0.0

var _worlds: Dictionary[StringName, ArenaPicture] = {}
var _seed: int = 0
var _rested: float = 0.0
var _last: StringName = &"" # the entry that was marked before


## The arena an entry is about, "" for none.
func arena_of(_entry: StringName) -> StringName:
	return &""


func stage_of(arena: StringName) -> StageSetup:
	return profile.stage_for(arena)


func read() -> void:
	_seed = profile.setup_for(GoalPosters.partner(profile), profile.arenas()[0]).world_seed


func step(delta: float) -> void:
	_rested = _rested + delta if marked == _last else 0.0
	_last = marked
	if _rested >= patience and _rested - delta < patience and arena_of(marked) != &"":
		flow.change_picture()


func _is_open(entry: StringName) -> bool:
	return arena_of(entry) != &"" and (patience <= 0.0 or entry == _last and _rested >= patience)


## Its picture. The one that was not needed for the longest time makes room for a new one.
func world(arena: StringName) -> ArenaPicture:
	var picture: ArenaPicture = _worlds.get(arena)
	if picture == null:
		picture = ArenaPicture.new(stage_of(arena), profile.open_generation(), _seed, profile.today())
		keep(picture)
	_worlds.erase(arena)
	_worlds[arena] = picture
	if _worlds.size() > _MOST:
		var oldest: StringName = _worlds.keys()[0]
		_worlds[oldest].queue_free()
		_worlds.erase(oldest)
	return picture


## The one of the page before goes on here.
func take_over(arena: StringName, picture: ArenaPicture) -> void:
	if picture != null:
		_worlds[arena] = picture


func upper_key(entry: StringName) -> String:
	return super(entry) + (" world" if _is_open(entry) else "") if entry != BACK else ""


func upper(entry: StringName) -> PageView:
	var show: Poster = poster(entry)
	if _is_open(entry):
		show.living = world(arena_of(entry))
		show.formation = Herd.Formation.GONE # those who live there are in the picture
	var view: PosterUpper = PosterUpper.new(show)
	if patience > 0.0 and _is_open(entry):
		view.age = 1.0 # the words are there already
	return view


## "Wartet am Ende" for the lower screen.
func boss_text(stage: StageSetup) -> String:
	if stage.boss == 0:
		return Say.text("Kein Boss")
	if stage.gym:
		return Say.text("Arenaleiter: %s") % GymBook.find(stage.gym).title
	if stage.boss_is_legend:
		return Say.text("Legendärer Boss")
	if GoalPosters.is_unknown(profile, stage.boss):
		return Say.text("Boss: unbekannt")
	return Say.text("Boss: %s") % SpeciesBook.record(stage.boss).title


## Who waits at the end, for a row of its own.
func boss_name(stage: StageSetup) -> String:
	if stage.boss == 0:
		return Say.text("Keiner")
	if stage.gym:
		return GymBook.find(stage.gym).title
	return "???" if GoalPosters.is_unknown(profile, stage.boss) else SpeciesBook.record(stage.boss).title


## Families of which nobody is there yet.
func new_families(stage: StageSetup) -> int:
	var found: Dictionary[int, bool] = {}
	for type: PokeType.Kind in stage.families:
		for one: int in stage.families[type]:
			if not profile.is_owned(one):
				found[one] = true
	return found.size()


func tell_about(show: Poster, stage: StageSetup) -> void:
	show.tell(Say.text("Boss"), boss_name(stage))
	show.tell(Say.text("Neue Familien"), str(new_families(stage)))
	show.tell(Say.text("Empfohlen"), SpeciesBook.record(profile.best_leader(stage.arena)).title)


## The most frequent types and how much of the arena brings them.
func _who_comes(home: ArenaTable.Arena) -> String:
	var parts: PackedStringArray = []
	for type: PokeType.Kind in home.types.slice(0, 4):
		parts.append("%s %s" % [PokeType.title(type), LocalText.percent(home.shares[type])])
	return ", ".join(parts).replace(" %", "\u00a0%") # both stay in one line


## Words over the world of an arena.
func about(arena: StringName, kicker: String) -> Poster:
	var home: ArenaTable.Arena = ArenaTable.find(arena)
	var show: Poster = Poster.make(home.types[0], kicker, home.title.to_upper(), Lettering.wrap(Lettering.TEXT, _who_comes(home), 200.0))
	show.flock = Flock.living_in(stage_of(arena), home.types)
	tell_about(show, stage_of(arena))
	return show
