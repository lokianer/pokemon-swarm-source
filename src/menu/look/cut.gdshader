shader_type canvas_item;
render_mode unshaded, blend_premul_alpha;
// Puts the two sheets of a screen together. A slanted cut opens at one place, runs through both screens and shows the new
// sheet, while the halves of the old one slip aside. Everything is counted in game pixels.

uniform sampler2D before : filter_nearest, repeat_disable;
uniform sampler2D after : filter_nearest, repeat_disable;
uniform vec2 size = vec2(480.0, 270.0);
uniform vec2 origin = vec2(0.0); // of this screen on the plane that both screens share
uniform float middle = 0.0;
uniform float reach = 9999.0; // half of the width of the opening
uniform float slip = 14.0;
uniform vec4 edge : source_color = vec4(1.0);
uniform vec4 rim : source_color = vec4(1.0);

void fragment() {
	vec2 at = floor(UV * size);
	vec2 far = at + origin;
	float off = far.x + floor(far.y / 3.0) - middle;
	float inside = reach - abs(off);
	if (inside >= 0.0) {
		COLOR = texture(after, (at + 0.5) / size);
		if (reach < 9000.0) {
			if (inside < 3.0) {
				COLOR = vec4(edge.rgb, 1.0);
			} else if (inside < 6.0 || (inside >= 9.0 && inside < 11.0)) {
				COLOR = vec4(rim.rgb, 1.0);
			}
		}
	} else {
		float aside = sign(off) * min(slip, floor(reach * 0.12));
		COLOR = texture(before, (at + vec2(-aside, floor(aside / 12.0)) + 0.5) / size);
	}
}
