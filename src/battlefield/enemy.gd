class_name Enemy
extends Walker
## One of the many. The swarm moves it, it only knows itself.

const _WINGS: float = 5.0 # up and down in one second, in radians
const _BOB: float = 2.0 # pixels
const _GHOST: Color = Color(1.0, 1.0, 1.0, 0.72)

var hp: int = 1
var max_hp: int = 1
## Pixels per second from the last hit, fades quickly.
var push: Vector2 = Vector2.ZERO
## Pixels per second away from neighbours, worked out by the swarm.
var apart: Vector2 = Vector2.ZERO
var alive: bool = false
## Moments it has been standing behind an obstacle out of sight.
var stuck: int = 0
## Shiny and strong. It keeps its health when it is left behind, and leaves a ball.
var is_rare: bool = false
## One of the team of the rival. It keeps its health too.
var has_trainer: bool = false
## It rests until somebody comes close: neither walks nor hurts, and nobody aims at it. See Alphas.
var is_resting: bool = false
## Belongs to a place and never comes after the leader from somewhere else.
var has_den: bool = false
## Factor for how far hits push it back.
var weight: float = 1.0
## Counts up with everyone who appears.
var number: int = 0
## Wild level, factor for the health and what a touch costs, as in the order it came with.
var level: int = 1
var strength: float = 1.0
var touch: float = 0.0
## Held: stands still and hurts nobody. Slowed: only creeps. Softened: takes more damage. Sick: burns or is poisoned. All of it in
## seconds, see Ailments.
var held: float = 0.0
var slowed: float = 0.0
var softened: float = 0.0
var sick: float = 0.0
var is_ailing: bool = false
## It is ice that holds it.
var in_ice: bool = false
## One of the few who attack from afar or rush at the moment, see EnemyFire: how many pixels it stays away, seconds it still aims (then it
## stands), and until it can aim again.
var is_gunner: bool = false
var keeps: float = 0.0
var aiming: float = 0.0
var ready_in: float = 0.0
## A rush: pixels per second, and seconds until it is over.
var rush: Vector2 = Vector2.ZERO
var rushing: float = 0.0
var rush_length: float = 0.0

var _flapping: float = 0.0
var _usual_color: Color = Color.WHITE
var _shadow_fits: float = 7.0 # radius of the body that the shadow picture was made for

@onready var _shadow: Sprite2D = $Shadow


func appear(kind: SpeciesData, at: Vector2, order: WaveDirector.Order) -> void:
	show_species(kind)
	position = at
	is_rare = false
	has_trainer = false
	is_resting = false
	has_den = false
	weight = 1.0
	level = order.level
	strength = order.strength
	touch = order.touch
	max_hp = maxi(1, roundi(kind.max_hp * strength))
	hp = max_hp
	push = Vector2.ZERO
	apart = Vector2.ZERO
	stuck = 0
	is_gunner = false
	keeps = 0.0
	aiming = 0.0
	rushing = 0.0
	alive = true
	visible = true
	_flapping = number * 0.7 # neighbours do not flap at the same time
	_usual_color = _GHOST if kind.way == SpeciesData.Way.PASS else Color.WHITE
	_recover()
	_picture.position.y = -kind.height
	_shadow.scale = Vector2.ONE * kind.radius / _shadow_fits * (0.75 if kind.height > 0.0 else 1.0)
	reset_physics_interpolation()


## Turns and steps, and who flies goes up and down.
func walk(way: Vector2) -> void:
	super(way)
	if species.height > 0.0:
		_flapping += 1.0 / 30.0 # called at every second tick
		_picture.position.y = -species.height + _BOB * sin(_flapping * _WINGS)


## Where to go this moment, in pixels per second. `way` is a unit vector.
func steer(way: Vector2, distance: float, delta: float) -> Vector2:
	if rushing > 0.0:
		rushing -= delta
		return rush
	if aiming > 0.0 or distance < keeps:
		return Vector2.ZERO
	return way * species.speed


## Something of an attack stays with it for so many seconds. What it has already goes on if that is longer.
func suffer(hold: float, slow: float, soften: float, sickness: float, color: Color) -> void:
	held = maxf(held, hold)
	slowed = maxf(slowed, slow)
	softened = maxf(softened, soften)
	sick = maxf(sick, sickness)
	is_ailing = true
	_picture.self_modulate = _usual_color * color


## Only while it is ailing: factor on its speed in this moment.
func pace(delta: float) -> float:
	held -= delta
	slowed -= delta
	softened -= delta
	sick -= delta
	if maxf(maxf(held, slowed), maxf(softened, sick)) <= 0.0:
		_recover()
	return 0.0 if held > 0.0 else AttackBook.rules().creep if slowed > 0.0 else 1.0


func is_frozen() -> bool:
	return in_ice and held > 0.0


## Factor for damage it takes.
func softness() -> float:
	return AttackBook.rules().softer if softened > 0.0 else 1.0


## Factor for how far hits push it back.
func lightness() -> float:
	return weight


func hurt(amount: int) -> void:
	hp = maxi(0, hp - amount)
	flash()


## Comes back with the health it had.
func wound(left: int) -> void:
	hp = clampi(left, 1, max_hp)


func _recover() -> void:
	held = 0.0
	slowed = 0.0
	softened = 0.0
	sick = 0.0
	in_ice = false
	is_ailing = false
	_picture.self_modulate = _usual_color
