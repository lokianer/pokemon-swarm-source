class_name Pickups
extends Node2D
## What defeated enemies leave behind: experience now and then a berry, and rarely the stone of a mega form or something that
## brings all experience, stops everybody, beats them all or teaches an attack. Flies to the player when close.
## Experience that lands next to other experience joins it, the fuller the field the sooner. So the ground stays visible.

signal collected(kind: Kind, value: int)

enum Kind { EXPERIENCE, BERRY, STONE, CHARM, CLOCK, BLAST, FOSSIL, BALL, MACHINE = 9 }

const _CHEST: int = 8 # in rounds that were saved when there still were some
const _MOST: int = 260
const _TOUCH: float = 9.0
const _JOIN: float = 12.0 # pixels, on an empty field
const _JOIN_PER_DROP: float = 0.4
const _GEMS: Array[Texture2D] = [preload("res://assets/items/gem_1.png"), preload("res://assets/items/gem_2.png"),
		preload("res://assets/items/gem_3.png"), preload("res://assets/items/gem_4.png")]
const _GEM_FROM: Array[int] = [0, 4, 15, 60] # points a bundle needs to look like this
const _RARE: Dictionary[Kind, Color] = {Kind.STONE: Palette.GOLD, Kind.CHARM: Color("6fb8ff"), Kind.CLOCK: Color("9ff0d0"), Kind.BLAST: Color("ff8a5c"), Kind.FOSSIL: Color("d9b98a"),
	Kind.BALL: Color("ff7a6e"), Kind.MACHINE: Color("d0b4ff")} # they shine and never have to go
const _RARE_SIZE: float = 16.0 # pixels on the ground
const _BALL_SIZE: float = 28.0 # its whole picture, the ball itself is 17
const _BALL_UP: Vector2 = Vector2(0, 3) # it lies in the lower half of its picture
const _PICTURES: Dictionary[Kind, Texture2D] = {
	Kind.CHARM: preload("res://assets/items/exp_charm.png"), Kind.CLOCK: preload("res://assets/items/metronome.png"), Kind.BLAST: preload("res://assets/items/adrenaline_orb.png"),
	Kind.BALL: preload("res://assets/items/ground_ball.png"),
}
const _BERRY: Texture2D = preload("res://assets/items/ground_berry.png")


class Drop:
	extends RefCounted
	var at: Vector2
	var kind: Kind = Kind.EXPERIENCE
	var value: int = 1
	var picture: Texture2D
	var speed: float = 0.0 ## Above zero: on its way to the player.


var drops: Array[Drop] = []
## Nobody is hungry: berries stay where they are.
var leaves_berries: bool = false
## So that nothing worth a walk lies in the water.
var world: World

var _view: Rect2
var _time: float = 0.0
var _spare: int = 0 # points of drops that were too many, added to the next one


## Experience joins what lies close by, but not what comes from a saved round: that lies as it lay.
func leave(at: Vector2, kind: Kind, value: int, joins: bool = true) -> void:
	if kind == Kind.EXPERIENCE and joins:
		var bundle: Drop = _bundle_near(at)
		if bundle:
			_fill(bundle, value)
			return
	var drop: Drop = Drop.new()
	drop.at = (at if world == null or kind == Kind.EXPERIENCE else world.free_near(at, WorldGenerator.SOLID | WorldGenerator.WET)).round()
	drop.kind = kind
	drop.value = 0
	drop.picture = _BERRY
	if kind == Kind.EXPERIENCE:
		_fill(drop, value + _spare)
		_spare = 0
	elif kind == Kind.STONE:
		drop.value = value
		drop.picture = SpeciesForm.all()[value].stone.icon
	elif kind == Kind.FOSSIL: # the value is the first stage of its family
		drop.value = value
		drop.picture = FossilBook.picture(value)
	elif kind == Kind.MACHINE: # the value is the place of its attack in MachineBook.moves()
		drop.value = value
		drop.picture = MachineBook.picture(MachineBook.at(value).type)
	elif _PICTURES.has(kind):
		drop.picture = _PICTURES[kind]
	drops.append(drop)
	if drops.size() > _MOST:
		var oldest: Drop = drops.pop_at(drops.find_custom(func(one: Drop) -> bool: return not _RARE.has(one.kind)))
		if oldest.kind == Kind.EXPERIENCE:
			_spare += oldest.value


