class_name ColumnsUpper
extends NumberUpper
## The last rounds as leaning columns, as high as the level that was reached. All have the same colour. Whoever led a round
## stands on it, and on the highest one somebody jumps for joy.

const _GROW: float = 0.45

var numbers: PlayerNumbers


func _init(profile: Profile) -> void:
	numbers = profile.numbers
	super(profile, holder(profile), Say.text("HÖCHSTES LEVEL"), str(numbers.highest_level.value) if numbers.rounds > 0 else Say.text("NOCH KEINS"))
	are_words_moving = numbers.rounds > 0


## Who reached the highest level.
static func holder(profile: Profile) -> int:
	var leader: int = profile.numbers.highest_level.leader
	return leader if FamilyBook.exists(leader) else profile.partner()


## There is no room beside so many columns: whoever holds the record is a shape behind them.
func set_up() -> void:
	sheet.herd.form(Herd.Formation.GONE, Rect2())


func edge(_y: float) -> float:
	return size.x - 8.0


func draw_surfaces(on: CanvasItem) -> void:
	Slant.fill(on, Rect2(-300, -300, 1500, 1500), ramp[Ramp.INK])
	Slant.picture(on, poster.hero, Rect2(0, 0, 64, 64), Vector2(size.x - 260.0, size.y - 262.0), [Vector2.ZERO, Vector2(size.x, 0), size, Vector2(0, size.y)], ramp[Ramp.SHADE], 4.0)


func draw_section(on: CanvasItem) -> void:
	var beside: Vector2 = Vector2(_title_at().x + Lettering.width(_headline_font(), poster.headline) + 24.0, _title_at().y + 14.0)
	if numbers.rounds == 0:
		draw_nothing(on, Say.text("Noch keine Runde gespielt."))
		return
	for fact: String in [Say.text("%s gespielt") % LocalText.many(numbers.rounds, Say.text("Runde"), Say.text("Runden")),
			Say.text("Längste Runde %s") % numbers.longest_round.value_text(), Say.text("Meiste Gegner %s") % numbers.most_defeated.value_text()]:
		Lettering.write(on, Lettering.TEXT, beside.round(), fact, Ramp.pale(ramp), Color(0, 0, 0, 0), 1, arrival(0.1, 0.3))
		beside.y += 15.0
	var past: Array[PlayedRound] = numbers.last_rounds if is_wide() else numbers.last_rounds.slice(-8)
	var ground: float = size.y - 3.0
	var tallest: float = minf(140.0, ground - top() - 26.0)
	var pitch: float = floorf(minf(44.0, (size.x - 6.0 - tallest * Slant.LEAN) / past.size())) # the last one leans to the right, too
	var first_at: float = 6.0 + ground * Slant.LEAN
	Slant.fill(on, Rect2(-100, ground, 900, 2), ramp[Ramp.DEEP])
	var highest: int = 1
	for played: PlayedRound in past:
		highest = maxi(highest, played.level)
	for i: int in past.size():
		var high: float = maxf(16.0, tallest * past[i].level / highest) * arrival(0.03 * i, _GROW)
		_draw_column(on, past[i], Rect2(first_at + i * pitch, ground - high, pitch - 8.0, high), past[i].level == highest, i)


func _draw_column(on: CanvasItem, past: PlayedRound, area: Rect2, is_best: bool, place: int) -> void:
	Slant.fill(on, area, ramp[Ramp.MID])
	Slant.fill(on, Rect2(area.end.x - 5.0, area.position.y, 5.0, area.size.y), ramp[Ramp.DEEP])
	Slant.fill(on, Rect2(area.position.x, area.position.y, area.size.x, 2.0), ramp[Ramp.LIGHT])
	if area.size.y > 14.0:
		Lettering.write_centered(on, Lettering.TEXT, Slant.to_screen(area.get_center().x - 2.0, area.position.y + 14.0), str(past.level), ramp[Ramp.GLOW])
	var leader: int = past.leader if FamilyBook.exists(past.leader) else known.number
	if not WalkingSheets.has(SpeciesBook.generation_of(leader)):
		return
	var joy: float = roundf(absf(sin(age * 5.0)) * 12.0) * arrival(0.8, 0.2) if is_best else 0.0
	Herd.paint(on, leader, 0, fposmod(age * 1.6 + place * 0.3, 1.0) > 0.5, Slant.to_screen(area.get_center().x, area.position.y) - Vector2(0, joy))
