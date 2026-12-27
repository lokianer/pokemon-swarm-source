class_name AttackField
extends RefCounted
## A battlefield with a crowd around the leader, for tests and tools about attacks. The round itself stands still: no waves,
## no cards, nothing happens between two calls of step(). Everything here is the same in every run.

const TICK: float = 1.0 / 60.0
## Everybody in the crowd is an Evoli: its speed and its size lie in the middle of all first stages.
const ENEMY: int = 133
const _TOUGH: Array[float] = [1.0, 0.6, 1.4, 0.8, 1.2]
const _CLOSE: float = 60.0 # pixels: the first ones come from so much closer, that saves waiting
const _THINK: int = 12 # ticks between two decisions
const _SEES: float = 100.0 # pixels
const _KEEPS_ON: float = 0.8 # how much it likes to go on in the same direction

var screen: SubViewport
var field: Battlefield
var attacks: Attacks
var swarm: Swarm
## What the attacks have done since reset().
var hits: int = 0
var damage: int = 0
## The part of the damage that has really cost somebody health.
var worth: int = 0

## Pixels: closer than this the player walks away. 34 gives the distances of the bots, 26 a bold and 50 a timid player.
var caution: float = 34.0

var _way: Vector2 = Vector2.RIGHT
var _added: int = 0


func _init(tree: SceneTree, world: int = 101) -> void:
	screen = SubViewport.new()
	screen.size = ScreenPlan.FIELD
	tree.root.add_child(screen)
	field = (load("res://src/battlefield/battlefield.tscn") as PackedScene).instantiate()
	screen.add_child(field)
	field.set_physics_process(false)
	field.begin(Setups.round_of(world))
	attacks = field.attacks
	swarm = field.swarm
	attacks.slots.clear()
	attacks.struck.connect(_on_struck)


## The move at this level, for example ("ember", 3).
func learn(key: String, level: int = 1) -> AttackSlot:
	for i: int in level:
		attacks.learn(AttackBook.for_move(SpeciesBook.move(key)))
	return attacks.slots.back()


## So many more, with `toughness` times as much health. They come from the edge of the visible part, or of a smaller one.
func add(count: int, toughness: float = 50.0, from: Rect2 = field.view()) -> void:
	var order: WaveDirector.Order = WaveDirector.Order.new()
	order.species = SpeciesData.of(ENEMY)
	order.count = count
	order.strength = toughness
	swarm.spawn(order, field.player, from)


## They come closer and nobody attacks.
func gather(ticks: int = 360) -> void:
	for i: int in ticks:
		swarm.step(TICK, field.player, field.view())


func step() -> void:
	swarm.step(TICK, field.player, field.view())
	attacks.step(TICK, field.sheet)


func run(ticks: int) -> void:
	for i: int in ticks:
		step()


## Steps of a player who keeps away from the crowd, but only just. Measured in rounds of the bots with 40 enemies:
## 1 to 2 of them are closer than 40 pixels, 4 to 6 closer than 60, 8 to 11 closer than 80, 13 to 17 closer than 110.
func run_like_a_player(ticks: int, crowd: int, toughness: float) -> void:
	var from: Rect2 = field.view().grow(-_CLOSE) if swarm.enemies.is_empty() else field.view()
	for i: int in ticks:
		while swarm.enemies.size() < crowd: # not all of them equally tough, otherwise a little more power would change nothing
			_added += 1
			add(1, toughness * _TOUGH[_added % _TOUGH.size()], from if i == 0 else field.view())
		if i % _THINK == 0:
			_way = _away()
		field.player.move = _way
		field.player.step(TICK, field.sheet.speed(), field.world)
		field.world.keep_around(field.view())
		step()


## Distances of everybody to the leader, the closest first.
func distances() -> PackedFloat32Array:
	var found: PackedFloat32Array = []
	for enemy: Enemy in swarm.enemies:
		found.append(enemy.middle().distance_to(field.player.middle()))
	found.sort()
	return found


func reset() -> void:
	hits = 0
	damage = 0
	worth = 0


func close() -> void:
	screen.free()


func _away() -> Vector2:
	var me: Vector2 = field.player.position
	var sum: Vector2 = _way * _KEEPS_ON
	var closest: float = INF
	for enemy: Enemy in swarm.enemies:
		var gap: Vector2 = me - enemy.position
		var distance: float = maxf(1.0, gap.length())
		closest = minf(closest, distance)
		if distance < _SEES:
			sum += gap / distance * (1.0 - distance / _SEES)
	return sum.normalized() if closest < caution else Vector2.ZERO


func _on_struck(enemy: Enemy, _slot: AttackSlot, amount: int) -> void:
	hits += 1
	damage += amount
	worth += mini(amount, enemy.hp)
