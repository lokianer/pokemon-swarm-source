class_name BossMove
extends RefCounted
## One way of a boss to fight. First it shows on the ground where it is going to hurt, then it strikes.

## Heavy ones drop on their belly, quick ones ram, those with strong special attacks throw, and who can fly or float leaps. That is what
## each boss does best. Everything else is for everybody, and in _MOVING the boss is on its way all the time.
enum Kind { STOMP, RAM, THROW, LEAP, FAN, NOVA, QUAKE, DASH, HOPS, CIRCLE, VOLLEY, TRAIL, WAVE, HUNT, STRIPES, SHELTER, SWEEP, PULL }

const _MOVING: Array[Kind] = [Kind.DASH, Kind.HOPS, Kind.CIRCLE, Kind.VOLLEY, Kind.TRAIL]
## What fits to the first type of a boss. Everybody has one of these from the beginning, and another one when it gets serious.
const _SPECIAL: Dictionary[Kind, Array] = {
	Kind.WAVE: [PokeType.Kind.WATER, PokeType.Kind.ICE, PokeType.Kind.GROUND],
	Kind.HUNT: [PokeType.Kind.GHOST, PokeType.Kind.POISON, PokeType.Kind.BUG],
	Kind.STRIPES: [PokeType.Kind.ELECTRIC, PokeType.Kind.STEEL, PokeType.Kind.GRASS],
	Kind.SHELTER: [PokeType.Kind.NORMAL, PokeType.Kind.FIGHTING, PokeType.Kind.ROCK],
	Kind.SWEEP: [PokeType.Kind.FIRE, PokeType.Kind.FAIRY, PokeType.Kind.DRAGON],
	Kind.PULL: [PokeType.Kind.FLYING, PokeType.Kind.PSYCHIC, PokeType.Kind.DARK],
}

const _QUICK: int = 80 # base speed
const WARN: Color = Color("ffd23c")
const NOW: Color = Color("ff5a3c")
const SAFE: Color = Color("5cf08c") # the way out, where nearly everything is going to hurt
const _EDGE: Color = Color(0.1, 0.06, 0.12, 0.4)
const _BREATH: float = 0.8 # seconds from one puff to the next

## Set for the one moment in which something heavy lands: the ground shakes by so many pixels.
var tremor: float = 0.0
## It has hit the boss itself.
var backfired: bool = false
var kind: Kind = Kind.STOMP

## How many times the usual damage it does, and how much of its usual time the boss takes for the warning.
var power: float = 1.0
var haste: float = 1.0

var _boss: Boss
var _rules: BossRules = BossRules.values()
var _look: TypeLook
## Seconds since the warning began, and since it struck. Below zero: it has not yet.
var _shown: float = 0.0
var _struck: float = -1.0
var _side: float = 1.0 # of two ways around the leader


static func kind_for(record: SpeciesRecord) -> Kind:
	for type: PokeType.Kind in [PokeType.Kind.PSYCHIC, PokeType.Kind.GHOST, PokeType.Kind.FLYING]:
		if type in record.types:
			return Kind.LEAP
	if record.special_attack > record.attack:
		return Kind.THROW
	return Kind.RAM if record.speed >= _QUICK else Kind.STOMP


## Seven that a boss knows: what it does best, two that it does on the spot, the one of its type, two on its way, and the last one for when
## it gets serious.
static func kinds_for(record: SpeciesRecord) -> Array[Kind]:
	var best: Kind = kind_for(record)
	var others: Array[Kind] = [Kind.FAN, Kind.NOVA, Kind.QUAKE]
	if record.special_attack > record.attack:
		others.append(Kind.THROW if best != Kind.THROW else Kind.STOMP)
	else:
		others.append(Kind.RAM if best != Kind.RAM else Kind.STOMP)
	var known: Array[Kind] = [best]
	for i: int in 2: # neighbours do not fight alike
		known.append(others[(record.number + i) % others.size()])
	var special: int = 0
	for i: int in _SPECIAL.size():
		if record.types[0] in _SPECIAL.values()[i]:
			special = i
	known.append(_SPECIAL.keys()[special])
	@warning_ignore("integer_division")
	var apart: int = 1 + record.number / _MOVING.size() % 2
	known.append(_MOVING[record.number % _MOVING.size()])
	known.append(_MOVING[(record.number + apart) % _MOVING.size()])
	known.append(_SPECIAL.keys()[(special + 1 + record.number % (_SPECIAL.size() - 1)) % _SPECIAL.size()])
	return known


static func make(wanted: Kind, boss: Boss) -> BossMove:
	var made: BossMove = _new_one(wanted, boss)
	made.kind = wanted
	return made


static func _new_one(wanted: Kind, boss: Boss) -> BossMove:
	match wanted:
		Kind.STOMP:
			return StompMove.new(boss)
		Kind.RAM:
			return RamMove.new(boss)
		Kind.THROW:
			return ThrowMove.new(boss)
		Kind.FAN:
			return FanMove.new(boss)
		Kind.NOVA:
			return NovaMove.new(boss)
		Kind.QUAKE:
			return QuakeMove.new(boss)
		Kind.DASH:
			return DashMove.new(boss)
		Kind.HOPS:
			return HopMove.new(boss)
		Kind.CIRCLE:
			return CircleMove.new(boss)
		Kind.VOLLEY:
			return VolleyMove.new(boss)
		Kind.TRAIL:
			return TrailMove.new(boss)
		Kind.WAVE:
			return WaveMove.new(boss)
		Kind.HUNT:
			return HuntMove.new(boss)
		Kind.STRIPES:
			return StripeMove.new(boss)
		Kind.SHELTER:
			return ShelterMove.new(boss)
		Kind.SWEEP:
			return SweepMove.new(boss)
		Kind.PULL:
			return PullMove.new(boss)
	return LeapMove.new(boss)


