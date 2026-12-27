shader_type canvas_item;
render_mode unshaded;
// An egg in the light of its type. The signs on it shine from the bottom up, whoever is inside can be seen when there is
// light in it, and the cracks run from the blow in front to all sides. See egg() in tools/draw_camp.py for the map.

#include "res://src/menu/camp/shaders/night.gdshaderinc"

const vec2 EGG = vec2(112.0, 138.0);

uniform sampler2D map : filter_nearest, repeat_disable;
uniform sampler2D marks : filter_nearest, repeat_disable;
uniform sampler2D inside : filter_nearest, repeat_disable, hint_default_transparent;
uniform vec2 size = vec2(144.0, 146.0); // of this area
uniform vec2 corner = vec2(16.0, 8.0); // of the egg in it
uniform vec4 ramp[6] : source_color; // of the shell
uniform vec4 light[6] : source_color; // of what comes out
uniform float kind = 0.0; // row of the signs
uniform float share = 1.0; // how far they shine
uniform float glow = 0.0; // light inside
uniform float crack = 0.0; // how far it is broken
uniform float open = 0.0; // 1: the upper half is gone
uniform float tilt = 0.0; // pixels the top leans to the side
uniform vec4 body = vec4(0.0, 0.0, 64.0, 64.0); // place and size of the picture inside
uniform vec2 stir = vec2(0.0); // and how it moves
uniform vec4 fire = vec4(-0.8, 0.1, 0.0, 0.0); // direction to a fire, and in w its strength
uniform vec3 fire_tint : source_color = vec3(1.0, 0.56, 0.24);
uniform float dark = 0.0; // steps the shell is darker at night

float shape(vec2 at) {
	vec2 q = floor(at * 0.5 + body.xy + body.zw * 0.5);
	return q.x < 0.0 || q.y < 0.0 || q.x > 63.0 || q.y > 63.0 ? 0.0 : texelFetch(inside, ivec2(q), 0).a;
}

void fragment() {
	vec2 pixel = floor(UV * size);
	vec2 p = pixel - corner;
	p.x -= round(tilt * pow(clamp(1.0 - p.y / EGG.y, 0.0, 1.0), 1.3));
	vec4 found = vec4(0.0);
	if (p.x >= 0.0 && p.y >= 0.0 && p.x < EGG.x && p.y < EGG.y) {
		found = texelFetch(map, ivec2(p + vec2(open * EGG.x, 0.0)), 0);
	}
	float dot_here = dots(p);
	vec3 color = ramp[0].rgb;
	if (found.a > 0.9) {
		vec2 way = (p - vec2(56.0, 78.0)) / vec2(56.0, 70.0);
		float level = found.r * 4.3 - dark;
		int step_here = int(clamp(floor(level + dot_here * 0.7 + 0.15) + 1.0, 1.0, 5.0));
		vec3 skin = ramp[step_here].rgb;
		bool sign_here = texelFetch(marks, ivec2(p + vec2(0.0, kind * EGG.y)), 0).r > 0.5;
		bool lit = 1.0 - p.y / EGG.y + (dot_here - 0.5) * 0.05 < share;
		color = sign_here ? (lit ? ramp[5].rgb : ramp[max(step_here - 1, 1)].rgb) : skin;
		// a fire beside it
		float facing = pow(clamp(dot(way, fire.xy), 0.0, 1.0), 1.7) * fire.w;
		color += (skin * 0.8 + 0.2) * fire_tint * floor(facing * 5.0 + dot_here) / 5.0;
		// light inside makes the shell a lantern, and who is in it a shadow on its wall
		if (glow > 0.0) {
			float away = length(way);
			float warm = floor(clamp(glow * (1.7 - away), 0.0, 1.0) * 4.0 + dot_here) / 4.0;
			float close = away + (dot_here - 0.5) * 0.16;
			vec3 lantern = light[close < glow * 0.62 ? 5 : close < glow * 0.95 ? 4 : 3].rgb;
			color = mix(color, sign_here ? light[close < glow * 0.62 ? 4 : 5].rgb : lantern, warm);
			vec2 q = p - vec2(56.0, 78.0) - stir;
			float who = shape(q) * 0.5 + 0.125 * (shape(q + vec2(2.0, 0.0)) + shape(q - vec2(2.0, 0.0)) + shape(q + vec2(0.0, 2.0)) + shape(q - vec2(0.0, 2.0)));
			color = mix(color, light[2].rgb, step(dot_here * 0.5 + 0.3, who) * clamp(glow * 1.5, 0.0, 1.0) * (1.0 - open));
		}
		if (found.g > 0.0 && found.g <= crack) {
			float fresh = clamp((crack - found.g) * 9.0, 0.0, 1.0);
			float shine = pow(found.b, 2.6) * fresh * (0.35 + 0.65 * glow);
			color = mix(color, light[4].rgb, floor(shine * 4.0 + dot_here) / 4.0);
			if (found.b > 0.99) {
				color = light[5].rgb;
			}
		}
	} else if (found.a > 0.7) { // the wall behind, seen from inside
		color = mix(ramp[2].rgb, light[4].rgb, floor(clamp(glow * (0.5 + found.r * 0.7), 0.0, 1.0) * 4.0 + dot_here) / 4.0);
	}
	COLOR = vec4(color, step(0.4, found.a));
}
