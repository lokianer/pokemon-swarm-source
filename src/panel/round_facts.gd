class_name RoundFacts
extends PanelLayer
## What stays true for a while in a round: the families on the ground under the feet, the boss and the time until it comes,
## the wave, the nest. It is looked at for half a second, so it says little and in the same place every time.

const _STEP: float = 0.3 # seconds between two walking pictures
const _GOLD: Color = Color("f2ce55")
const _FRAME: float = 64.0

var families: Array[int] = []
## 0 when it is there, below zero when nobody knows.
var boss_seconds: int = -1
var boss: int = 0
var is_legend: bool = false
## Below zero as long as it is not there.
var boss_share: float = -1.0
var is_boss_gone: bool = false
var wave: int = 0
var waves: int = 0
var seconds: int = 0
var defeated: int = 0
## Levels in the nest, and how many make a mark. 0 for none.
var nest: int = 0
var nest_mark: int = 0
var hint: String = ""
## The table of the attacks lies below: wave, time and score share one line.
var is_low: bool = false

var _seconds: Array[int] = [] # families whose second egg is counted
var _counts: Dictionary[int, Vector2i] = {} # defeated and price of each family that still has something to win
var _time: float = 0.0
var _is_second: bool = false
var _shown_boss: float = 1.0


static func family_text(count: int, price: int) -> String:
	if price <= 0:
		return Say.text("gefangen")
	return Say.text("noch %s") % LocalText.count(price - count) if count < price else Say.text("Ei bereit")


func show_stage(stage: StageSetup) -> void:
	families = []
	_counts = {}
	for number: int in stage.prices:
		_counts[number] = Vector2i(stage.defeated.get(number, 0), stage.prices[number])
	_seconds = stage.seconds
	boss = stage.boss
	is_legend = stage.boss_is_legend
	boss_share = -1.0
	boss_seconds = -1
	is_boss_gone = false
	if stage.is_finale: # there are no waves
		wave = 0
	_shown_boss = 1.0
	queue_redraw()


func show_family(number: int, count: int, price: int) -> void:
	_counts[number] = Vector2i(count, price)
	queue_redraw()


func _process(delta: float) -> void:
	if not is_visible_in_tree():
		return
	_time += delta
	var second: bool = fmod(_time, 2.0 * _STEP) >= _STEP
	if second != _is_second or not is_equal_approx(_shown_boss, maxf(0.0, boss_share)):
		_is_second = second
		_shown_boss = move_toward(_shown_boss, maxf(0.0, boss_share), delta * 0.9)
		queue_redraw()


func _draw() -> void:
	Slant.fill(self, Rect2(plan.families.position - Vector2(0, PanelPlan.GAP), Vector2(plan.families.size.x, PanelPlan.GAP)), ramp[Ramp.DEEP])
	Slant.fill(self, plan.families, ramp[Ramp.SHADE].lerp(ramp[Ramp.INK], 0.4))
	for i: int in families.size() if hint.is_empty() else 0:
		_draw_family(i, families[i])
	_draw_nest()
	_draw_boss()
	_draw_numbers()
	if hint:
		var under: float = plan.families.position.y + 20.0 - plan.size.x * 0.5 * Slant.RISE
		Lettering.write_centered(self, Lettering.TEXT, Vector2(plan.size.x * 0.5, under).floor(), hint, ramp[Ramp.LIGHT])


func _draw_family(i: int, number: int) -> void:
	var wide: float = plan.size.x / 3.0
	var x: float = wide * i
	var v: float = plan.families.position.y
	var count: Vector2i = _counts.get(number, Vector2i.ZERO)
	var is_paid: bool = count.y > 0 and count.x >= count.y
	var feet: Vector2 = Vector2(x + 17.0, v + 27.0 - (x + 17.0) * Slant.RISE)
	Herd.paint(self, number, 0, _is_second, feet.floor())
	if number in _seconds: # it can hatch shiny
		Sparkle.paint(self, Rect2(feet + Vector2(-13, -22), Vector2(26, 20)), 3, _time, 3.0, _GOLD)
	var u: float = plan.column(x + 34.0, v + 16.0)
	var color: Color = _GOLD if is_paid else ramp[Ramp.LIGHT] if count.y > 0 else Ramp.pale(ramp).lerp(ramp[Ramp.INK], 0.35)
	Lettering.write(self, Lettering.FINE if plan.size.x < 300.0 else Lettering.TEXT, Slant.to_screen(u, v + 16.0).floor(), family_text(count.x, count.y), color)
	var bar: Rect2 = Rect2(u, v + 21.0, wide - 42.0, 4.0)
	Slant.fill(self, bar, ramp[Ramp.DEEP])
	Slant.fill(self, Rect2(bar.position, Vector2(roundf(bar.size.x * (clampf(float(count.x) / count.y, 0.0, 1.0) if count.y > 0 else 1.0)), 4.0)), color if count.y > 0 else ramp[Ramp.MID])


