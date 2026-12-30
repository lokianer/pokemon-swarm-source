class_name Research
extends RefCounted
## The three tasks of the professor. Every Monday there are new ones, and those that are not done are gone.

const EACH: int = 3
const _DAY: int = 86400
const _FEWEST: int = 8 # kinds that a type needs, else there is nothing to look for

## Counts the weeks from Monday to Sunday.
var week: int = -1
var tasks: Array[ResearchTask] = []


## Of a moment, in the time zone of the device.
static func week_of(unix_time: int) -> int:
	return floori((_day_of(unix_time) + 3) / 7.0) # the first day of 1970 was a Thursday


## Until the next Monday, 1 to 7.
static func days_left(unix_time: int) -> int:
	return 7 - posmod(_day_of(unix_time) + 3, 7)


static func _day_of(unix_time: int) -> int:
	return floori((unix_time + (Time.get_time_zone_from_system()["bias"] as int) * 60) / float(_DAY))


## Gives new tasks if another week has begun. Says whether it has.
func renew(now: int, luck: int, collection: Collection, numbers: PlayerNumbers) -> bool:
	if week_of(now) == week and tasks.size() == EACH:
		return false
	week = week_of(now)
	var rng: RandomNumberGenerator = Luck.of(luck, "research", week)
	var types: Array[PokeType.Kind] = _common_types(collection)
	var kinds: Dictionary[PokeType.Kind, bool] = {}
	for number: int in collection.owned():
		for type: PokeType.Kind in SpeciesBook.record(number).types:
			kinds[type] = true
	var own: Array[PokeType.Kind] = kinds.keys()
	Luck.shuffle(types, rng)
	tasks = [ResearchTask.make(ResearchTask.Kind.DIFFERENT, clampi(roundi(_living(types[0], collection) * 0.4), 3, 20), types[0])]
	if rng.randf() < 0.5 or own.is_empty():
		tasks.append(ResearchTask.make(ResearchTask.Kind.DEFEAT, clampi(roundi(numbers.usual_defeated() / 100.0) * 100, 300, 5000), types[1]))
	else:
		tasks.append(ResearchTask.make(ResearchTask.Kind.LEAD, 3, own[rng.randi_range(0, own.size() - 1)]))
	match rng.randi_range(0, 2):
		0: tasks.append(ResearchTask.make(ResearchTask.Kind.ARENAS, 4))
		1: tasks.append(ResearchTask.make(ResearchTask.Kind.BOSSES, 4))
		_: tasks.append(ResearchTask.make(ResearchTask.Kind.LEVEL, clampi(floori(numbers.highest_level.value * 0.16) * 5, 20, 100)))
	return true


## Those that this round has finished.
func count(result: RoundResult) -> Array[ResearchTask]:
	return tasks.filter(func(task: ResearchTask) -> bool: return task.count(result))


func done() -> int:
	return tasks.filter(func(task: ResearchTask) -> bool: return task.is_done()).size()


## Types that are the main ground of an open arena and have enough kinds, so that one can look for them.
static func _common_types(collection: Collection) -> Array[PokeType.Kind]:
	var found: Array[PokeType.Kind] = []
	for arena: ArenaTable.Arena in ArenaTable.open_in(collection.generation):
		if not arena.types[0] in found and _living(arena.types[0], collection) >= _FEWEST:
			found.append(arena.types[0])
	return found


## How many kinds of a type walk around in the open generations.
static func _living(type: PokeType.Kind, collection: Collection) -> int:
	var found: int = 0
	for number: int in SpeciesBook.numbers_up_to(collection.generation):
		if type in SpeciesBook.record(number).types and not FamilyBook.is_legend(number):
			found += 1
	return found


func to_table() -> Dictionary:
	return { "week": week, "tasks": tasks.map(func(task: ResearchTask) -> Dictionary: return task.to_table()) }


func restore(data: Dictionary) -> void:
	week = SaveFile.take_int(data, "week", -1)
	tasks = []
	for saved: Variant in SaveFile.take_list(data, "tasks"):
		var task: ResearchTask = ResearchTask.from_table(saved as Dictionary) if saved is Dictionary else null
		if task and tasks.size() < EACH:
			tasks.append(task)
