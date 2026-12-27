class_name DamageRules
extends RefCounted
## Damage = power x attack / defense x own type x types, at least 1. The factors are in data/attacks/rules.tres.


class Hit:
	extends RefCounted
	var amount: int = 0
	## As in the games, for the display: 0, 0.25, 0.5, 1, 2 or 4.
	var effectiveness: float = 1.0


static func hit(power: float, type: PokeType.Kind, attack: float, attacker: Array[PokeType.Kind], defense: float, defender: Array[PokeType.Kind]) -> Hit:
	var result: Hit = Hit.new()
	result.effectiveness = PokeType.effectiveness(type, defender)
	result.amount = maxi(1, roundi(exact(power, type, attack, attacker, defense, defender)))
	return result


## The same without rounding.
static func exact(power: float, type: PokeType.Kind, attack: float, attacker: Array[PokeType.Kind], defense: float, defender: Array[PokeType.Kind]) -> float:
	var bonus: float = AttackBook.rules().own_type if type in attacker else 1.0
	return power * attack / defense * bonus * factor(PokeType.effectiveness(type, defender))


## What the types really change. Less than in the games: one attack against the wrong crowd shall not ruin a round.
static func factor(effectiveness: float) -> float:
	var rules: AttackRules = AttackBook.rules()
	if effectiveness == PokeType.NONE:
		return rules.no_effect
	if effectiveness > 1.0:
		return rules.strong_type if effectiveness <= PokeType.STRONG else rules.strong_type * rules.strong_type
	if effectiveness < 1.0:
		return rules.weak_type if effectiveness >= PokeType.WEAK else rules.weak_type * rules.weak_type
	return 1.0
