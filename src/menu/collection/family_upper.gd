class_name FamilyUpper
extends SectionUpper
## A species with everybody of its family that the open generations know. Who is missing is a shape and says what it needs.

const _LINE: float = 13.0


## One of them and what is still to be done.
class Member:
	extends RefCounted
	var number: int
	var is_owned: bool
	var is_met: bool
	var is_shiny: bool
	## "Ab Level 16", or how far it got if it is there.
	var word: String

	func title() -> String:
		return SpeciesBook.record(number).title if is_met else "???"


var members: Array[Member] = []


func _init(profile: Profile, number: int, shiny: bool) -> void:
	super(profile, number, shiny, Say.text("FAMILIE"))
	members = of(profile, number)
	for one: Member in members:
		if one.number == number:
			one.is_shiny = shiny


## Stage by stage.
static func of(profile: Profile, number: int) -> Array[Member]:
	var book: FamilyBook = FamilyBook.of(maxi(profile.open_generation(), SpeciesBook.since(number)))
	var numbers: Array[int] = []
	numbers.assign(book.members(book.first_stage(number)))
	numbers.sort_custom(func(a: int, b: int) -> bool: return Vector2i(SpeciesBook.record(a).stage, a) < Vector2i(SpeciesBook.record(b).stage, b))
	var found: Array[Member] = []
	for other: int in numbers:
		var entry: DexEntry = profile.entry(other)
		var one: Member = Member.new()
		one.number = other
		one.is_owned = entry.state == DexEntry.State.OWNED
		one.is_met = entry.state != DexEntry.State.UNKNOWN
		one.is_shiny = entry.shiny
		one.word = _need(profile, entry, book) if not one.is_owned else Say.text("Level %d") % entry.best_level if entry.best_level > 0 else Say.text("Vorhanden")
		found.append(one)
	return found


static func owned_in(all: Array[Member]) -> int:
	return all.filter(func(one: Member) -> bool: return one.is_owned).size()


## What is missing until it joins, in few words.
static func _need(profile: Profile, entry: DexEntry, book: FamilyBook) -> String:
	var thing: EvolutionThing = EvolutionThing.new(entry.record().evolves_from, entry.number)
	match book.way_to(entry.number):
		FamilyBook.Way.EGG:
			return Say.text("Ei bereit") if entry.state == DexEntry.State.EGG_READY else Say.text("Noch %s") % LocalText.count(entry.price - entry.defeated)
		FamilyBook.Way.LEVEL:
			return Say.text("Ab Level %d") % thing.evolution().level
		FamilyBook.Way.FRIENDSHIP:
			var left: int = GrowthRules.values().rounds_to_evolve(profile.entry(thing.from).rounds)
			return Say.text("Freundschaft") if left == 0 or not profile.is_owned(thing.from) else Say.text("Noch %s") % LocalText.many(left, Say.text("Runde"), Say.text("Runden"))
		FamilyBook.Way.THING:
			for waiting: EvolutionThing in profile.bag():
				if waiting.into == entry.number:
					return Say.text("Im Beutel")
			return thing.title()
		FamilyBook.Way.LEGEND:
			return Say.text("Als Boss")
	return ""


func draw_section(on: CanvasItem) -> void:
	if members.size() > 4:
		_draw_cells(on)
	elif is_wide() or members.size() == 4 and is_small():
		_draw_windows(on)
	else:
		_draw_bands(on)


## Beside each other, with room for the big pictures.
func _draw_windows(on: CanvasItem) -> void:
	var above: float = top() - 12.0
	var foot: float = size.y - 34.0
	var pitch: float = roundf(minf(124.0, (edge(foot) + 4.0) / members.size()))
	var skew: float = roundf(foot * Slant.LEAN) # all are equally wide at their feet
	for i: int in members.size():
		var shown: float = arrival(0.03 + PACE * i, 0.32)
		var place: Rect2 = Rect2(i * pitch + skew + 3.0, above, pitch - 6.0, foot - above)
		_draw_window(on, members[i], _to_the_edge(place, i == 0), 2.0 if pitch >= 75.0 else 1.0, roundf(40.0 * (1.0 - shown)))
		var next: float = Slant.to_screen(place.end.x + 6.0, foot + 28.0).x
		var words: Vector2 = _below(place, 15.0, 14.0)
		_draw_member_words(on, members[i], words, next - words.x, false)
	if members.size() == 1:
		for i: int in 2:
			Lettering.write(on, Lettering.TEXT, Slant.to_screen(pitch + skew + 16.0, (above + foot) * 0.5 + i * 15.0).round(),
					[Say.text("Entwickelt sich"), Say.text("nicht weiter.")][i], Ramp.pale(ramp), Color(0, 0, 0, 0), 1, arrival(0.1, 0.3))


## One below the other, as long as the screen is wide.
func _draw_bands(on: CanvasItem) -> void:
	var above: float = top() - 12.0
	var pitch: float = floorf(minf(74.0, (size.y - 6.0 - above) / members.size()))
	var times: float = 2.0 if pitch >= 56.0 else 1.0
	for i: int in members.size():
		var one: Member = members[i]
		var place: Rect2 = Rect2(-200, above + i * pitch, 1000, pitch - 5.0)
		_draw_ground(on, one, place)
		var x: float = size.x - 70.0 + roundf(50.0 * (1.0 - arrival(0.03 + PACE * i, 0.32)))
		_draw_picture(on, one, x, place.position.y - x * Slant.RISE, place.size.y, Slant.quad(place), times)
		_draw_member_words(on, one, Vector2(12.0, place.position.y + place.size.y * 0.5 + 2.0).round(), size.x * 0.5, one.is_owned)
	if members.size() == 1:
		Lettering.write(on, Lettering.TEXT, Vector2(12.0, above + pitch + 14.0), Say.text("Entwickelt sich nicht weiter."), Ramp.pale(ramp), Color(0, 0, 0, 0), 1, arrival(0.1, 0.3))


