class_name HatchLower
extends PageView
## While an egg hatches: the egg itself, close to the thumb. Every tap breaks it further. After a golden mark the open shell
## stays there and shines, until everybody knows whether it was a shiny one.

var _visit: NestVisit
var _water: EggWater
var _way: Vector2 # from the goal of the jump to the egg


func _init(visit: NestVisit, water: EggWater, way: Vector2) -> void:
	_visit = visit
	_way = way
	_water = water
	living = water
	kind = Hatching.kind(visit)
	are_words_moving = true


func touched(at: Vector2) -> void:
	_water.ring(at, 0.6)


func draw_words(on: CanvasItem) -> void:
	var middle: Vector2 = Slant.to_plane(_water.middle())
	Hatching.draw_slit(on, Hatching.slit(_visit), middle.x, middle.y, ramp)
	if _visit.part == NestVisit.Part.SHAPE:
		Hatching.draw_leaving(on, HeroBook.picture(_visit.result.number), _water.middle(), _way, ramp, _visit.age)
		Hatching.draw_pieces(on, _water.middle(), Ramp.of(EggPicture.kind(_visit.result.number)), _visit.age)
