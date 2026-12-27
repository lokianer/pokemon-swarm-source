class_name AllArenasPage
extends WorldPage
## Every arena that is open, in the order of the types.

var leader: int = 0

var _stages: Dictionary[StringName, StageSetup] = {}


func _init(wanted_leader: int = 0) -> void:
	leader = wanted_leader
	list = MenuList.new()
	patience = 0.22


func read() -> void:
	super()
	_stages.clear()
	list.fill(profile.arenas(), 1, 42.0)


func stage_of(arena: StringName) -> StageSetup:
	if not _stages.has(arena):
		_stages[arena] = super(arena)
	return _stages[arena]


func arena_of(entry: StringName) -> StringName:
	return entry if list.has(entry) else &""


func title() -> String:
	return Say.text("ALLE ARENEN")


func rows() -> Array[Array]:
	return [[LIST], [BACK]]


func heights() -> Array[float]:
	return [214.0, 56.0]


func kind(entry: StringName) -> PokeType.Kind:
	return ArenaTable.find(entry).types[0] if list.has(entry) else PokeType.Kind.NORMAL


func look(entry: StringName) -> EntryLook:
	if not list.has(entry):
		return super(entry)
	var arena: ArenaTable.Arena = ArenaTable.find(entry)
	var row: EntryLook = EntryLook.make(arena.title.to_upper(), Lettering.SMALL, [grounds(arena.types)], arena.types[0])
	row.number = stage_of(entry).families[arena.types[0]][0]
	return row


func poster(entry: StringName) -> Poster:
	return about(entry, PokeType.title(ArenaTable.find(entry).types[0]).to_upper())


func choose(entry: StringName) -> void:
	var next: DeparturePage = DeparturePage.new(entry, leader if leader > 0 else profile.best_leader(entry))
	next.take_over(entry, world(entry))
	flow.open(next)
