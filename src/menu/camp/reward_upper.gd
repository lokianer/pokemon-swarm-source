class_name RewardUpper
extends PosterUpper
## Whoever came out of the egg jumps up from the lower screen, still made of light, and lands in the light of its type.
## After a golden mark it is there already, as a shape. Then everybody sees whether it is shiny.

const _COLOURS: float = 0.12 # seconds in which it gets its colours after landing
const _STARS: int = 14
const _SPARKS: int = 18

## From where it stands down to the egg on the lower screen.
var way: Vector2

var _is_there: bool = false # it jumped before this view came
var _is_shiny: bool = false


## `was_there`: it jumped before.
func _init(new_poster: Poster, room: MenuRoom, shiny: bool = false, was_there: bool = false) -> void:
	super(new_poster)
	size = room.upper
	way = room.lower_at + EggWater.egg_in(room.lower) - _middle()
	_is_shiny = shiny
	_is_there = was_there
	are_words_moving = true


func _middle() -> Vector2:
	return _feet() - Vector2(0, 26.0 * _times())


func set_up() -> void:
	super()
	if not _is_there:
		sheet.hero_shape(ramp[Ramp.GLOW])


func step(_delta: float) -> void:
	if not poster.is_secret and not _is_there:
		sheet.hero_shape(Color(ramp[Ramp.GLOW], 1.0 - clampf((age - Hatching.JUMP_TIME) / _COLOURS, 0.0, 1.0)))


func hero_way(_from: Vector2) -> Vector2:
	return Vector2(0, -absf(sin(age * PI / 0.28)) * 12.0 if age < 0.56 else 0.0) if _is_there else Hatching.jump(way, age)


func draw_words(on: CanvasItem) -> void:
	super(on)
	if not _is_there:
		_draw_trail(on)
	if _is_shiny:
		_draw_stars(on)


## Splinters of light that fall behind it.
func _draw_trail(on: CanvasItem) -> void:
	var middle: Vector2 = _middle()
	for i: int in _SPARKS:
		var born: float = i * Hatching.JUMP_TIME / _SPARKS
		var old: float = age - born
		if old <= 0.0 or old > 0.6:
			continue
		var luck: float = fmod(i * 0.618, 1.0)
		var at: Vector2 = middle + Hatching.jump(way, born) + Vector2((luck - 0.5) * 70.0, sin(i * 2.4) * 30.0 + old * old * 220.0)
		var side: float = roundf((1.0 - old / 0.6) * (4.0 + luck * 5.0))
		Slant.fill(on, Rect2(Slant.to_plane(at), Vector2(side, side)), ramp[Ramp.GLOW if i % 3 == 0 else Ramp.LIGHT])


## Stars burst out of a shiny one and go on twinkling around it.
func _draw_stars(on: CanvasItem) -> void:
	var middle: Vector2 = _middle()
	for i: int in _STARS:
		var luck: float = fmod(i * 0.618 + 0.3, 1.0)
		var turn: float = TAU * i / _STARS + luck
		var burst: float = 1.0 - pow(1.0 - clampf(age / 0.7, 0.0, 1.0), 3.0)
		var at: Vector2 = middle + Vector2(cos(turn) * (30.0 + 13.0 * luck), sin(turn) * (24.0 + 10.0 * luck)) * _times() * burst
		var light: float = 1.0 if age < 0.7 else maxf(0.0, sin(age * 3.1 + i * 2.1))
		_draw_star(on, at.round(), roundf(light * (4.0 + 6.0 * luck)), ramp[Ramp.GLOW])


static func _draw_star(on: CanvasItem, at: Vector2, arm: float, color: Color) -> void:
	if arm < 1.0:
		return
	on.draw_rect(Rect2(at.x - arm, at.y, arm * 2.0 + 1.0, 1.0), color)
	on.draw_rect(Rect2(at.x, at.y - arm, 1.0, arm * 2.0 + 1.0), color)
	if arm >= 6.0:
		on.draw_rect(Rect2(at - Vector2.ONE, Vector2(3, 3)), color)
