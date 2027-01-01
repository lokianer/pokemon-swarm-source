class_name SpeciesRules
extends Resource
## How the values of the games become values of a round, one formula for all 1025 kinds: data/species_rules.tres.

const _FILE: String = "res://data/species_rules.tres"

@export_group("For everybody")
## Attack and defense in a round = flat + base value * share. So Raupy can stand beside Mewtu.
@export var value_flat: float = 50.0
@export var value_share: float = 0.5
## Defense of somebody usual. The damage that the player reads is that against it.
@export var usual_defense: int = 70

@export_group("Enemies")
## Pixels per second of somebody without any speed, and what every point of it adds.
@export var enemy_speed: float = 28.0
@export var enemy_speed_per_point: float = 0.24
@export var fastest_enemy: float = 68.0
## Health at the start of a round = all six base values together * this.
@export var health_per_point: float = 0.0348
## Who has much health compared with its other values gets more of it: that ratio to this power, within the two limits.
@export var health_power: float = 0.7
@export var least_health: float = 0.5
@export var most_health: float = 2.2
## Points it leaves = experience of the games / this, from 1 to most_experience.
@export var experience_divisor: float = 45.0
@export var most_experience: int = 8
## Radius of the body = flat + width of the picture * share, within the two limits.
@export var radius_flat: float = 1.5
@export var radius_share: float = 0.4
@export var smallest_radius: float = 5.0
@export var largest_radius: float = 18.0
## Pixels between the ground and somebody who flies.
@export var flying_height: float = 9.0

## A hit throws somebody of this many kilograms as far as it says. Who is lighter flies farther, who is heavier less far: that ratio
## to this power, within the two limits.
@export var usual_weight: float = 25.0
@export var weight_power: float = 0.3
@export var least_thrown: float = 0.4
@export var most_thrown: float = 1.5

@export_group("The leader")
@export var leader_speed: float = 66.0
@export var leader_speed_per_point: float = 0.12
## Health at the start = attack and defense formula on the health value * this.
@export var leader_health: float = 0.6
@export var leader_radius_flat: float = 3.0
@export var leader_radius_share: float = 0.2
@export var leader_largest_radius: float = 8.0

@export_group("Bosses")
## Pictures of bosses are twice as large. Bodies up to this many pixels three times, larger ones than the second number once.
@export var boss_small: int = 18
@export var boss_large: int = 50
## Its feet cover less ground than its picture.
@export var boss_radius_share: float = 0.7
@export var boss_smallest_radius: float = 10.0
@export var boss_largest_radius: float = 26.0

static var _values: SpeciesRules


static func values() -> SpeciesRules:
	if _values == null:
		_values = load(_FILE)
	return _values


func value(base: int) -> float:
	return value_flat + base * value_share


func health_of(record: SpeciesRecord) -> float:
	var ratio: float = record.hp * 6.0 / record.total()
	return record.total() * health_per_point * clampf(pow(ratio, health_power), least_health, most_health)


func speed_of(record: SpeciesRecord) -> float:
	return minf(enemy_speed + record.speed * enemy_speed_per_point, fastest_enemy)


func experience_of(record: SpeciesRecord) -> int:
	return clampi(roundi(record.experience / experience_divisor), 1, most_experience)


func radius_of(record: SpeciesRecord) -> float:
	return clampf(radius_flat + record.body.size.x * radius_share, smallest_radius, largest_radius)


## Factor for how far hits throw somebody of this many kilograms.
func thrown(kilograms: float) -> float:
	return clampf(pow(usual_weight / kilograms, weight_power), least_thrown, most_thrown) if kilograms > 0.0 else 1.0


func boss_scale_of(record: SpeciesRecord) -> int:
	var size: int = maxi(record.body.size.x, record.body.size.y)
	if size <= boss_small:
		return 3
	return 2 if size <= boss_large else 1
