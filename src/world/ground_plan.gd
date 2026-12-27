class_name GroundPlan
extends RefCounted
## A square piece of the world in plots of 2 x 2 cells: which ground lies there, which wall stands there and
## what is kept for a landmark.

enum Kept { NOTHING, AROUND, INSIDE } ## around a landmark the layers paint nothing solid, inside nothing at all

## Plots around the start that stay free of everything solid.
const START: int = 5

## Upper left plot, in plots of the world.
var corner: Vector2i
var width: int
var ground: PackedByteArray = [] ## place in ArenaData.grounds
var wall: PackedByteArray = [] ## 0: none, else place in the list of walls + 1
var kept: PackedByteArray = [] ## see Kept


func _init(new_width: int) -> void:
	width = new_width
	ground.resize(width * width)
	wall.resize(width * width)
	kept.resize(width * width)


## Starts anew at another place, with the first ground everywhere.
func begin(new_corner: Vector2i) -> void:
	corner = new_corner
	ground.fill(0)
	wall.fill(0)
	kept.fill(Kept.NOTHING)


func is_start(x: int, y: int) -> bool:
	return absi(corner.x + x) < START and absi(corner.y + y) < START


## No way may be narrower than two plots: a plot that is not part of a free square of 2 x 2 gets the water or the hole
## next to it. `flags` are those of the grounds, 0 is free.
func widen(flags: PackedByteArray) -> void:
	var barred: PackedByteArray = []
	barred.resize(width * width)
	var waters: int = 0
	for i: int in width * width:
		if wall[i] != 0:
			barred[i] = 1
		elif flags[ground[i]] != 0:
			barred[i] = 1
			waters += 1
	if waters == 0:
		return
	for y: int in range(1, width - 1):
		for i: int in range(y * width + 1, y * width + width - 1):
			var up: int = barred[i - width]
			var down: int = barred[i + width]
			var left: int = barred[i - 1]
			var right: int = barred[i + 1]
			if (barred[i] != 0 or up | left | barred[i - width - 1] == 0 or up | right | barred[i - width + 1] == 0
					or down | left | barred[i + width - 1] == 0 or down | right | barred[i + width + 1] == 0):
				continue
			if kept[i] != Kept.NOTHING or is_start(i % width, y):
				continue
			for step: int in [-1, 1, -width, width, -width - 1, 1 - width, width - 1, width + 1]:
				if barred[i + step] != 0 and wall[i + step] == 0:
					ground[i] = ground[i + step]
					break


## The part of a rectangle that lies inside of the plan, in plots of the plan.
func inside(rect: Rect2i) -> Rect2i:
	return Rect2i(rect.position - corner, rect.size).intersection(Rect2i(0, 0, width, width))


func is_wall_near(x: int, y: int, plots: int) -> bool:
	for row: int in range(maxi(0, y - plots), mini(width, y + plots + 1)):
		for i: int in range(row * width + maxi(0, x - plots), row * width + mini(width, x + plots + 1)):
			if wall[i] != 0:
				return true
	return false
