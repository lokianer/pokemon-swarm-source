class_name RunsUpper
extends NumberUpper
## The best runs of a mode, one below the other.

var runs: Array[BestRun] = []


func _init(profile: Profile, mode: RoundMode.Kind) -> void:
	runs = profile.numbers.best_runs(mode)
	super(profile, holder(profile, mode), Say.text(RoundMode.TITLES[mode]), RoundResult.time_text(runs[0].seconds) if not runs.is_empty() else "0:00")


static func holder(profile: Profile, mode: RoundMode.Kind) -> int:
	var all: Array[BestRun] = profile.numbers.best_runs(mode)
	return all[0].leader if not all.is_empty() and FamilyBook.exists(all[0].leader) else profile.partner()


func draw_section(on: CanvasItem) -> void:
	if runs.is_empty():
		draw_nothing(on, Say.text("Noch keine Runde gespielt."))
		return
	var above: float = top() - 12.0
	var pitch: float = floorf(minf(34.0, (size.y - 4.0 - above) / BestRun.MOST))
	for i: int in runs.size():
		_draw_run(on, runs[i], above + i * pitch, pitch - 3.0, i)


func _draw_run(on: CanvasItem, run: BestRun, y: float, high: float, place: int) -> void:
	var end: float = edge(y + high) + (y + high) * Slant.LEAN + 4.0 - roundf(60.0 * (1.0 - arrival(0.03 + PACE * place, 0.32)))
	Slant.fill(on, Rect2(-200, y, end + 200.0, high), ramp[Ramp.SHADE])
	var left: float = _title_at().x
	var line: float = y + high * 0.5 + 6.0
	Lettering.write(on, Lettering.SMALL, Vector2(left, line - left * Slant.RISE).round(), "%d." % (place + 1), ramp[Ramp.LIGHT])
	if FamilyBook.exists(run.leader) and WalkingSheets.has(SpeciesBook.generation_of(run.leader)):
		Herd.paint(on, run.leader, 0, false, Vector2(left + 36.0, y + high - 2.0 - left * Slant.RISE).round())
	var text: String = LocalText.day(run.at)
	if run.grade > 0:
		text = "%s, %s" % [Say.text(RoundMode.GRADES[run.grade]).capitalize(), text]
	Lettering.write(on, Lettering.TEXT, Vector2(left + 58.0, line - 1.0 - (left + 58.0) * Slant.RISE).round(), text, Ramp.pale(ramp))
	var value_at: float = edge(y + high) - 10.0
	Lettering.write_right(on, Lettering.MEDIUM, Vector2(value_at, line + 1.0 - value_at * Slant.RISE), RoundResult.time_text(run.seconds), ramp[Ramp.GLOW])
