class_name Camp
extends Control
## The camp at the lake at night, a living picture for the upper screen (PageView.living). It has three places along the same
## shore, and whoever shows it says which one and who is there. It grows calmer the longer one stays: the fire burns down,
## more and more fall asleep, and the fireflies come.
## The lake on the lower screen mirrors it: camp.get_viewport().get_texture()

enum Scene {
	SHORE, ## Everybody stands at the water, close to the viewer, and looks down at the egg on the lower screen.
	NEST, ## A giant egg in its nest beside the fire.
	REST, ## The leader at the fire with its friends around it.
}

## Rows of water at the foot of the picture. The lake on the lower screen goes on from there.
const POND: int = 32
const _NIGHT: Color = Color(0.2, 0.25, 0.47)
const _NARROW: float = 380.0
const _PLACES: Dictionary[Scene, float] = { Scene.SHORE: 780.0, Scene.NEST: 780.0, Scene.REST: 260.0 } # along the shore, see tools/draw_camp.py
const _MOON: Vector2 = Vector2(-66, 44) # from the upper right corner
const _MOON_NARROW: Vector2 = Vector2(-44, 40)
const _ARRIVAL: float = 30.0 # so many pixels higher the camera looks when it arrives, and sinks
const _CALM_AFTER: float = 75.0 # seconds until everything is quiet
const _FLIES: Vector2i = Vector2i(34, 90) # at the beginning and when it is quiet
const _ROWS: Array[int] = [5, 4] # who stands at the shore: close to the viewer, and behind them
const _GAP: float = 90.0 # between two of them
## Beside the nest and beside the fire of a rest: how large, where, and whether they look to the right. The first ones come first.
const _AT_THE_NEST: Array[Vector4] = [Vector4(1, -146, -8, 1), Vector4(1, -98, -58, 0), Vector4(1, -240, -20, 1), Vector4(1, -156, -52, 1),
		Vector4(0, 88, -36, 0), Vector4(0, -246, -26, 1), Vector4(0, -206, -58, 1), Vector4(0, -286, -12, 1), Vector4(0, 104, -10, 0)]
const _AT_THE_FIRE: Array[Vector4] = [Vector4(2, 106, -4, 0), Vector4(1, -98, -14, 1), Vector4(1, -46, -48, 1), Vector4(1, 34, -58, 0),
		Vector4(1, 184, -46, 0), Vector4(0, -112, -28, 1), Vector4(0, -4, -78, 0), Vector4(0, -94, -66, 1), Vector4(0, 206, -20, 0), Vector4(0, -150, -56, 1)]
const _TRAINER_AT_THE_NEST: Vector2 = Vector2(-186, -4)
const _TRAINER_AT_THE_FIRE: Vector2 = Vector2(-46, -2)
const _FIRE_AT_THE_NEST: Vector2 = Vector2(-106, -14)
const _EGG: Vector2 = Vector2(0, -12)
const _PLANTS: Dictionary[Scene, Array] = {
	Scene.NEST: [["flower_0", -52, -4], ["flower_2", 58, -3], ["mushrooms", 74, -14], ["fern", 98, -36], ["boulder_1", 118, -10], ["flower_1", -224, -4], ["fern", -300, -38]],
	Scene.REST: [["boulder_0", -92, -4], ["flower_1", 40, -4], ["mushrooms", 142, -10], ["fern", 214, -50], ["flower_0", -176, -8], ["boulder_2", 232, -8]],
}
const _IN_THE_WATER: Dictionary[Scene, Array] = {
	Scene.NEST: [["reeds_0", 126, 8], ["reeds_2", -236, 10], ["lily", -70, 16], ["lily", 66, 20]],
	Scene.REST: [["reeds_0", 186, 8], ["reeds_2", -232, 10], ["lily", -46, 18], ["lily", 40, 22]],
}

var scene: Scene = Scene.SHORE

var _time: float = 0.0
var _stay: float = 0.0 # seconds since everybody has come
var _darker: float = 0.0
var _where: Vector2 = Vector2.ZERO # the place of the scene, on the screen
var _guests: Array[CampGuest] = []
var _trainer: CampGuest # of the player, awake as long as it is there
var _egg_light: Lamp = Lamp.new()
var _nest: EggNest = EggNest.new(false)
var _is_ready: bool = false
var _fires: Dictionary[Scene, Campfire] = {}
var _grounds: Dictionary[Scene, Node2D] = {}
var _world: Node2D # both are there before the camp is on a screen, so that it can be filled at once
var _moon: Sprite2D

