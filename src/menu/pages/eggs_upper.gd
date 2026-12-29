class_name EggsUpper
extends PageView
## Families that came closer to their egg in a round: everybody runs along its bar, from where it was before.

const MOST: int = 5
const _RUN: float = 1.1

var steps: Array[FamilyStep] = []
var more: int = 0


func _init(all: Array[FamilyStep]) -> void:
	steps = all.slice(0, MOST)
	more = all.size() - steps.size()
	kind = SpeciesBook.record(steps[0].number).types[0]
	are_words_moving = true


static func new_eggs(all: Array[FamilyStep]) -> int:
	return all.filter(func(family: FamilyStep) -> bool: return family.is_new_egg()).size()


func _edge() -> float:
	return size.x * 0.80 if is_wide() else size.x + 200.0


func set_up() -> void:
	var egg: Texture2D = load("res://assets/menu/eggs/%s.png" % ("electric" if new_eggs(steps) > 0 else "ice")) as Texture2D
	if is_wide():
		var feet: Vector2 = Vector2(size.x - 62.0, size.y - 14.0)
		sheet.light(Slant.to_plane(feet - Vector2(0, 92)).x, 60.0)
		sheet.shade(egg, feet - Vector2(30, 96), 5.0, ramp[Ramp.DEEP])
		sheet.hero(egg, feet)
	else:
		sheet.light(size.x * 0.9, 60.0)
		sheet.shade(egg, Vector2(size.x * 0.72, size.y * 0.55), 5.0, ramp[Ramp.SHADE])
	sheet.herd.form(Herd.Formation.GONE, Rect2())


func draw_surfaces(on: CanvasItem) -> void:
	var edge: float = _edge() - (1.0 - arrival(0.0, 0.3)) * 80.0
	Slant.fill(on, Rect2(-200, -200, edge + 200.0, 900), ramp[Ramp.INK])
	Slant.fill(on, Rect2(edge + 5.0, -200, 8, 900), ramp[Ramp.INK])
	Slant.fill(on, Rect2(edge + 18.0, -200, 4, 900), ramp[Ramp.INK])


func draw_words(on: CanvasItem) -> void:
	var ready: int = new_eggs(steps)
	var top: float = 54.0 if is_wide() else 40.0
	var words: String = Say.text("NÄHER AM EI") if ready == 0 else Say.text("1 EI BEREIT") if ready == 1 else Say.text("%d EIER BEREIT") % ready
	Lettering.write(on, Lettering.LARGE if is_wide() else Lettering.MEDIUM, Vector2(15, top), words, ramp[Ramp.GLOW], ramp[Ramp.MID], 2, arrival(0.0, 0.25))
	if more > 0 and is_wide():
		Lettering.write(on, Lettering.TEXT, Vector2(16, top + 18.0), Say.text("und %s") % LocalText.many(more, Say.text("weitere Familie"), Say.text("weitere Familien")), Ramp.pale(ramp))
	var lanes: float = top + (50.0 if is_wide() else 40.0)
	var pitch: float = floorf((size.y - 10.0 - lanes) / (MOST - 0.7))
	for i: int in steps.size():
		_lane(on, steps[i], i, Vector2(14, lanes + i * pitch))


func _lane(on: CanvasItem, family: FamilyStep, place: int, at: Vector2) -> void:
	var record: SpeciesRecord = SpeciesBook.record(family.number)
	var light: PackedColorArray = Ramp.of(record.types[0])
	var room: float = (size.x * 0.80 - at.y * Slant.LEAN - 96.0) if is_wide() else size.x - 104.0
	var run: float = arrival(0.15 + place * 0.08, _RUN)
	var before: float = clampf(float(family.before) / family.price, 0.0, 1.0)
	var now: float = lerpf(before, family.share(), run)
	var corner: Vector2 = Slant.to_plane(at)
	Slant.fill(on, Rect2(corner, Vector2(room, 9)), ramp[Ramp.SHADE])
	Slant.fill(on, Rect2(corner, Vector2(roundf(room * now), 9)), light[Ramp.LIGHT])
	Slant.fill(on, Rect2(corner, Vector2(roundf(room * before), 9)), light[Ramp.MID])
	Lettering.write(on, Lettering.TEXT, at + Vector2(2, -3), Say.text("%s, Shiny-Jagd") % record.title if family.is_second else record.title, light[Ramp.LIGHT])
	var is_ready: bool = family.is_new_egg() and now >= 1.0
	var hop: float = absf(sin(age * 7.0 + place)) * 5.0 if is_ready else 0.0
	var head: Vector2 = Slant.to_screen(corner.x + room * now + 4.0, corner.y + 9.0) - Vector2(0, roundf(hop))
	Herd.paint(on, family.number, 0 if is_ready else 3, run < 1.0 and fmod(age * 8.0 + place, 2.0) >= 1.0, head)
	var left: int = maxi(0, family.price - roundi(lerpf(family.before, family.after, run)))
	var words: String = Say.text("BEREIT") if is_ready else Say.text("NOCH %s") % LocalText.count(left)
	Lettering.write_right(on, Lettering.SMALL, Slant.to_screen(corner.x + room + 92.0 - (0.0 if is_wide() else 16.0), corner.y + 8.0), words, ramp[Ramp.GLOW] if is_ready else Ramp.pale(ramp))
