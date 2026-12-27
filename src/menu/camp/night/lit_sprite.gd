class_name LitSprite
extends Sprite2D
## A picture in the night world that lamps can reach.

const _SHADER: Shader = preload("res://src/menu/camp/shaders/lit.gdshader")

## Which way every pixel faces, drawn by tools/draw_camp.py. Without it only the edges catch the light.
@export var directions: Texture2D
## Colour of the night, where no CanvasModulate brings it.
var night: Vector3 = Vector3.ONE
## Twice as large, but with fine pixels.
var is_double: bool = false


func _ready() -> void:
	var lit: ShaderMaterial = ShaderMaterial.new()
	lit.shader = _SHADER
	if directions:
		lit.set_shader_parameter("directions", directions)
		lit.set_shader_parameter("has_directions", true)
	lit.set_shader_parameter("night", night)
	lit.set_shader_parameter("is_double", is_double)
	if is_double:
		scale = Vector2(2, 2)
	material = lit


## One pixel lower and up again: breathing.
func breathe(low: bool) -> void:
	(material as ShaderMaterial).set_shader_parameter("squash", 1.0 if low else 0.0)
