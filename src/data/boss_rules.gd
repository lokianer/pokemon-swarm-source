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
## Closer than this it circles around the leader: how far beside the straight way, and how many times as fast.
@export var circles_within: float = 120.0
@export var circles_by: float = 1.15
@export var circles_pace: float = 1.5
## How far from the leader it stays while it attacks on its way.
@export var orbit: float = 92.0
## Parts of the usual damage for each hit of an attack that can hit several times on its way.
@export var many_power: float = 0.7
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
## The same in the last part of a fight, and how large that part is.
@export var last_chance: float = 0.9
@export var last_share: float = 0.33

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
@export var throw_pace: float = 60.0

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

## Three lanes in a zigzag: how far beside the leader the later ones pass, and how far beyond.
@export_group("Dash")
@export var dash_warning: float = 1.1
@export var dash_count: int = 3
@export var dash_length: float = 180.0
@export var dash_half_width: float = 17.0
@export var dash_speed: float = 320.0
@export var dash_beside: float = 26.0
@export var dash_beyond: float = 64.0

## Leaps in a row. Each place is fixed when it leaps.
@export_group("Hops")
@export var hop_count: int = 3
@export var hop_time: float = 0.9
@export var hop_shortest: float = 0.75
@export var hop_radius: float = 36.0
@export var hop_rest: float = 0.3

## Once around the leader, then everything inside bursts.
@export_group("Circle")
@export var circle_warning: float = 1.0
@export var circle_radius: float = 62.0
@export var circle_half_width: float = 15.0
@export var circle_speed: float = 250.0
@export var circle_rest: float = 0.45

## Lights that it leaves behind, each of them shoots.
@export_group("Volley")
@export var volley_warning: float = 1.0
@export var volley_count: int = 5
@export var volley_gap: float = 0.42
@export var volley_length: float = 220.0
@export var volley_half_width: float = 10.0
@export var volley_pace: float = 90.0

## What it drops while it runs around the leader.
@export_group("Trail")
@export var trail_warning: float = 1.0
@export var trail_count: int = 9
@export var trail_gap: float = 0.24
@export var trail_radius: float = 24.0
@export var trail_pace: float = 150.0

## A front with one gap: how far beside the leader the gap is, and how fast the boss follows, as a part of the speed of the wave.
@export_group("Wave")
@export var wave_warning: float = 1.1
@export var wave_half_width: float = 104.0
@export var wave_length: float = 235.0
@export var wave_speed: float = 165.0
@export var wave_thick: float = 16.0
@export var wave_gap_half: float = 21.0
@export var wave_gap_beside: float = 46.0
@export var wave_follows: float = 0.55

## A ball that follows the leader, slower than anybody walks. The ground shows its way for so many seconds.
@export_group("Hunt")
@export var hunt_warning: float = 1.0
@export var hunt_speed: float = 46.0
@export var hunt_turn: float = 2.2
@export var hunt_blind: float = 30.0
@export var hunt_radius: float = 11.0
@export var hunt_shows: float = 1.0
@export var hunt_time: float = 3.6
## Then it stands still for so long and bursts.
@export var hunt_fuse: float = 0.8
@export var hunt_burst: float = 34.0
@export var hunt_pace: float = 54.0

## An odd number of them, so that the leader stands in one that strikes first. They reach so far to both sides.
@export_group("Stripes")
@export var stripe_warning: float = 1.05
@export var stripe_count: int = 5
@export var stripe_width: float = 38.0
@export var stripe_length: float = 120.0
@export var stripe_beats: int = 3
@export var stripe_beat: float = 0.95
@export var stripe_pace: float = 95.0

## How far the burst reaches, and the places that stay whole.
@export_group("Shelter")
@export var shelter_warning: float = 2.0
@export var shelter_leap: float = 0.6
@export var shelter_reach: float = 138.0
@export var shelter_count: int = 3
@export var shelter_radius: float = 27.0
@export var shelter_beside: float = 66.0
@export var shelter_pace: float = 90.0
@export var shelter_rest: float = 0.6

## A ray that turns. Half of the angle it passes.
@export_group("Sweep")
@export var sweep_warning: float = 1.05
@export var sweep_time: float = 1.1
@export var sweep_length: float = 155.0
@export var sweep_half_angle: float = 0.7
@export var sweep_half_width: float = 12.0

## Draws the leader towards it, slower than anybody walks.
@export_group("Pull")
@export var pull_warning: float = 1.9
@export var pull_speed: float = 28.0
@export var pull_inside: float = 0.3
@export var pull_reach: float = 170.0
@export var pull_radius: float = 66.0

static var _loaded: BossRules


static func values() -> BossRules:
	if _loaded == null:
		_loaded = load(_FILE)
	return _loaded
