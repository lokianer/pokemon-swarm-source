class_name Player
extends Walker
## The starter. Walks where the stick points, everything else happens on its own.

signal health_changed(hp: int, max_hp: int)
## Share of its full health that a hit has taken.
signal lost(share: float)
signal evolved
## So much has come back little by little since the last time, at most once a second.
signal mended(points: int)

const _HALF: Vector2 = Vector2(5, 3) # body that bumps into trees
const _SAFE_AFTER_HIT: float = 0.7
const _EVOLUTION: float = 2.2
const _PUSH_ENDS: float = 540.0 # pixels per second it loses in a second

var hp: int = 1
var max_hp: int = 1
## Healing beyond the full health, up to `most_shield`. It takes hits first.
var shield: float = 0.0
var most_shield: float = 0.0
## Nothing brings health back otherwise, see Challenge.
var can_heal: bool = true
var move: Vector2 = Vector2.ZERO
## So many pixels beside it the camera looks, for the moments in which somebody else counts.
var glance: Vector2 = Vector2.ZERO

## Pixels per second by which it can change its speed on slippery ground, 0 on any other.
var grip: float = 0.0

## Pixels per second by which something draws it along. Counts for one step only.
var drift: Vector2 = Vector2.ZERO

var _safe: float = 0.0
var _speed: Vector2 = Vector2.ZERO
var _push: Vector2 = Vector2.ZERO # somebody has thrown it back
var _evolving: float = 0.0
var _next_species: SpeciesData
var _shake: float = 0.0
var _mended: float = 0.0 # less than a whole point
var _worn: float = 0.0 # the same for what gets lost
var _untold: int = 0 # points that came back since `mended`
var _told: float = 0.0 # seconds since then

@onready var _camera: Camera2D = $Camera


func start(starter: SpeciesData, health: int) -> void:
	show_species(starter)
	hp = health
	max_hp = health


func step(delta: float, speed: float, world: World) -> void:
	var before: Vector2 = position
	var wanted: Vector2 = move.limit_length() * speed
	_speed = _speed.move_toward(wanted, grip * delta) if grip > 0.0 else wanted
	position = world.slide(position, (_speed + _push + drift) * delta, _HALF, WorldGenerator.SOLID | WorldGenerator.WET)
	drift = Vector2.ZERO
	_push = _push.move_toward(Vector2.ZERO, _PUSH_ENDS * delta)
	walk(position - before if move != Vector2.ZERO else Vector2.ZERO)
	_safe = maxf(0.0, _safe - delta)
	_picture.visible = _safe <= 0.0 or fmod(_safe, 0.12) < 0.08
	fade_flash(delta)
	_told += delta
	if _untold > 0 and _told >= 1.0:
		mended.emit(_untold)
		_untold = 0
		_told = 0.0


func is_safe() -> bool:
	return _safe > 0.0


## A small hit gives no time in which nobody can hurt it, else it would be a shield against the large ones.
func hurt(amount: int, is_small: bool = false) -> void:
	var caught: int = mini(amount, floori(shield))
	shield -= caught
	lost.emit(float(mini(amount - caught, hp)) / max_hp)
	hp = maxi(0, hp - amount + caught)
	if not is_small:
		_safe = _SAFE_AFTER_HIT
	flash()
	_tell()


## Comes back with the health it had.
func hurt_to(left: int) -> void:
	hp = clampi(left, 1, max_hp)


func heal(amount: int) -> void:
	revive(amount if can_heal else 0)


## Gets up again, whatever the rules say.
func revive(amount: int) -> void:
	_protect_with(maxi(0, hp + amount - max_hp))
	hp = mini(max_hp, hp + amount)
	_tell()


## Heals a little at a time. Whole points count as soon as they are together.
func mend(amount: float) -> void:
	if hp >= max_hp and can_heal:
		_protect_with(amount)
	_mended = _mended + amount if hp < max_hp and hp > 0 and can_heal else 0.0
	if _mended >= 1.0:
		_untold += mini(floori(_mended), max_hp - hp)
		heal(floori(_mended))
		_mended = fmod(_mended, 1.0)


func _protect_with(amount: float) -> void:
	shield = minf(shield + amount, most_shield)


## Loses a little at a time, but never the last point.
func wear(amount: float) -> void:
	_worn += amount
	if _worn >= 1.0:
		hp = maxi(mini(hp, 1), hp - floori(_worn))
		_worn = fmod(_worn, 1.0)
		_tell()


## A higher maximum gives the same amount of health on top, as in the games.
func set_max_hp(health: int) -> void:
	hp = clampi(hp + maxi(0, health - max_hp), 0, health)
	max_hp = health
	_tell()


func evolve(next: SpeciesData) -> void:
	_next_species = next
	_evolving = _EVOLUTION
	_picture.visible = true


## Nobody can hurt it for so many seconds.
func protect(seconds: float) -> void:
	_safe = maxf(_safe, seconds)


## Beaten: sinks to the ground.
func fall() -> void:
	_picture.visible = true
	var tween: Tween = create_tween().set_parallel()
	tween.tween_property(_picture, "position:y", 14.0, 0.7).set_ease(Tween.EASE_IN)
	tween.tween_property(_picture, "modulate:a", 0.0, 0.7).set_ease(Tween.EASE_IN)


func throw_back(speed: Vector2) -> void:
	_push = speed


func shake(pixels: float) -> void:
	_shake = pixels


## Both outlines take turns, faster and faster, until the next stage stands there.
func step_evolution(delta: float) -> void:
	_evolving -= delta
	if _evolving <= 0.0:
		show_species(_next_species)
		walk(Vector2.ZERO)
		evolved.emit()
		return
	var progress: float = 1.0 - _evolving / _EVOLUTION
	var other: bool = fmod(progress * progress * 14.0, 1.0) > 0.5
	_picture.frame = _DOWN
	_picture.flip_h = false
	_wear(_next_species if other else species)
	_picture.material = _WHITE


func _process(delta: float) -> void:
	if _shake > 0.0:
		_shake = maxf(0.0, _shake - delta * 14.0)
		_camera.offset = glance + Vector2(randf_range(-_shake, _shake), randf_range(-_shake, _shake)).round()
	else:
		_camera.offset = glance


func _tell() -> void:
	health_changed.emit(hp, max_hp)


func _is_wild() -> bool:
	return false
