shader_type canvas_item;
render_mode unshaded;
// Water at the foot of the picture: mirrors what stands above it.

#include "res://src/menu/camp/shaders/night.gdshaderinc"

uniform sampler2D picture : hint_screen_texture, filter_nearest;
uniform vec2 size = vec2(480.0, 40.0);
uniform vec3 deep : source_color = vec3(0.03, 0.05, 0.14);
uniform float drift = 0.0;

void fragment() {
	vec2 pixel = floor(UV * size);
	float depth = pixel.y + 1.0;
	float wave = sin(depth * 0.9 - TIME * 2.1) + sin(depth * 0.37 + TIME * 1.3 + (pixel.x + drift) * 0.02);
	vec2 way = vec2(round(wave * min(depth * 0.09, 1.6)), 1.0 - depth * 2.0);
	vec3 mirrored = texture(picture, SCREEN_UV + way * SCREEN_PIXEL_SIZE).rgb;
	COLOR = vec4(mix(deep, mirrored, 0.62), 1.0);
}
