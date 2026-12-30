class_name SeaSerpentMotion
extends FusionMotion
## A sea serpent leaps in arcs from one crowd to the next. Wherever it dives, a whirlpool opens in the ground.

const _LEAPS: int = 4
const _HIGH: float = 62.0 # pixels
const _POINT: float = 4.0 # pixels from one point of its way to the next
const _PIECES: int = 11
const _APART: float = 11.0


func use(slot: AttackSlot) -> bool:
	var from: Vector2 = _field.user(slot).middle()
	if _field.swarm.nearest(from, slot.attack.reach).is_empty():
		return false
	var body: Body = _add(slot, from, Vector2.RIGHT, 0.0)
	_dives.clear()
	_lay(body, _places(slot, slot.attack.reach, _LEAPS))
	body.left = 0
	body.until = (body.points.size() * _POINT + (_PIECES + 1) * _APART) / slot.attack.shot_speed + 0.3
	return true


## Pixels of its way until it dives, with the place: x and y, and the pixels as z.
var _dives: PackedVector3Array = []


func _lay(body: Body, places: PackedVector2Array) -> void:
	var from: Vector2 = body.at + Vector2(0, 8)
	_dives.append(Vector3(from.x, from.y, 0.0))
	var last: Vector2 = from
	body.points.append(last)
	for place: Vector2 in places:
		if place.distance_to(from) < 30.0: # a leap needs some room
			place = from + Vector2(34.0 if place.x >= from.x else -34.0, 6.0)
		for i: int in range(1, 81):
			var share: float = i / 80.0
			var at: Vector2 = from.lerp(place, share) - Vector2(0, sin(share * PI) * _HIGH)
			while last.distance_to(at) >= _POINT:
				last = last.move_toward(at, _POINT)
				body.points.append(last)
		from = place
		_dives.append(Vector3(place.x, place.y, body.points.size() * _POINT))


## Everybody around the place where it comes down is hit, once by the head and once by the tail.
func _move(body: Body, delta: float) -> void:
	for i: int in range(1, _dives.size()):
		for late: float in [0.0, _PIECES * _APART]:
			var when: float = (_dives[i].z + late) / body.slot.attack.shot_speed
			if body.time >= when and body.time - delta < when:
				body.hit.clear()
				_hit_all(body, _field.swarm.near(Vector2(_dives[i].x, _dives[i].y), body.size), Vector2(_dives[i].x, _dives[i].y))


func _on_the_way(body: Body, along: float) -> Vector2:
	var place: float = clampf(along / _POINT, 0.0, body.points.size() - 1.001)
	return body.points[floori(place)].lerp(body.points[floori(place) + 1], place - floorf(place))


func paint_ground(canvas: CanvasItem) -> void:
	var web: EffectPicture = EffectBook.fusion("whirl_web")
	for body: Body in bodies:
		for dive: Vector3 in _dives:
			_play(canvas, web, Vector2(dive.x, dive.y + 4.0), body.time - dive.z / body.slot.attack.shot_speed + 0.16, Color.WHITE, false, body.large)


func paint_air(canvas: CanvasItem) -> void:
	var crown: EffectPicture = EffectBook.fusion("water_crown")
	for body: Body in bodies:
		var head: float = body.time * body.slot.attack.shot_speed
		var whole: float = (body.points.size() - 1) * _POINT
		for i: int in range(_PIECES + 1, -1, -1): # the tail first
			var along: float = head - i * _APART * body.large
			if along < 0.0 or along > whole:
				continue
			var ahead: Vector2 = _on_the_way(body, along + 5.0) - _on_the_way(body, along - 5.0)
			var part: EffectPicture = EffectBook.fusion("serpent" if i == 0 else "serpent_tail" if i == _PIECES + 1 else "serpent_body")
			part.paint(canvas, _on_the_way(body, along), part.frame_at(body.time, ahead), Color.WHITE, false, false, body.large)
		for dive: Vector3 in _dives:
			var age: float = body.time - dive.z / body.slot.attack.shot_speed
			if age >= 0.0 and age < crown.duration():
				crown.stand(canvas, Vector2(dive.x, dive.y + 12.0), crown.frame_at(age), Color.WHITE, false, body.large)
