shader_type canvas_item;
render_mode unshaded;
// Lies over the battlefield while the start menu is open: the world stands still in the light of the menu. The same cut
// that opens the sheets turns it into that light, into another one or back to life.

uniform sampler2D screen : hint_screen_texture, repeat_disable, filter_nearest;
uniform vec4 ramp_before[6] : source_color;
uniform vec4 ramp_after[6] : source_color;
uniform bool still_before = false; // whether the world stands still outside of the cut
uniform bool still_after = true; // and inside of it
uniform vec2 size = vec2(480.0, 270.0);
uniform vec2 origin = vec2(0.0);
uniform float middle = 0.0;
uniform float reach = 0.0;

void fragment() {
	vec2 far = floor(UV * size) + origin;
	bool open = abs(far.x + floor(far.y / 3.0) - middle) < reach;
	if (!(open ? still_after : still_before)) {
		discard;
	}
	vec3 colour = textureLod(screen, SCREEN_UV, 0.0).rgb;
	float light = dot(colour, vec3(0.30, 0.56, 0.14));
	float place = clamp((light - 0.13) * 5.4, 0.0, 9.0);
	place = min(place, 2.25 + (place - 2.25) * 0.30); // snow does not dazzle, grass is not night
	int step_below = int(floor(place));
	vec3 low = open ? ramp_after[step_below].rgb : ramp_before[step_below].rgb;
	vec3 high = open ? ramp_after[step_below + 1].rgb : ramp_before[step_below + 1].rgb;
	COLOR = vec4(mix(low, high, fract(place)), 1.0);
}
