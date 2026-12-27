class_name BossRules
extends Resource
## How bosses fight: data/bosses.tres. Times in seconds, distances in pixels.

const _FILE: String = "res://data/bosses.tres"

## So long it walks up to the leader between two attacks.
@export var walk_time: float = 3.2
## Something stands between it and the leader. So long it looks for a way, then it attacks from where it is.
@export var patience: float = 2.5
## It hurries when it is farther away than this, so many times as fast as it walks.
@export var far: float = 150.0
@export var hurry: float = 2.6
## After so many attacks it is tired for a while and takes so many times the damage.
@export var tired_after: int = 3
@export var tired_time: float = 3.2
@export var tired_softness: float = 1.5
## So long the ground hurts where something has landed.
@export var hurts_for: float = 0.1

@export_group("Stomp")
@export var stomp_warning: float = 1.15
@export var stomp_time: float = 0.5
@export var stomp_radius: float = 78.0
## Pixels by which the screen shakes.
@export var stomp_tremor: float = 5.0

@export_group("Ram")
@export var ram_warning: float = 0.95
@export var ram_length: float = 230.0
@export var ram_half_width: float = 20.0
@export var ram_speed: float = 340.0

@export_group("Throw")
@export var throw_warning: float = 1.0
@export var throw_count: int = 6
@export var throw_radius: float = 27.0
## The first one flies to the leader, the others land around it, at least and at most so far away.
@export var throw_nearest: float = 44.0
@export var throw_farthest: float = 96.0
## Between two of them, and until the last one has burst.
@export var throw_gap: float = 0.13
@export var throw_time: float = 0.45

@export_group("Leap")
## It crouches, and the place follows the leader. Then it is fixed, and the boss is on its way for so long.
@export var leap_warning: float = 0.6
@export var leap_time: float = 1.0
@export var leap_radius: float = 46.0
@export var leap_height: float = 84.0
@export var leap_rest: float = 0.4
@export var leap_tremor: float = 4.0

## Three rays: the angle between two of them.
@export_group("Fan")
@export var fan_warning: float = 1.05
@export var fan_angle: float = 0.6
@export var fan_length: float = 210.0
@export var fan_half_width: float = 13.0
@export var fan_time: float = 0.45

## Waves that run outwards: how far each of them reaches, and the time between two.
@export_group("Nova")
@export var nova_warning: float = 1.0
@export var nova_radii: PackedFloat32Array = [56.0, 100.0, 144.0]
@export var nova_gap: float = 0.6
@export var nova_time: float = 0.4
@export var nova_tremor: float = 2.5

## The ground breaks open: places in a row, how far apart, and how far beside the line.
@export_group("Quake")
@export var quake_warning: float = 0.95
@export var quake_count: int = 8
@export var quake_step: float = 30.0
@export var quake_jag: float = 8.0
@export var quake_radius: float = 22.0
@export var quake_gap: float = 0.09

static var _loaded: BossRules


static func values() -> BossRules:
	if _loaded == null:
		_loaded = load(_FILE)
	return _loaded
