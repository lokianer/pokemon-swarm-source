class_name BadgesUpper
extends NumberUpper
## The badges of a generation: who gives them, of which type they are, and which ones are there.

const _ROWS: int = 4

var gyms: Array[GymBook.Gym] = []
var won: Array[int] = []


func _init(profile: Profile, generation: int) -> void:
	gyms = GymBook.of(generation)
	won = profile.badges()
	super(profile, holder(profile, generation), Say.text("GENERATION %d") % generation, Say.text("%d VON %d") % [gyms.filter(_is_won).size(), gyms.size()])


## The Pokémon of the last one that was beaten here.
static func holder(profile: Profile, generation: int) -> int:
	var found: int = profile.partner()
	for gym: GymBook.Gym in GymBook.of(generation):
		if gym.id in profile.badges():
			found = gym.species
	return found


func _is_won(gym: GymBook.Gym) -> bool:
	return gym.id in won


func draw_section(on: CanvasItem) -> void:
	var above: float = top() - 12.0
	var pitch: float = floorf(minf(38.0, (size.y - 4.0 - above) / _ROWS))
	for i: int in gyms.size():
		var y: float = above + (i % _ROWS) * pitch
		_draw_badge(on, gyms[i], y, pitch - 3.0, i >= _ROWS, arrival(0.03 + PACE * i, 0.32))


func _draw_badge(on: CanvasItem, gym: GymBook.Gym, y: float, high: float, is_right: bool, shown: float) -> void:
	var is_here: bool = _is_won(gym)
	var skew: float = (y + high) * Slant.LEAN
	var half: float = roundf((edge(y + high) + 4.0) * 0.5)
	var area: Rect2 = Rect2(half + skew + 2.0, y, half - 4.0, high) if is_right else Rect2(-200.0, y, half + skew + 198.0, high)
	area.position.x += roundf(30.0 * (1.0 - shown))
	Slant.fill(on, area, ramp[Ramp.SHADE] if is_here else ramp[Ramp.SHADE].lerp(ramp[Ramp.INK], 0.6))
	var x: float = half + 12.0 if is_right else _title_at().x
	var middle: Vector2 = Vector2(x + 9.0, y + high * 0.5 - (x + 9.0) * Slant.RISE).round()
	var color: Color = PokeType.COLORS[gym.type]
	_draw_stone(on, middle, 9.0, color.darkened(0.45) if is_here else ramp[Ramp.MID].lerp(ramp[Ramp.INK], 0.4))
	_draw_stone(on, middle, 7.0, color if is_here else ramp[Ramp.INK])
	if is_here:
		_draw_stone(on, middle - Vector2(1, 1), 3.0, color.lightened(0.55))
	var word: Color = Ramp.pale(ramp) if is_here else ramp[Ramp.LIGHT].lerp(ramp[Ramp.INK], 0.4)
	var from: Vector2 = Vector2(x + 24.0, y + high * 0.5 - 1.0 - (x + 24.0) * Slant.RISE).round()
	Lettering.write(on, Lettering.TEXT if Lettering.width(Lettering.TEXT, gym.title) < half - 44.0 else Lettering.FINE, from, gym.title, word)
	Lettering.write(on, Lettering.FINE, from + Vector2(0, 11), PokeType.title(gym.type), word.lerp(ramp[Ramp.INK], 0.25))


func _draw_stone(on: CanvasItem, middle: Vector2, radius: float, color: Color) -> void:
	var corners: PackedVector2Array = []
	for i: int in 8:
		corners.append(middle + Vector2.from_angle(TAU * (i + 0.5) / 8.0) * radius)
	on.draw_colored_polygon(corners, color)
