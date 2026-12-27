class_name TileBook
extends Resource
## The pictures of one arena: which tile of the sheet shows what. Written by tools/arena_tiles.py.
##
## Every pattern repeats after 4 x 4 cells, so it has 16 tiles. An edge has seven states for each of these 16 places:
## 0 corner, 1 edge above or below, 2 edge at the side, 3 inner corner, 4 and 5 like 1 and 2 but right before an inner
## corner, 6 the tip that reaches into the lower ground at an inner corner. Walls only have the first four.

## Tiles per row of a sheet.
const COLUMNS: int = 32
## Pictures of a moving tile.
const PHASES: int = 8

## One sheet, or one for spring, summer, autumn and winter.
@export var sheets: Array[Texture2D] = []
## Tiles that never move come first in the sheet. Number 0 is empty.
@export var still: int = 1
## Tiles that move. After the still ones comes the first picture of each of them, then the second, and so on.
@export var moving: int = 0
## 16 tiles of the pattern, then the rarer pictures, 16 each.
@export var grounds: Dictionary[StringName, PackedInt32Array] = {}
## "upper>lower" or "upper": 112 tiles.
@export var edges: Dictionary[StringName, PackedInt32Array] = {}
## 16 tiles of the top, 64 of its edges, then the front: for each row left end, right end, the same two next to a wall
## that goes on downwards, and four for the middle.
@export var walls: Dictionary[StringName, PackedInt32Array] = {}
## Four tiles for the row behind a wall that cover a Pokémon there, for example tree tips.
@export var tips: Dictionary[StringName, PackedInt32Array] = {}
## Columns, rows of the footprint, rows above it, then two numbers for each cell from the upper left on:
## tile | tile above a Pokémon << 16, flags.
@export var things: Dictionary[StringName, PackedInt32Array] = {}
