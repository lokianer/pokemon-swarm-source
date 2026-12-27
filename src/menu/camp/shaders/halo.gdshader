shader_type canvas_item;
render_mode unshaded, blend_add;
// The shine in the air around a light.

#include "res://src/menu/camp/shaders/night.gdshaderinc"

uniform vec3 tint : source_color = vec3(1.0, 0.7, 0.4);
uniform float strength = 0.6;
uniform float size = 96.0;

void fragment() {
	vec2 pixel = floor(UV * size);
	float away = length(pixel + 0.5 - size * 0.5) / (size * 0.5);
	float value = pow(max(0.0, 1.0 - away), 2.2) * strength;
	COLOR = vec4(tint * floor(value * 14.0 + dots(pixel) * 0.9) / 14.0, 1.0);
}