func _init(boss: Boss) -> void:
	_boss = boss
	_look = TypeLook.of(boss.species.types[0])


## The leader has to be closer than this.
func reach() -> float:
	return 100.0


## Whether the boss runs while it does this, or stays where it is.
func is_moving() -> bool:
	return kind in _MOVING or kind in [Kind.RAM, Kind.LEAP, Kind.WAVE, Kind.HUNT, Kind.STRIPES, Kind.SHELTER]


## Whether nothing stands between it and the leader that would stop this attack.
func is_open() -> bool:
	return true


## Shows where it is going to hurt. Returns how long it shows it.
func begin() -> float:
	_shown = 0.0
	_struck = -1.0
	return 1.0


## The warning is over. Returns how long the attack takes.
func strike() -> float:
	_struck = 0.0
	return 0.5


func step(delta: float) -> void:
	_shown += delta
	if _struck >= 0.0:
		_struck += delta


## Pixels per second of the boss while it still warns.
func sway(_delta: float) -> Vector2:
	return Vector2.ZERO


## Pixels per second of the boss while it attacks.
func speed(_delta: float) -> Vector2:
	return Vector2.ZERO


## Where it looks meanwhile.
func looks() -> Vector2:
	return _boss.goal - _boss.position


## So many pixels it steps on the spot from one picture to the next.
func stamping() -> float:
	return 0.0


## How high its picture is above the ground, and how much of it can be seen.
func height() -> float:
	return 0.0


func alpha() -> float:
	return 1.0


## In the air it hurts nobody and passes over everything.
func is_away() -> bool:
	return false


## Whether it is going to hurt here, or does so already.
func threatens(_point: Vector2) -> bool:
	return false


## Whether it hurts here in this moment.
func hits(_point: Vector2) -> bool:
	return false


## Pixels per second by which it draws somebody here along.
func pull(_point: Vector2) -> Vector2:
	return Vector2.ZERO


## Where it has struck, at most four places: some types leave something there.
func places() -> PackedVector2Array:
	return []


## Which way around the leader it goes this time.
func _choose_side() -> void:
	_side = 1.0 if _boss.rng.randf() < 0.5 else -1.0


## Around the leader at some distance. It turns back at a wall.
func _orbit(pace: float) -> Vector2:
	var gap: Vector2 = _boss.goal - _boss.position
	if gap == Vector2.ZERO:
		return Vector2.ZERO
	var ahead: Vector2 = gap.normalized()
	var way: Vector2 = (ahead.orthogonal() * _side + ahead * clampf((gap.length() - _rules.orbit) / 40.0, -1.0, 1.0)).normalized()
	if _boss.free_way(way, 12.0) < 8.0:
		_side = -_side
	return way * pace


## Three places around a middle.
func _around(middle: Vector2, far: float) -> PackedVector2Array:
	var found: PackedVector2Array = []
	for i: int in 3:
		found.append(middle + Vector2.from_angle(_boss.facing.angle() + TAU * i / 3.0) * far)
	return found


## What the player reads when it has to rest.
func tired_text() -> String:
	return Say.text("%s ist erschöpft!")


func paint_ground(_canvas: CanvasItem) -> void:
	pass


func paint_air(_canvas: CanvasItem) -> void:
	pass


## Shows that it cannot fight for a while. It breathes heavily, unless somebody knows better.
func paint_tired(canvas: CanvasItem, time: float) -> void:
	var puff: EffectPicture = EffectBook.shared("dust")
	var side: float = -1.0 if _boss.facing.x < 0.0 else 1.0
	var mouth: Vector2 = _boss.position + Vector2(side * _boss.species.radius, -_boss.species.middle)
	for i: int in 2:
		var share: float = fposmod(time / _BREATH - i * 0.25, 1.0)
		puff.paint(canvas, mouth + Vector2(side * (3.0 + 13.0 * share), -5.0 * share), puff.frame_after(share), Color(1.0, 1.0, 1.0, 0.95 - 0.6 * share), side < 0.0)


## What has landed so many seconds ago still hurts. Below zero: it has not landed yet.
func _hurts(since: float) -> bool:
	return since >= 0.0 and since < _rules.hurts_for


## A place where something is going to land. `near` goes from 0 to 1 until then: the inner ring closes and all becomes red.
func _paint_place(canvas: CanvasItem, at: Vector2, radius: float, near: float) -> void:
	var color: Color = WARN.lerp(NOW, near)
	var middle: Vector2 = at.round()
	canvas.draw_circle(middle, radius - 1.0, Color(color, 0.12 + 0.2 * near)) # its smooth edge lies under the ring
	AttackPaint.ring(canvas, middle, radius + 1.0, _EDGE)
	AttackPaint.ring(canvas, middle, radius, color)
	AttackPaint.ring(canvas, middle, radius - 1.0, Color(color, 0.6))
	AttackPaint.ring(canvas, middle, maxf(3.0, radius * (1.0 - near)), Color(color, 0.85), 2)


## Splinters of the type fly up in a circle. `share` goes from 0 to 1.
func _paint_burst(canvas: CanvasItem, at: Vector2, radius: float, share: float) -> void:
	var count: int = maxi(6, roundi(radius / 5.0))
	for i: int in count:
		var way: Vector2 = Vector2.from_angle(TAU * (i + 0.5 * AttackPaint.noise(i, 3)) / count)
		var far: float = radius * (0.35 + 0.75 * share) * (0.8 + 0.3 * AttackPaint.noise(i, 5))
		_look.hit.paint(canvas, at + way * far - Vector2(0, 14.0 * sin(PI * share)), _look.hit.frame_after(share), Color(1.0, 1.0, 1.0, 1.0 - share * share))
