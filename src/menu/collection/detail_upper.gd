class_name DetailUpper
extends SectionUpper
## What matters about one species at a glance: its types, its values, ability and nature, what it turns into, what is strong against it
## and where it comes from. What has no room any more is left out as a whole, the least important first.

const _TITLES: Array[String] = ["KP", "Angriff", "Verteid.", "Sp.-Ang.", "Sp.-Vert.", "Initiative"]
const _FULL: float = 160.0 # only few have more, then the highest one fills the bar
const _BESIDE: float = 48.0 # from the title to its bar
const _LONG: float = 84.0 # of a bar
const _FOR_PICTURE: float = 340.0 # width from which the big picture stands beside the words
const _FOR_FACTS: float = 440.0 # and the facts beside the values
const _ROW: float = 13.0
const _MOST_WAYS: int = 2 # more evolutions than these are only counted

var facts: Array[String] = []
var words: Array[String] = []


## `first`: sentences that matter more than all others.
func _init(profile: Profile, number: int, shiny: bool, first: Array[String] = []) -> void:
	super(profile, number, shiny, Say.text("NR. %d") % SpeciesBook.record(number).national)
	if known.nickname:
		poster.kicker += "  " + known.record().title.to_upper()
	poster.share = SpeciesUpper.way(profile, number)
	if known.state == DexEntry.State.OWNED:
		if known.best_level > 0:
			facts.append(Say.text("Level %d") % known.best_level)
	facts.append(AbilityBook.of(number).title)
	if known.state == DexEntry.State.OWNED:
		facts.append(Say.text("Wesen: %s") % NatureBook.title_of(known.nature))
	words.append_array(first)
	words.append(next_forms(profile, number))
	if first.is_empty(): # else they say how it does there
		words.append(_matchups(PokeType.STRONG, Say.text("Schwach gegen %s.")))
	words.append_array(SpeciesUpper.story(profile, number))
	words.append(_matchups(PokeType.WEAK, Say.text("Resistent gegen %s.")))
	words = words.filter(func(one: String) -> bool: return one != "")


func is_wide() -> bool:
	return size.x >= _FOR_PICTURE


## "Ab Level 16: Glutexo." Who was not met yet has no name.
static func next_forms(profile: Profile, number: int) -> String:
	var ways: Array[EvolutionRecord] = SpeciesBook.record(number).evolutions_with(maxi(profile.open_generation(), SpeciesBook.since(number)))
	if ways.is_empty():
		return Say.text("Keine Entwicklung") + "."
	if ways.size() > _MOST_WAYS:
		return Say.text("%d Entwicklungen") % ways.size() + "."
	var parts: PackedStringArray = []
	for next: EvolutionRecord in ways:
		var need: String = EvolutionThing.new(number, next.into).title()
		if next.level > 0 and not next.regional:
			need = Say.text("Ab Level %d") % next.level
		elif next.kind == EvolutionRecord.Kind.FRIENDSHIP and not next.regional:
			need = Say.text("Freundschaft")
		parts.append("%s: %s." % [need, SpeciesBook.record(next.into).title if profile.entry(next.into).state != DexEntry.State.UNKNOWN else "???"])
	return " ".join(parts)


## The types that do at least so much more, or so much less.
func _matchups(factor: float, sentence: String) -> String:
	var found: PackedStringArray = []
	for type: PokeType.Kind in PokeType.Kind.values():
		var does: float = PokeType.effectiveness(type, known.record().types)
		if does >= factor if factor > 1.0 else does <= factor:
			found.append(PokeType.title(type))
	return sentence % ", ".join(found) if not found.is_empty() else ""


func draw_section(on: CanvasItem) -> void:
	draw_plates(on)
	var from: Vector2 = _plates_at() + Vector2(0, 19.0)
	_draw_values(on, from)
	var line: Vector2 = from + Vector2(0, _ROW * _TITLES.size() + 5.0)
	var are_beside: bool = size.x >= _FOR_FACTS
	if are_beside:
		var at: Vector2 = from + Vector2(_BESIDE + _LONG + 38.0, 0)
		at.y -= (at.x - from.x) * Slant.RISE
		for i: int in facts.size():
			Lettering.write(on, Lettering.TEXT, at.round(), facts[i], ramp[Ramp.GLOW] if i == 0 else Ramp.pale(ramp), Color(0, 0, 0, 0), 1, arrival(0.08 + PACE * i, 0.3))
			at.y += 17.0
	if poster.share >= 0.0:
		draw_bar(on, line + Vector2(0, -8.0), 160.0, poster.share * arrival(0.1, 0.55))
		line.y += 12.0
	for sentence: String in words if are_beside else [", ".join(facts) + "."] + words:
		var all: Array[String] = Lettering.wrap(Lettering.TEXT, sentence, edge(size.y) - line.x)
		if line.y + (all.size() - 1) * 15.0 > size.y - 4.0:
			continue
		for part: String in all:
			Lettering.write(on, Lettering.TEXT, line.round(), part, Ramp.pale(ramp), Color(0, 0, 0, 0), 1, arrival(0.1, 0.3))
			line.y += 15.0


func _draw_values(on: CanvasItem, from: Vector2) -> void:
	var values: PackedInt32Array = ValuesUpper.values_of(known.record())
	var highest: int = Array(values).max()
	var room: float = _LONG if is_wide() else 120.0
	for i: int in values.size():
		var at: Vector2 = from + Vector2(0, i * _ROW)
		var is_best: bool = values[i] == highest
		var shown: float = arrival(0.04 + PACE * i, 0.4)
		var corner: Vector2 = Slant.to_plane(at + Vector2(_BESIDE, -7.0 - _BESIDE * Slant.RISE))
		Lettering.write(on, Lettering.FINE, at, Say.text(_TITLES[i]), ramp[Ramp.GLOW] if is_best else Ramp.pale(ramp))
		Slant.fill(on, Rect2(corner, Vector2(room, 7.0)), ramp[Ramp.SHADE])
		Slant.fill(on, Rect2(corner, Vector2(roundf(room * values[i] / maxf(_FULL, highest) * shown), 7.0)), ramp[Ramp.LIGHT] if is_best else ramp[Ramp.MID])
		Lettering.write(on, Lettering.FINE, Slant.to_screen(corner.x + room + 6.0, corner.y + 7.0).round(), str(values[i]), ramp[Ramp.GLOW] if is_best else Ramp.pale(ramp))
