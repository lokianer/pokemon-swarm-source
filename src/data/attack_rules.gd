class_name AttackRules
extends Resource
## Numbers that decide which form a move gets and how strong it is.

@export var forms: Array[AttackForm] = []

@export_group("Form")
## Power in the games from which a move that touches becomes a rush.
@export var rush_from: int = 80
## Power from which something falls from above, and the same for physical moves that do not touch.
@export var impact_from: int = 110
@export var impact_from_physical: int = 90
## Power from which a special move becomes a beam.
@export var beam_from: int = 75

@export_group("Strength")
## All attacks together. With 1 a usual move does 10 points of damage per second at level 1 against a crowd of 40.
@export var overall: float = 1.1
## That damage per second, and how much more every further level does. tests/attack_yardstick.gd makes it true for every form.
@export var crowd_damage: float = 10.0
@export var level_step: float = 1.5
## A move with this power has the strength 1.
@export var usual_power: float = 60.0
## 0.5: four times the power in the games is twice the damage here.
@export var power_share: float = 0.5
## Powers outside of these limits count as the limit.
@export var least_power: float = 35.0
@export var most_power: float = 150.0
## Strikes of a move that strikes two to five times.
@export var usual_strikes: float = 3.0

## Moves of a type the user has itself.
@export var own_type: float = 1.5
## Very effective, not very effective and no effect at all. Against two types the first two count twice.
@export var strong_type: float = 1.5
@export var weak_type: float = 0.7
@export var no_effect: float = 0.35

@export_group("Ailments")
## Fire and poison: seconds between two ticks, how many there are, and the share of the hit that each of them does.
@export var sick_every: float = 0.5
@export var sick_ticks: int = 6
@export var sick_share: float = 0.12
## Seconds somebody stands still, or only creeps with this share of its speed.
@export var held_for: Dictionary[MoveExtra.Kind, float] = {MoveExtra.Kind.FREEZE: 1.8, MoveExtra.Kind.SLEEP: 2.2, MoveExtra.Kind.CONFUSION: 0.9, MoveExtra.Kind.FLINCH: 0.35}
@export var slowed_for: Dictionary[MoveExtra.Kind, float] = {MoveExtra.Kind.PARALYSIS: 3.0, MoveExtra.Kind.SLOW: 2.5, MoveExtra.Kind.HOLD: 0.8}
@export var creep: float = 0.5
## Seconds in which somebody takes so many times the damage.
@export var softened_for: float = 4.0
@export var softer: float = 1.25
## Who flinches is thrown back so much further.
@export var flinch_push: float = 2.2
## A critical hit does so many times the damage.
@export var critical: float = 2.0
## Moves that drain in the games give back this share of what they drain there: 0.03 of half the damage.
@export var drain_share: float = 0.03
## Damage grows much faster than health. So damage never heals more than this share of the full health in a second.
@export var drain_limit: float = 0.025
## Seconds until an attack that is ready again at once is used again.
@export var again_after: float = 0.12

@export_group("Learning")
@export var start_level: int = 5
## Attacks at the same time.
## Strength of an attack that was fused from two at each of its levels, compared to the stronger one of them at its highest.
@export var fused: PackedFloat32Array = [1.6, 1.9, 2.2, 2.5, 2.8]
@export var slots: int = 4
## Levels from which everybody knows at least one, two, three and four. Who learns too little itself inherits the rest.
@export var least_attacks_from: PackedInt32Array = [1, 1, 10, 14]


func least_attacks_at(level: int) -> int:
	var count: int = 0
	for from: int in least_attacks_from:
		if from <= level:
			count += 1
	return count