## Only a shape until it comes.
func _draw_boss() -> void:
	if boss <= 0:
		return
	var area: Rect2 = plan.boss
	var outline: PackedVector2Array = Slant.quad(area)
	var is_there: bool = boss_share >= 0.0
	Slant.fill(self, Rect2(area.position.x - 6.0, area.position.y, 3.0, area.size.y), ramp[Ramp.DEEP])
	Slant.fill(self, area, ramp[Ramp.MID] if is_there else ramp[Ramp.SHADE])
	var picture: HeroPicture = HeroBook.picture(boss)
	var middle: Vector2 = plan.middle_of(area)
	var at: Vector2 = Vector2(middle.x + 8.0, middle.y + minf(area.size.y * 0.5, 30.0)) - Vector2(picture.body.get_center().x, picture.body.end.y)
	Slant.picture(self, picture, Rect2(0, 0, _FRAME, _FRAME), at, outline, Color(0, 0, 0, 0) if is_there else ramp[Ramp.DEEP])
	var word: Vector2 = Slant.to_screen(area.position.x + 6.0, area.end.y - 5.0).floor()
	if is_there:
		var bar: Rect2 = Rect2(area.position.x + 5.0, area.end.y - 9.0, plan.right(area.end.y) - area.position.x - 12.0, 5.0)
		Slant.fill(self, bar.grow(1.0), ramp[Ramp.INK])
		Slant.fill(self, Rect2(bar.position, Vector2(roundf(bar.size.x * _shown_boss), bar.size.y)), Palette.health(_shown_boss))
	elif is_boss_gone:
		Lettering.write(self, Lettering.SMALL, word, Say.text("WEG"), ramp[Ramp.LIGHT], ramp[Ramp.INK])
	elif boss_seconds >= 0:
		Lettering.write(self, Lettering.MEDIUM, word, Lettering.minutes(boss_seconds), ramp[Ramp.GLOW] if boss_seconds > 20 else _GOLD, ramp[Ramp.INK])


func _draw_numbers() -> void:
	var pale: Color = Ramp.pale(ramp)
	var quiet: Color = pale.lerp(ramp[Ramp.INK], 0.25)
	if is_low:
		_draw_one_line(quiet)
		return
	var v: float = plan.play.position.y + 18.0
	if waves > 0:
		Lettering.write(self, Lettering.SMALL, _left(v), Say.text("WELLE %d/%d") % [wave, waves] if wave > 0 else Say.text("BOSS"), ramp[Ramp.LIGHT])
	var font: FontFile = Lettering.FINE if plan.is_narrow() else Lettering.TEXT
	Lettering.write(self, font, _left(v + 15.0), Lettering.minutes(seconds), quiet)
	Lettering.write(self, font, _left(v + 28.0), Say.text("%s besiegt") % LocalText.count(defeated), quiet)


func _draw_one_line(quiet: Color) -> void:
	var v: float = plan.play.position.y + 14.0
	var at: Vector2 = _left(v)
	if waves > 0:
		at.x = Lettering.write(self, Lettering.SMALL, at, Say.text("WELLE %d/%d") % [wave, waves] if wave > 0 else Say.text("BOSS"), ramp[Ramp.LIGHT]) + 8.0
	for text: String in [Lettering.minutes(seconds), Say.text("%s besiegt") % LocalText.count(defeated)]:
		at.y = floorf(v - at.x * Slant.RISE)
		at.x = Lettering.write(self, Lettering.FINE, at, text, quiet) + 8.0


## The screen ends level, so there is room below the families on the right.
func _draw_nest() -> void:
	if nest_mark <= 0 or hint:
		return
	var from: float = plan.size.x * 0.46
	var v: float = plan.size.y + from * Slant.RISE - 5.0
	var text: String = Say.text("Nest %d/%d") % [nest, nest_mark]
	var x: float = Lettering.write(self, Lettering.FINE, Vector2(from, v - from * Slant.RISE).floor(), text, Ramp.pale(ramp)) + 6.0
	var u: float = plan.column(x, v - 5.0)
	var bar: Rect2 = Rect2(u, v - 5.0, plan.right(v - 5.0) - 10.0 - u, 4.0)
	Slant.fill(self, bar, ramp[Ramp.DEEP])
	Slant.fill(self, Rect2(bar.position, Vector2(roundf(bar.size.x * nest / nest_mark), bar.size.y)), Ramp.pale(ramp))


func _left(v: float) -> Vector2:
	return Slant.to_screen(plan.column(8.0, v), v).floor()
