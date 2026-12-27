class_name DecorationData
extends Resource
## Small things without a body, one cell each: flowers, pebbles, cracks.

## Names in the tile book, one of them is picked for each place.
@export var things: Array[StringName] = []
## Only on these grounds. Empty: on every ground that can be walked on.
@export var on: Array[GroundData] = []
## Share of the cells.
@export_range(0.0, 1.0) var share: float = 0.01
## Only in drifts with empty ground between them, with this share of the ground. Zero: evenly spread.
@export_range(0.0, 1.0) var drifts: float = 0.0
## Only right below a wall.
@export var at_walls: bool = false