@onready var _night: CanvasModulate = %Night
@onready var _sky: ColorRect = %Sky
@onready var _pond: ColorRect = %Pond
@onready var _front: Node2D = %Front
@onready var _flies: Flies = %Flies
## Strips that repeat: how fast they pass compared to the ground, and how far their foot is above the water.
@onready var _strips: Dictionary[Sprite2D, Vector2] = {
	%Clouds: Vector2(0.06, 158.0), %Hills: Vector2(0.12, 128.0), %WoodsFar: Vector2(0.24, 108.0), %MistFar: Vector2(0.3, 100.0),
	%WoodsNear: Vector2(0.42, 92.0), %MistNear: Vector2(0.6, 84.0),
}


static func make() -> Camp:
	return (load("res://src/menu/camp/camp.tscn") as PackedScene).instantiate() as Camp


## Who comes to the fire after a boss: the leader as it is now, those who have helped, then the others by how far they have come.
static func guests(so_far: RoundResult, helpers: Array[int], profile: Profile) -> Array[int]:
	var leader: int = so_far.leader_stages[-1] if not so_far.leader_stages.is_empty() else profile.partner()
	var found: Array[int] = []
	if leader > 0:
		found.append(leader)
	var others: Array[int] = profile.owned()
	others.sort_custom(func(one: int, other: int) -> bool: return profile.entry(one).best_level > profile.entry(other).best_level)
	for number: int in helpers + others:
		if found.size() < _AT_THE_FIRE.size() and not number in found and not number in so_far.leader_stages:
			found.append(number)
	return found


## Who has helped on this field, nobody if there is none.
static func helpers_on(field: Battlefield) -> Array[int]:
	var found: Array[int] = []
	if field:
		found.assign(field.helpers.present.map(func(helper: Helper) -> int: return helper.species.number))
	return found


func _notification(what: int) -> void:
	if what == NOTIFICATION_SCENE_INSTANTIATED:
		_world = %World
		_moon = %Moon
		for place: Scene in _PLACES:
			_grounds[place] = _build(place)
			_world.add_child(_grounds[place])
		_world.add_child(_egg_light)


func _ready() -> void:
	var halo: Halo = Halo.new(92, Color(0.62, 0.7, 1.0))
	halo.shine(0.3)
	_moon.add_child(halo)
	_flies.wander(_FLIES.y, 5)
	_egg_light.reach = 270.0
	_egg_light.strength = 0.0
	_egg_light.height = 60.0
	for place: Scene in _IN_THE_WATER:
		for plant: Array in _IN_THE_WATER[place]:
			_front.add_child(_plant(plant, _PLACES[place]))
	resized.connect(_fit)
	_fit()


## How much of the moon is lit, for example as much as there is of the generation.
func fill_moon(share: float) -> void:
	(_moon.material as ShaderMaterial).set_shader_parameter(&"share", share)


## These stand at the shore and look down, some close to the viewer and the others behind them. The first one is in the middle.
func watch(numbers: Array[int], profile: Profile) -> void:
	_go_to(Scene.SHORE)
	for i: int in mini(numbers.size(), _ROWS[0] + _ROWS[1]):
		_guests.append(CampGuest.new(numbers[i], profile.is_shiny(numbers[i]), 2 if i < _ROWS[0] else 1))
		_grounds[scene].add_child(_guests[i])
	_seat()


## The nest stands at this place of the screen, and these sit around the fire beside it.
func stay_at_the_nest(numbers: Array[int], profile: Profile, where: Vector2) -> void:
	_where = where
	if scene != Scene.NEST or _guests.is_empty():
		_go_to(Scene.NEST)
		_fill(numbers, profile, _AT_THE_NEST)
		_bring_trainer(profile, _TRAINER_AT_THE_NEST)
	_look()


## Whose egg lies in the nest, 0 for nobody's. Its signs shine as far as it is paid; if it is ready, light comes from inside,
## and that of a golden mark is gold.
func show_egg(number: int, share: float, is_ready: bool, is_golden: bool = false) -> void:
	_is_ready = is_ready
	_nest.egg.visible = number > 0
	if number == 0:
		return
	var light: PackedColorArray = Ramp.of(PokeType.Kind.ELECTRIC if is_golden else EggPicture.kind(number))
	_nest.egg.hold(number, light)
	_nest.egg.tell(&"share", share)
	_nest.light_up(light[Ramp.LIGHT], 1.3 if is_ready else 0.0)


