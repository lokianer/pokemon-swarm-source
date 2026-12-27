class_name Weather
extends Node2D
## Snow, rain, sand or leaves over the visible part. Only pictures: nothing here touches the round.

const _VIEW: float = 480.0 * 270.0 # pixels that WeatherData.amount belongs to
const _MARGIN: float = 24.0

## Set by the world.
var view: Rect2
## Brightness of a lightning flash, 0 most of the time.
var flash: float = 0.0

var _data: WeatherData
var _time: float = 0.0
var _until_flash: float = 0.0


## Null: nothing in the air.
func begin(data: WeatherData) -> void:
	_data = data
	flash = 0.0
	_until_flash = data.lightning if data else 0.0
	visible = data != null and data.picture != null
	set_process(data != null)
	queue_redraw()


func _process(delta: float) -> void:
	_time += delta
	queue_redraw()
	if _data and _data.lightning > 0.0:
		_until_flash -= delta
		flash = maxf(0.0, flash - delta * 1.6)
		if _until_flash <= 0.0:
			flash = 0.45
			_until_flash = _data.lightning * randf_range(0.5, 1.5)


func _draw() -> void:
	if not _data or not _data.picture:
		return
	var size: Vector2 = Vector2(floorf(float(_data.picture.get_width()) / _data.frames), _data.picture.get_height())
	var area: Rect2 = view.grow(_MARGIN + size.x)
	var count: int = roundi(_data.amount * view.get_area() / _VIEW)
	for i: int in count:
		var luck: Vector3 = Vector3(fposmod(i * 0.61803, 1.0), fposmod(i * 0.75488, 1.0), fposmod(i * 0.41421, 1.0))
		var speed: Vector2 = _data.speed * (0.75 + 0.5 * luck.z)
		var at: Vector2 = Vector2(luck.x, luck.y) * area.size + speed * _time
		at.x += sin((_time * _data.sway_speed + luck.z) * TAU) * _data.sway
		at = Vector2(fposmod(at.x - area.position.x, area.size.x), fposmod(at.y - area.position.y, area.size.y)) + area.position
		var frame: int = floori(_time * _data.frame_speed + luck.x * 16.0) % _data.frames
		draw_texture_rect_region(_data.picture, Rect2(at.round() - size * 0.5, size), Rect2(Vector2(size.x * frame, 0.0), size), Color(1.0, 1.0, 1.0, _data.alpha * (0.7 + 0.3 * luck.y)))