func step(delta: float, player: Vector2, radius: float, view: Rect2) -> void:
	_view = view.grow(16.0)
	_time += delta
	for i: int in range(drops.size() - 1, -1, -1):
		var drop: Drop = drops[i]
		if leaves_berries and drop.kind == Kind.BERRY:
			drop.speed = 0.0
			continue
		var gap: float = drop.at.distance_to(player)
		if drop.speed > 0.0:
			drop.speed += 520.0 * delta
			drop.at = drop.at.move_toward(player, drop.speed * delta)
			gap = drop.at.distance_to(player)
		elif gap < radius:
			drop.speed = 90.0
		if gap < _TOUCH:
			drops.remove_at(i)
			collected.emit(drop.kind, drop.value)
	queue_redraw()


## The value of a stone is the place of its form in SpeciesForm.all().
func has(kind: Kind) -> bool:
	return drops.any(func(drop: Drop) -> bool: return drop.kind == kind)


## Where balls lie, and everything else that shines with its colour, for the map.
func balls() -> Array[Vector2]:
	var found: Array[Vector2] = []
	for drop: Drop in drops:
		if drop.kind == Kind.BALL:
			found.append(drop.at)
	return found


func shining() -> Dictionary[Vector2, Color]:
	var found: Dictionary[Vector2, Color] = {}
	for drop: Drop in drops:
		if _RARE.has(drop.kind) and drop.kind != Kind.BALL:
			found[drop.at] = _RARE[drop.kind]
	return found


func pull_experience() -> void:
	for drop: Drop in drops:
		if drop.kind == Kind.EXPERIENCE:
			drop.speed = maxf(drop.speed, 260.0)


## Everything flies to the player at once, but for what has to be found.
func pull_all() -> void:
	for drop: Drop in drops:
		if drop.kind != Kind.BALL:
			drop.speed = maxf(drop.speed, 160.0)


## Something is still on its way to the player.
func are_flying() -> bool:
	return drops.any(func(drop: Drop) -> bool: return drop.speed > 0.0)


## What lies there, for going on later: kind, value and place.
func to_list() -> Array:
	return drops.map(func(drop: Drop) -> Array: return [drop.kind, drop.value, drop.at.x, drop.at.y])


func restore(list: Array) -> void:
	clear()
	for one: Variant in list:
		var values: Array = one if one is Array else []
		if values.size() == 4 and values.all(RoundMemory.is_number):
			var number: int = int(values[0] as float)
			var kind: Kind = (Kind.BALL if number == _CHEST else number) as Kind
			if not kind in Kind.values():
				continue
			var value: int = maxi(0, int(values[1] as float))
			if kind == Kind.FOSSIL and not value in FossilBook.all() or kind == Kind.MACHINE and MachineBook.at(value) == null:
				continue
			if kind != Kind.STONE or value < SpeciesForm.all().size() and SpeciesForm.all()[value].stone:
				leave(RoundMemory.place(values.slice(2)), kind, value, false)


func clear() -> void:
	drops.clear()
	_spare = 0
	queue_redraw()


## The closest experience on the ground that is close enough to join, or null.
func _bundle_near(at: Vector2) -> Drop:
	var closest: Drop = null
	var room: float = _JOIN + _JOIN_PER_DROP * drops.size()
	for drop: Drop in drops:
		if drop.kind == Kind.EXPERIENCE and drop.speed == 0.0 and drop.at.distance_to(at) < room:
			room = drop.at.distance_to(at)
			closest = drop
	return closest


func _fill(drop: Drop, points: int) -> void:
	drop.value += points
	for i: int in _GEMS.size():
		if drop.value >= _GEM_FROM[i]:
			drop.picture = _GEMS[i]


func _draw() -> void:
	for drop: Drop in drops:
		if _RARE.has(drop.kind) and _view.has_point(drop.at):
			var is_ball: bool = drop.kind == Kind.BALL
			var side: float = _BALL_SIZE if is_ball else _RARE_SIZE
			draw_arc(drop.at, (12.5 if is_ball else 9.0) + 2.0 * sin(_time * 5.0), 0.0, TAU, 24, Color(_RARE[drop.kind], 0.8), 1.0)
			draw_texture_rect(drop.picture, Rect2((drop.at - Vector2.ONE * side * 0.5 - (_BALL_UP if is_ball else Vector2.ZERO)).floor(), Vector2.ONE * side), false)
		elif _view.has_point(drop.at):
			draw_texture(drop.picture, drop.at - (drop.picture.get_size() * Vector2(0.5, 0.6)).floor())
