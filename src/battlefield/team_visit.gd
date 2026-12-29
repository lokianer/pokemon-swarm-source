class_name TeamVisit
extends RefCounted
## Somebody comes in the middle of a stage with a team of Pokémon, and leaves when it is beaten or time is over. Who that is and
## what it brings is up to RivalVisit and GangVisit.

signal told(text: String)
## The last one has fallen here.
signal beaten(at: Vector2)

const _SCENE: PackedScene = preload("res://src/battlefield/trainer.tscn")
const _APART: float = 22.0 # pixels between two of the team

## First stages of those that can come.
var families: Array[int] = []
var team: Array[Enemy] = []
var trainers: Array[Trainer] = []
## How many there were when it came.
var size: int = 0

var _begins: float = INF # seconds of the waves of this stage
var _time: float = 0.0 # that they have been there


func is_planned() -> bool:
	return not families.is_empty()


## Seconds until they go by themselves.
func time_left() -> float:
	return _stay() - _time


## `clock` are the seconds of the waves of this stage, below zero while a boss is there. `count` is the size of the own team.
func step(delta: float, clock: float, order: WaveDirector.Order, count: int, swarm: Swarm, player: Player, view: Rect2) -> void:
	if clock >= _begins:
		if clock < _begins + 1.0: # else the round goes on from later
			_come(order, count, swarm, player, view)
		_begins = INF
	if trainers.is_empty():
		return
	_time += delta
	for trainer: Trainer in trainers.duplicate() as Array[Trainer]:
		trainer.step(delta, player.position, swarm.ground())
		if trainer.is_leaving and not view.grow(24.0).has_point(trainer.position):
			trainers.erase(trainer)
			trainer.queue_free()
	if not team.is_empty() and (time_left() <= 0.0 or clock < 0.0):
		for enemy: Enemy in team:
			swarm.remove(enemy)
		team.clear()
		_leave()
		told.emit(_farewell())


## One of the team is beaten.
func lose(enemy: Enemy) -> void:
	team.erase(enemy)
	if team.is_empty() and not trainers.is_empty():
		_leave()
		_win()
		beaten.emit(enemy.position)


## Nobody is there any more. The swarm takes the team off the field itself.
func stop() -> void:
	team.clear()
	for trainer: Trainer in trainers:
		trainer.queue_free()
	trainers.clear()


func _leave() -> void:
	for trainer: Trainer in trainers:
		trainer.is_leaving = true


func _come(order: WaveDirector.Order, count: int, swarm: Swarm, player: Player, view: Rect2) -> void:
	stop()
	_time = 0.0
	order.strength *= _health()
	order.touch *= _touch()
	var at: Vector2 = swarm.place_outside(player, view)
	var side: Vector2 = (player.position - at).normalized().orthogonal()
	var people: Array[SpeciesData] = _people()
	for i: int in people.size():
		var trainer: Trainer = _SCENE.instantiate()
		swarm.get_parent().add_child(trainer)
		trainer.show_species(people[i])
		trainer.position = at + side * _APART * (i - (people.size() - 1) * 0.5)
		trainer.reset_physics_interpolation()
		trainers.append(trainer)
	size = mini(_wanted(count), families.size())
	for i: int in size:
		var kind: SpeciesData = SpeciesData.of(swarm.wildlife.grown(families[i], _grown_at(order.level)))
		team.append(swarm.spawn_for_trainer(kind, order, at + side * _APART * (i - (size - 1) * 0.5)))
	told.emit(_greeting())


func _people() -> Array[SpeciesData]:
	return []


## So many come if the own team has `count`.
func _wanted(count: int) -> int:
	return count


## The level that says how far they have evolved. They fight at that of the stage.
func _grown_at(level: int) -> int:
	return level


func _health() -> float:
	return 1.0


func _touch() -> float:
	return 1.0


func _stay() -> float:
	return 0.0


func _greeting() -> String:
	return ""


func _farewell() -> String:
	return ""


## All of them are beaten.
func _win() -> void:
	pass
