class_name Swarm
extends Node2D
## All enemies: lets them appear around the visible part, moves them and keeps them apart.

signal defeated(enemy: Enemy)
signal touched(enemy: Enemy)
signal shiny_came(enemy: Enemy)
## Somebody who rests was hit.
signal disturbed(enemy: Enemy)
## Somebody has reached what the leader guards.
signal guarded_touched(enemy: Enemy)

## Half of the body that bumps into trees.
const HALF: Vector2 = Vector2(4, 3)

const _ENEMY: PackedScene = preload("res://src/battlefield/enemy.tscn")
const _BOSS: PackedScene = preload("res://src/battlefield/boss.tscn")
const _GRID: float = 24.0 # pixels, to find neighbours quickly
const _COLUMNS: int = 64 # of the grid, enough for every screen
const _ROWS: int = 64
const _OUTSIDE: float = 26.0 # pixels beyond the visible part where enemies appear
const _LOST: float = 170.0 # beyond that somebody else takes their place
const _APART: float = 55.0 # pixels per second
const _PUSH_LEFT: float = 0.86 # of a push after a sixtieth of a second
const _BETWEEN: float = 15.0 # pixels between two of a bunch when they appear
const _STUCK: int = 40 # moments that somebody out of sight may stand behind an obstacle
const _HARDLY: float = 0.06 # square of the pixels in one moment that do not count as walking
const _TEMPTED: float = 58.0 # pixels between somebody and the leader in which it forgets what the leader guards
const _TRIES: int = 4 # families asked to come out of a ground on which not everybody can stand

var enemies: Array[Enemy] = []
var most: int = 170
## Rings and rushes may bring so many more.
var most_on_top: int = 40
var boss: Boss
## Comes with it in some stages.
var partner: Boss
## Those that the boss of a finale has called.
var called: Array[Boss] = []
## Seconds in which everybody but the boss stands still and hurts nobody.
var still: float = 0.0
## Only this family comes, 0: the ground decides.
var horde: int = 0
## Who appears where the order names nobody.
var wildlife: Wildlife
## Factor on the speed of everybody.
var haste: float = 1.0
## What the leader guards, null if there is nothing: then everybody goes there, and comes from all around it.
var guarded: GuardedEgg:
	set(value):
		guarded = value
		_to_guarded = FlowField.new(WorldGenerator.SOLID | WorldGenerator.WET)
		_swimming_to_guarded = FlowField.new(WorldGenerator.SOLID)

var _pool: Array[Enemy] = []
var _former: Array[Enemy] = [] # single ones that are gone. An attack may still know them, so they are kept until clear()
## Everybody at the beginning of this moment, sorted into a grid: the first one of every cell, then one after the other.
var _listed: Array[Enemy] = []
var _places: PackedVector2Array = []
var _radii: PackedFloat32Array = []
var _cells: PackedInt32Array = []
var _following: PackedInt32Array = []
var _first: PackedInt32Array = []
var _corner: Vector2 = Vector2.ZERO # of the grid
var _reach: float = 0.0 # from the feet to the furthest part of anybody's body
var _flow: FlowField = FlowField.new(WorldGenerator.SOLID | WorldGenerator.WET)
var _swimming: FlowField = FlowField.new(WorldGenerator.SOLID) # the ways of those who swim
var _to_guarded: FlowField
var _swimming_to_guarded: FlowField
var _world: World
var _rng: RandomNumberGenerator
var _tick: int = 0
var _appeared: int = 0


func setup(world: World, rng: RandomNumberGenerator) -> void:
	_world = world
	_rng = rng
	_first.resize(_COLUMNS * _ROWS)


