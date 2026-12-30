class_name RamMove
extends BossMove
## Shows a lane and runs along it, up to the next wall. Whoever steps aside is safe.

const _ARROWS: float = 24.0 # pixels from one arrow of the lane to the next
const _ARROW: float = 9.0
const _NARROW: float = 14.0 # pixels, up to there a lane has thin edges and filled arrows
const _HURRY: float = 95.0 # pixels per second of the arrows
const _SHADOWS: int = 3 # of itself that stay behind
const _STARS: Texture2D = preload("res://assets/effects/sparkle.png")
const _STAR: int = 32

var _from: Vector2
var _way: Vector2 = Vector2.RIGHT
var _length: float = 0.0


func reach() -> float:
	return _rules.ram_length * 0.72


func is_open() -> bool:
	var gap: Vector2 = _boss.goal - _boss.position
	return _boss.free_way(gap.normalized(), gap.length()) >= gap.length() - 1.0


func begin() -> float:
	super()
	_from = _boss.position
	_way = (_boss.goal - _from).normalized() if _boss.goal != _from else Vector2.DOWN
	_length = _boss.free_way(_way, _rules.ram_length)
	return _rules.ram_warning


func strike() -> float:
	super()
	return _length / _rules.ram_speed


func speed(_delta: float) -> Vector2:
	return _way * _rules.ram_speed


func looks() -> Vector2:
	return _way


## It paws the ground before it runs.
func stamping() -> float:
	return 3.0 if _struck < 0.0 else 0.0


func threatens(point: Vector2) -> bool:
	if _is_over():
		return false
	var beside: Vector2 = point - _from
	var along: float = beside.dot(_way)
	var done: float = (_boss.position - _from).dot(_way) if _struck >= 0.0 else 0.0
	return along > done - _rules.ram_half_width and along < _length + _rules.ram_half_width and absf(beside.dot(_way.orthogonal())) < _rules.ram_half_width


func hits(point: Vector2) -> bool:
	return _struck >= 0.0 and not _is_over() and point.distance_to(_boss.position) < _rules.ram_half_width


func places() -> PackedVector2Array:
	return [_from + _way * _length * 0.25, _from + _way * _length * 0.5, _from + _way * _length * 0.75, _from + _way * _length]


func tired_text() -> String:
	return Say.text("%s ist benommen!")


func paint_ground(canvas: CanvasItem) -> void:
	if _struck >= 0.0:
		return
	paint_lane(canvas, _from, _way, _length, _rules.ram_half_width, clampf(_shown / _rules.ram_warning, 0.0, 1.0), _shown)


## Where somebody is going to run. `near`: 0 when it is shown first, 1 when they start. `time`: seconds since then.
static func paint_lane(canvas: CanvasItem, from: Vector2, way: Vector2, length: float, half_width: float, near: float, time: float) -> void:
	var color: Color = WARN.lerp(NOW, near)
	var side: Vector2 = way.orthogonal() * half_width
	var last: Vector2 = from + way * (length + half_width)
	canvas.draw_colored_polygon([from + side, last + side, last - side, from - side], Color(color, 0.12 + 0.2 * near)) # its smooth edge lies under the lines
	for edge: Vector2 in [side, -side]:
		if half_width > _NARROW:
			AttackPaint.ray(canvas, from + edge * 1.06, last + edge * 1.06, _EDGE)
			AttackPaint.ray(canvas, from + edge, last + edge, color)
		else:
			canvas.draw_line(from + edge, last + edge, Color(color, 0.75), 1.0)
	if half_width > _NARROW:
		AttackPaint.ray(canvas, last + side, last - side, color)
	# arrows run ahead, so that everybody sees at once where it is going
	var arrow: float = minf(_ARROW, half_width * 0.8)
	var far: float = fmod(time * _HURRY, _ARROWS) + arrow
	while far < length + half_width - 2.0:
		var tip: Vector2 = from + way * far
		if half_width <= _NARROW:
			canvas.draw_colored_polygon([tip, tip + way.rotated(PI * 0.75) * arrow, tip + way.rotated(-PI * 0.75) * arrow], Color(color, 0.8))
			far += _ARROWS
			continue
		for turn: float in [0.75, -0.75]:
			AttackPaint.ray(canvas, tip, tip + way.rotated(PI * turn) * arrow, Color(color, 0.9))
		far += _ARROWS


func paint_air(canvas: CanvasItem) -> void:
	if _struck < 0.0:
		return
	for i: int in range(1, _SHADOWS + 1):
		var back: float = i * 17.0
		if (_boss.position - _from).length() > back:
			AttackPaint.runner(canvas, _boss, _boss.middle() - _way * back, _way, back, Color(_look.light, 0.42 - 0.11 * i))


## Stars go round and round above its head.
func paint_tired(canvas: CanvasItem, time: float) -> void:
	var head: Vector2 = _boss.position - Vector2(0, 2.0 * _boss.species.middle + 3.0)
	for i: int in 3:
		var turn: float = time * 4.5 + TAU * i / 3.0
		var at: Vector2 = head + Vector2(cos(turn) * _boss.species.radius * 0.9, sin(turn) * 4.0)
		var frame: int = 1 + posmod(floori(time * 9.0) + i, 3)
		canvas.draw_texture_rect_region(_STARS, Rect2((at - Vector2.ONE * _STAR * 0.5).round(), Vector2.ONE * _STAR), Rect2(Vector2(frame * _STAR, 0), Vector2.ONE * _STAR))


func _is_over() -> bool:
	return _struck >= _length / _rules.ram_speed
