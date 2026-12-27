class_name RocketRaid
extends RefCounted
## Team Rocket steals experience: a few of them come once in some stages, take what lies on the ground and run. Whoever is beaten
## leaves twice of what it has taken.

signal told(text: String)

const _REACH: float = 9.0 # pixels
const _AWAY: float = 420.0

var thieves: Array[Thief] = []

var _begins: float = INF # seconds of the waves of this stage
var _time: float = 0.0 # that they have been there
var _data: RoundData


## World and stage alone decide whether they come and when.
func plan(data: RoundData, world_seed: int, stage: int, is_allowed: bool) -> void:
	_data = data
	thieves.clear()
	var luck: RandomNumberGenerator = Luck.in_stage(world_seed, stage, "rocket")
	_begins = luck.randf_range(data.raid_from, data.raid_until) if is_allowed and luck.randf() < data.raid_chance else INF


## `clock` are the seconds of the waves of this stage.
func step(delta: float, clock: float, order: WaveDirector.Order, swarm: Swarm, pickups: Pickups, player: Player, view: Rect2) -> void:
	if clock >= _begins:
		if clock < _begins + 1.0: # else the round goes on from later
			_come(order, swarm, player, view)
		_begins = INF
	if thieves.is_empty():
		return
	_time += delta
	for thief: Thief in thieves.duplicate():
		if not thief.alive:
			thieves.erase(thief)
			continue
		if thief.is_fleeing:
			if not view.grow(24.0).has_point(thief.position):
				thieves.erase(thief)
				swarm.remove(thief)
				told.emit(Say.text("Team Rocket entkommt mit %d EP!") % thief.loot)
			continue
		var drop: Pickups.Drop = pickups.nearest_experience(thief.position)
		if _time >= _data.raid_time or drop == null and _time > 3.0:
			thief.is_fleeing = true
			thief.goal = thief.position + (thief.position - player.position).normalized() * _AWAY
		elif drop:
			thief.goal = drop.at
			if drop.at.distance_to(thief.position) < _REACH:
				thief.loot += pickups.take(drop)


## What a beaten one leaves behind.
func ransom(thief: Thief) -> int:
	return thief.loot * 2 + _data.raid_purse


func _come(order: WaveDirector.Order, swarm: Swarm, player: Player, view: Rect2) -> void:
	_time = 0.0
	order.strength *= _data.raid_health
	order.touch = 0.0
	for i: int in _data.raid_size:
		thieves.append(swarm.spawn_thief(SpeciesData.rocket(i % 2 == 1), order, player, view))
	told.emit(Say.text("Team Rocket klaut EP!"))
