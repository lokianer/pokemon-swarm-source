class_name OutbreakMotion
extends FusionMotion
## A net spreads over the ground and things break out of it: all over a place, in a line, in the arms of a spiral or in a ring that
## closes. Many shows work like this one, what makes them different are their pictures and the values under "motion" in fusion_shows.json.

const FLAT: float = 0.75
const _GOLDEN: float = 2.4 # radians from one thing to the next, so that they never stand in rows
const _AGAIN: float = 0.15
const _FADE: float = 0.4
const _ARMS: int = 6 # like a snowflake. Never four: bent like these they look like a swastika
const _WIDE: float = 0.62 # radians to each side of a fan
const _WINDS: float = 1.5 # radians from the beginning of an arm to its end

## Around the user instead of in the thickest crowd.
var _here: bool = false
## "area" from the inside to the outside, "line" or "fan" away from the user, "circle" or "spiral" around the middle, "closing" from
## the outside to the inside.
var _layout: String = "area"
var _web: String = ""
var _web_grows: int = 5
var _web_beats: int = 3
var _thing: String = ""
var _stands: bool = true
var _count: int = 10
## Only one of so many is painted, where they are so large that they would cover everything. All of them hit.
var _seen_each: int = 1
## Pixels around a thing that are hit when it breaks out.
var _blast: float = 22.0
## How often one thing hits, and seconds between.
var _strikes: int = 1
var _strike_every: float = 0.45
## Seconds that a thing needs until it hits.
var _lands: float = 0.0
var _strike_picture: String = ""
## Its picture looks to the right, and it is turned to the middle.
var _faces: bool = false
## Turned away from the middle instead.
var _outwards: bool = false
## Seconds until the first one, and from one to the next.
var _first: float = 0.35
var _every: float = 0.1
## Pixels per second outwards. Above zero they come as a ring and not one by one.
var _ring: float = 0.0
var _rounds: int = 1
var _round: float = 0.8
var _stays: float = 2.0
## Something large above the middle, with its pictures in the same order as those of a net.
var _crown: String = ""
var _crown_high: float = 50.0
## It stands behind everybody instead of above them.
var _crown_behind: bool = false
var _crown_grows: int = 3
var _crown_beats: int = 3
## Seconds until it breaks apart, zero: as long as everything else.
var _crown_ends: float = 0.0
## Small things that drift upwards.
var _mote: String = ""
var _motes: int = 0
var _rises: float = 30.0


func _init(field: Attacks, show: FusionShow) -> void:
	super(field, show.form)
	_read(show.motion)


func use(slot: AttackSlot) -> bool:
	var from: Vector2 = _field.user(slot).middle()
	if _field.swarm.nearest(from, slot.attack.reach).is_empty():
		return false
	if _layout in ["line", "fan"]: # its middle is halfway
		var way: Vector2 = _way_to_crowd(slot, from)
		_prepare(_add(slot, from + way * slot.attack.reach * 0.55, way, _stays + _FADE))
	else:
		_prepare(_add(slot, from if _here else _field.swarm.densest(from, slot.attack.reach), Vector2.RIGHT, _stays + _FADE))
	return true


func _prepare(body: Body) -> void:
	for i: int in _count * _rounds:
		body.points.append(_place(body, i))


## `points` are the places of all things.
func _move(body: Body, delta: float) -> void:
	for i: int in _count * _rounds:
		var age: float = body.time - _breaks_out(body, i) - _lands
		if age < 0.0 or _struck(age) == _struck(age - delta):
			continue
		var place: Vector2 = body.points[i]
		var inwards: Vector2 = (body.at - place).normalized() if _layout == "closing" else Vector2.ZERO
		if _strike_picture:
			_show_hit(body, place.move_toward(body.at, 14.0))
		_hit_all(body, _field.swarm.near(place, _blast * body.large), body.at, _AGAIN, inwards)


## How often a thing has hit when it is that old.
func _struck(age: float) -> int:
	return clampi(floori(age / _strike_every) + 1, 0, _strikes) if age >= 0.0 else 0


func _breaks_out(body: Body, i: int) -> float:
	var begins: float = _first + floorf(float(i) / _count) * _round
	return begins + (_out(body, i) / _ring if _ring > 0.0 else (i % _count) * _every)


