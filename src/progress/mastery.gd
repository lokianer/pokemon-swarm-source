class_name Mastery
extends RefCounted
## Three tasks for every kind of Pokémon: a boss without a hit, one that takes patience and one that takes skill. Which ones
## they are depends on its number, so they are the same for everybody. Who has done all three has a golden frame.

enum Task { UNHURT, DEFEAT, ROUNDS, BOSSES, IN_A_ROW, QUICK, HARD }

const EACH: int = 3
const GOALS: Dictionary[Task, int] = { Task.UNHURT: 1, Task.DEFEAT: 5000, Task.ROUNDS: 5, Task.BOSSES: 5, Task.IN_A_ROW: 3, Task.QUICK: 1, Task.HARD: 1 }
## Seconds that a quick fight may take. The bots manage that in every third round.
const QUICK_TIME: int = 20
const _PATIENCE: Array[Task] = [Task.DEFEAT, Task.ROUNDS, Task.BOSSES]
const _SKILL: Array[Task] = [Task.IN_A_ROW, Task.QUICK, Task.HARD]


static func tasks_of(number: int) -> Array[Task]:
	return [Task.UNHURT, _PATIENCE[number % 3], _SKILL[floori(number / 3.0) % 3]]


## How much of a task is done, never more than its goal.
static func done(task: Task, entry: DexEntry) -> int:
	var deeds: Deeds = entry.deeds
	var found: int = 0
	match task:
		Task.UNHURT: found = deeds.unhurt
		Task.DEFEAT: found = deeds.defeated
		Task.ROUNDS: found = entry.rounds
		Task.BOSSES: found = deeds.bosses
		Task.IN_A_ROW: found = deeds.most_bosses
		Task.QUICK: found = int(deeds.fastest > 0 and deeds.fastest <= QUICK_TIME)
		Task.HARD: found = deeds.hard
	return mini(found, GOALS[task])


static func is_done(task: Task, entry: DexEntry) -> bool:
	return done(task, entry) >= GOALS[task]


static func finished(entry: DexEntry) -> Array[Task]:
	return tasks_of(entry.number).filter(func(task: Task) -> bool: return is_done(task, entry))


static func is_mastered(entry: DexEntry) -> bool:
	return entry.state == DexEntry.State.OWNED and finished(entry).size() == EACH


static func text(task: Task) -> String:
	match task:
		Task.UNHURT: return Say.text("Besiege einen Boss ohne Treffer")
		Task.DEFEAT: return Say.text("Besiege %s Pokémon") % LocalText.count(GOALS[task])
		Task.ROUNDS: return Say.text("Spiele %d Runden") % GOALS[task]
		Task.BOSSES: return Say.text("Besiege %d Bosse") % GOALS[task]
		Task.IN_A_ROW: return Say.text("Besiege %d Bosse in einer Runde") % GOALS[task]
		Task.QUICK: return Say.text("Besiege einen Boss in %d Sekunden") % QUICK_TIME
	return Say.text("Besiege einen Boss auf Schwer")


## A task and how far it is: "Besiege 5 Bosse: 2 von 5"
static func line(task: Task, entry: DexEntry) -> String:
	if is_done(task, entry):
		return "%s: %s" % [text(task), Say.text("geschafft")]
	return "%s: %s" % [text(task), Say.text("%s von %s") % [LocalText.count(done(task, entry)), LocalText.count(GOALS[task])]] if GOALS[task] > 1 else text(task)
