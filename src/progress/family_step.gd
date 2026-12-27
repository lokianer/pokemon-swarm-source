class_name FamilyStep
extends RefCounted
## How far a round brought the egg of one family.

## National number of the first stage, the one in the egg.
var number: int = 0
var before: int = 0
var after: int = 0
var price: int = 0
## The first one has hatched already, this one can be shiny.
var is_second: bool = false


## The egg was paid in this round.
func is_new_egg() -> bool:
	return before < price and after >= price


## 0 to 1.
func share() -> float:
	return minf(1.0, float(after) / price)


## Order for showing them: eggs that are new, then the nearest ones, then those that are paid for long.
static func is_first(a: FamilyStep, b: FamilyStep) -> bool:
	if a._rank() != b._rank():
		return a._rank() > b._rank()
	return a.number < b.number


func _rank() -> float:
	return 2.0 if is_new_egg() else -1.0 if before >= price else share()
