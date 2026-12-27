class_name LegendStep
extends RefCounted
## What a round or a mark did to a legend.

var number: int = 0
## Share of its health before and after, 1 to 0.
var before: float = 1.0
var after: float = 1.0


## It belongs to the player now.
func has_joined() -> bool:
	return after <= 0.0
