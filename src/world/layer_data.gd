class_name LayerData
extends Resource
## Paints one ground or one kind of wall into the world. All sizes are cells of 16 pixels.

enum Shape {
	PATCHES, ## soft blots: meadows, lakes, sand
	BANDS, ## long winding strips of the same width: rivers, roads, tunnels
	LINES, ## thin winding paths, two or four cells wide
	WALLS, ## straight pieces that leave every room at least two ways out
	MOUNDS, ## single blocks: rocks, houses, containers
	ROOMS, ## the rooms between the walls of the same field
	STREETS, ## a net of streets, the blocks between them stay free for mounds of the same field
	ISLANDS, ## round blots with a middle
	BRIDGES, ## straight ways from middle to middle of the islands of the same field
}

@export var shape: Shape = Shape.PATCHES
## What is painted: a ground ...
@export var ground: GroundData
## ... or a wall, by its name in the tile book. Walls stand on the ground and nobody gets through.
@export var wall: StringName
## Only on these grounds. Empty: everywhere.
@export var on: Array[GroundData] = []
## Layers with the same name share their places: one patch inside the other, rooms between walls.
@export var field: StringName
## How likely a world has this layer at all.
@export_range(0.0, 1.0) var chance: float = 1.0
## Distance from the middle of one to the middle of the next.
@export var spacing: int = 32
## PATCHES: share of the ground. The others: how many of the possible places are used.
@export_range(0.0, 1.0) var share: float = 0.3
## Smallest and largest size. BANDS, LINES, STREETS, BRIDGES: x is the width. WALLS: length and thickness.
@export var least: Vector2i = Vector2i(4, 4)
@export var most: Vector2i = Vector2i(8, 6)
## How crooked it gets: walls with steps, blocks with a missing corner, islands with bays. BANDS: how much of them is missing.
@export_range(0.0, 1.0) var bend: float = 0.0
