class_name TitleLower
extends PageView
## The lower half of the title: the beam of light and the swarm come down from the upper one, and the whole screen is one
## button.

var by_touch: bool = false
## Middle of the beam of light, on the plane.
var beam: float = 0.0
var flock: PackedInt32Array = []


func _init(new_kind: PokeType.Kind, new_flock: PackedInt32Array, new_beam: float, new_by_touch: bool) -> void:
	kind = new_kind
	flock = new_flock
	beam = new_beam
	by_touch = new_by_touch
	are_surfaces_moving = true


func set_up() -> void:
	sheet.light(beam, TitleUpper.BEAM, 2.0, 0.8)
	sheet.swarm(flock, 9999.0, Color(ramp[Ramp.DEEP], 0.45), Color(ramp[Ramp.DEEP], 0.0))
	sheet.herd.form(Herd.Formation.STREAM, Rect2(beam - TitleUpper.BEAM - 16.0 - size.y * Slant.LEAN, 0, TitleUpper.BEAM * 2.0 + 32.0, size.y))


func outlines() -> Dictionary[StringName, PackedVector2Array]:
	return {&"start": [Vector2.ZERO, Vector2(size.x, 0), size, Vector2(0, size.y)] as PackedVector2Array}


func _middle() -> Vector2:
	return (size * 0.5).round()


func draw_surfaces(on: CanvasItem) -> void:
	var middle: Vector2 = Slant.to_plane(_middle())
	var beat: float = 2.0 + 2.0 * sin(age * 3.0)
	Slant.fill(on, Rect2(-100, middle.y - 42.0, 900, 84), ramp[Ramp.INK])
	Slant.fill(on, Rect2(-100, middle.y - 49.0 - beat, 900, 3), ramp[Ramp.INK])
	Slant.fill(on, Rect2(-100, middle.y + 46.0 + beat, 900, 3), ramp[Ramp.INK])


func draw_words(on: CanvasItem) -> void:
	Lettering.write_centered(on, Lettering.MEDIUM, _middle() + Vector2(-46, -14), Say.text("TIPPEN ZUM") if by_touch else Say.text("DRÜCKE"), ramp[Ramp.LIGHT])
	Lettering.write_centered(on, Lettering.HUGE, _middle() + Vector2(0, 32), Say.text("START"), ramp[Ramp.GLOW], ramp[Ramp.MID], 3)
