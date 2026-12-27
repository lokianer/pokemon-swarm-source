class_name LandmarkData
extends Resource
## A small place that lies somewhere in the world, drawn as text. Even width and height in cells.

@export var title: String
## How often it is chosen, compared with the others. Something rare: less than a tenth of the others.
@export var weight: float = 1.0
## One character for each plot of 2 x 2 cells: a dot lets the layers paint whatever is free to walk on, a dash keeps the
## lowest ground, everything else is in the signs. Without it the lowest ground lies everywhere.
@export var floor_plan: PackedStringArray = PackedStringArray()
@export var floor_signs: Dictionary[String, GroundData] = {}
@export var wall_signs: Dictionary[String, StringName] = {}
## One character for each cell: the upper left cell of a thing's footprint. Dots are free.
@export var thing_plan: PackedStringArray = PackedStringArray()
@export var thing_signs: Dictionary[String, StringName] = {}


## The same place with left and right swapped. Things keep their pictures, those that end in _l and _r change places.
func mirrored(book: TileBook) -> LandmarkData:
	var other: LandmarkData = duplicate()
	other.floor_plan = []
	for row: String in floor_plan:
		other.floor_plan.append(row.reverse())
	other.thing_plan = []
	for row: String in thing_plan:
		var turned: String = ".".repeat(row.length())
		for x: int in row.length():
			if thing_signs.has(row[x]):
				turned[maxi(0, row.length() - x - book.things[thing_signs[row[x]]][0])] = row[x]
		other.thing_plan.append(turned)
	other.thing_signs = {}
	for letter: String in thing_signs:
		var thing: String = thing_signs[letter]
		other.thing_signs[letter] = StringName(thing.left(-1) + ("r" if thing.ends_with("_l") else "l")) if thing.ends_with("_l") or thing.ends_with("_r") else thing_signs[letter]
	return other


## In cells.
func size() -> Vector2i:
	if not floor_plan.is_empty():
		return Vector2i(floor_plan[0].length(), floor_plan.size()) * 2
	return Vector2i(thing_plan[0].length(), thing_plan.size()) if not thing_plan.is_empty() else Vector2i.ZERO