func _out(body: Body, i: int) -> float:
	var share: float = (i % _count + 0.6) / _count
	match _layout:
		"spiral": return body.size * (floorf(i % _count / float(_ARMS)) + 0.8) / ceilf(_count / float(_ARMS))
		"circle": return body.size
		"fan": return body.slot.attack.reach * 1.05 * sqrt(share)
		"closing": return body.size * lerpf(1.0, 0.15, share)
	return body.size * sqrt(share)


func _place(body: Body, i: int) -> Vector2:
	if _layout == "line":
		var along: float = ((i % _count + 0.7) / _count - 0.5) * body.slot.attack.reach * 1.1
		return body.at + body.way * along + body.way.orthogonal() * 13.0 * (1.0 if i % 2 == 0 else -1.0)
	if _layout == "fan":
		var apex: Vector2 = body.at - body.way * body.slot.attack.reach * 0.55
		return apex + body.way.rotated(_WIDE * (2.0 * fposmod(i * 0.618 + 0.5, 1.0) - 1.0)) * _out(body, i)
	if _layout == "circle":
		return body.at + Vector2.from_angle(TAU * (i % _count + 0.5 * floorf(float(i) / _count)) / _count + body.at.x * 0.37) * Vector2(1.0, FLAT) * body.size
	if _layout == "spiral":
		var place: int = i % _count
		var beside: int = mini(_ARMS, _count - place + place % _ARMS) # the last ones share the whole circle
		return body.at + Vector2.from_angle(TAU * (place % _ARMS) / beside + _WINDS * _out(body, i) / body.size + body.at.x * 0.37) * Vector2(1.0, FLAT) * _out(body, i)
	return body.at + Vector2.from_angle(i * _GOLDEN + body.at.x * 0.37) * Vector2(1.0, FLAT) * _out(body, i)


func paint_ground(canvas: CanvasItem) -> void:
	for body: Body in bodies:
		if _web:
			_net(canvas, _web, body.at + Vector2(0, 5), body.time, _stays - 0.1, _web_grows, _web_beats, body.large)
		if _crown and _crown_behind:
			_paint_crown(canvas, body)


func paint_air(canvas: CanvasItem) -> void:
	for body: Body in bodies:
		_paint_things(canvas, body)
		if _strike_picture:
			_paint_hits(canvas, body, EffectBook.fusion(_strike_picture))
		if _crown and not _crown_behind:
			_paint_crown(canvas, body)
		if _mote:
			_paint_motes(canvas, body)


func _paint_crown(canvas: CanvasItem, body: Body) -> void:
	_net(canvas, _crown, body.at - Vector2(0, _crown_high), body.time, _crown_ends if _crown_ends > 0.0 else _stays - 0.1, _crown_grows, _crown_beats, 1.0, 1.0)


func _paint_things(canvas: CanvasItem, body: Body) -> void:
	var thing: EffectPicture = EffectBook.fusion(_thing)
	var there: Array[int] = []
	for i: int in range(0, _count * _rounds, _seen_each):
		var age: float = body.time - _breaks_out(body, i)
		if age >= 0.0 and age < thing.duration():
			there.append(i)
	there.sort_custom(func(a: int, b: int) -> bool: return body.points[a].y < body.points[b].y)
	for i: int in there:
		var frame: int = thing.frame_at(body.time - _breaks_out(body, i))
		if _stands:
			thing.stand(canvas, body.points[i] + Vector2(0, 6), frame, Color.WHITE, (body.points[i].x > body.at.x) != _outwards if _faces else i % 2 == 0, body.large)
		else:
			thing.paint(canvas, body.points[i], frame, Color.WHITE, i % 2 == 0, false, body.large)


func _paint_motes(canvas: CanvasItem, body: Body) -> void:
	var mote: EffectPicture = EffectBook.fusion(_mote)
	var lasts: float = 1.0 if mote.loops else mote.duration()
	for i: int in _motes:
		var age: float = body.time - _first - (_stays - _first - lasts) * i / _motes
		if age >= 0.0 and age < lasts:
			var at: Vector2 = body.at + Vector2.from_angle(TAU * AttackPaint.noise(i, 71)) * Vector2(1.0, FLAT) * body.size * sqrt(AttackPaint.noise(i, 72))
			mote.paint(canvas, at + Vector2(4.0 * sin(age * 6.0 + i), -8.0 - _rises * age), mote.frame_at(age), _clear((lasts - age) * 6.0), i % 2 == 0)