func step(delta: float, player: Player, view: Rect2) -> void:
	_tick += 1
	still = maxf(0.0, still - delta)
	_flow.update(player.position, _world)
	_swimming.update(player.position, _world)
	if guarded:
		_to_guarded.update(guarded.position, _world)
		_swimming_to_guarded.update(guarded.position, _world)
	view = _whole(view)
	_fill_grid(view)
	var known: Rect2 = view.grow(_LOST)
	var push_left: float = pow(_PUSH_LEFT, delta * 60.0)
	for one: Boss in bosses():
		one.goal = guarded.position if _wants_guarded(one, player) else player.position
	for i: int in _listed.size():
		var enemy: Enemy = _listed[i]
		var kind: SpeciesData = enemy.species
		var at: Vector2 = _places[i]
		if enemy.is_resting:
			enemy.fade_flash(delta)
			continue
		if not known.has_point(at):
			if not enemy.has_den:
				_replace(enemy, player, view)
			continue
		if still > 0.0 and not enemy is Boss:
			enemy.fade_flash(delta)
			continue
		var is_tempted: bool = not _wants_guarded(enemy, player)
		var to_goal: Vector2 = (player.position if is_tempted else guarded.position) - at
		var distance: float = to_goal.length()
		var way: Vector2 = to_goal / maxf(distance, 0.001)
		var blocked_by: int = kind.blocked_by if not enemy is Boss or not (enemy as Boss).is_away() else 0
		if blocked_by and (_world.is_blocked(at, blocked_by) or _ways_for(blocked_by, is_tempted).is_cut_off(at)): # it stands in the water, in a tree or on an island and has to come out
			blocked_by = 0
		if blocked_by:
			var around: Vector2 = _ways_for(blocked_by, is_tempted).direction(at)
			if around != Vector2.ZERO:
				way = around
		var speed: Vector2 = enemy.steer(way, distance, delta) * haste
		if enemy.rushing > 0.0:
			way = enemy.rush.normalized()
		if enemy.is_ailing:
			speed *= enemy.pace(delta)
		if distance < _radii[i] + (player.species.radius if is_tempted else GuardedEgg.RADIUS) and not (enemy is Boss and (enemy as Boss).is_busy()): # then only its attack counts
			speed = Vector2.ZERO
			enemy.rushing = 0.0
			if enemy.held <= 0.0 and not is_tempted:
				guarded_touched.emit(enemy)
			elif enemy.held <= 0.0:
				touched.emit(enemy)
				if not enemy.alive: # it has hurt itself at an item
					continue
		# half of them look around for neighbours, the other half turns its picture
		if (i + _tick) & 1:
			enemy.walk(way * speed.length() * delta * 2.0)
		else:
			enemy.apart = _keep_apart(i) * enemy.lightness()
		speed += enemy.apart + enemy.push
		enemy.push *= push_left
		var to: Vector2 = at + speed * delta
		if blocked_by == 0 or _flow.is_open(to - HALF, to + HALF, blocked_by):
			enemy.position = to
		else:
			enemy.position = _world.slide(at, speed * delta, HALF, blocked_by)
			if not view.has_point(at) and enemy.position.distance_squared_to(at) < _HARDLY:
				enemy.stuck += 1
				if enemy.stuck > _STUCK and not enemy.has_den:
					_replace(enemy, player, view)
		enemy.fade_flash(delta)


## Lets new ones appear just outside of the visible part. Everybody of a bunch and of a rush is of one family, in a ring
## the ground decides for each. Gives back the kind of the last one, null if there was no room.
func spawn(order: WaveDirector.Order, player: Player, view: Rect2) -> SpeciesData:
	view = _whole(view)
	var room: int = most + (most_on_top if order.ring or order.rush else 0) - enemies.size()
	var family: int = 0
	var kind: SpeciesData = null
	var anchor: Vector2 = Vector2.ZERO if order.ring else _edge_point(view, player.move, WorldGenerator.SOLID)
	for i: int in mini(order.count, room):
		var at: Vector2 = _ring_point(view, float(i) / order.count) if order.ring else _bunch_point(anchor, view, i, order.count)
		if order.species:
			kind = order.species
		elif order.ring or family == 0:
			for attempt: int in _TRIES:
				family = horde if horde else wildlife.family_on(_world.spawn_types(at))
				kind = wildlife.one_of(family, order.level)
				if not _world.is_blocked(at, kind.blocked_by):
					break
		else:
			kind = wildlife.one_of(family, order.level)
		if _world.is_blocked(at, kind.blocked_by):
			at = _edge_point(view, player.move, kind.blocked_by)
		var enemy: Enemy = _let_in(kind, at, wildlife.order_for(kind, order))
		if kind.shiny:
			shiny_came.emit(enemy)
	return kind


