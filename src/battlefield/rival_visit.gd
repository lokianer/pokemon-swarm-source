class_name RivalVisit
extends RefCounted
## The rival comes once in every few stages with a team that is as high as the own one and as large, with one more
## for each time it was beaten. Whoever beats all of it gets a chest.

signal told(text: String)
## The last one has fallen here.
signal beaten(at: Vector2)

const _SCENE: PackedScene = preload("res://src/battlefield/rival.tscn")
const _APART: float = 22.0 # pixels between two of the team

## First stages of those that can come, the partner first.
var families: Array[int] = []
var team: Array[Enemy] = []
var rival: Rival
## How often it was beaten, in all rounds.
var wins: int = 0

var _begins: float = INF # seconds of the waves of this stage
var _time: float = 0.0 # that the rival has been there
var _data: RoundData


## World and stage alone decide whether the rival comes and when. The partner is somebody whose type is strong against the leader.
func plan(data: RoundData, world_seed: int, stage: int, home: StageSetup, generation: int, leader: Array[PokeType.Kind], is_allowed: bool) -> void:
	_data = data
	stop()
	families.clear()
	_begins = INF
	if not is_allowed or posmod(hash([world_seed, "rival"]) + stage, data.rival_every) != 0:
		return
	var luck: RandomNumberGenerator = Luck.in_stage(world_seed, stage, "rival")
	_begins = luck.randf_range(data.rival_from, data.rival_until)
	var known: Array[int] = RivalBook.partners(generation)
	var strong: Array[int] = known.filter(func(number: int) -> bool: return PokeType.effectiveness(SpeciesBook.record(number).types[0], leader) > 1.0)
	var pool: Array[int] = known if strong.is_empty() else strong
	families.append(pool[luck.randi() % pool.size()])
	for i: int in data.rival_team - 1:
		families.append(home.family_on(luck.randi_range(0, PokeType.Kind.size() - 1) as PokeType.Kind, luck))


func is_planned() -> bool:
	return not families.is_empty()


## `clock` are the seconds of the waves of this stage, below zero while a boss is there. `count` is the size of the own team.
func step(delta: float, clock: float, order: WaveDirector.Order, count: int, swarm: Swarm, player: Player, view: Rect2) -> void:
	if clock >= _begins:
		if clock < _begins + 1.0: # else the round goes on from later
			_come(order, count, swarm, player, view)
		_begins = INF
	if rival == null:
		return
	rival.step(delta, player.position, swarm.ground())
	_time += delta
	if rival.is_leaving:
		if not view.grow(24.0).has_point(rival.position):
			stop()
	elif _time >= _data.rival_time or clock < 0.0:
		for enemy: Enemy in team:
			swarm.remove(enemy)
		team.clear()
		rival.is_leaving = true
		told.emit(Say.text("Dein Rivale geht."))


## One of the team is beaten.
func lose(enemy: Enemy) -> void:
	team.erase(enemy)
	if team.is_empty() and rival and not rival.is_leaving:
		rival.is_leaving = true
		wins += 1
		if RivalBook.brings_egg(wins):
			told.emit(Say.text("Rivale besiegt! Du bekommst ein Ei."))
		else:
			told.emit(Say.text("Rivale besiegt! Siege bis zum Ei: %d") % (RivalBook.WINS_FOR_EGG - wins % RivalBook.WINS_FOR_EGG))
		beaten.emit(enemy.position)


## Nobody is there any more. The swarm takes the team off the field itself.
func stop() -> void:
	team.clear()
	if rival:
		rival.queue_free()
		rival = null


func _come(order: WaveDirector.Order, count: int, swarm: Swarm, player: Player, view: Rect2) -> void:
	_time = 0.0
	order.strength *= _data.rival_health
	order.touch *= _data.rival_touch
	rival = _SCENE.instantiate()
	swarm.get_parent().add_child(rival)
	rival.show_species(SpeciesData.rival())
	rival.position = swarm.place_outside(player, view)
	rival.reset_physics_interpolation()
	var side: Vector2 = (player.position - rival.position).normalized().orthogonal()
	var size: int = mini(count + wins, families.size())
	for i: int in size:
		var kind: SpeciesData = SpeciesData.of(swarm.wildlife.grown(families[i], order.level))
		team.append(swarm.spawn_for_rival(kind, order, rival.position + side * _APART * (i - (size - 1) * 0.5)))
	told.emit(Say.text("Dein Rivale fordert dich heraus!"))
