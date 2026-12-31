class_name FieldLetters
extends Control
## The lettering over the battlefield, on the slanted plane of the menus: the arena where a stage begins, short news on a
## strip that sweeps across the screen, and the boss in the upper left corner with its health along the edge.

const NEWS: FontFile = Lettering.SMALL

const _SIDE: float = 12.0 # empty pixels beside a line
const _BEYOND: float = 80.0 # surfaces reach that far over the edges
const _SWEEP: float = 0.2 # seconds until a strip has crossed the screen
const _STAY: float = 2.2
const _LEAVE: float = 0.14
const _LINE: float = 15.0
const _CORNER: float = 41.0 # height of the boss' corner at the left edge
const _NAME: float = 28.0 # base line
const _BAR: float = 32.0
const _GLIDE: float = 0.9 # share of the full health per second
const _GOLD: Color = Color("f2ce55")

## The light of the news: that of the leader's type.
var ramp: PackedColorArray = Ramp.of(PokeType.Kind.NORMAL)

## Pixels at the left edge that belong to somebody else.
var taken: float = 0.0

var _title: String = ""
var _hint: String = ""
var _title_ramp: PackedColorArray = ramp
var _title_age: float = 0.0
var _news: Array[String] = []
var _news_age: float = 0.0
var _count: String = ""
var _boss: String = ""
var _is_legend: bool = false
var _boss_ramp: PackedColorArray = ramp
var _share: float = 1.0
var _shown: float = 1.0
var _boss_in: float = 0.0 # how far its corner has come in
var _boss_goal: float = 0.0


## The typeface of the menus has only capitals.
static func capitals(text: String) -> String:
	return text.replace("ß", "ss").replace(" …", " ...").to_upper()


static func title_font(title: String, wide: float) -> FontFile:
	return Lettering.LARGE if Lettering.width(Lettering.LARGE, capitals(title)) <= wide - 2.0 * _SIDE else Lettering.MEDIUM


static func lines_for(text: String, wide: float) -> Array[String]:
	return Lettering.wrap(NEWS, capitals(text), wide - 2.0 * _SIDE)


static func boss_fits(title: String, is_legend: bool, wide: float) -> bool:
	var font: FontFile = _boss_font(title, is_legend)
	var end: float = 10.0 + Lettering.width(font, capitals(title))
	return end <= wide - _SIDE and _NAME - end * Slant.RISE - Lettering.CAPITAL[font] >= 0.0 and not Lettering.has_gaps(font, capitals(title))


## Long names rise out of the screen in large letters, and two at once need the smallest ones.
static func _boss_font(title: String, _legend: bool) -> FontFile:
	var end: float = 10.0 + Lettering.width(Lettering.MEDIUM, capitals(title))
	if _NAME - end * Slant.RISE - Lettering.CAPITAL[Lettering.MEDIUM] >= 1.0:
		return Lettering.MEDIUM
	end = 10.0 + Lettering.width(Lettering.SMALL, capitals(title))
	return Lettering.SMALL if _NAME - end * Slant.RISE - Lettering.CAPITAL[Lettering.SMALL] >= 0.0 else Lettering.FINE


static func boss_title(record: SpeciesRecord, partner: SpeciesRecord = null) -> String:
	return capitals("%s & %s" % [record.title, partner.title] if partner else record.title)


func show_title(title: String, hint: String, type: PokeType.Kind) -> void:
	_title = capitals(title)
	_hint = capitals(hint)
	_title_ramp = Ramp.of(type)
	_title_age = 0.0
	_news = []


func hide_title() -> void:
	_title = ""
	queue_redraw()


func show_news(text: String) -> void:
	_news = lines_for(text, size.x)
	_news_age = 0.0


## Stands at the upper edge until it is empty.
func show_count(text: String) -> void:
	_count = capitals(text)
	queue_redraw()


## `partner` is there only as long as two of them fight. Whoever is left stands there alone.
func show_boss(record: SpeciesRecord, is_legend: bool, share: float, partner: SpeciesRecord = null) -> void:
	_boss = boss_title(record, partner)
	_is_legend = is_legend
	_boss_ramp = Ramp.of(record.types[0])
	if _boss_goal == 0.0:
		_boss_goal = 1.0
		_shown = share
	_share = share


func hide_boss() -> void:
	_boss_goal = 0.0


## The health that the bar shows at the moment.
func shown_share() -> float:
	return _shown


func _process(delta: float) -> void:
	_title_age += delta
	_news_age += delta
	if not _news.is_empty() and _news_age > _STAY:
		_news = []
		queue_redraw()
	_shown = move_toward(_shown, _share, delta * _GLIDE)
	_boss_in = move_toward(_boss_in, _boss_goal, delta / _SWEEP)
	if _title or not _news.is_empty() or _boss_in > 0.0:
		queue_redraw()


