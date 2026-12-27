class_name PixelScreen
extends SubViewportContainer
## Shows one scene. Inside, everything is measured in game pixels, outside each of them is `scale` screen pixels.

@onready var viewport: SubViewport = $Viewport


func place(target: ScreenPlan.Place) -> void:
	position = target.rect.position
	size = target.rect.size
	viewport.size_2d_override = Vector2i(Vector2(target.rect.size) / target.scale)
	viewport.size_2d_override_stretch = true


## Size in game pixels.
func pixels() -> Vector2i:
	return viewport.size_2d_override


func pixel_scale() -> int:
	return roundi(size.x / viewport.size_2d_override.x)
