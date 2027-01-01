class_name Attacks
extends Node2D
## Uses the learned attacks on its own as soon as they are ready and somebody is close enough.
## How an attack moves, hits and looks is up to its form, see the folder forms.

signal changed
## The leader or a helper uses an attack.
signal used(slot: AttackSlot)
signal struck(enemy: Enemy, slot: AttackSlot, amount: int)
## Somebody defeated takes those around with it.
signal burst(at: Vector2, reach: float)

const _PUSH: float = 95.0
const _BURST_REACH: float = 44.0
const _CLEARING: Shader = preload("res://src/battlefield/fusions/clearing.gdshader")

var slots: Array[AttackSlot] = []
## Attacks of the helpers. They are used in the same way.
var guests: Array[AttackSlot] = []
var swarm: Swarm
## Keys of the moves that the leader uses in their second colour.
var second_colours: PackedStringArray = []
var ailments: Ailments

var _motions: Array[AttackMotion] = []
var _shows: Dictionary[String, AttackMotion] = {}
var _player: Player
var _sheet: StatSheet
var _numbers: DamageNumbers
var _ground: Node2D
## Fused attacks and the marks of all hits have layers of their own, which leave out the place of the leader.
var _show_ground: Node2D
var _show_air: Node2D
var _clearing: ShaderMaterial = ShaderMaterial.new()
## All other attacks are smaller and begin closer to the leader, so they leave out less.
var _narrow: ShaderMaterial = ShaderMaterial.new()
var _idle: bool = true
var _drain_left: float = 0.0 # health that damage may still give back, never more than for one second
var _rng: RandomNumberGenerator
var _everybody: Array[AttackSlot] = [] # leader and helpers
var _hit: DamageRules.Hit = DamageRules.Hit.new() # one for all hits
var _marks: HitMarks = HitMarks.new()


func _ready() -> void:
	EffectBook.forget_fusions() # those of the round before
	ailments = Ailments.new(self)
	_ground = Node2D.new()
	_ground.z_index = -1 - z_index # below all Pokémon, like everything that lies there
	_ground.draw.connect(_paint_ground)
	add_child(_ground)
	_clearing.shader = _CLEARING
	_narrow.shader = _CLEARING
	_narrow.set_shader_parameter("near", 8.0)
	_narrow.set_shader_parameter("far", 18.0)
	_narrow.set_shader_parameter("faintest", 0.25)
	material = _narrow
	_ground.material = _narrow
	_show_ground = _show_layer(-1 - z_index, _paint_shows_ground)
	_show_air = _show_layer(0, _paint_shows_air)
	_motions = [
		QuakeMotion.new(self, AttackData.Form.QUAKE), ChainMotion.new(self, AttackData.Form.CHAIN), PoolMotion.new(self, AttackData.Form.POOL), OrbitMotion.new(self, AttackData.Form.ORBIT),
		RushMotion.new(self, AttackData.Form.RUSH), SlashMotion.new(self, AttackData.Form.SLASH), FanMotion.new(self, AttackData.Form.FAN), ImpactMotion.new(self, AttackData.Form.IMPACT),
		BeamMotion.new(self, AttackData.Form.BEAM), ShotMotion.new(self, AttackData.Form.SHOT),
	]


func setup(player: Player, enemies: Swarm, _effects: Effects, numbers: DamageNumbers, rng: RandomNumberGenerator) -> void:
	_player = player
	swarm = enemies
	_numbers = numbers
	_rng = rng


## Learns an attack or makes a known one stronger.
func learn(attack: AttackData, level: int = 1) -> void:
	for slot: AttackSlot in slots:
		if slot.attack == attack:
			slot.level = mini(slot.level + 1, attack.levels.size())
			changed.emit()
			return
	var fresh: AttackSlot = AttackSlot.new(attack)
	fresh.level = clampi(level, 1, attack.levels.size())
	slots.append(fresh)
	changed.emit()


## Forgets one attack and learns another in its place. Without a level that is as well trained at once.
func swap(old: AttackSlot, attack: AttackData, level: int = 0) -> void:
	var fresh: AttackSlot = AttackSlot.new(attack) # what is still in the air belongs to the old one
	fresh.level = level if level > 0 else old.level
	slots[slots.find(old)] = fresh
	changed.emit()


## Two complete attacks become one at its first level, and a place gets free.
func fuse(first: AttackSlot, second: AttackSlot, attack: AttackData) -> void:
	if attack.show:
		EffectBook.prepare_fusion(attack.show.pair) # now, because the game stands still behind the cards
	swap(first, attack, 1)
	slots.erase(second)
	changed.emit()


