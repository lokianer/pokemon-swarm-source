class_name LeaderRules
extends Resource
## How the leader grows with its level and how all 1025 kinds are brought closer together: data/leader.tres.
## The formula for a single value is the same for everybody and lives in SpeciesRules.

const _FILE: String = "res://data/leader.tres"

## Pixels from which candy comes flying.
@export var pickup_radius: float = 30.0

@export_group("With the level")
## Level at which the values are just that.
@export var base_level: int = 5
## Share of attack and defense, and of the health, that every further level adds.
@export var growth: float = 0.02
@export var health_growth: float = 0.045

@export_group("Balance")
## Might of somebody in the middle of everything, see AttackBook.might_at(). Set by tests/attack_yardstick.gd.
@export var usual_might: float = 470.0
## Levels at which the kinds are compared.
@export var compared_at: PackedInt32Array = [14, 25, 40]
## Strong families do less, weak ones more: 0 leaves them as they are, 1 makes all families the same. One number for the
## whole family, so that evolving is always worth it.
@export var evening: float = 0.7
## Nobody is further from the middle than this factor.
@export var most_apart: float = 1.35

static var _values: LeaderRules


static func values() -> LeaderRules:
	if _values == null:
		_values = load(_FILE)
	return _values