## After a boss. The fire is at this place of the screen, the first of them close to it and the others around.
func gather(numbers: Array[int], profile: Profile, where: Vector2) -> void:
	_where = where
	if scene != Scene.REST or _guests.is_empty():
		_go_to(Scene.REST)
		_fill(numbers, profile, _AT_THE_FIRE)
		_bring_trainer(profile, _TRAINER_AT_THE_FIRE)
		for guest: CampGuest in _guests + (([_trainer] if _trainer else []) as Array[CampGuest]): # they arrive one after the other
			guest.position = guest.goal + Vector2(signf(guest.goal.x) * (70.0 + 50.0 * randf()), -6.0)
	_look()


## The light of the egg shines up from the lower screen. `middle`: column of this picture above it.
func light_up(tint: Color, strength: float, middle: float) -> void:
	_egg_light.color = tint
	_egg_light.strength = strength
	_egg_light.position = Vector2(middle, size.y + 6.0) - _world.position


## Everybody jumps for joy, one after the other.
func cheer(high: float) -> void:
	for guest: CampGuest in _guests:
		get_tree().create_timer(randf() * 0.16).timeout.connect(guest.hop.bind(high * randf_range(0.6, 1.0)))


## 1: only what shines by itself can be seen.
func darken(share: float) -> void:
	_darker = share


## How quiet it is by now, 0 to 1.
func calm() -> float:
	return smoothstep(0.0, 1.0, _stay / _CALM_AFTER)


func _go_to(place: Scene) -> void:
	scene = place
	_stay = 0.0
	_darker = 0.0
	_egg_light.strength = 0.0
	for guest: CampGuest in _guests:
		guest.queue_free()
	_guests.clear()
	if _trainer:
		_trainer.queue_free()
		_trainer = null
	for other: Scene in _grounds: # nobody computes what nobody sees
		_grounds[other].visible = other == place
		_grounds[other].process_mode = PROCESS_MODE_INHERIT if other == place else PROCESS_MODE_DISABLED


func _fill(numbers: Array[int], profile: Profile, seats: Array[Vector4]) -> void:
	for i: int in mini(numbers.size(), seats.size()):
		var guest: CampGuest = CampGuest.new(numbers[i], profile.is_shiny(numbers[i]), int(seats[i].x))
		guest.looks_right = seats[i].w > 0.0
		guest.stand_at(Vector2(seats[i].y, seats[i].z))
		_guests.append(guest)
		_grounds[scene].add_child(guest)


func _bring_trainer(profile: Profile, where: Vector2) -> void:
	if not profile.settings.trainer:
		return
	_trainer = CampGuest.trainer(TrainerPicture.sheet(profile.trainer))
	_trainer.stand_at(where)
	_grounds[scene].add_child(_trainer)


## At the shore, from the middle to both sides. Those behind stand in the gaps.
func _seat() -> void:
	for i: int in _guests.size():
		var is_back: bool = i >= _ROWS[0]
		var place: int = i - _ROWS[0] if is_back else i
		var side: float = ceilf(place * 0.5) * (1.0 if place % 2 == 1 else -1.0) + (0.5 if is_back else 0.0)
		_guests[i].stand_at(Vector2(side * _GAP, -58.0 if is_back else 2.0 - (i * 5) % 6))
		_guests[i].visible = absf(side) * _GAP < size.x * 0.5


## Fire, nest and plants of a place. Whoever is further down stands in front.
func _build(place: Scene) -> Node2D:
	var ground: Node2D = Node2D.new()
	ground.position.x = _PLACES[place]
	ground.y_sort_enabled = true
	if place == Scene.SHORE:
		return ground
	_fires[place] = Campfire.new()
	_fires[place].position = _FIRE_AT_THE_NEST if place == Scene.NEST else Vector2(0, -12)
	ground.add_child(_fires[place])
	for plant: Array in _PLANTS[place]:
		ground.add_child(_plant(plant))
	if place == Scene.NEST:
		_nest.position = _EGG
		ground.add_child(_nest)
	else:
		ground.add_child(_tent(Vector2(-198, -22)))
	return ground