## Takes everything out of the air and off the ground: when the round is over and before it moves to another arena.
func clear() -> void:
	for motion: AttackMotion in _motions:
		motion.clear()
	ailments.clear()
	_marks.clear()
	_redraw()


## How many things are in the air or on the ground right now.
func on_the_way() -> int:
	var count: int = 0
	for motion: AttackMotion in _motions:
		count += motion.bodies.size()
	return count


func step(delta: float, sheet: StatSheet) -> void:
	_sheet = sheet
	var limit: float = AttackBook.rules().drain_limit * _player.max_hp
	_drain_left = minf(limit, _drain_left + limit * delta)
	var haste: float = sheet.haste()
	var again: float = sheet.bonus(StatUpgrade.Stat.AGAIN)
	for slot: AttackSlot in slots:
		slot.change(sheet.bonus(StatUpgrade.Stat.SIZE) + sheet.perk_for(slot.attack, MoveMastery.Perk.LARGER), sheet.bonus(StatUpgrade.Stat.STAY), roundi(sheet.bonus(StatUpgrade.Stat.COUNT)))
	_everybody.assign(slots)
	_everybody.append_array(guests)
	for slot: AttackSlot in _everybody:
		slot.wait -= delta * (haste if slot.user == null else 1.0)
		if slot.wait <= 0.0 and _motion_of(slot).use(slot):
			var is_lucky: bool = again > 0.0 and slot.user == null and _rng.randf() < again
			slot.wait = AttackBook.rules().again_after if is_lucky else slot.values().cooldown * (1.0 - (sheet.perk_for(slot.attack, MoveMastery.Perk.SOONER) if slot.user == null else 0.0))
			used.emit(slot)
	ailments.step(delta)
	for motion: AttackMotion in _motions:
		if not motion.bodies.is_empty():
			motion.step(delta)
	_marks.step(delta)
	var idle: bool = _marks.is_empty() and on_the_way() == 0
	if not (idle and _idle):
		_redraw()
	_idle = idle


## Fused attacks with a show of their own have a motion of their own, made when it is needed.
func _motion_of(slot: AttackSlot) -> AttackMotion:
	var own: FusionShow = slot.attack.show
	if own == null:
		return _motions[slot.attack.form]
	if not _shows.has(own.pair):
		_shows[own.pair] = FusionMotion.make(own, self)
		_motions.append(_shows[own.pair])
	return _shows[own.pair]


## The pictures of an attack, in its second colour if the leader has earned that.
func look_of(slot: AttackSlot) -> TypeLook:
	if slot.user == null and slot.attack.show == null and slot.attack.move and slot.attack.key in second_colours:
		return TypeLook.second_of(slot.attack)
	return TypeLook.of_attack(slot.attack)


## Who uses an attack: the leader or a helper.
func user(slot: AttackSlot) -> Walker:
	return slot.user if slot.user else _player


