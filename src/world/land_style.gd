class_name LandStyle
extends RefCounted
## How ChunkLayout puts a world together: how many places and ways there are, how the ways run, how large the fields and the lakes are.

enum Kind {
	PATCHWORK, ## A bit of everything.
	OPEN, ## Wide and empty, with huge fields and few ways.
	WILD, ## Dense, with hardly a way.
	LAKES, ## Large lakes, and ways between them.
	VILLAGES, ## Many places close together with ways that wind.
	TOWN, ## Straight streets in a narrow net, square yards.
}

var kind: Kind
## Pieces per side of a square with one place in it.
var region: int = 5
## Share of neighbouring places with a way between them.
var links: float = 0.75
## How often a way turns. 0: it bends twice at most.
var winding: float = 0.3
## Share of the squares with a brook, and how many pieces that can have.
var brooks: float = 0.5
var brook_length: int = 5
## Share of the free squares of 2 x 2 pieces with a big one.
var big: float = 0.45
## From empty to full, 0 to 1, and how much that differs from one part of the land to another.
var density: float = 0.45
var contrast: float = 0.45
## The noise above which a field begins. The lower, the more of them. And the plots from one to the next, roughly.
var field_from: float = 0.2
var field_size: float = 46.0
## Share of the squares with a lake, and how many plots they have per side.
var lakes: float = 0.25
var lake_size: int = 40
## Fields and lakes consist of squares with so many plots per side.
var square: int = 1


static func of(new_kind: Kind) -> LandStyle:
	var style: LandStyle = LandStyle.new()
	style.kind = new_kind
	match new_kind:
		Kind.OPEN:
			style._ways(8, 0.55, 0.45, 0.35, 7)
			style._land(0.3, 0.12, 0.5, 0.12, 0.3, 74.0, 56)
		Kind.WILD:
			style._ways(7, 0.3, 0.6, 0.5, 6)
			style._land(0.65, 0.75, 0.4, 0.2, 0.3, 52.0, 36)
		Kind.LAKES:
			style._ways(6, 0.7, 0.5, 0.7, 6)
			style._land(0.35, 0.4, 0.5, 0.26, 0.75, 44.0, 48)
		Kind.VILLAGES:
			style._ways(4, 0.9, 0.4, 0.45, 4)
			style._land(0.35, 0.45, 0.4, 0.24, 0.25, 40.0, 40)
		Kind.TOWN:
			style._ways(3, 0.95, 0.0, 0.7, 4)
			style._land(0.5, 0.6, 0.4, 0.2, 0.3, 40.0, 32)
			style.square = 4
	return style


func _ways(new_region: int, new_links: float, new_winding: float, new_brooks: float, longest: int) -> void:
	region = new_region
	links = new_links
	winding = new_winding
	brooks = new_brooks
	brook_length = longest


func _land(new_big: float, new_density: float, new_contrast: float, fields: float, new_lakes: float, wide: float, wide_lakes: int) -> void:
	big = new_big
	density = new_density
	contrast = new_contrast
	field_from = fields
	field_size = wide
	lakes = new_lakes
	lake_size = wide_lakes
