class_name HeldItems
extends RefCounted
## Items that do something at a certain moment: when somebody hits the leader, when little health is left, or all the time.

const _SAFE: float = 0.7 # seconds after the balloon has burst
const _DODGED: float = 0.4
const _SMOKE_REACH: float = 110.0
const _THROWN: float = 170.0 # pixels
const _SMOKE: Color = Color("c8c8d8")
const _BURST: Color = Color("ff8a7a")

## Seconds until they work again.
var _waits: Dictionary[StatUpgrade.Stat, float] = {}
## The berry for an emergency has been eaten in this arena.
var _is_eaten: bool = false

var _ring: ShieldRing
var _field: Battlefield


func _init(field: Battlefield) -> void:
	_field = field


## A new arena: there is a new berry.
func arrive() -> void:
	_is_eaten = false


func step(delta: float) -> void:
	var player: Player = _field.player
	_field.sheet.untouched += delta
	if not _field.swarm.enemies.is_empty() and _is_ready(StatUpgrade.Stat.MASTER):
		_field.finds.has_blast = true
	for stat: StatUpgrade.Stat in _waits:
		_waits[stat] = maxf(0.0, _waits[stat] - delta)
	_step_shield()
	player.mend(_field.sheet.healing() / 60.0 * delta)
	var wounds: float = _field.sheet.wounds()
	if wounds > 0.0 and player.hp > 1 and _field.setup.mode != RoundMode.Kind.SAFARI:
		player.wear(wounds / 60.0 * delta)
	var berry: float = _field.sheet.bonus(StatUpgrade.Stat.EMERGENCY)
	if berry > 0.0 and not _is_eaten and player.hp > 0 and player.hp < player.max_hp * StatSheet.LITTLE_HEALTH:
		_is_eaten = true
		var before: int = player.hp
		player.heal(ceili(player.max_hp * berry * _field.sheet.berries()))
		_field.numbers.show_text(player.middle() - Vector2(0, 10), "+%d" % (player.hp - before), Finds.HEALED, true)


func _step_shield() -> void:
	var player: Player = _field.player
	player.most_shield = _field.sheet.bonus(StatUpgrade.Stat.SHIELD) * player.max_hp
	if player.most_shield <= 0.0:
		return
	if _ring == null:
		_ring = ShieldRing.new()
		player.add_child(_ring)
	_ring.show_share(player.shield / player.most_shield, player.middle() - player.position)


## Whether the balloon takes this hit.
func catches() -> bool:
	if not _is_ready(StatUpgrade.Stat.BALLOON):
		return false
	_field.player.protect(_SAFE)
	_field.marks.spread(_field.player.position, 26.0, _BURST, 0.35, 4.0)
	_field.numbers.show_text(_field.player.middle() - Vector2(0, 10), "0", _BURST, false)
	return true


## Whether this hit goes past. Draws luck only with such an item, so that a round without it stays as it was.
func dodges() -> bool:
	var chance: float = _field.sheet.bonus(StatUpgrade.Stat.DODGE)
	if chance <= 0.0 or _field.dice.randf() >= chance:
		return false
	_field.player.protect(_DODGED)
	_field.numbers.show_text(_field.player.middle() - Vector2(0, 10), Say.text("Daneben"), _SMOKE, false)
	return true


func was_hit() -> void:
	_field.sheet.untouched = 0.0
	if _is_ready(StatUpgrade.Stat.SMOKE):
		_field.swarm.throw_back(_field.player.position, _SMOKE_REACH)
		_field.marks.spread(_field.player.position, _SMOKE_REACH, _SMOKE, 0.5, 8.0)


func touched_by(enemy: Enemy) -> void:
	if not enemy is Boss and _is_ready(StatUpgrade.Stat.THROW):
		_field.swarm.throw_away(enemy, _field.player.position, _THROWN)


func to_table() -> Dictionary:
	return {"eaten": _is_eaten, "shield": _field.player.shield, "untouched": _field.sheet.untouched, "waits": _waits.keys().map(func(stat: StatUpgrade.Stat) -> Array: return [int(stat), _waits[stat]])}


func restore(data: Dictionary) -> void:
	_is_eaten = data.get("eaten") is bool and data["eaten"]
	_field.player.shield = maxf(0.0, SaveFile.take_float(data, "shield"))
	_field.sheet.untouched = SaveFile.take_float(data, "untouched", StatSheet.RAGE_TIME)
	for one: Variant in SaveFile.take_list(data, "waits"):
		var pair: Array = one if one is Array else []
		if pair.size() == 2 and pair.all(RoundMemory.is_number) and int(pair[0] as float) in StatUpgrade.Stat.values():
			_waits[int(pair[0] as float) as StatUpgrade.Stat] = pair[1] as float


## If it is there and has waited long enough. Then it has to wait again.
func _is_ready(stat: StatUpgrade.Stat) -> bool:
	var pause: float = _field.sheet.bonus(stat)
	if pause <= 0.0 or _waits.get(stat, 0.0) > 0.0:
		return false
	_waits[stat] = pause
	return true
