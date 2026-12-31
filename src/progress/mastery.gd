class_name Mastery
extends RefCounted
## Three tasks for every kind of Pokémon: a boss without a hit, one that takes patience and one that takes skill. Which ones
## they are depends on its number, so they are the same for everybody. Who has done all three has a golden frame.
## With the first stars of the Prestige they become harder.

enum Task { UNHURT, DEFEAT, ROUNDS, BOSSES, IN_A_ROW, QUICK, HARD }

const EACH: int = 3
## After so many stars they stay as they are: there are a hundred to get.
const HARDEST: int = 4
const GOALS: Dictionary[Task, int] = { Task.UNHURT: 1, Task.DEFEAT: 5000, Task.ROUNDS: 5, Task.BOSSES: 5, Task.IN_A_ROW: 3, Task.QUICK: 1, Task.HARD: 1 }
const _MORE: Dictionary[Task, int] = { Task.UNHURT: 1, Task.DEFEAT: 2500, Task.ROUNDS: 1, Task.BOSSES: 3, Task.IN_A_ROW: 0, Task.QUICK: 0, Task.HARD: 1 }
## Seconds that a quick fight may take. The bots manage that in every third round.
const QUICK_TIME: int = 20
const _PATIENCE: Array[Task] = [Task.DEFEAT, Task.ROUNDS, Task.BOSSES]
const _SKILL: Array[Task] = [Task.IN_A_ROW, Task.QUICK, Task.HARD]


static func tasks_of(number: int) -> Array[Task]:
	return [Task.UNHURT, _PATIENCE[number % 3], _SKILL[floori(number / 3.0) % 3]]


## What a task asks for after so many stars.
static func goal(task: Task, stars: int = 0) -> int:
	var harder: int = mini(stars, HARDEST)
	return GOALS[task] + _MORE[task] * harder + (floori(harder / 2.0) if task == Task.IN_A_ROW else 0)


static func quick_time(stars: int = 0) -> int:
	return QUICK_TIME - 2 * mini(stars, HARDEST)


## How much of a task is done, never more than its goal.
static func done(task: Task, entry: DexEntry) -> int:
	var deeds: Deeds = entry.deeds
	var found: int = 0
	match task:
		Task.UNHURT: found = deeds.unhurt
		Task.DEFEAT: found = deeds.defeated
		Task.ROUNDS: found = entry.rounds - entry.rounds_before
		Task.BOSSES: found = deeds.bosses
		Task.IN_A_ROW: found = deeds.most_bosses
		Task.QUICK: found = int(deeds.fastest > 0 and deeds.fastest <= quick_time(entry.stars))
		Task.HARD: found = deeds.hard
	return mini(found, goal(task, entry.stars))


static func is_done(task: Task, entry: DexEntry) -> bool:
	return done(task, entry) >= goal(task, entry.stars)


static func finished(entry: DexEntry) -> Array[Task]:
	return tasks_of(entry.number).filter(func(task: Task) -> bool: return is_done(task, entry))


static func is_mastered(entry: DexEntry) -> bool:
	return entry.state == DexEntry.State.OWNED and finished(entry).size() == EACH


static func text(task: Task, stars: int = 0) -> String:
	var wanted: int = goal(task, stars)
	match task:
		Task.UNHURT: return Say.text("Besiege einen Boss ohne Treffer") if wanted == 1 else Say.text("Besiege %d Bosse ohne Treffer") % wanted
		Task.DEFEAT: return Say.text("Besiege %s Pokémon") % LocalText.count(wanted)
		Task.ROUNDS: return Say.text("Spiele %d Runden") % wanted
		Task.BOSSES: return Say.text("Besiege %d Bosse") % wanted
		Task.IN_A_ROW: return Say.text("Besiege %d Bosse in einer Runde") % wanted
		Task.QUICK: return Say.text("Besiege einen Boss in %d Sekunden") % quick_time(stars)
	return Say.text("Besiege einen Boss auf Schwer") if wanted == 1 else Say.text("Besiege %d Bosse auf Schwer") % wanted


## A task and how far it is: "Besiege 5 Bosse: 2/5"
static func line(task: Task, entry: DexEntry) -> String:
	var wanted: int = goal(task, entry.stars)
	if is_done(task, entry):
		return "%s: %s" % [text(task, entry.stars), Say.text("geschafft")]
	return "%s: %s" % [text(task, entry.stars), "%s/%s" % [LocalText.count(done(task, entry)), LocalText.count(wanted)]] if wanted > 1 else text(task, entry.stars)
