class_name FormBench
extends RefCounted
## A battlefield with a real leader and a real crowd around him, for pictures, measurements and tests of the attacks.

const TICK: float = 1.0 / 60.0
## Who shows the attacks of a type: Evoli, Glumanda, Schiggy, Pikachu, Bisasam and so on.
const LEADERS: Dictionary[PokeType.Kind, int] = {
	PokeType.Kind.NORMAL: 133, PokeType.Kind.FIRE: 4, PokeType.Kind.WATER: 7, PokeType.Kind.ELECTRIC: 25, PokeType.Kind.GRASS: 1, PokeType.Kind.ICE: 87,
	PokeType.Kind.FIGHTING: 66, PokeType.Kind.POISON: 23, PokeType.Kind.GROUND: 104, PokeType.Kind.FLYING: 84, PokeType.Kind.PSYCHIC: 64, PokeType.Kind.BUG: 123,
	PokeType.Kind.ROCK: 74, PokeType.Kind.GHOST: 92, PokeType.Kind.DRAGON: 147, PokeType.Kind.DARK: 228, PokeType.Kind.STEEL: 81, PokeType.Kind.FAIRY: 35,
}
## Rattfratz, Taubsi, Zubat, Tentacha.
const CROWD: Array[int] = [19, 16, 41, 72]

var screen: SubViewport
var field: Battlefield

static var _attacks: Dictionary[Vector2i, AttackData] = {}


## `scale` is how many real pixels a pixel of the game gets, like on the device.
func _init(parent: Node, leader: int, count: int, scale: int = 1, world: int = 101, at: Vector2 = Vector2(8, 60), strength: float = 60.0) -> void:
	screen = SubViewport.new()
	screen.size = ScreenPlan.FIELD * scale
	screen.size_2d_override = ScreenPlan.FIELD
	screen.size_2d_override_stretch = true
	screen.disable_3d = true
	screen.canvas_item_default_texture_filter = Viewport.DEFAULT_CANVAS_ITEM_TEXTURE_FILTER_NEAREST
	screen.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	parent.add_child(screen)
	field = (load("res://src/battlefield/battlefield.tscn") as PackedScene).instantiate()
	screen.add_child(field)
	field.set_physics_process(false)
	field.begin(Setups.round_of(world, leader))
	field.hud.visible = false
	field.attacks.slots.clear()
	field.player.position = at
	field.world.keep_around(field.view(), true)
	for i: int in CROWD.size():
		var order: WaveDirector.Order = WaveDirector.Order.new()
		order.species = SpeciesData.of(CROWD[i])
		order.count = ceili(count / float(CROWD.size()))
		order.strength = strength
		field.swarm.spawn(order, field.player, field.view())


## An attack of this form and type: the most common one of the games, or one made up if there is none.
static func attack(form: AttackData.Form, type: PokeType.Kind) -> AttackData:
	var key: Vector2i = Vector2i(form, type)
	if not _attacks.has(key):
		var users: Dictionary[String, int] = {}
		for number: int in range(1, SpeciesBook.count() + 1):
			for learned: LearnedMove in SpeciesBook.record(number).moves:
				users[learned.move.key] = users.get(learned.move.key, 0) + (4 if number <= 151 else 1)
		var best: MoveRecord = null
		for name: String in SpeciesBook.move_keys():
			var move: MoveRecord = SpeciesBook.move(name)
			if move.type == type and move.power > 0 and AttackBook.form_of(move) == form and (best == null or users.get(name, 0) > users.get(best.key, 0)):
				best = move
		_attacks[key] = AttackBook.for_move(best) if best else _made_up(form, type)
	return _attacks[key]


## A fused attack with a show of its own, out of a usual attack of both types.
static func fused(pair: String) -> AttackData:
	var both: Array[AttackData] = []
	for title: String in pair.split("+"):
		for form: AttackData.Form in AttackData.Form.values():
			var found: AttackData = attack(form, PokeType.Kind[title])
			if found.move and (both.is_empty() or found != both[0]):
				both.append(found)
				break
	return AttackBook.fuse(both[0], both[1])


## Lets the crowd walk up.
func gather(ticks: int) -> void:
	for i: int in ticks:
		field.swarm.step(TICK, field.player, field.view())


func learn(data: AttackData, level: int) -> void:
	for i: int in level:
		field.attacks.learn(data)


func step() -> void:
	field.swarm.step(TICK, field.player, field.view())
	field.attacks.step(TICK, field.sheet)


func free_all() -> void:
	screen.free()


static func _made_up(form: AttackData.Form, type: PokeType.Kind) -> AttackData:
	var shape: AttackForm = AttackBook.rules().forms[form]
	var data: AttackData = AttackData.new()
	data.key = "%s_%s" % [AttackData.Form.keys()[form], PokeType.Kind.keys()[type]]
	data.title = "(%s)" % PokeType.title(type)
	data.type = type
	data.form = form
	data.reach = shape.reach
	data.shot_speed = shape.speed
	data.levels = shape.levels
	return data
