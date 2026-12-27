class_name GroundData
extends Resource
## One kind of ground in an arena: how it looks and which types come from it.

enum Way { FREE, WET, BLOCKED } ## for everybody, only for swimmers, for nobody

@export var title: String
## Name of its pictures in the tile book.
@export var tiles: StringName
## How often each type comes from here, compared with each other.
@export var types: Dictionary[PokeType.Kind, float] = {}
@export var way: Way = Way.FREE
## Share of the cells that show one of the rarer pictures.
@export_range(0.0, 1.0) var variety: float = 0.06
