class_name HatchUpper
extends PageView
## While an egg hatches: the camp at night. Everybody has come to the shore and looks down at the egg on the lower screen,
## whose light shines up to them.

var _visit: NestVisit
var _camp: Camp
var _from: float # the middle of the lower screen, on the plane


func _init(visit: NestVisit, camp: Camp, room: MenuRoom) -> void:
	_visit = visit
	_camp = camp
	_from = Slant.to_plane(room.lower_at + room.lower * 0.5).x
	living = camp
	kind = Hatching.kind(visit)
	are_words_moving = true
	visit.went_on.connect(_on_went_on)


func step(_delta: float) -> void:
	var glow: float = Hatching.glow(_visit)
	_camp.darken(clampf(0.25 + glow * 0.75, 0.0, 1.0))
	_camp.light_up(ramp[Ramp.LIGHT], glow * 1.8, _from - size.y * Slant.LEAN)


func draw_words(on: CanvasItem) -> void:
	Hatching.draw_slit(on, Hatching.slit(_visit), _from, size.y * 2.0, ramp)


func _on_went_on(part: NestVisit.Part) -> void:
	if part >= NestVisit.Part.CRACK_1 and part <= NestVisit.Part.CRACK_3:
		_camp.cheer(5.0 + 5.0 * (part - NestVisit.Part.CRACK_1))
