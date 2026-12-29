class_name HistoryUpper
extends NumberUpper
## How the damage of a round has grown, and after which card it grew most.

const _GOLD: Color = Color("f2ce55")

var result: RoundResult


func _init(profile: Profile, of: RoundResult) -> void:
	result = of
	super(profile, of.leader_stages[-1] if not of.leader_stages.is_empty() else 0, Say.text("SCHADEN PRO SEKUNDE"), Say.text("BIS %s") % LocalText.count(roundi(_most())))


## Too short to show anything.
static func has_enough(of: RoundResult) -> bool:
	return of != null and of.history.size() >= 4


func _most() -> float:
	var most: float = 1.0
	for i: int in result.history.size():
		most = maxf(most, result.pace_at(i))
	return most


func draw_section(on: CanvasItem) -> void:
	var best: int = result.best_card()
	var left: float = _title_at().x
	var above: float = top()
	var bottom: float = size.y - (34.0 if best >= 0 else 20.0)
	var right: float = edge(bottom) - 6.0
	var count: int = result.history.size()
	var most: float = _most()
	var line: PackedVector2Array = []
	for i: int in count:
		var x: float = lerpf(left, right, float(i) / (count - 1))
		line.append(Vector2(x, bottom - x * Slant.RISE - (bottom - above) * result.pace_at(i) / most * arrival(0.05, 0.5)))
	for i: int in count - 1: # one piece after the other, so that it is never a crossed shape
		on.draw_colored_polygon([Vector2(line[i].x, bottom + 1.0 - line[i].x * Slant.RISE), line[i], line[i + 1],
				Vector2(line[i + 1].x, bottom + 1.0 - line[i + 1].x * Slant.RISE)], ramp[Ramp.SHADE])
	on.draw_polyline(line, ramp[Ramp.LIGHT], 2.0)
	Lettering.write(on, Lettering.FINE, Vector2(left, bottom + 11.0 - left * Slant.RISE).round(), "0:00", ramp[Ramp.LIGHT])
	Lettering.write_right(on, Lettering.FINE, Vector2(right, bottom + 11.0 - right * Slant.RISE).round(), RoundResult.time_text(count * RoundResult.STEP), ramp[Ramp.LIGHT])
	if best < 0 or not SpeciesBook.has_move(result.cards[best][1] as String):
		return
	var place: int = mini(result.cards[best][0] as int, count - 1)
	var foot: Vector2 = Vector2(line[place].x, bottom - line[place].x * Slant.RISE)
	on.draw_line(foot, line[place], _GOLD, 1.0)
	on.draw_circle(line[place], 3.0, _GOLD)
	var words: String = Say.text("Beste Karte: %s (%s)") % [SpeciesBook.move(result.cards[best][1] as String).title, RoundResult.time_text(place * RoundResult.STEP)]
	Lettering.write(on, Lettering.TEXT, Vector2(left, size.y - 8.0 - left * Slant.RISE).round(), words, _GOLD)