## The second one that is called stands beside the first one.
func spawn_boss(species: SpeciesData, order: WaveDirector.Order, player: Player, view: Rect2) -> Boss:
	var new: Boss = _let_boss_in(species, order, player, view)
	if boss:
		partner = new
	else:
		boss = new
	return new


func spawn_called(species: SpeciesData, order: WaveDirector.Order, player: Player, view: Rect2) -> Boss:
	var new: Boss = _let_boss_in(species, order, player, view)
	called.append(new)
	return new


func _let_boss_in(species: SpeciesData, order: WaveDirector.Order, player: Player, view: Rect2) -> Boss:
	var new: Boss = _BOSS.instantiate()
	new.rng = _rng
	new.world = _world
	add_child(new)
	view = _whole(view)
	new.appear(species, _edge_point(view, player.move, species.blocked_by), order)
	enemies.append(new)
	return new


## Those that still stand.
func bosses() -> Array[Boss]:
	var found: Array[Boss] = []
	for one: Boss in [boss, partner] + called:
		if one and one.alive:
			found.append(one)
	return found


## One of two is beaten, the other one is the boss from now on. Those that were called only go.
func lose(fallen: Boss) -> void:
	_former.append(fallen)
	if fallen in called:
		called.erase(fallen)
		return
	if fallen == boss:
		boss = partner
	partner = null


## Somebody shiny who takes a while to beat.
func spawn_rare(kind: SpeciesData, order: WaveDirector.Order, player: Player, view: Rect2) -> Enemy:
	var enemy: Enemy = _let_in(kind, _edge_point(view, player.move, kind.blocked_by), order)
	enemy.is_rare = true
	return enemy


## One of the team of a trainer.
func spawn_for_trainer(kind: SpeciesData, order: WaveDirector.Order, at: Vector2) -> Enemy:
	var enemy: Enemy = _let_in(kind, _free_near(at, kind.blocked_by), order)
	enemy.has_trainer = true
	return enemy


## Somebody who stays where it is until it is disturbed.
func spawn_resting(kind: SpeciesData, order: WaveDirector.Order, at: Vector2) -> Enemy:
	var enemy: Enemy = _let_in(kind, _world.free_near(at, kind.blocked_by), order)
	enemy.is_resting = true
	enemy.turn(Vector2.DOWN)
	enemy.walk(Vector2.ZERO)
	return enemy


## Where trainers may walk.
func ground() -> World:
	return _world


## A place just outside of the visible part where anybody can stand.
func place_outside(player: Player, view: Rect2) -> Vector2:
	return _edge_point(view, player.move, WorldGenerator.SOLID | WorldGenerator.WET)


## Null if there is none.
func rare() -> Enemy:
	for enemy: Enemy in enemies:
		if enemy.is_rare:
			return enemy
	return null


## The boss is gone and the fight goes on without it.
func forget_boss() -> void:
	for one: Boss in [boss, partner] + called:
		if one:
			remove(one)
			_former.append(one)
	boss = null
	partner = null
	called.clear()


func hurt(enemy: Enemy, amount: int, push: Vector2) -> void:
	if enemy.is_resting:
		disturbed.emit(enemy)
	enemy.hurt(amount)
	enemy.push += push * enemy.lightness() * enemy.species.thrown
	if enemy.hp <= 0 and enemy.alive:
		enemy.alive = false
		enemies.erase(enemy)
		defeated.emit(enemy)
		remove(enemy)


## Takes somebody off the field.
func remove(enemy: Enemy) -> void:
	enemy.alive = false
	enemy.visible = false
	enemies.erase(enemy)
	if not enemy is Boss:
		_pool.append(enemy)


## Nobody is left, not even the boss.
func clear() -> void:
	for enemy: Enemy in enemies.duplicate():
		remove(enemy)
	_listed.clear()
	forget_boss()
	for enemy: Enemy in _former:
		enemy.queue_free()
	_former.clear()


## Everybody but the boss, for going on later: kind, level, factor for the health, share of a touch, health and place. A rare one
## has a 1 behind it, another shiny one a 2.
func to_list() -> Array:
	return enemies.filter(func(enemy: Enemy) -> bool: return not enemy is Boss and not enemy.has_trainer and not enemy.has_den and not enemy.is_resting).map(func(enemy: Enemy) -> Array:
		var values: Array = [enemy.species.number, enemy.level, enemy.strength, enemy.touch, enemy.hp, enemy.position.x, enemy.position.y]
		return values + [1] if enemy.is_rare else values + [2] if enemy.species.shiny else values)


