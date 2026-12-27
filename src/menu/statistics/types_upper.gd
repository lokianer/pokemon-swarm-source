class_name TypesUpper
extends NumberUpper
## How many of every type were defeated, the most first. Every bar has the light of its type and says its name.

const _COLUMNS: int = 2

var amounts: Dictionary[PokeType.Kind, int] = {}
var order: Array[PokeType.Kind] = []


func _init(profile: Profile) -> void:
	amounts = profile.numbers.defeated_by_type
	order = sorted(profile.numbers)
	super(profile, _best_of(profile, order[0]), Say.text("BESIEGT NACH TYP"), PokeType.title(order[0]).to_upper() if amounts.size() > 0 else Say.text("NOCH KEINER"))
	if amounts.size() > 0: # its light, although somebody with two types may stand in it
		kind = order[0]


## All of them, those that nobody met at the end.
static func sorted(numbers: PlayerNumbers) -> Array[PokeType.Kind]:
	var all: Array[PokeType.Kind] = []
	all.assign(PokeType.Kind.values())
	all.sort_custom(func(a: PokeType.Kind, b: PokeType.Kind) -> bool:
		var more: int = numbers.defeated_by_type.get(a, 0) - numbers.defeated_by_type.get(b, 0)
		return more > 0 if more != 0 else a < b)
	return all


## Who of this type was defeated most, else whoever led last.
static func _best_of(profile: Profile, type: PokeType.Kind) -> int:
	for foe: DexEntry in profile.most_defeated(SpeciesBook.count()):
		if type in foe.record().types:
			return foe.number
	return profile.partner()


func draw_section(on: CanvasItem) -> void:
	var lines: int = ceili(float(order.size()) / _COLUMNS)
	var pitch: float = floorf((size.y - 12.0 - top()) / (lines - 0.6))
	var half: float = floorf((edge(top() + (lines - 1) * pitch) - _title_at().x + 6.0) / _COLUMNS)
	for i: int in order.size():
		var column: int = floori(float(i) / lines)
		_draw_type(on, order[i], Vector2(_title_at().x + column * half, top() + (i % lines) * pitch - column * half * Slant.RISE), half - 8.0, i)


func _draw_type(on: CanvasItem, type: PokeType.Kind, at: Vector2, room: float, place: int) -> void:
	var light: PackedColorArray = Ramp.of(type)
	var amount: int = amounts.get(type, 0)
	var share: float = arrival(0.02 * place, 0.5)
	Lettering.write(on, Lettering.TEXT if is_wide() else Lettering.FINE, at.round(), PokeType.title(type), Ramp.pale(ramp) if amount > 0 else ramp[Ramp.LIGHT].lerp(ramp[Ramp.INK], 0.5))
	Lettering.write_right(on, Lettering.FINE, at + Vector2(room, -room * Slant.RISE), LocalText.count(roundi(amount * share)),
			ramp[Ramp.GLOW] if amount > 0 else ramp[Ramp.LIGHT].lerp(ramp[Ramp.INK], 0.5))
	var corner: Vector2 = Slant.to_plane(at + Vector2(0, 2))
	Slant.fill(on, Rect2(corner, Vector2(room, 4)), ramp[Ramp.SHADE])
	if amount > 0:
		Slant.fill(on, Rect2(corner, Vector2(maxf(2.0, roundf(room * amount / maxi(1, amounts[order[0]]) * share)), 4)), light[Ramp.LIGHT])
