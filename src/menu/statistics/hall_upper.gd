class_name HallUpper
extends NumberUpper
## The hall of fame: who has beaten an Elite Four or won a finale, the newest one first, some at a time.

const EACH: int = 5

var wins: Array[HallEntry] = []

var _all: int = 0


func _init(profile: Profile, part: int) -> void:
	_all = profile.numbers.hall.size()
	var newest: Array[HallEntry] = profile.numbers.hall.duplicate()
	newest.reverse()
	wins = newest.slice(part * EACH, (part + 1) * EACH)
	super(profile, wins[0].leader if not wins.is_empty() else profile.partner(), Say.text("RUHMESHALLE"), LocalText.many(_all, Say.text("SIEG"), Say.text("SIEGE")))


static func parts(profile: Profile) -> int:
	return maxi(1, ceili(float(profile.numbers.hall.size()) / EACH))


func draw_section(on: CanvasItem) -> void:
	if wins.is_empty():
		draw_nothing(on, Say.text("Noch kein Sieg."))
		return
	var above: float = top() - 12.0
	var pitch: float = floorf(minf(38.0, (size.y - 4.0 - above) / EACH))
	for i: int in wins.size():
		_draw_win(on, wins[i], above + i * pitch, pitch - 3.0, i)


## As many of its attacks as fit, none after the Elite Four.
func _moves_of(win: HallEntry, wide: float) -> String:
	var shown: HallEntry = HallEntry.new()
	shown.moves = win.moves.duplicate()
	while not shown.moves.is_empty() and Lettering.width(Lettering.FINE, shown.moves_text()) > wide:
		shown.moves.remove_at(shown.moves.size() - 1)
	return shown.moves_text()


func _draw_win(on: CanvasItem, win: HallEntry, y: float, high: float, place: int) -> void:
	var end: float = edge(y + high) + (y + high) * Slant.LEAN + 4.0 - roundf(60.0 * (1.0 - arrival(0.03 + PACE * place, 0.32)))
	Slant.fill(on, Rect2(-200, y, end + 200.0, high), ramp[Ramp.SHADE])
	var left: float = _title_at().x
	var middle: float = y + high * 0.5 - (left + 32.0) * Slant.RISE
	if WalkingSheets.has(SpeciesBook.generation_of(win.leader)):
		Herd.paint(on, win.leader, 0, false, Vector2(left + 12.0, y + high - 2.0 - left * Slant.RISE).round(), Color(0, 0, 0, 0), win.shiny)
	Lettering.write(on, Lettering.TEXT, Vector2(left + 32.0, middle - 1.0).round(), "%s, %s" % [win.title(), Say.text("Level %d") % win.level], Ramp.pale(ramp))
	var about: String = "%s, %s" % [Say.text("Finale") if win.is_finale() else Say.text("Generation %d") % win.generation, LocalText.day(win.at)]
	var moves: String = _moves_of(win, edge(y + high) - left - 130.0)
	if moves:
		about = Say.text("Finale mit %s") % moves
	if win.grade > 0:
		about = "%s, %s" % [about, Say.text(RoundMode.GRADES[win.grade]).capitalize()]
	Lettering.write(on, Lettering.FINE, Vector2(left + 32.0, middle + 10.0).round(), about, ramp[Ramp.LIGHT])
	var value_at: float = edge(y + high) - 10.0
	Lettering.write_right(on, Lettering.MEDIUM, Vector2(value_at, y + high * 0.5 + 7.0 - value_at * Slant.RISE), RoundResult.time_text(win.seconds), ramp[Ramp.GLOW])
