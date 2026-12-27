shader_type canvas_item;
render_mode unshaded;
// A camp fire in five colours.

#include "res://src/menu/camp/shaders/night.gdshaderinc"

uniform vec2 size = vec2(34.0, 46.0);
uniform float height : hint_range(0.0, 1.0) = 1.0;

void fragment() {
	vec2 pixel = floor(UV * size);
	float up = 1.0 - (pixel.y + 0.5) / size.y;
	float side = (pixel.x + 0.5 - size.x * 0.5) / (size.x * 0.5);
	float beat = floor(TIME * 18.0) / 18.0;
	float wild = clouds(vec2(pixel.x * 0.15, pixel.y * 0.1 + beat * 4.6)) * 0.62 + clouds(vec2(pixel.x * 0.31 + 7.0, pixel.y * 0.19 + beat * 7.9)) * 0.38;
	float reach = up / max(height, 0.05);
	float width = 0.88 * pow(max(0.0, 1.0 - reach * 0.93), 0.72) + 0.03;
	float bend = (wild - 0.5) * 1.5 * up + sin(beat * 3.1 + up * 4.0) * 0.12 * up;
	float heat = (1.0 - abs(side + bend) / width) * 1.05 - reach * 0.62 + (wild - 0.5) * 0.95;
	vec4 color = vec4(0.0);
	if (heat > 0.66) {
		color = vec4(1.0, 0.98, 0.8, 1.0);
	} else if (heat > 0.44) {
		color = vec4(1.0, 0.85, 0.42, 1.0);
	} else if (heat > 0.24) {
		color = vec4(1.0, 0.6, 0.2, 1.0);
	} else if (heat > 0.1) {
		color = vec4(0.9, 0.34, 0.14, 1.0);
	} else if (heat > 0.02) {
		color = vec4(0.56, 0.16, 0.16, 1.0);
	}
	COLOR = color;
}
