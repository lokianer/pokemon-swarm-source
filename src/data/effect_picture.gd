class_name EffectPicture
extends RefCounted
## Pictures of an attack in a row. What points somewhere is there once for each of its directions.

## The whole row. For a Sprite2D: hframes = count(), frame = frame_at(...).
var texture: AtlasTexture
## Pictures that play one after the other.
var frames: int = 1
## 1 or more: right first, then clockwise.
var directions: int = 1
## Pictures per second.
var speed: float = 12.0
## Starts again at the end, otherwise it plays once.
var loops: bool = false
## The pictures do not play, they are different ones to choose from.
var varied: bool = false
## Size of one picture.
var size: Vector2i
## Pixels from the middle of a picture down to its lowest one, for things that stand on the ground.
var foot: int = 0

var _sheet: Texture2D
## Where each picture is in the sheet.
var _parts: Array[Rect2] = []
var _cell: Vector2
var _half: Vector2


func _init(sheet: Texture2D, data: Dictionary) -> void:
	frames = int(data["frames"] as float)
	directions = int(data["directions"] as float)
	speed = data["speed"]
	loops = data["loops"]
	varied = data["varied"]
	size = Vector2i(int(data["w"] as float), int(data["h"] as float))
	foot = int(data["foot"] as float)
	_sheet = sheet
	_cell = size
	_half = (_cell * 0.5).floor()
	var corner: Vector2 = Vector2(data["x"] as float, data["y"] as float)
	for i: int in count():
		_parts.append(Rect2(corner + Vector2(_cell.x * i, 0), _cell))
	texture = AtlasTexture.new()
	texture.atlas = sheet
	texture.region = Rect2(corner, Vector2(_cell.x * count(), _cell.y))


## The same pictures from another sheet, where they are in the same places.
func on_sheet(sheet: Texture2D) -> EffectPicture:
	return EffectPicture.new(sheet, { "frames": float(frames), "directions": float(directions), "speed": speed, "loops": loops, "varied": varied, "w": float(size.x),
			"h": float(size.y), "foot": float(foot), "x": texture.region.position.x, "y": texture.region.position.y })


func count() -> int:
	return frames * directions


## Seconds until it has played once.
func duration() -> float:
	return frames / speed


## Which picture to show after so many seconds, for something on its way in this direction.
func frame_at(time: float, way: Vector2 = Vector2.RIGHT) -> int:
	var step: int = floori(time * speed)
	step = posmod(step, frames) if loops else clampi(step, 0, frames - 1)
	return step if directions == 1 else posmod(roundi(way.angle() / TAU * directions), directions) * frames + step


## The picture for a share of the whole time, 0 to 1. For what has to be over after a certain time.
func frame_after(share: float) -> int:
	return clampi(floori(share * frames), 0, frames - 1)


## Paints one picture with its middle at `at`, on whole pixels of the game and never turned. `large`: only for items that make
## attacks larger, everything else keeps the size of its pixels.
func paint(canvas: CanvasItem, at: Vector2, frame: int, tint: Color = Color.WHITE, mirrored: bool = false, upside_down: bool = false, large: float = 1.0) -> void:
	var shown: Vector2 = _cell if large == 1.0 else (_cell * large).round()
	var corner: Vector2 = at.round() - (_half if large == 1.0 else (shown * 0.5).floor())
	if mirrored or upside_down:
		shown *= Vector2(-1.0 if mirrored else 1.0, -1.0 if upside_down else 1.0)
	canvas.draw_texture_rect_region(_sheet, Rect2(corner, shown), _parts[frame], tint)


## The same for something that stands with its lowest pixel at `at`.
func stand(canvas: CanvasItem, at: Vector2, frame: int, tint: Color = Color.WHITE, mirrored: bool = false, large: float = 1.0) -> void:
	paint(canvas, Vector2(at.x, at.y - foot * large), frame, tint, mirrored, false, large)
