class_name Bot
extends Node
## Plays like somebody who pays attention: keeps away from enemies, picks up candy, takes cards by chance.
## Uses the same ways as a player: a direction and the cards of the control panel. Without a Main it plays a Battlefield alone.
## The clumsy one decides late and not very well. Real players are somewhere between the two.
## At a rest it goes on to another arena until it has played enough stages, then it goes home.

const _LOOK: int = 16 # directions
const _THINK: float = 0.08 # seconds between two decisions
const _THINK_CLUMSY: float = 0.4
const _MISTAKE: float = 1.1 # how much chance is in a decision of the clumsy one
const _CARD_DELAY: float = 0.5 # seconds
const _REST: float = 1.0


## What it has seen in a stage.
class StageNote:
	extends RefCounted
	var arena: StringName = &""
	var is_done: bool = false
	var level: int = 0
	## The most enemies at the same time.
	var crowd: int = 0
	## Shares of the full health lost in each wave. The last one is the fight with the boss.
	var lost: PackedFloat32Array = [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0]
	var director: float = 1.0
	var boss: String = ""
	var boss_seconds: float = 0.0
	## Seconds of the whole round at its end.
	var seconds: int = 0


var main: Main
var field: Battlefield:
	get:
		return main.field if main else _field
var clumsy: bool = false
## How many stages it plays at most.
var stages: int = 1
var ticks: int = 0
var notes: Array[StageNote] = []

var _field: Battlefield
var _rng: RandomNumberGenerator = RandomNumberGenerator.new()
var _way: Vector2 = Vector2.RIGHT
var _wait: float = 0.0 # seconds since cards or a rest are there
var _thought: float = 0.0 # seconds since the last decision
var _hp: int = 0


func _init(game: Main, luck: int, is_clumsy: bool = false, alone: Battlefield = null) -> void:
	main = game
	_field = alone
	clumsy = is_clumsy
	_rng.seed = luck


func is_done() -> bool:
	return field.state == Battlefield.State.ENDED


func _physics_process(delta: float) -> void:
	act(delta)


## Decides what to do in this moment.
func act(delta: float) -> void:
	ticks += 1
	_watch(delta)
	_wait += delta
	match field.state:
		Battlefield.State.READY:
			_steer(Vector2.RIGHT)
		Battlefield.State.RUNNING:
			_wait = 0.0
			_thought += delta
			if _thought >= (_THINK_CLUMSY if clumsy else _THINK):
				_thought = 0.0
				_way = _decide()
			_steer(_way)
		Battlefield.State.CHOOSING:
			if main == null:
				field.hand.choose(_pick(field.hand.cards))
			elif _wait >= _CARD_DELAY:
				_wait = 0.0 # the next hand can come in the very next tick
				main.panel.choose(_pick(field.hand.cards))
		Battlefield.State.RESTING:
			_steer(Vector2.ZERO)
			if main and _wait < _REST:
				return
			_wait = 0.0
			var done: int = field.so_far().stages
			if done >= stages:
				field.go_home()
			else:
				var stage_seed: int = absi(hash(Vector2i(field.setup.world_seed, done)))
				field.go_on(Setups.stage_of(stage_seed, ArenaBook.pick(stage_seed).id, field.setup.generation))
		_:
			_steer(Vector2.ZERO)


func _steer(way: Vector2) -> void:
	if main:
		main.steering = way
	else:
		field.set_move(way)


func _watch(delta: float) -> void:
	if field.state == Battlefield.State.ENDED:
		return
	if notes.size() <= field.waves.stage:
		notes.append(StageNote.new())
		notes.back().arena = field.stage.arena
	var note: StageNote = notes.back()
	var part: int = 6 if field.waves.is_boss_time() else field.waves.wave()
	note.lost[part] += maxf(0.0, float(_hp - field.player.hp) / field.player.max_hp)
	_hp = field.player.hp
	note.crowd = maxi(note.crowd, field.swarm.enemies.size())
	note.level = field.progress.level
	note.seconds = floori(field.clock)
	note.director = field.director.factor
	note.is_done = note.is_done or field.state == Battlefield.State.RESTING
	if field.swarm.boss and field.swarm.boss.alive:
		note.boss = field.swarm.boss.species.title
		note.boss_seconds += delta if field.state == Battlefield.State.RUNNING else 0.0


