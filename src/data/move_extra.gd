class_name MoveExtra
extends RefCounted
## Something a move does to its target besides the damage.

enum Kind { BURN, POISON, FREEZE, PARALYSIS, FLINCH, CONFUSION, SLEEP, SLOW, SOFT, HOLD, ANY }

const TEXTS: Dictionary[Kind, String] = {
	Kind.BURN: "Kann verbrennen.",
	Kind.POISON: "Kann vergiften.",
	Kind.FREEZE: "Kann einfrieren.",
	Kind.PARALYSIS: "Kann lähmen.",
	Kind.FLINCH: "Stößt manchmal zurück.",
	Kind.CONFUSION: "Kann verwirren.",
	Kind.SLEEP: "Kann einschläfern.",
	Kind.SLOW: "Macht langsamer.",
	Kind.SOFT: "Senkt die Abwehr.",
	Kind.HOLD: "Hält fest.",
	Kind.ANY: "Kann lähmen, verbrennen oder einfrieren.",
}
## What ANY can turn out to be, all equally likely.
const ANY_OF: Array[Kind] = [Kind.PARALYSIS, Kind.BURN, Kind.FREEZE]

var kind: Kind = Kind.BURN
## 0.1 is one in ten.
var chance: float = 1.0


func _init(data: Array) -> void:
	kind = Kind[(data[0] as String).to_upper()]
	chance = (data[1] as float) / 100.0
