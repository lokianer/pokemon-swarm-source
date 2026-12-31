class_name AttackMotion
extends RefCounted
## What one form of attack does on the battlefield: it begins, moves, hits and draws itself.
## There is one object for each form. It keeps everything of its form that is on its way and uses it again later.


class Body:
	extends RefCounted
	var slot: AttackSlot
	var look: TypeLook
	var at: Vector2 = Vector2.ZERO
	var way: Vector2 = Vector2.RIGHT
	## Seconds since it began, below zero: it still waits.
	var time: float = 0.0
	var until: float = 1.0
	var size: float = 10.0
	## How much larger its pictures are than usual.
	var large: float = 1.0
	## Enemies it can still pass.
	var left: int = 0
	## Who has been hit, by number, and when.
	var hit: Dictionary[int, float] = {}
	var points: PackedVector2Array = []
	## Whom it has chosen, and their numbers, because somebody else can take the place of who is beaten.
	var targets: Array[Enemy] = []
	var numbers: PackedInt32Array = []
	## Places with a number of their own as z, such as when somebody was hit there.
	var places: PackedVector3Array = []


var bodies: Array[Body] = []

var _spare: Array[Body] = []
var _field: Attacks
var _shared: AttackForm


func _init(field: Attacks, form: AttackData.Form) -> void:
	_field = field
	_shared = AttackBook.rules().forms[form]


## Uses the attack once. False if nobody is close enough.
func use(_slot: AttackSlot) -> bool:
	return false


func step(delta: float) -> void:
	for i: int in range(bodies.size() - 1, -1, -1):
		var body: Body = bodies[i]
		var waited: bool = body.time < 0.0
		body.time += delta
		if body.time < 0.0:
			continue
		if waited:
			_begin(body)
		_move(body, delta)
		if body.time >= body.until:
			bodies.remove_at(i)
			_spare.append(body)


func clear() -> void:
	_spare.append_array(bodies)
	bodies.clear()


## On the ground, below all Pokémon.
func paint_ground(_canvas: CanvasItem) -> void:
	pass


## Above all Pokémon.
func paint_air(_canvas: CanvasItem) -> void:
	pass


## Something that had to wait starts now.
func _begin(_body: Body) -> void:
	pass


func _move(_body: Body, _delta: float) -> void:
	pass


## To where most enemies stand, zero if nobody is close enough.
func _way_to_crowd(slot: AttackSlot, from: Vector2) -> Vector2:
	var targets: Array[Enemy] = _field.swarm.nearest(from, slot.attack.reach)
	if targets.is_empty():
		return Vector2.ZERO
	var way: Vector2 = (_field.swarm.densest(from, slot.attack.reach) - from).normalized()
	return way if way != Vector2.ZERO else (targets[0].middle() - from).normalized()


func _add(slot: AttackSlot, at: Vector2, way: Vector2, until: float, wait: float = 0.0) -> Body:
	var body: Body = _spare.pop_back() if not _spare.is_empty() else Body.new()
	body.slot = slot
	body.look = _field.look_of(slot)
	body.at = at
	body.way = way
	body.time = -wait
	body.until = until
	body.size = slot.values().size
	body.large = slot.large()
	body.left = slot.values().pierce
	body.hit.clear()
	body.points.clear()
	body.targets.clear()
	body.numbers.clear()
	body.places.clear()
	bodies.append(body)
	return body


## Hits everybody of these who has not been hit by this body yet, or not for a while if the form says so.
func _strike(body: Body, enemies: Array[Enemy], from: Vector2) -> void:
	for enemy: Enemy in enemies:
		if body.hit.has(enemy.number) and (_shared.again <= 0.0 or body.time - body.hit[enemy.number] < _shared.again):
			continue
		body.hit[enemy.number] = body.time
		_field.strike(enemy, body.slot, (enemy.middle() - from).normalized())


## Up to `count` places worth hitting: the thickest crowd first, then others at least `_shared.spread` away from it where
## somebody stands. If there is nobody else, they lie next to the first one.
func _places(slot: AttackSlot, within: float, count: int) -> PackedVector2Array:
	var from: Vector2 = _field.user(slot).middle()
	var middle: Vector2 = _field.swarm.densest(from, within)
	var places: PackedVector2Array = [middle]
	var around: Array[Enemy] = []
	if count > 1:
		around = _field.swarm.near(from, within)
	for i: int in range(1, count):
		var best: Vector2 = middle + Vector2.from_angle((middle - from).angle() + PI * (i - 0.5)) * _shared.spread
		var gap: float = INF
		for enemy: Enemy in around:
			var at: Vector2 = enemy.middle()
			var closest: float = INF
			for place: Vector2 in places:
				closest = minf(closest, at.distance_to(place))
			if closest >= _shared.spread and closest < gap:
				gap = closest
				best = at
		places.append(best)
	return places


## 0 at the beginning, 1 at the end.
func _progress(body: Body) -> float:
	return clampf(body.time / body.until, 0.0, 1.0)