## The few very large families in several rows.
func _draw_cells(on: CanvasItem) -> void:
	var columns: int = 5 if is_wide() or (is_small() and members.size() > 6) else 3
	var above: float = top() - 12.0
	var lines: int = ceili(float(members.size()) / columns)
	var high: float = floorf(minf(86.0, (size.y - 4.0 - above) / lines))
	var skew: float = roundf((above + high * lines) * Slant.LEAN)
	var lost: float = 0.0 if is_wide() else (lines - 1) * high * Slant.LEAN # the upper rows stand further to the right
	var pitch: float = floorf((edge(above + high * lines) + 4.0 - lost) / columns)
	for i: int in members.size():
		var one: Member = members[i]
		var place: Rect2 = Rect2(i % columns * pitch + skew + 2.0, above + floorf(float(i) / columns) * high, pitch - 4.0, high - 27.0)
		_draw_window(on, one, _to_the_edge(place, i % columns == 0), 1.0, roundf(24.0 * (1.0 - arrival(0.02 + 0.03 * i, 0.3))))
		var words: Vector2 = _below(place, 11.0, 8.0)
		Lettering.write(on, Lettering.FINE, words, one.title(), ramp[Ramp.GLOW] if one.number == known.number else Ramp.pale(ramp))
		Lettering.write(on, Lettering.FINE, words + Vector2(0, 10), one.word, _light(one)[Ramp.LIGHT])


## The first one in a row goes on beyond the edge of the screen.
func _to_the_edge(place: Rect2, is_first: bool) -> Rect2:
	return place.grow_individual(200, 0, 0, 0) if is_first else place


## Where the words below a window begin: at its left edge, but not outside of the screen.
func _below(place: Rect2, deep: float, least: float) -> Vector2:
	var at: Vector2 = Slant.to_screen(place.position.x + 4.0, place.end.y + deep)
	return at.round() if at.x > least else Vector2(least, place.end.y + deep - least * Slant.RISE).round()


func _light(one: Member) -> PackedColorArray:
	return Ramp.of(SpeciesBook.record(one.number).types[0])


## In the light of its type, dark for those who are missing, with a bright edge for the one this page is about.
func _draw_ground(on: CanvasItem, one: Member, place: Rect2) -> void:
	var light: PackedColorArray = _light(one)
	var is_here: bool = one.number == known.number
	Slant.fill(on, place, light[Ramp.MID] if one.is_owned else light[Ramp.DEEP].lerp(light[Ramp.SHADE], 0.35))
	Slant.fill(on, Rect2(place.position.x, place.end.y, place.size.x, 3.0 if is_here else 1.0), light[Ramp.GLOW] if is_here else light[Ramp.LIGHT])


## A window and whoever stands in it, in the middle of what can be seen.
func _draw_window(on: CanvasItem, one: Member, place: Rect2, times: float, way_off: float) -> void:
	place.position.x += way_off
	_draw_ground(on, one, place)
	var body: Rect2 = HeroBook.picture(one.number, one.is_shiny).body
	var middle: float = place.end.y - 22.0 - body.size.y * times * 0.5 # about its height on the screen
	var left: float = maxf(0.0, place.position.x - middle * Slant.LEAN)
	var x: float = roundf((left + place.end.x - middle * Slant.LEAN) * 0.5)
	_draw_picture(on, one, x, place.position.y - x * Slant.RISE, place.size.y, Slant.quad(place), times)


## Stands at the lower edge of a window that begins at `y` and is `high`. Is it too large for that, one sees its head.
func _draw_picture(on: CanvasItem, one: Member, x: float, y: float, high: float, window: PackedVector2Array, times: float) -> void:
	var picture: HeroPicture = HeroBook.picture(one.number, one.is_shiny)
	var below: float = maxf(4.0, high - 6.0 - picture.body.size.y * times)
	Slant.picture(on, picture, Rect2(0, 0, 64, 64), Vector2(x, y + below) - Vector2(picture.body.get_center().x, picture.body.position.y) * times, window, _cover(one), times)


func _cover(one: Member) -> Color:
	return Color(0, 0, 0, 0) if one.is_owned else Color(_light(one)[Ramp.INK], 0.55 if one.is_met else 1.0)


## `is_on_light`: they do not lie below the window but on it.
func _draw_member_words(on: CanvasItem, one: Member, at: Vector2, room: float, is_on_light: bool) -> void:
	var title: String = SpeciesUpper.capitals(one.title())
	var bright: Color = ramp[Ramp.GLOW] if one.number == known.number or is_on_light else Ramp.pale(ramp)
	if Lettering.width(Lettering.SMALL, title) < room - 6.0:
		Lettering.write(on, Lettering.SMALL, at, title, bright)
	else:
		Lettering.write(on, Lettering.TEXT, at, one.title(), bright)
	var font: FontFile = Lettering.TEXT if Lettering.width(Lettering.TEXT, one.word) < room - 10.0 else Lettering.FINE
	Lettering.write(on, font, at + Vector2(0, _LINE), one.word, bright if is_on_light else _light(one)[Ramp.LIGHT] if not one.is_owned else ramp[Ramp.LIGHT])
