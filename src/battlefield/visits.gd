class_name Visits
extends RefCounted
## Who comes in the middle of a stage: a horde, somebody rare, Team Rocket and the rival. World and stage alone decide when and
## who, so a round that goes on later knows it as well.

var raid: RocketRaid = RocketRaid.new()
var rival: RivalVisit = RivalVisit.new()
## Seconds of the waves of this stage.
var rare_from: float = INF

var _field: Battlefield


func _init(field: Battlefield) -> void:
	_field = field
	raid.told.connect(field.say)
	raid.counted.connect(func(left: int, all: int) -> void: field.hud.show_count(Say.text("Team Rocket %d/%d") % [left, all] if left > 0 else ""))
	rival.told.connect(field.say)
	rival.beaten.connect(_on_rival_beaten)


func step(delta: float, seen: Rect2) -> void:
	step_raid(delta, seen)
	step_rival(delta, seen)
	_watch_rare(seen)


## Team Rocket stays away when the rival comes.
func plan() -> void:
	var is_allowed: bool = _field.setup.mode == RoundMode.Kind.JOURNEY or RoundMode.is_endless(_field.setup.mode)
	rival.wins = _field.setup.rival_wins + _field.log_book.rivals_beaten()
	rival.plan(_field.round_data, _field.setup.world_seed, _field.waves.stage, _field.stage, _field.setup.generation, _field.sheet.species.types, is_allowed)
	raid.plan(_field.round_data, _field.setup.world_seed, _field.waves.stage, is_allowed and not rival.is_planned())


## Somebody rare comes once in some stages. World and stage alone decide when.
func plan_rare() -> void:
	var luck: RandomNumberGenerator = Luck.in_stage(_field.setup.world_seed, _field.waves.stage, "rare")
	rare_from = luck.randf_range(_field.round_data.rare_from, _field.round_data.rare_until) if not RoundMode.is_rush(_field.setup.mode) and luck.randf() < _field.round_data.rare_chance else INF


## For a while only one family comes, best one whose egg is still missing. World and stage alone decide when and who, so a round
## that goes on later knows it as well.
func watch_horde() -> void:
	var luck: RandomNumberGenerator = Luck.in_stage(_field.setup.world_seed, _field.waves.stage, "horde")
	var is_planned: bool = luck.randf() < _field.round_data.horde_chance
	var from: float = _field.round_data.horde_waves[luck.randi() % _field.round_data.horde_waves.size()] * _field.round_data.wave_time + _field.round_data.horde_delay
	var family: int = 0
	if is_planned and _field.waves.time >= from and _field.waves.time < from + _field.round_data.horde_time and not _field.waves.is_boss_time():
		family = _family_of_horde(luck)
	if family == _field.swarm.horde:
		return
	_field.swarm.horde = family
	_field.living_here = []
	if family:
		var last: float = _field.waves.minutes() + (from + _field.round_data.horde_time - _field.waves.time) / 60.0
		_field.say(swarm_text(family, _field.round_data.wild_level_at(_field.waves.minutes(), _field.setup.generation), _field.round_data.wild_level_at(last, _field.setup.generation)))


## Names who really comes at these wild levels, not the first stage of the family.
func swarm_text(family: int, from: int, to: int) -> String:
	var spread: int = _field.round_data.level_spread
	var names: Array = _field.swarm.wildlife.members_between(family, from - spread, to + spread).map(func(number: int) -> String: return SpeciesBook.record(number).title)
	if names.size() == 1:
		return Say.text("Schwarm: %s!") % names[0]
	if names.size() == 2:
		return Say.text("Schwarm: %s und %s!") % names
	return Say.text("Schwarm: Familie von %s!") % SpeciesBook.record(family).title


func _family_of_horde(luck: RandomNumberGenerator) -> int:
	var living: Array[int] = []
	for type: PokeType.Kind in _field.stage.families:
		for first: int in _field.stage.families[type]:
			if not first in living:
				living.append(first)
	if _field.stage.target in living and _field.stage.is_missing(_field.stage.target):
		return _field.stage.target
	var missing: Array[int] = living.filter(func(first: int) -> bool: return _field.stage.is_missing(first))
	var pool: Array[int] = missing if not missing.is_empty() else living
	return pool[luck.randi() % pool.size()]


func _watch_rare(seen: Rect2) -> void:
	if _field.waves.time >= rare_from:
		if _field.waves.time < rare_from + 1.0 and _field.swarm.rare() == null: # else the round goes on from later
			_call_rare(seen)
		rare_from = INF


func _call_rare(seen: Rect2) -> void:
	var order: WaveDirector.Order = WaveDirector.Order.new()
	_field.measure_out(order)
	order.level += _field.round_data.rare_levels
	order.strength *= _field.round_data.rare_health
	order.touch *= _field.round_data.rare_touch
	var family: int = _field.swarm.wildlife.family_on(_field.world.spawn_types(_field.player.position))
	var kind: SpeciesData = SpeciesData.of(_field.swarm.wildlife.grown(family, order.level), true)
	_field.swarm.spawn_rare(kind, order, _field.player, seen)
	_field.say(Say.text("Seltenes %s!") % kind.title)


func step_raid(delta: float, seen: Rect2) -> void:
	var order: WaveDirector.Order = WaveDirector.Order.new()
	_field.measure_out(order)
	raid.step(delta, _field.waves.time if not _field.waves.is_boss_time() else -1.0, order, _field.swarm, _field.pickups, _field.player, seen)
	_field.hud.point_to(raid.thieves, seen)


## The team is as large as the own one: the leader and its helpers. After each win one more comes.
func step_rival(delta: float, seen: Rect2) -> void:
	var order: WaveDirector.Order = WaveDirector.Order.new()
	_field.measure_out(order)
	order.level = maxi(order.level, _field.progress.level)
	rival.step(delta, _field.waves.time if not _field.waves.is_boss_time() else -1.0, order, 1 + _field.helpers.present.size(), _field.swarm, _field.player, seen)
	if Engine.get_physics_frames() % 40 == 0:
		for enemy: Enemy in rival.team:
			_field.marks.spread(enemy.position, 20.0, Color("ff4a3c"), 0.65, 5.0)


func _on_rival_beaten(at: Vector2) -> void:
	_field.log_book.beat_rival(rival.families[0])
	_field.pickups.leave(at + Vector2(0, 12), Pickups.Kind.CHEST, 0)
