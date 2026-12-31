class_name Alphas
extends RefCounted
## A giant Pokémon that rests somewhere in a stage, with its pack around it. Who stays away has nothing to fear. Who comes close or hits
## it has to fight it, and it leaves a ball. Whoever runs far enough gets rid of it: it goes back to its place with its wounds.
## World and stage alone decide where it is and who.

const COLOUR: Color = Color("ff4a3c")

const _TURN: float = 0.5 # of a circle, to both sides
const _WAKES: float = 74.0 # pixels between it and the leader
const _EARLY: float = 60.0 # pixels outside of the view
const _LEAVES: float = 170.0
const _AROUND: float = 46.0 # pixels between it and its pack
const _PULSE: float = 0.8 # seconds from one ring to the next

## Where it rests, and what it is. 0: there is none, or it is beaten.
var den: Vector2 = Vector2.ZERO
var family: int = 0
## Share of its health that is left.
var health: float = 1.0
## Null as long as nobody is close.
var alpha: Enemy
var pack: Array[Enemy] = []

var _has_pack: bool = true # it was not woken yet
var _is_told: bool = false
var _pulse: float = 0.0
var _field: Battlefield


func _init(field: Battlefield) -> void:
	_field = field
	field.swarm.disturbed.connect(_on_disturbed)


## Before anything of the stage is loaded.
func plan(stage: int, around: Vector2, is_allowed: bool) -> void:
	forget()
	var data: RoundData = _field.round_data
	var luck: RandomNumberGenerator = Luck.in_stage(_field.setup.world_seed, stage, "alpha")
	if not is_allowed or _field.setup.is_first or luck.randf() >= data.alpha_chance:
		return
	den = around + Vector2.from_angle(luck.randf_range(-_TURN, _TURN) * TAU) * luck.randf_range(data.alpha_near, data.alpha_far)
	var living: Array[int] = []
	for type: PokeType.Kind in _field.stage.families:
		for first: int in _field.stage.families[type]:
			if not first in living:
				living.append(first)
	family = living[luck.randi() % living.size()]


## It is gone for a while, nothing of it stays on the field.
func withdraw() -> void:
	_leave()


## The stage is over, or another place comes. It takes everybody along who still rests.
func forget() -> void:
	_leave()
	family = 0
	health = 1.0
	_has_pack = true
	_is_told = false


func step(delta: float, seen: Rect2) -> void:
	if family == 0:
		return
	if alpha == null:
		if seen.grow(_EARLY).has_point(den):
			_come()
		return
	if alpha.is_resting:
		if alpha.position.distance_to(_field.player.position) < _WAKES:
			wake()
		elif not seen.grow(_LEAVES).has_point(alpha.position):
			_leave()
			return
		elif not _is_told and seen.has_point(alpha.position):
			_is_told = true
			_field.say(Say.text("Alpha-%s mit Rudel!") % alpha.species.title)
	elif not seen.grow(_LEAVES).has_point(alpha.position):
		_field.say(Say.text("Alpha-%s gibt auf.") % alpha.species.title)
		_leave()
		return
	elif _field.swarm.boss == null:
		_field.hud.show_boss(alpha.species.record(), false, float(alpha.hp) / alpha.max_hp)
	_pulse -= delta
	if _pulse <= 0.0:
		_pulse = _PULSE
		_field.marks.spread(alpha.position, 34.0, COLOUR, _PULSE, 6.0)


## Now everybody comes.
func wake() -> void:
	if alpha == null or not alpha.is_resting:
		return
	alpha.is_resting = false
	for one: Enemy in pack:
		one.is_resting = false
	pack = []
	_has_pack = false
	_field.player.shake(4.0)
	for i: int in 2:
		_field.marks.spread(alpha.position, 80.0 + 40.0 * i, COLOUR, 0.5 + 0.2 * i, 8.0)
	_field.say(Say.text("Alpha-%s greift an!") % alpha.species.title)


## Somebody is beaten.
func lose(enemy: Enemy) -> void:
	pack.erase(enemy)
	if enemy != alpha:
		return
	alpha = null
	family = 0
	_hide_health()
	_field.log_book.beat_alpha()
	_field.say(Say.text("Alpha-%s besiegt!") % enemy.species.title)
	_field.effects.sparkle(enemy.middle(), 12, 30.0)
	_field.pickups.leave(enemy.position + Vector2(0, 12), Pickups.Kind.BALL, 0)
	_field.pickups.leave(enemy.position, Pickups.Kind.EXPERIENCE, enemy.species.experience * _field.round_data.alpha_experience)


## For the map.
func marks() -> Dictionary[Vector2, Color]:
	var found: Dictionary[Vector2, Color] = {}
	if family:
		found[alpha.position if alpha else den] = COLOUR
	return found


func to_table() -> Dictionary:
	return {"family": family, "den": [den.x, den.y], "health": float(alpha.hp) / alpha.max_hp if alpha else health, "pack": _has_pack, "told": _is_told}


## Rounds from before keep what the stage has planned.
func restore(data: Dictionary) -> void:
	if not data.has("family"):
		return
	forget()
	var known: Array[int] = RoundMemory.species([data["family"]])
	family = known[0] if not known.is_empty() else 0
	den = RoundMemory.place(data.get("den"))
	health = clampf(SaveFile.take_float(data, "health", 1.0), 0.01, 1.0)
	_has_pack = SaveFile.take_bool(data, "pack", true)
	_is_told = SaveFile.take_bool(data, "told")


func _come() -> void:
	den = _field.world.free_near(_field.world.shore_near(den), WorldGenerator.SOLID | WorldGenerator.WET)
	var data: RoundData = _field.round_data
	var order: WaveDirector.Order = WaveDirector.Order.new()
	_field.measure_out(order)
	var touch: float = order.touch
	var strength: float = order.strength
	order.level += data.alpha_levels
	order.strength = strength * data.alpha_health
	order.touch = touch * data.alpha_touch
	alpha = _field.swarm.spawn_resting(SpeciesData.alpha(_field.swarm.wildlife.grown(family, order.level)), order, den)
	alpha.has_den = true
	alpha.weight = data.alpha_weight
	alpha.wound(roundi(alpha.max_hp * health))
	order.level -= data.alpha_levels
	order.strength = strength * data.alpha_pack_health
	order.touch = touch
	for i: int in data.alpha_pack if _has_pack else 0:
		var at: Vector2 = den + Vector2.from_angle(TAU * (i + 0.5) / data.alpha_pack) * _AROUND * Vector2(1.0, 0.8)
		pack.append(_field.swarm.spawn_resting(SpeciesData.of(_field.swarm.wildlife.grown(family, order.level)), order, at))


func _leave() -> void:
	if alpha:
		health = float(alpha.hp) / alpha.max_hp
		if alpha.alive:
			_field.swarm.remove(alpha)
		_hide_health()
	for one: Enemy in pack:
		if one.alive:
			_field.swarm.remove(one)
	alpha = null
	pack = []


func _hide_health() -> void:
	if _field.swarm.boss == null:
		_field.hud.hide_boss()


func _on_disturbed(enemy: Enemy) -> void:
	if enemy == alpha or enemy in pack:
		wake()