func _draw() -> void:
	if _boss_in > 0.0:
		_draw_boss()
	if _count:
		_draw_count()
	if not _news.is_empty():
		var leaving: float = clampf((_STAY - _news_age) / _LEAVE, 0.0, 1.0)
		_draw_strip(size.y * 0.2, _news.size() * _LINE + 9.0, _news_age, leaving, ramp)
		if _news_age > _SWEEP * 0.5 and leaving >= 1.0:
			for i: int in _news.size():
				var down: float = (i - (_news.size() - 1) * 0.5) * _LINE + 5.0
				Lettering.write_centered(self, NEWS, Vector2(size.x * 0.5, size.y * 0.2 + down), _news[i], ramp[Ramp.GLOW], ramp[Ramp.INK])
	if _title:
		var font: FontFile = title_font(_title, size.x)
		_draw_strip(size.y * 0.27, 46.0, _title_age, 1.0, _title_ramp)
		if _title_age > _SWEEP * 0.5:
			Lettering.write_centered(self, font, Vector2(size.x * 0.5, size.y * 0.27 + Lettering.CAPITAL[font] * 0.5), _title, _title_ramp[Ramp.GLOW], _title_ramp[Ramp.MID], 2)
		if _hint and _title_age > _SWEEP * 2.0:
			var light: Color = _title_ramp[Ramp.LIGHT].lerp(_title_ramp[Ramp.GLOW], 0.5 + 0.5 * sin(_title_age * 3.0))
			_draw_strip(size.y * 0.76, 20.0, _title_age - _SWEEP * 2.0, 1.0, _title_ramp)
			Lettering.write_centered(self, NEWS, Vector2(size.x * 0.5, size.y * 0.76 + 5.0), _hint, light, _title_ramp[Ramp.INK])


## A dark strip over the whole width whose middle is at this height of the screen.
func _draw_strip(y: float, high: float, age: float, open: float, light: PackedColorArray) -> void:
	var middle: float = y + size.x * 0.5 * Slant.RISE
	var wide: float = (size.x + size.y * Slant.LEAN + 2.0 * _BEYOND) * clampf(age / _SWEEP, 0.0, 1.0)
	var half: float = high * 0.5 * open
	Slant.fill(self, Rect2(-_BEYOND, middle - half, wide, 2.0 * half), Color(light[Ramp.INK], 0.8))
	for edge: float in [middle - half - 2.0, middle + half]:
		Slant.fill(self, Rect2(-_BEYOND, edge, wide, 2.0), light[Ramp.MID])


## In the middle, between the leader's corner and the buttons. Below the health of a boss if there is one.
func _draw_count() -> void:
	var down: float = roundf(_boss_in * (_CORNER - 4.0))
	var half: float = Lettering.width(NEWS, _count) * 0.5 + 10.0
	var middle: Vector2 = Slant.to_plane(Vector2(size.x * 0.5, 13.0 + down))
	Slant.fill(self, Rect2(middle.x - half, middle.y - 9.0, 2.0 * half, 18.0), Color(ramp[Ramp.INK], 0.8))
	Lettering.write_centered(self, NEWS, Vector2(size.x * 0.5, 18.0 + down), _count, ramp[Ramp.GLOW], ramp[Ramp.INK])


func _draw_boss() -> void:
	var aside: float = taken * Slant.RISE # everything rises to the right, so further right it has to begin lower
	var up: float = aside - (_CORNER + 8.0 + aside) * pow(1.0 - _boss_in, 2.0)
	var wide: float = size.x + 2.0 * _BEYOND
	Slant.fill(self, Rect2(-_BEYOND, up - _BEYOND - aside, wide, _BEYOND + _CORNER + aside), Color(_boss_ramp[Ramp.INK], 0.86))
	Slant.fill(self, Rect2(-_BEYOND, up + _CORNER, wide, 2.0), _boss_ramp[Ramp.MID])
	if _is_legend:
		Slant.fill(self, Rect2(-_BEYOND, up + _CORNER + 4.0, wide, 1.0), _GOLD)
	Lettering.write(self, _boss_font(_boss, _is_legend), Vector2(taken + 10.0, up + _NAME - 1.0 - aside).floor(), _boss, _GOLD if _is_legend else _boss_ramp[Ramp.GLOW], _boss_ramp[Ramp.MID])
	var from: float = Slant.to_plane(Vector2(taken + 8.0, up + _BAR - aside)).x
	var end: float = Slant.to_plane(Vector2(minf(size.x - 10.0, taken + (_BAR - 3.0) / Slant.RISE), up + _BAR - aside)).x
	Slant.fill(self, Rect2(from, up + _BAR, end - from, 6.0), _boss_ramp[Ramp.DEEP])
	var filled: Rect2 = Rect2(from, up + _BAR, roundf((end - from) * _shown), 6.0)
	Slant.fill(self, filled, Palette.health(_shown).darkened(0.1))
	Slant.fill(self, Rect2(filled.position + Vector2(0, 1), Vector2(filled.size.x, 2.0)), Palette.health(_shown).lightened(0.3))
