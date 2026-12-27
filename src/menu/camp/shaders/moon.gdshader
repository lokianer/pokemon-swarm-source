shader_type canvas_item;
render_mode unshaded;
// The moon is lit as far as the generation is complete: full moon, everything found.

#include "res://src/menu/camp/shaders/night.gdshaderinc"

uniform float share : hint_range(0.0, 1.0) = 0.3;

void fragment() {
	vec4 color = texture(TEXTURE, UV);
	vec2 at = UV * 2.0 - 1.0;
	float border = (1.0 - 2.0 * share) * sqrt(max(0.0, 1.0 - at.y * at.y));
	float day = step((dots(floor(UV / TEXTURE_PIXEL_SIZE)) - 0.5) * 0.12, at.x - border);
	COLOR = vec4(mix(color.rgb * vec3(0.17, 0.19, 0.34) + vec3(0.03, 0.03, 0.08), color.rgb, day), color.a);
}
