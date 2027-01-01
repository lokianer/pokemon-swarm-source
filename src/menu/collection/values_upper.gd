class_name ValuesUpper
extends SectionUpper
## The six values of a species as bars. The highest one stands out.

const _TITLES: Array[String] = ["KP", "Angriff", "Verteidigung", "Sp.-Angriff", "Sp.-Verteid.", "Initiative"]
const _FULL: float = 180.0 # only few have more, then this one fills the bar
const _BESIDE: float = 78.0 # from the title to its bar


func _init(profile: Profile, number: int, shiny: bool) -> void:
	super(profile, number, shiny, Say.text("WERTE"))


static func values_of(record: SpeciesRecord) -> PackedInt32Array:
	return [record.hp, record.attack, record.defense, record.special_attack, record.special_defense, record.speed]


## "Initiative 90"
static func best_of(record: SpeciesRecord) -> String:
	var values: PackedInt32Array = values_of(record)
	var best: int = 0
	for i: int in values.size():
		if values[i] > values[best]:
			best = i
	return "%s %d" % [Say.text(_TITLES[best]), values[best]]


static func total_of(record: SpeciesRecord) -> int:
	var total: int = 0
	for value: int in values_of(record):
		total += value
	return total


func draw_section(on: CanvasItem) -> void:
	var values: PackedInt32Array = values_of(known.record())
	var highest: int = 0
	for value: int in values:
		highest = maxi(highest, value)
	var pitch: float = floorf((size.y - 14.0 - top()) / (values.size() + 0.4))
	var left: float = _title_at().x
	var thick: float = clampf(floorf(pitch * 0.42), 8.0, 13.0)
	var room: float = roundf(edge(top() + values.size() * pitch) - left - _BESIDE - 40.0)
	for i: int in values.size():
		var at: Vector2 = Vector2(left, top() + i * pitch)
		var shown: float = arrival(0.04 + PACE * i, 0.45)
		var is_best: bool = values[i] == highest
		var corner: Vector2 = Slant.to_plane(at + Vector2(_BESIDE, -thick * 0.5 - 4.0 - _BESIDE * Slant.RISE))
		var long: float = roundf(room * values[i] / maxf(_FULL, highest) * shown)
		Lettering.write(on, Lettering.TEXT, at, Say.text(_TITLES[i]), ramp[Ramp.GLOW] if is_best else Ramp.pale(ramp))
		Slant.fill(on, Rect2(corner, Vector2(room, thick)), ramp[Ramp.SHADE])
		Slant.fill(on, Rect2(corner, Vector2(long, thick)), ramp[Ramp.LIGHT] if is_best else ramp[Ramp.MID])
		Slant.fill(on, Rect2(corner, Vector2(long, 2)), ramp[Ramp.GLOW] if is_best else ramp[Ramp.LIGHT])
		Lettering.write(on, Lettering.SMALL, Slant.to_screen(corner.x + room + 8.0, corner.y + thick * 0.5 + 5.0).round(), str(roundi(values[i] * shown)),
				ramp[Ramp.GLOW] if is_best else Ramp.pale(ramp))
	Lettering.write(on, Lettering.TEXT, Vector2(left, top() + values.size() * pitch), Say.text("Summe %d") % known.record().total(), ramp[Ramp.LIGHT])
