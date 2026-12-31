class_name Rift
extends Node2D
## Now and then a rift opens beside the leader and stays for a while. Behind it lies a strange world full of ultra beasts, and a giant one
## among them. After a minute the leader is back where it was. Whoever beats the giant brings a ball along.
## What the leader has left behind waits. A round that is put aside in there goes on from the moment before.

signal world_changed(arena: ArenaData)

const _REACH: float = 17.0
const _SAFE: float = 1.5 # seconds in which nobody hurts it, on both sides
const _BESIDE: float = 95.0 # pixels
const _HURRY: int = 10 # seconds at which it says how many are left
const _RADIUS: Vector2 = Vector2(17, 27)
const _GROWS: float = 0.5 # seconds
const _COLOURS: Array[Color] = [Color("fff4ff"), Color("c8f0ff"), Color("78a8ff"), Color("7c50e0"), Color("3c2090"), Color("180c48")]

var is_open: bool = false
var is_inside: bool = false
## Seconds until it closes, or until the way back.
var left: float = 0.0
## Seconds of the waves at which it opens in this stage.
var opens_at: float = INF
var giant: Enemy
var has_won: bool = false
var other: UltraWorld

var _is_leaving: bool = false # on the way through it, to one side or the other
var _before: Dictionary = {} # the round as it was
var _age: float = 0.0
var _next: float = 0.0
var _had_giant: bool = false
var _count: String = ""
var _field: Battlefield


static func beside(field: Battlefield, ground: Node2D) -> Rift:
	var rift: Rift = Rift.new()
	rift._field = field
	rift.visible = false
	ground.add_child(rift)
	return rift


## World and stage alone decide whether it opens, when, and where it leads.
func plan(stage: int, is_allowed: bool) -> void:
	close()
	is_inside = false
	_is_leaving = false
	_before = {}
	opens_at = INF
	var data: RoundData = _field.round_data
	var luck: RandomNumberGenerator = Luck.in_stage(_field.setup.world_seed, stage, "rift")
	var is_there: bool = luck.randf() < data.rift_chance
	var when: float = luck.randf_range(data.rift_from, data.rift_until)
	other = UltraWorld.pick(luck)
	if is_allowed and is_there and stage + 1 >= UltraWorld.FROM_STAGE and not _field.setup.is_first:
		opens_at = when


func close() -> void:
	is_open = false
	visible = false


func step(delta: float) -> void:
	_age += delta
	if not is_open:
		if _field.waves.time >= opens_at and not _is_busy() and not _field.waves.is_boss_time():
			open()
		return
	queue_redraw()
	if _is_busy(): # nobody leaves in the middle of that, so it waits
		return
	left -= delta
	if left <= 0.0:
		close()
		_field.say(Say.text("Die Ultrapforte ist zu."))
	elif _age > _GROWS and position.distance_to(_field.player.position) < _REACH:
		_go_through()


func open() -> void:
	opens_at = INF
	is_open = true
	visible = true
	left = _field.round_data.rift_open
	_age = 0.0
	var heading: Vector2 = _field.player.move if _field.player.move != Vector2.ZERO else Vector2.RIGHT
	position = _field.world.free_near(_field.player.position + heading.normalized() * _BESIDE, WorldGenerator.SOLID | WorldGenerator.WET)
	reset_physics_interpolation()
	_field.player.shake(3.0)
	_field.say(Say.text("Eine Ultrapforte!"))


## For the map.
func marks() -> Dictionary[Vector2, Color]:
	var found: Dictionary[Vector2, Color] = {}
	if is_open:
		found[position] = Color("b890ff")
	return found


## While the leader is away: the round as it was before.
func before() -> Dictionary:
	return _before


func is_on_the_way() -> bool:
	return _is_leaving


## The screen is dark. Says goodbye to one world and opens the other one.
func arrive() -> void:
	_is_leaving = false
	if is_inside:
		_come_back()
	else:
		_go_in()
	_field.player.protect(_SAFE)
	world_changed.emit(_field.world.arena)


## One moment in the other world.
func step_inside(delta: float, seen: Rect2) -> void:
	var data: RoundData = _field.round_data
	left -= delta
	_next -= delta
	_tell_time()
	if _next <= 0.0 and _field.swarm.enemies.size() < data.rift_most and left > 0.0:
		_next = data.rift_every
		var order: WaveDirector.Order = WaveDirector.Order.new()
		_field.measure_out(order)
		order.strength *= data.rift_health
		order.count = 2
		order.species = SpeciesData.of(UltraWorld.BEASTS[_field.dice.randi() % UltraWorld.BEASTS.size()])
		_field.swarm.spawn(order, _field.player, seen)
	if not _had_giant and data.rift_time - left >= data.rift_giant_after:
		_call_giant(seen)
	if giant:
		_field.hud.show_boss(giant.species.record(), false, float(giant.hp) / giant.max_hp)
	if left <= 0.0:
		_is_leaving = true
		_field.hud.hide_boss()
		_field.hud.show_count("")
		_field.travel()


func lose(enemy: Enemy) -> void:
	if enemy == null or enemy != giant:
		return
	giant = null
	has_won = true
	_field.hud.hide_boss()
	_field.effects.sparkle(enemy.middle(), 14, 34.0)
	_field.say(Say.text("%s ist besiegt!") % enemy.species.title)


func to_table() -> Dictionary:
	return {"opens_at": opens_at if is_finite(opens_at) else -1.0, "left": left if is_open else 0.0, "at": [position.x, position.y]}


