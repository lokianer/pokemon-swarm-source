class_name DeparturePage
extends WorldPage
## The last look before a round: this arena, this Pokémon. The recommended one leads until somebody else is chosen.

var arena: StringName
var leader: int = 0
var target: int = 0
var mode: RoundMode.Kind = RoundMode.Kind.JOURNEY
var grade: int = 0
## Exactly what is played.
var setup: RoundSetup

var _best: int = 0


func _init(chosen_arena: StringName = &"village_green", chosen_leader: int = 0, wanted: int = 0) -> void:
	arena = chosen_arena
	leader = chosen_leader
	target = wanted


func read() -> void:
	_best = profile.best_leader(arena)
	if leader == 0:
		leader = _best
	setup = profile.setup_for(leader, arena, target, mode, grade)
	_seed = setup.world_seed


func title() -> String:
	return ArenaTable.find(arena).title.to_upper()


func rows() -> Array[Array]:
	return [[&"go"], [&"leader"], [&"mode", &"grade"], [BACK]]


func heights() -> Array[float]:
	return [96.0, 68.0, 56.0, 50.0]


func arena_of(_entry: StringName) -> StringName:
	return arena


func stage_of(_arena: StringName) -> StageSetup:
	return setup.stage


func voice() -> int:
	return leader


func kind(entry: StringName) -> PokeType.Kind:
	return ArenaTable.find(arena).types[0] if entry != &"leader" else SpeciesBook.record(leader).types[0]


func look(entry: StringName) -> EntryLook:
	match entry:
		&"go":
			var start: EntryLook = EntryLook.make(Say.text("START"), Lettering.LARGE, [ArenaTable.find(arena).title, boss_text(setup.stage)], kind(entry),
					HeroBook.picture(setup.stage.boss if setup.stage.boss > 0 else leader))
			start.is_secret = setup.stage.boss > 0
			return start
		&"leader":
			var why: String = Say.text("Empfohlen: %s") % SpeciesBook.record(_best).title
			return EntryLook.make(Say.text("POKÉMON WÄHLEN"), Lettering.MEDIUM, [why], kind(entry), GoalPosters.picture(profile, leader))
		&"mode":
			return EntryLook.make(Say.text(RoundMode.TITLES[mode]), Lettering.SMALL, [Say.text(RoundMode.TEXTS[mode])], kind(entry))
		&"grade":
			return EntryLook.make(Say.text(RoundMode.GRADES[setup.grade]), Lettering.SMALL, [_grade_text()], kind(entry))
	return super(entry)


func _grade_text() -> String:
	if mode == RoundMode.Kind.SAFARI:
		return Say.text("Immer normal")
	if profile.open_grades() == 1:
		return Say.text("Ab dem ersten Sieg")
	var more: float = GrowthRules.values().grade_levels[setup.grade]
	return Say.text("+%s Level") % LocalText.percent(more) if more > 0.0 else Say.text("Schwierigkeit")


## Left and right go through the modes and grades only when the mark can go nowhere else, so taking it does that.
func _turn_on(entry: StringName) -> void:
	if entry == &"mode":
		mode = RoundMode.FREE[(RoundMode.FREE.find(mode) + 1) % RoundMode.FREE.size()]
	else:
		grade = (setup.grade + 1) % profile.open_grades()
	flow.refresh()
	flow.change_picture()


## The leader stands in front of the place where the round begins.
func upper_key(_entry: StringName) -> String:
	return "departure %s %d %d %d" % [arena, leader, mode, setup.grade]


func poster(_entry: StringName) -> Poster:
	var record: SpeciesRecord = SpeciesBook.record(leader)
	var level: int = profile.entry(leader).best_level
	var show: Poster = Poster.make(ArenaTable.find(arena).types[0], Say.text("DEIN POKÉMON"), profile.entry(leader).title().to_upper(),
			[LocalText.types(record.types, Say.text("und")), Say.text("Bestes Level %d") % level if level > 0 else Say.text("Noch nicht gespielt")],
			GoalPosters.picture(profile, leader))
	if setup.prepared != null:
		show.lines.append(Say.text("Dabei: %s") % setup.prepared.title())
	show.lines.append(Say.text("Fähigkeit: %s") % AbilityBook.of(leader).title)
	if setup.nature:
		show.lines.append(Say.text("Wesen: %s") % NatureBook.title_of(setup.nature))
	show.tell(Say.text("Boss"), boss_name(setup.stage))
	var hearts: int = profile.entry(leader).hearts()
	if hearts > 0:
		show.lines.append(Say.text("Freundschaft %d von 5") % hearts)
	return show


func choose(entry: StringName) -> void:
	if entry == &"go":
		flow.play(setup)
	elif entry != &"leader":
		_turn_on(entry)
	else:
		var choice: PokemonPage = PokemonPage.new(arena)
		choice.picked.connect(func(number: int) -> void: leader = number)
		flow.open(choice)