## Its foot is its place. Some shine by themselves.
static func _plant(plant: Array, beside: float = 0.0) -> LitSprite:
	var path: String = "res://assets/menu/camp/%s" % plant[0]
	var sprite: LitSprite = LitSprite.new()
	sprite.texture = load(path + ".png")
	sprite.offset.y = sprite.texture.get_height() * -0.5
	sprite.position = Vector2(beside + plant[1], plant[2])
	if ResourceLoader.exists(path + "_light.png"):
		sprite.add_child(_shining(path + "_light.png", sprite.offset))
	return sprite


static func _tent(at: Vector2) -> LitSprite:
	var tent: LitSprite = _plant(["tent", at.x, at.y])
	tent.directions = load("res://assets/menu/camp/tent_n.png")
	tent.add_child(_shining("res://assets/menu/camp/tent_glow.png", tent.offset))
	return tent


static func _shining(path: String, offset: Vector2) -> Sprite2D:
	var light: Sprite2D = Sprite2D.new()
	light.texture = load(path)
	light.offset = offset
	light.material = preload("res://src/menu/camp/night/shine.tres")
	return light


func _fit() -> void:
	if size.x < 1.0 or size.y < 1.0:
		return
	(_sky.material as ShaderMaterial).set_shader_parameter(&"size", size)
	(_pond.material as ShaderMaterial).set_shader_parameter(&"size", Vector2(size.x, POND + 8))
	_pond.size = Vector2(size.x, POND + 8)
	_flies.tell(&"size", size)
	for strip: Sprite2D in _strips:
		strip.region_rect = Rect2(Vector2.ZERO, Vector2(size.x, strip.texture.get_height()))
	if scene == Scene.SHORE:
		_seat()
	_look()


func _process(delta: float) -> void:
	_time += delta
	_stay += delta
	if scene != Scene.SHORE:
		_calm_down()
	_look()


## The fire burns down a little, and those who are further away fall asleep one after the other.
func _calm_down() -> void:
	var fire: Campfire = _fires[scene]
	fire.burn(1.0 - 0.7 * calm())
	_flies.multimesh.visible_instance_count = roundi(lerpf(_FLIES.x, _FLIES.y, calm()))
	for i: int in _guests.size():
		_guests[i].is_asleep = i >= _guests.size() * (1.0 - 0.75 * calm()) - 1.0 and i > 0
	if scene == Scene.NEST:
		_nest.egg.tell(&"fire", Vector4(-0.9, 0.43, 0.0, fire.brightness() * 0.8))
		_nest.egg.tell(&"dark", 1.5)
		_nest.egg.tell(&"glow", 0.62 + 0.07 * sin(_time * 1.9) if _is_ready else 0.0)


## Puts every layer where the camera sees it, always on whole pixels.
func _look() -> void:
	if not is_node_ready():
		return
	var where: Vector2 = Vector2(floorf(size.x * 0.5), size.y - POND) if scene == Scene.SHORE else _where - Vector2(0, _EGG.y)
	var high: float = _ARRIVAL * exp(-3.2 * _time) # sinks to its place
	var along: float = _PLACES[scene] + floorf(size.x * 0.5) - where.x # what is in the middle of the picture
	var water: float = roundf(where.y + high)
	_world.position = Vector2(where.x - _PLACES[scene], water)
	_front.position = _world.position
	_pond.position = Vector2(0, water)
	(_pond.material as ShaderMaterial).set_shader_parameter(&"drift", along)
	for strip: Sprite2D in _strips:
		var passing: float = _strips[strip].x
		strip.region_rect.position.x = roundf(along * passing + _wind(strip))
		strip.position = Vector2(0, where.y + roundf(high * lerpf(0.55, 1.0, passing) - _strips[strip].y) - strip.texture.get_height() * 0.5).round()
	var paint: ShaderMaterial = _sky.material as ShaderMaterial
	paint.set_shader_parameter(&"clear", 1.0 - _darker * 0.7)
	paint.set_shader_parameter(&"horizon", where.y + high * 0.6 - 96.0)
	paint.set_shader_parameter(&"drift", Vector2(0.0, roundf(high * -0.5)))
	_moon.position = (Vector2(size.x, high * 0.5) + (_MOON_NARROW if size.x < _NARROW else _MOON)).round()
	_night.color = _NIGHT.darkened(_darker * 0.6)


func _wind(strip: Sprite2D) -> float:
	match strip.name:
		&"Clouds":
			return _time * 2.0
		&"MistFar":
			return _time * -3.0
		&"MistNear":
			return _time * 5.0
	return 0.0