func restore(data: Dictionary) -> void:
	if not data.has("opens_at"):
		return
	close()
	var when: float = SaveFile.take_float(data, "opens_at", -1.0)
	opens_at = when if when >= 0.0 else INF
	var open_for: float = SaveFile.take_float(data, "left")
	if open_for > 0.0:
		open()
		left = minf(open_for, _field.round_data.rift_open)
		position = RoundMemory.place(data.get("at"))


## Somebody or something here needs the leader now.
func _is_busy() -> bool:
	return _field.swarm.boss != null or _field.visits.is_busy() or _field.places.is_busy()


func _go_through() -> void:
	close()
	_field.alphas.withdraw()
	_before = _field.remember()
	_is_leaving = true
	_field.hud.flash()
	_field.player.shake(4.0)
	_field.travel()


func _go_in() -> void:
	is_inside = true
	left = _field.round_data.rift_time
	giant = null
	_had_giant = false
	has_won = false
	_next = 1.0
	_field.show_land(absi(hash([_field.setup.world_seed, _field.waves.stage, "ultra"])), other.arena, ArenaSky.new(), Battlefield.START)
	_field.places.show_all(false)
	_field.say(Say.text("%s: %d Sekunden!") % [other.arena.title, roundi(left)])


## Experience comes along, and what is rare.
func _come_back() -> void:
	var found: Array[Pickups.Drop] = _field.pickups.drops.duplicate()
	var at: Vector2 = RoundMemory.place(_before.get("at"))
	is_inside = false
	giant = null
	_field.return_to_land(at)
	_field.places.show_all(true)
	_field.swarm.restore(SaveFile.take_list(_before.duplicate(true), "enemies"))
	_field.pickups.restore(SaveFile.take_list(_before.duplicate(true), "drops"))
	_before = {}
	for drop: Pickups.Drop in found:
		if drop.kind == Pickups.Kind.EXPERIENCE:
			_field.finds.collect(drop.kind, drop.value)
		elif drop.kind != Pickups.Kind.BERRY:
			_field.pickups.leave(at + Vector2(0, 20), drop.kind, drop.value)
	if has_won:
		_field.pickups.leave(at + Vector2(0, 58), Pickups.Kind.BALL, 0)


func _call_giant(seen: Rect2) -> void:
	_had_giant = true
	var order: WaveDirector.Order = WaveDirector.Order.new()
	_field.measure_out(order)
	order.strength *= _field.round_data.rift_giant_health
	order.touch *= _field.round_data.alpha_touch
	giant = _field.swarm.spawn_for_trainer(SpeciesData.alpha(other.giant), order, _field.swarm.place_outside(_field.player, seen))
	giant.weight = _field.round_data.alpha_weight
	_field.say("%s!" % giant.species.title)


func _tell_time() -> void:
	var text: String = Say.text("Ultrawelt: %d s") % maxi(0, ceili(left))
	if text != _count:
		_count = text
		_field.hud.show_count(text)
		if ceili(left) == _HURRY:
			_field.say(Say.text("Noch %d Sekunden!") % _HURRY)


## An upright hole in the air whose rings turn inwards, with sparks around it. Drawn in whole pixels like everything else.
func _draw() -> void:
	var grown: float = minf(1.0, _age / _GROWS) * (minf(1.0, left / _GROWS) if left < 1.0 else 1.0)
	if left < 5.0 and fmod(left, 0.4) < 0.12:
		grown *= 0.85
	var size: Vector2 = _RADIUS * grown
	var middle: Vector2 = Vector2(0, -_RADIUS.y - 1.0)
	draw_set_transform(Vector2.ZERO, 0.0, Vector2(1.0, 0.35))
	draw_circle(Vector2.ZERO, size.x + 5.0, Color(_COLOURS[2], 0.28))
	draw_set_transform(Vector2.ZERO)
	for y: int in range(-ceili(size.y), ceili(size.y) + 1):
		var from: int = 0
		var last: Color = Color.TRANSPARENT
		for x: int in range(-ceili(size.x) - 1, ceili(size.x) + 2):
			var color: Color = _colour_at(Vector2(x, y), size)
			if color != last:
				if last.a > 0.0:
					draw_rect(Rect2(middle + Vector2(from, y), Vector2(x - from, 1)), last)
				from = x
				last = color
	for i: int in 9:
		var age: float = fposmod(_age * 0.7 + i / 9.0, 1.0)
		var way: Vector2 = Vector2.from_angle(i * 2.4 + age * 1.6)
		var at: Vector2 = (middle + way * size * lerpf(1.7, 0.8, age)).round()
		draw_rect(Rect2(at, Vector2.ONE * (2.0 if i % 3 == 0 else 1.0)), Color(_COLOURS[i % 3], sin(age * PI)))


func _colour_at(at: Vector2, size: Vector2) -> Color:
	if size.x < 1.0:
		return Color.TRANSPARENT
	var flat: Vector2 = at / size
	var angle: float = flat.angle()
	var far: float = flat.length() + 0.06 * sin(angle * 5.0 + _age * 4.0)
	if far > 1.0:
		return Color.TRANSPARENT
	if far > 0.88:
		return _COLOURS[0] if fposmod(angle * 3.0 + _age * 5.0, TAU) < 3.6 else _COLOURS[1]
	if far < 0.16:
		return _COLOURS[0]
	var arm: float = fposmod(angle / TAU * 3.0 - _age * 0.8 - log(far) * 1.3, 1.0) # three arms that wind inwards
	var depth: float = 2.2 + (0.88 - far) * 4.2
	return _COLOURS[1 if arm < 0.1 else clampi(floori(depth + (arm - 0.55) * 2.2), 2, 5)]
