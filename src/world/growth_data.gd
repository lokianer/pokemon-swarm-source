class_name GrowthData
extends Resource
## Things that stand around: which ones, on which ground and in which formation.

enum Form {
	SINGLE,
	GROUP, ## close together without order
	ROW, ## side by side
	COLUMN, ## one behind the other
	FIELD, ## in rows and columns
}

## Names in the tile book, one of them is picked for each place.
@export var things: Array[StringName] = []
## Only on these grounds. Empty: on every ground that can be walked on.
@export var on: Array[GroundData] = []
## How often this growth is chosen, compared with the others on the same ground.
@export var weight: float = 1.0
## Takes a square of 16 x 16 cells instead of 8 x 8.
@export var large: bool = false
@export var form: Form = Form.SINGLE
## How many things stand together. FIELD: how many side by side, and how many rows.
@export var least: int = 1
@export var most: int = 1
## Free cells between two things. Less than zero: they overlap.
@export var gap: Vector2i = Vector2i.ZERO