## One hit of an attack. `way` is where the enemy is pushed to, `later` the seconds until it can be seen.
func strike(enemy: Enemy, slot: AttackSlot, way: Vector2, later: float = 0.0) -> void:
	if not enemy.alive:
		return
	var attack: AttackData = slot.attack
	var rules: AttackRules = AttackBook.rules()
	var sheet: StatSheet = slot.sheet if slot.sheet else _sheet
	var category: MoveRecord.Category = attack.category()
	var type: PokeType.Kind = attack.type_against(enemy.species.types)
	var effectiveness: float = PokeType.effectiveness(type, enemy.species.types)
	var exact: float = DamageRules.exact(slot.values().power * enemy.softness(), type, sheet.attack(category), sheet.record.types,
			_defense_of(enemy, category), enemy.species.types) * slot.share * _sheet.weather(type)
	if attack.move and attack.parts.is_empty() and attack.move.weighs != MoveRecord.Weighs.NOBODY:
		exact *= AttackBook.weight_factor(attack.move, DexText.weight_of(sheet.record.number), DexText.weight_of(enemy.species.number))
	if slot.user == null:
		exact *= _sheet.boost(attack, effectiveness)
		if enemy.is_frozen():
			exact *= 1.0 + _sheet.bonus(StatUpgrade.Stat.FROZEN)
		if _happens(_sheet.bonus(StatUpgrade.Stat.CRITICAL)):
			exact *= _sheet.critical()
			effectiveness = maxf(effectiveness, PokeType.STRONG) # shown in gold as well
		if enemy is Boss:
			exact *= _sheet.against_bosses()
	_hit.amount = slot.whole(exact)
	if slot.user == null and not enemy is Boss and enemy.hp - _hit.amount < enemy.max_hp * _sheet.bonus(StatUpgrade.Stat.FINISH):
		_hit.amount = maxi(_hit.amount, enemy.hp)
	_hit.effectiveness = effectiveness
	_numbers.show_hit(enemy.middle() - Vector2(0, 6.0 * enemy.species.picture_scale), _hit)
	_marks.add(enemy.middle(), look_of(slot) if type == attack.type else TypeLook.of(type), way, later, attack.form == AttackData.Form.POOL)
	struck.emit(enemy, slot, _hit.amount)
	var push: float = _PUSH
	if _happens(_sheet.bonus(StatUpgrade.Stat.FLINCH) if slot.user == null else 0.0):
		push *= rules.flinch_push
		ailments.afflict(MoveExtra.Kind.FLINCH, enemy, _hit.amount, slot)
	if attack.move:
		push *= _add_extras(attack.move.extras, enemy, slot)
	if not attack.parts.is_empty():
		push *= _add_extras(attack.parts[1].move.extras, enemy, slot)
	if attack.show:
		push *= _add_extras([attack.show.extra], enemy, slot)
	if slot.user == null:
		for item: StatUpgrade in _sheet.items:
			if item.stat == StatUpgrade.Stat.AFFLICT and _happens(item.amount * _sheet.extras()):
				ailments.afflict(item.ailment, enemy, _hit.amount, slot)
	var drain: float = _sheet.bonus(StatUpgrade.Stat.DRAIN) + (attack.move.drain * rules.drain_share if attack.move else 0.0) + (attack.parts[1].move.drain * rules.drain_share if not attack.parts.is_empty() else 0.0)
	if drain > 0.0:
		var healed: float = minf(minf(_hit.amount, enemy.hp) * drain * (1.0 + _sheet.bonus(StatUpgrade.Stat.ROOT)), _drain_left)
		_drain_left -= healed
		_player.mend(healed)
	var done: int = _hit.amount
	swarm.hurt(enemy, done, way * push)
	if slot.user == null and not enemy.alive:
		_burst(enemy, slot, roundi(done * _sheet.bonus(StatUpgrade.Stat.BLAST)))


## Whoever is defeated takes those around with it. They do not burst themselves.
func _burst(fallen: Enemy, slot: AttackSlot, amount: int) -> void:
	if amount <= 0:
		return
	burst.emit(fallen.middle(), _BURST_REACH)
	for enemy: Enemy in swarm.near(fallen.middle(), _BURST_REACH):
		if not enemy.is_resting:
			struck.emit(enemy, slot, amount)
			swarm.hurt(enemy, amount, Vector2.ZERO)


## Gives back the factor for the push.
func _add_extras(extras: Array[MoveExtra], enemy: Enemy, slot: AttackSlot) -> float:
	var push: float = 1.0
	for extra: MoveExtra in extras:
		if _happens(extra.chance * (_sheet.extras() if slot.user == null else 1.0)):
			push *= AttackBook.rules().flinch_push if extra.kind == MoveExtra.Kind.FLINCH else 1.0
			var one: MoveExtra.Kind = MoveExtra.ANY_OF[_rng.randi_range(0, MoveExtra.ANY_OF.size() - 1)] if extra.kind == MoveExtra.Kind.ANY else extra.kind
			ailments.afflict(one, enemy, _hit.amount, slot)
	return push


## Draws luck only if there is any, so that a round without such things stays as it was.
func _happens(chance: float) -> bool:
	return chance > 0.0 and _rng.randf() < chance


func _defense_of(enemy: Enemy, category: MoveRecord.Category) -> float:
	return enemy.species.special_defense if category == MoveRecord.Category.SPECIAL else enemy.species.defense


func _redraw() -> void:
	for layer: ShaderMaterial in [_clearing, _narrow]:
		layer.set_shader_parameter("middle", _player.middle())
	queue_redraw()
	_ground.queue_redraw()
	_show_ground.queue_redraw()
	_show_air.queue_redraw()


func _show_layer(height: int, painter: Callable) -> Node2D:
	var layer: Node2D = Node2D.new()
	layer.z_index = height
	layer.material = _clearing
	layer.draw.connect(painter)
	add_child(layer)
	return layer


func _paint_ground() -> void:
	for motion: AttackMotion in _motions:
		if not motion is FusionMotion:
			motion.paint_ground(_ground)


func _paint_shows_ground() -> void:
	for motion: AttackMotion in _shows.values():
		motion.paint_ground(_show_ground)


func _paint_shows_air() -> void:
	for motion: AttackMotion in _shows.values():
		motion.paint_air(_show_air)
	_marks.paint(_show_air)


func _draw() -> void:
	for motion: AttackMotion in _motions:
		if not motion is FusionMotion:
			motion.paint_air(self)
