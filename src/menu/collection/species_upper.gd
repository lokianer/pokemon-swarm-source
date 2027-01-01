class_name SpeciesUpper
extends PosterUpper
## One species on the upper screen: its number, its name, plates with its types, and the sentences a page has for it. Shiny
## ones sparkle, and whoever has not been met yet is only a shape without a name.

const _PLATES: float = 20.0 # height of the row with the plates

static var _gold: PackedColorArray = Ramp.of(PokeType.Kind.ELECTRIC)

var known: DexEntry
var is_shiny: bool
## They are broken into lines as soon as the size of the screen is known.
var sentences: Array[String] = []
## The player wants it next.
var is_pinned: bool = false
## A golden plate beside its types that is more important than all others.
var badge: String = ""
## Where its feet were in the view before, so that it only steps aside. Nothing if it comes in from the side.
var stood_at: Vector2 = Vector2.INF


func _init(profile: Profile, number: int, words: Array[String], shiny: bool) -> void:
	known = profile.entry(number)
	is_shiny = shiny
	sentences = words
	is_pinned = profile.pinned == number and known.state != DexEntry.State.OWNED
	var type: PokeType.Kind = known.record().types[0]
	var show: Poster = Poster.make(type, Say.text("NR. %d") % known.record().national, capitals(known.title()) if is_met() else "???", [], HeroBook.picture(number, shiny))
	if known.nickname:
		show.kicker += "  " + known.record().title.to_upper()
	show.is_secret = not is_met()
	show.flock = Flock.of(type, profile)
	super(show)
	are_words_moving = is_shiny


## What there is to say in general: where it comes from, or how to get it.
static func story(profile: Profile, number: int) -> Array[String]:
	var entry: DexEntry = profile.entry(number)
	if entry.state != DexEntry.State.OWNED:
		return [entry.how]
	var past: String = Say.text("%s gespielt, bis Level %d.") % [LocalText.many(entry.rounds, Say.text("Runde"), Say.text("Runden")), entry.best_level]
	var words: Array[String] = [entry.origin_text() + ".", past if entry.rounds > 0 else Say.text("Noch nicht gespielt.")]
	if entry.stars > 0:
		words.append(Say.text("Prestige: %s.") % LocalText.many(entry.stars, Say.text("Stern"), Say.text("Sterne")))
	if entry.wants_second:
		words.append(Say.text("Nächstes Ei: noch %s besiegen.") % LocalText.count(entry.second_left) if entry.second_left > 0 else Say.text("Nächstes Ei bereit."))
		words.append(Say.text("Shiny-Chance %s.") % LocalText.percent(entry.second_chance))
	return words


## How far the way to it is, for the bar. Negative if there is nothing to be seen yet or it is there.
static func way(profile: Profile, number: int) -> float:
	var entry: DexEntry = profile.entry(number)
	return entry.share() if entry.state != DexEntry.State.OWNED and entry.share() > 0.0 else -1.0


## A name in the letters that the large typeface has. A sign at its end that it does not have is drawn beside it.
static func capitals(title: String) -> String:
	return _in_capitals(title).trim_suffix(sign_of(title))


## The last letter of a name, if the large typeface does not have it, else "".
static func sign_of(title: String) -> String:
	var last: String = _in_capitals(title).right(1)
	return last if last != "" and not Lettering.HUGE.has_char(last.unicode_at(0)) else ""


static func _in_capitals(title: String) -> String:
	return title.replace("ß", "ss").to_upper()


func is_met() -> bool:
	return known.state != DexEntry.State.UNKNOWN


func set_up() -> void:
	poster.lines.clear()
	for sentence: String in sentences:
		poster.lines.append_array(Lettering.wrap(Lettering.TEXT, sentence, _room()))
	super()


## How long a line may be.
func _room() -> float:
	return 200.0 if is_wide() else size.x - 28.0


func hero_way(from: Vector2) -> Vector2:
	return super(from) if not stood_at.is_finite() else (stood_at - feet()) * (1.0 - arrival(0.0, 0.34))


## Where it stands.
func feet() -> Vector2:
	return _feet()


func _first_line() -> Vector2:
	return super() + Vector2(0, _PLATES)


## Left end of the row of plates.
func _plates_at() -> Vector2:
	return super._first_line() + Vector2(0, 2)


func _corner() -> Vector2:
	var corner: Vector2 = super()
	if is_wide(): # as far as the words need it, although the edge leans away from them
		var at: Vector2 = _first_line()
		for line: String in poster.lines:
			corner.x = maxf(corner.x, roundf(Slant.to_plane(at + Vector2(Lettering.width(Lettering.TEXT, line), 0)).x + 14.0))
			at.y += _pitch()
	return corner


func draw_words(on: CanvasItem) -> void:
	super(on)
	_draw_sign(on)
	if is_shiny:
		_draw_sparkles(on)
	draw_plates(on)


## Its types, and the most important other thing about it.
func draw_plates(on: CanvasItem) -> void:
	var at: Vector2 = _plates_at()
	for type: PokeType.Kind in known.record().types:
		at = Plate.paint_type(on, at, type, arrival(0.06, 0.22))
	var shown: float = arrival(0.12, 0.22)
	if known.has_crown and shown > 0.0:
		RankMark.crown(on, (at + Vector2(7, -5)).round())
		at += Vector2(18.0, -18.0 * Slant.RISE)
	if badge:
		Plate.paint(on, at, badge, _gold, shown)
	elif is_shiny:
		Plate.paint(on, at, Say.text("SCHILLERND"), _gold, shown)
	elif known.state == DexEntry.State.EGG_READY:
		Plate.paint(on, at, Say.text("EI BEREIT"), _gold, shown)
	elif is_pinned:
		Plate.paint(on, at, Say.text("ZIEL"), _gold, shown)
	elif not is_met():
		Plate.paint(on, at, Say.text("UNBEKANNT"), Ramp.of(PokeType.Kind.DARK), shown)


func _draw_sparkles(on: CanvasItem) -> void:
	Sparkle.paint(on, Rect2(_feet() + Vector2(-34, -58) * _times(), Vector2(68, 54) * _times()), 7, age + 1.0, 7.0, _gold[Ramp.GLOW])


## The end of a name that the large typeface cannot write, taken from the small one.
func _draw_sign(on: CanvasItem) -> void:
	var last: String = sign_of(known.title()) if is_met() else ""
	if last == "":
		return
	var font: FontFile = _headline_font()
	var times: float = 4.0 if font == Lettering.HUGE else 3.0
	var wide: float = Lettering.width(font, poster.headline)
	var at: Vector2 = Vector2(_title_at().x + wide + 5.0, _headline_line() - floorf(wide * Slant.RISE) - 2.0)
	for way_off: Vector2 in [Vector2(-3, 3), Vector2.ZERO]:
		on.draw_set_transform(at + way_off, 0.0, Vector2(times, times))
		Lettering.TEXT.draw_char(on.get_canvas_item(), Vector2.ZERO, last.unicode_at(0), Lettering.TEXT.fixed_size, ramp[Ramp.MID] if way_off != Vector2.ZERO else ramp[Ramp.GLOW])
	on.draw_set_transform(Vector2.ZERO)