func restore(list: Array) -> void:
	for one: Variant in list:
		var values: Array = one if one is Array else []
		if not values.size() in [7, 8] or not values.all(RoundMemory.is_number) or RoundMemory.species([values[0]]).is_empty():
			continue
		var order: WaveDirector.Order = WaveDirector.Order.new()
		order.level = int(values[1] as float)
		order.strength = values[2]
		order.touch = values[3]
		var is_shiny: bool = values.size() == 8
		var enemy: Enemy = _let_in(SpeciesData.of(int(values[0] as float), is_shiny), RoundMemory.place(values.slice(5, 7)), order)
		enemy.wound(int(values[4] as float))
		enemy.is_rare = is_shiny and int(values[7] as float) == 1


func _let_in(kind: SpeciesData, at: Vector2, order: WaveDirector.Order) -> Enemy:
	var enemy: Enemy = _pool.pop_back() if not _pool.is_empty() else _ENEMY.instantiate() as Enemy
	if enemy.get_parent() == null:
		add_child(enemy)
	_appeared += 1
	enemy.number = _appeared
	enemy.appear(kind, at, order)
	enemies.append(enemy)
	return enemy


## Everybody whose body lies within `reach` of a point. Uses the places from the beginning of this moment.
func near(point: Vector2, reach: float) -> Array[Enemy]:
	var found: Array[Enemy] = []
	if _listed.is_empty():
		return found
	var room: Vector2 = Vector2.ONE * (reach + _reach)
	var first: int = _cell_of(point - room)
	var last: int = _cell_of(point + room)
	var columns: int = last % _COLUMNS - first % _COLUMNS + 1
	for row: int in range(first, last + 1, _COLUMNS):
		for cell: int in range(row, row + columns):
			var i: int = _first[cell]
			while i >= 0:
				var enemy: Enemy = _listed[i]
				if enemy.alive and enemy.middle().distance_to(point) <= reach + _radii[i]:
					found.append(enemy)
				i = _following[i]
	return found


## Everybody whose body touches a beam from one point to the other, `half_width` to both sides. Uses the places from the
## beginning of this moment.
func in_line(from: Vector2, to: Vector2, half_width: float) -> Array[Enemy]:
	var found: Array[Enemy] = []
	if _listed.is_empty():
		return found
	var room: float = half_width + _reach
	var way: Vector2 = to - from
	var square: float = way.length_squared()
	var last: int = _row_of(maxf(from.y, to.y) + room)
	for row: int in range(_row_of(minf(from.y, to.y) - room), last + 1):
		var a: float = from.x # the part of the beam that comes close to this row
		var b: float = to.x
		if absf(way.y) > 0.01:
			var upper: float = (_corner.y + row * _GRID - room - from.y) / way.y if row > 1 else -signf(way.y) * INF
			var lower: float = (_corner.y + (row + 1) * _GRID + room - from.y) / way.y if row < _ROWS - 2 else signf(way.y) * INF
			a = from.x + way.x * clampf(minf(upper, lower), 0.0, 1.0)
			b = from.x + way.x * clampf(maxf(upper, lower), 0.0, 1.0)
		for cell: int in range(row * _COLUMNS + _column_of(minf(a, b) - room), row * _COLUMNS + _column_of(maxf(a, b) + room) + 1):
			var i: int = _first[cell]
			while i >= 0:
				var enemy: Enemy = _listed[i]
				if enemy.alive:
					var gap: Vector2 = enemy.middle() - from
					if square > 0.0:
						gap -= way * clampf(gap.dot(way) / square, 0.0, 1.0)
					if gap.length() <= half_width + _radii[i]:
						found.append(enemy)
				i = _following[i]
	return found


