shader_type canvas_item;
render_mode unshaded;
// Water in front of something that floats: mirrors what stands above the upper edge of this area, in the middle of it.

#include "res://src/menu/camp/shaders/night.gdshaderinc"

uniform sampler2D picture : hint_screen_texture, repeat_disable, filter_nearest;
uniform vec2 size = vec2(310.0, 60.0);
uniform vec3 deep : source_color = vec3(0.02, 0.035, 0.11);
uniform float half_width = 92.0;

void fragment() {
	vec2 pixel = floor(UV * size);
	float depth = pixel.y + 1.0;
	float wave = sin(depth * 0.62 - TIME * 2.3) + 0.7 * sin(depth * 0.27 + TIME * 1.4 + pixel.x * 0.02);
	vec2 way = vec2(round(wave * min(0.4 + depth * 0.06, 2.6)), 1.0 - depth * 2.0);
	vec3 mirrored = textureLod(picture, SCREEN_UV + way * SCREEN_PIXEL_SIZE, 0.0).rgb;
	float there = 1.0 - smoothstep(half_width * 0.72, half_width, abs(pixel.x - size.x * 0.5));
	float seen = there * mix(0.8, 0.35, clamp(depth / size.y, 0.0, 1.0));
	COLOR = vec4(mix(deep, mirrored, 0.7), floor(seen * 10.0 + dots(pixel)) / 10.0);
}
