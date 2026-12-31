class_name GuardedEgg
extends Node2D
## The egg in the middle of RoundMode.DEFENSE. Everybody walks up to it from all sides. When it has taken too much the round is over.

const RADIUS: float = 9.0
const REACH: float = 270.0 ## Pixels that the leader can go away from it.

const _PICTURE: Texture2D = preload("res://assets/pokemon/egg.png")
const _SHADOW: Texture2D = preload("res://assets/ui/shadow.png")
const _SAFE: float = 0.5 # seconds after a hit
const _LOW: float = 0.3
const _STRAW: Array[Color] = [Color("4a2e1c"), Color("8a5a2c"), Color("c08c44"), Color("e4bc6c")]
const _BAR: Vector2 = Vector2(30, 3)

## Share of its shell that is still whole.
var left: float = 1.0

var _safe: float = 0.0
var _white: float = 0.0
var _time: float = 0.0
var _count: String = ""
var _is_far: bool = false
var _was_low: bool = false
var _field: Battlefield


static func beside(field: Battlefield, ground: Node2D) -> GuardedEgg:
	var egg: GuardedEgg = GuardedEgg.new()
	egg._field = field
	ground.add_child(egg)
	return egg


func step(delta: float) -> void:
	_time += delta
	_safe = maxf(0.0, _safe - delta)
	_white = maxf(0.0, _white - delta)
	var text: String = "%s %s" % [Say.text("Ei"), LocalText.percent(ceilf(left * 100.0) / 100.0)]
	if text != _count:
		_count = text
		_field.hud.show_count(text)
	queue_redraw()


## Keeps the leader close, and says so once.
func hold(player: Player) -> void:
	var gap: Vector2 = player.position - position
	if gap.length() > REACH:
		player.position = _field.world.free_near(position + gap.limit_length(REACH), WorldGenerator.SOLID | WorldGenerator.WET)
		if not _is_far:
			_field.say(Say.text("Bleib beim Ei!"))
		_is_far = true
	elif gap.length() < REACH * 0.8:
		_is_far = false


func hurt(share: float) -> void:
	if _safe > 0.0 or left <= 0.0:
		return
	left = maxf(0.0, left - share)
	_safe = _SAFE
	_white = 0.1
	_field.effects.sparkle(position - Vector2(0, 26), 1, 6.0)
	if left < _LOW and not _was_low:
		_field.say(Say.text("Das Ei ist in Gefahr!"))
	_was_low = left < _LOW


func heal(share: float) -> void:
	left = minf(1.0, left + share)
	_was_low = left < _LOW
	_field.marks.spread(position, 26.0, Finds.HEALED, 0.7, 4.0)


func is_lost() -> bool:
	return left <= 0.0


func to_table() -> Dictionary:
	return {"left": left, "at": [position.x, position.y]}


func restore(data: Dictionary) -> void:
	if data.has("at"):
		position = RoundMemory.place(data["at"])
		left = clampf(SaveFile.take_float(data, "left", 1.0), 0.01, 1.0)
		_was_low = left < _LOW


func _draw() -> void:
	var side: float = _PICTURE.get_height()
	var swing: float = sin(_time * 22.0) * 0.12 if _safe > 0.0 else 0.0
	draw_texture_rect(_SHADOW, Rect2(-13, -5, 26, 10), false)
	_draw_nest(-1)
	draw_set_transform(Vector2(0, 3), swing)
	draw_texture_rect_region(_PICTURE, Rect2(-side * 0.5, -side, side, side), Rect2(side * (0 if left > 0.66 else 1 if left > 0.33 else 2), 0, side, side), Color(2.2, 2.2, 2.2) if _white > 0.0 else Color.WHITE)
	draw_set_transform(Vector2.ZERO)
	_draw_nest(1)
	var corner: Vector2 = Vector2(-_BAR.x * 0.5, 12)
	draw_rect(Rect2(corner - Vector2.ONE, _BAR + Vector2.ONE * 2.0), Color("161a28"))
	draw_rect(Rect2(corner, Vector2(ceilf(_BAR.x * left), _BAR.y)), Palette.health(left))


## A ring of straw, first the part behind the egg, then the one before it.
func _draw_nest(side: int) -> void:
	for i: int in 22:
		var angle: float = PI * (i + 0.5) / 22.0 * side
		var at: Vector2 = (Vector2.from_angle(angle) * Vector2(17, 7)).round()
		var lies: Vector2 = Vector2(3 + i % 3, 1 + (i * 7) % 3 * side)
		draw_line(at - lies + Vector2(0, 1), at + lies + Vector2(0, 1), _STRAW[0], 2.0)
		draw_line(at - lies, at + lies, _STRAW[1 + (i * 5) % 3], 1.0)