## Middle of the thickest crowd within so many pixels. The place itself if nobody is there.
func densest(around: Vector2, within: float) -> Vector2:
	var counts: Dictionary[int, int] = {}
	for i: int in _listed.size():
		if _listed[i].alive and _places[i].distance_to(around) <= within:
			counts[_cells[i]] = counts.get(_cells[i], 0) + 1
	var best: int = -1
	var most_there: int = 0
	for cell: int in counts:
		var sum: int = 0
		for row: int in range(cell - _COLUMNS - 1, cell + _COLUMNS, _COLUMNS):
			sum += counts.get(row, 0) + counts.get(row + 1, 0) + counts.get(row + 2, 0)
		if sum > most_there:
			most_there = sum
			best = cell
	if best < 0:
		return around
	var middle: Vector2 = Vector2.ZERO
	var count: int = 0
	for row: int in range(best - _COLUMNS - 1, best + _COLUMNS, _COLUMNS):
		for cell: int in range(row, row + 3):
			var i: int = _first[cell]
			while i >= 0:
				var enemy: Enemy = _listed[i]
				if enemy.alive and _places[i].distance_to(around) <= within:
					middle += _places[i] + enemy.middle() - enemy.position
					count += 1
				i = _following[i]
	return middle / count


## Throws everybody back who is closer than `reach`, up to there.
func throw_back(from: Vector2, reach: float) -> void:
	for enemy: Enemy in enemies:
		var gap: Vector2 = enemy.position - from
		if gap.length() < reach:
			throw_away(enemy, from, reach - gap.length())


## Throws one of them so many pixels away from there.
func throw_away(enemy: Enemy, from: Vector2, pixels: float) -> void:
	var gap: Vector2 = enemy.position - from
	var way: Vector2 = gap.normalized() if gap.length() > 0.1 else Vector2.from_angle(enemy.number)
	enemy.push = way * pixels * (1.0 - _PUSH_LEFT) * 60.0 * minf(1.0, enemy.lightness())


## Up to `count` enemies, the closest first.
func nearest(point: Vector2, within: float, count: int = 1) -> Array[Enemy]:
	var found: Array[Enemy] = []
	var gaps: PackedFloat32Array = []
	for enemy: Enemy in enemies:
		var gap: float = enemy.middle().distance_to(point) - enemy.species.radius
		if enemy.is_resting or gap > within or (found.size() == count and gap >= gaps[count - 1]):
			continue
		var place: int = gaps.bsearch(gap)
		gaps.insert(place, gap)
		found.insert(place, enemy)
		if found.size() > count:
			gaps.resize(count)
			found.resize(count)
	return found


## Somebody from the ground where the player is now takes the place of one who was left behind. A shiny one comes after the player.
func _replace(enemy: Enemy, player: Player, view: Rect2) -> void:
	var kind: SpeciesData = enemy.species
	var at: Vector2 = _edge_point(view, player.move, WorldGenerator.SOLID)
	if not enemy is Boss and not enemy.is_rare and not enemy.has_trainer and not enemy.species.shiny:
		var order: WaveDirector.Order = WaveDirector.Order.new()
		order.level = enemy.level
		order.strength = enemy.strength
		order.touch = enemy.touch
		kind = wildlife.one_of(horde, enemy.level) if horde else wildlife.somebody(_world.spawn_types(at), enemy.level)
		enemy.appear(kind, at, wildlife.order_for(kind, order))
		if kind.shiny:
			shiny_came.emit(enemy)
	enemy.position = at if not _world.is_blocked(at, kind.blocked_by) else _edge_point(view, player.move, kind.blocked_by)
	enemy.reset_physics_interpolation()


## The leader is only worth a detour if it is close.
func _wants_guarded(enemy: Enemy, player: Player) -> bool:
	return guarded != null and enemy.position.distance_squared_to(player.position) > _TEMPTED * _TEMPTED * (4.0 if enemy is Boss else 1.0)


## What has to be kept free of newcomers: the visible part, and as much around what is guarded.
func _whole(view: Rect2) -> Rect2:
	return view.merge(Rect2(guarded.position - view.size * 0.5, view.size)) if guarded else view


func _ways_for(blocked_by: int, to_player: bool = guarded == null) -> FlowField:
	if not to_player:
		return _to_guarded if blocked_by & WorldGenerator.WET else _swimming_to_guarded
	return _flow if blocked_by & WorldGenerator.WET else _swimming