## Attacks first, like most people do, otherwise by chance.
func _pick(cards: Array[Card]) -> int:
	if cards[0].kind == Card.Kind.EVOLVE:
		return 0
	if cards[0].kind == Card.Kind.MACHINE: # only into a free place
		return 0 if field.attacks.slots.size() < AttackBook.rules().slots else 1
	if cards[0].kind == Card.Kind.FORGET: # the weakest one
		var order: Array = range(cards.size())
		order.sort_custom(func(a: int, b: int) -> bool: return CardDeck.worth(cards[a].attack, field.sheet) * cards[a].level < CardDeck.worth(cards[b].attack, field.sheet) * cards[b].level)
		return order[0]
	if cards[0].is_found:
		return _rng.randi() % (cards.size() - 1)
	for i: int in cards.size():
		if cards[i].needs_a_place() and field.attacks.slots.all(func(slot: AttackSlot) -> bool: return slot.level >= 3): # it would begin at the first rank
			continue
		if cards[i].attack and _rng.randf() < 0.7:
			return i
	return _rng.randi() % cards.size()


func _decide() -> Vector2:
	var me: Vector2 = field.player.position
	var close: Array[Enemy] = []
	for enemy: Enemy in field.swarm.enemies:
		if enemy.position.distance_squared_to(me) < 130.0 * 130.0:
			close.append(enemy)
	var goal: Vector2 = _goal(me)
	var hurry: float = 1.0 - float(field.player.hp) / field.player.max_hp
	var best: Vector2 = Vector2.ZERO
	var best_score: float = -INF
	for i: int in _LOOK + 1:
		var way: Vector2 = Vector2.ZERO if i == _LOOK else Vector2.from_angle(TAU * i / _LOOK)
		var score: float = way.dot(goal) * (0.9 - 0.5 * hurry) + way.dot(_way) * 0.25
		for step: float in [16.0, 40.0]:
			var at: Vector2 = me + way * step
			if field.world.is_blocked(at, WorldGenerator.SOLID | WorldGenerator.WET):
				score -= 4.0
			for enemy: Enemy in close:
				var room: float = 26.0 + enemy.species.radius
				var gap: float = at.distance_to(enemy.position)
				if gap < room:
					score -= (1.0 - gap / room) * (2.0 + hurry * 2.0)
			if field.fire.threatens(at):
				score -= 3.0
			if field.traces.threatens(at):
				score -= 3.0
			for boss: Boss in field.swarm.bosses():
				if boss.threatens(at):
					score -= 6.0
		if clumsy:
			score += _rng.randf_range(-_MISTAKE, _MISTAKE)
		if score > best_score:
			best_score = score
			best = way
	return best


## Direction of what is worth going to: candy and berries, the boss when it sleeps.
func _goal(me: Vector2) -> Vector2:
	if field.egg and field.egg.position.distance_to(me) > 70.0:
		return (field.egg.position - me).normalized() * 1.5
	var boss: Boss = field.swarm.boss
	for one: Boss in field.swarm.bosses():
		if one.is_charging() and one.threatens(me) and one.time_left() < 1.9 and one.broken() < 0.75: # it cannot be broken off in time
			return (me - one.position).normalized() * 4.0
	if boss and (boss.mood == Boss.Mood.TIRED or boss.position.distance_to(me) > 110.0):
		return (boss.position - me).normalized()
	var sum: Vector2 = Vector2.ZERO
	for drop: Pickups.Drop in field.pickups.drops:
		var gap: Vector2 = drop.at - me
		var length: float = maxf(gap.length(), 8.0)
		if length < 220.0:
			sum += gap / length * (drop.value + (30.0 if drop.kind == Pickups.Kind.BERRY else 0.0)) / length
	return sum.normalized()
