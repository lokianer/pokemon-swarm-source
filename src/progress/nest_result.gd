class_name NestResult
extends RefCounted
## What came out of a mark of the nest.

var card: NestCard
## The mark was golden, so a shiny was possible.
var golden: bool = false
## Who hatched, 0 if nobody did. A golden mark can bring a shiny egg on top of a thing or a legend.
var number: int = 0
var shiny: bool = false
## Lies in the bag now, null if the card was no thing.
var thing: EvolutionThing
## Legend that lost a fight, null if the card was none.
var legend: LegendStep
## Generation that opened because of this, 0 if none.
var opened_generation: int = 0


## Whether it is shiny shows only at the very end: after a golden mark, and with an egg that has a chance of its own.
func is_exciting() -> bool:
	return golden or card != null and card.chance > 0.0