func _fill_grid(view: Rect2) -> void:
	_corner = view.get_center() - Vector2(_COLUMNS, _ROWS) * _GRID * 0.5
	_listed = enemies.duplicate()
	var count: int = _listed.size()
	_places.resize(count)
	_radii.resize(count)
	_cells.resize(count)
	_following.resize(count)
	_first.fill(-1)
	_reach = 0.0
	for i: int in count:
		var enemy: Enemy = _listed[i]
		var kind: SpeciesData = enemy.species
		var at: Vector2 = enemy.position
		var cell: int = _cell_of(at)
		_places[i] = at
		_radii[i] = kind.radius
		_reach = maxf(_reach, kind.radius + kind.middle)
		_cells[i] = cell
		_following[i] = _first[cell]
		_first[cell] = i


## Who is outside of the grid counts to its rim, but never to the outermost cells: so everybody has neighbours all around.
func _cell_of(point: Vector2) -> int:
	return clampi(floori((point.y - _corner.y) / _GRID), 1, _ROWS - 2) * _COLUMNS + clampi(floori((point.x - _corner.x) / _GRID), 1, _COLUMNS - 2)


func _column_of(x: float) -> int:
	return clampi(floori((x - _corner.x) / _GRID), 1, _COLUMNS - 2)


func _row_of(y: float) -> int:
	return clampi(floori((y - _corner.y) / _GRID), 1, _ROWS - 2)


func _keep_apart(i: int) -> Vector2:
	var sum: Vector2 = Vector2.ZERO
	var at: Vector2 = _places[i]
	var radius: float = _radii[i]
	var middle: int = _cells[i]
	for row: int in range(middle - _COLUMNS - 1, middle + _COLUMNS, _COLUMNS):
		for cell: int in range(row, row + 3):
			var other: int = _first[cell]
			while other >= 0:
				var gap: Vector2 = at - _places[other]
				var room: float = radius + _radii[other]
				var square: float = gap.length_squared()
				if square < room * room and other != i:
					if square < 0.01: # in the same place: everyone goes a different way, but the same in every run
						sum += Vector2.from_angle(_listed[i].number)
					else:
						sum += gap * (1.0 / sqrt(square) - 1.0 / room)
				other = _following[other]
	return sum.limit_length(1.5) * _APART


## A point just outside the visible part, more often where the player is heading.
func _edge_point(view: Rect2, heading: Vector2, blocked_by: int) -> Vector2:
	var at: Vector2 = Vector2.ZERO
	for attempt: int in 12:
		var angle: float = _rng.randf() * TAU
		if heading != Vector2.ZERO and _rng.randf() < 0.45:
			angle = heading.angle() + _rng.randf_range(-0.8, 0.8)
		at = _border(view.grow(_OUTSIDE), angle)
		if not _world.is_blocked(at, blocked_by) and not (blocked_by and _ways_for(blocked_by).is_cut_off(at)):
			return at
	return _free_near(at, blocked_by)


## The closest place around a point where somebody can stand, the point itself if there is none far and wide.
func _free_near(at: Vector2, blocked_by: int) -> Vector2:
	return _world.free_near(at, blocked_by, func(place: Vector2) -> bool: return not (blocked_by and _ways_for(blocked_by).is_cut_off(place)))


func _ring_point(view: Rect2, share: float) -> Vector2:
	var half: Vector2 = view.size * 0.5 + Vector2.ONE * _OUTSIDE
	var way: Vector2 = Vector2.from_angle(share * TAU)
	var at: Vector2 = view.get_center()
	for attempt: int in 5:
		at = view.get_center() + way * (half + Vector2.ONE * 16.0 * attempt)
		if not _world.is_blocked(at, WorldGenerator.SOLID):
			return at
	return at


## Places for a bunch: rows one behind the other, away from the player.
func _bunch_point(anchor: Vector2, view: Rect2, i: int, count: int) -> Vector2:
	var outward: Vector2 = (anchor - view.get_center()).normalized()
	var width: int = ceili(sqrt(count))
	var column: float = i % width - (width - 1) * 0.5
	var row: int = floori(float(i) / width)
	return anchor + (outward * (row + 0.4 * (i % 2)) + outward.orthogonal() * column) * _BETWEEN


func _border(area: Rect2, angle: float) -> Vector2:
	var way: Vector2 = Vector2.from_angle(angle)
	var half: Vector2 = area.size * 0.5
	return area.get_center() + way * minf(half.x / maxf(absf(way.x), 0.001), half.y / maxf(absf(way.y), 0.001))
