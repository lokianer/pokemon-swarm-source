shader_type canvas_item;
// A golden edge around a shiny Pokémon, inside of its own frame of the strip.

uniform vec4 gold : source_color = vec4(1.0, 0.86, 0.3, 1.0);
uniform float frames = 6.0;

void fragment() {
	if (COLOR.a < 0.1) {
		float from = floor(UV.x * frames) / frames;
		float to = from + 1.0 / frames;
		float beside = 0.0;
		for (int i = 0; i < 4; i++) {
			vec2 way = i == 0 ? vec2(1.0, 0.0) : i == 1 ? vec2(-1.0, 0.0) : i == 2 ? vec2(0.0, 1.0) : vec2(0.0, -1.0);
			vec2 at = UV + way * TEXTURE_PIXEL_SIZE;
			if (at.x > from && at.x < to && at.y > 0.0 && at.y < 1.0) {
				beside = max(beside, texture(TEXTURE, at).a);
			}
		}
		if (beside > 0.5) {
			COLOR = vec4(mix(gold.rgb, vec3(1.0), 0.35 + 0.35 * sin(TIME * 5.0)), 1.0);
		}
	}
}
