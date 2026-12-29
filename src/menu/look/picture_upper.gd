class_name PictureUpper
extends PageView
## The picture of a round as it will be saved, as large as fits on this screen.

var picture: Texture2D


func _init(new_picture: Texture2D, light: PokeType.Kind) -> void:
	picture = new_picture
	kind = light


func set_up() -> void:
	sheet.light(size.x * 0.5, 104.0, 1.0, 0.25)


func draw_words(on: CanvasItem) -> void:
	var side: Vector2 = picture.get_size()
	side *= minf((size.x - 24.0) / side.x, (size.y - 24.0) / side.y)
	var frame: Rect2 = Rect2(((size - side) * 0.5).floor(), side.floor())
	on.draw_rect(frame.grow(2.0), ramp[Ramp.GLOW])
	on.draw_texture_rect(picture, frame, false, Color(0, 0, 0, 0))
