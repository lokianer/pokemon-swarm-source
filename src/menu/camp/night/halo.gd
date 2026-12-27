class_name Halo
extends ColorRect
## The shine in the air around a light.

const _SHADER: Shader = preload("res://src/menu/camp/shaders/halo.gdshader")

var _paint: ShaderMaterial = ShaderMaterial.new()


func _init(reach: float, tint: Color) -> void:
	size = Vector2.ONE * roundf(reach) * 2.0
	position = -size * 0.5
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	_paint.shader = _SHADER
	_paint.set_shader_parameter("size", size.x)
	_paint.set_shader_parameter("tint", tint)
	material = _paint


func shine(strength: float) -> void:
	_paint.set_shader_parameter("strength", strength)
