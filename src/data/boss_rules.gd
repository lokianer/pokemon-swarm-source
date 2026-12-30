class_name BossRules
extends Resource
## How bosses fight: data/bosses.tres. Times in seconds, distances in pixels.

const _FILE: String = "res://data/bosses.tres"

## So long it walks up to the leader between two attacks.
@export var walk_time: float = 3.2
## The leader is out of reach or something stands in between. So long it comes after them, then it takes an attack that gets there.
@export var patience: float = 2.5
## It hurries when it is farther away than this or wants to attack, so many times as fast as it walks.
@export var far: float = 150.0
@export var hurry: float = 2.6
## After so many attacks it is tired for a while and takes so many times the damage.
@export var tired_after: int = 3
@export var tired_time: float = 3.2
@export var tired_softness: float = 1.5
## So long the ground hurts where something has landed.
@export var hurts_for: float = 0.1

## So much of its usual time a warning takes, and once the boss is angry. Never so short that nobody can walk away.
@export var warning_share: float = 0.9
@export var angry_share: float = 0.8

## Below half of its health it roars, throws the leader back and sometimes attacks twice without a break.
@export_group("Rage")
@export var roar_time: float = 0.9
@export var roar_push: float = 270.0
## Whoever is farther away is not thrown back.
@export var roar_reach: float = 200.0
@export var twice_chance: float = 0.7

## Once in each half of the fight it gathers strength for a very heavy attack. Enough damage meanwhile breaks it off.
@export_group("Blast")
@export var blast_warning: float = 3.6
@export var blast_time: float = 0.6
@export var blast_radius: float = 130.0
@export var blast_tremor: float = 7.0
## So many times the damage of its other attacks.
@export var blast_power: float = 1.8
## Share of the health of this fight that breaks it off, and how long it rests then.
@export var blast_need: float = 0.04
@export var broken_time: float = 5.0

## What the attacks of some types leave on the ground.
@export_group("Traces")
@export var trace_time: float = 5.0
@export var trace_warning: float = 0.7
@export var trace_radius: float = 21.0
@export var trace_most: int = 12
## Parts of the damage of an attack, and seconds between two hits.
@export var trace_share: float = 0.35
@export var trace_pause: float = 0.8
## A spark jumps so often, is announced so long before, and hurts so far beside its line.
@export var spark_every: float = 1.6
@export var spark_width: float = 9.0
## Pixels per second by which the leader can change its speed on ice.
@export var ice_grip: float = 130.0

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
