shader_type canvas_item;
render_mode unshaded;
// The giant shadow of a Pokémon on the light: only the shape of its battle sprite, with a smooth edge at any size.

uniform sampler2D sheet : filter_linear, repeat_disable;
uniform vec2 cell = vec2(0.0);
uniform vec2 size = vec2(480.0, 270.0);
uniform vec2 corner = vec2(0.0); // of the shape in this area
uniform float times = 6.0;
uniform vec4 colour : source_color = vec4(0.0, 0.0, 0.0, 1.0);

float shape(vec2 q) {
	return texture(sheet, (clamp(q, vec2(0.5), vec2(63.5)) + cell * 64.0) / vec2(textureSize(sheet, 0))).a;
}

void fragment() {
	vec2 q = (floor(UV * size) + 0.5 - corner) / times;
	float sum = 0.0;
	if (all(greaterThan(q, vec2(0.0))) && all(lessThan(q, vec2(64.0)))) {
		sum = shape(q) * 2.0 + shape(q + vec2(0.45, 0.0)) + shape(q - vec2(0.45, 0.0)) + shape(q + vec2(0.0, 0.45)) + shape(q - vec2(0.0, 0.45));
	}
	COLOR = vec4(colour.rgb, sum > 3.0 ? colour.a : 0.0);
}
