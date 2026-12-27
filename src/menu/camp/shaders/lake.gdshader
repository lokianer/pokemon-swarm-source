shader_type canvas_item;
render_mode unshaded;
// The lake on the lower screen. It mirrors what the upper screen shows, the shore begins right at the upper edge. Waves
// grow towards the viewer, and there the water gets darker.

#include "res://src/menu/camp/shaders/night.gdshaderinc"

const int RINGS = 8;

uniform sampler2D above : filter_nearest, repeat_disable;
// Size of the upper and of this picture in game pixels.
uniform vec2 above_size = vec2(480.0, 270.0);
uniform vec2 size = vec2(310.0, 270.0);
// Rows of water that the upper screen shows itself.
uniform float pond = 32.0;
uniform vec3 far : source_color = vec3(0.07, 0.11, 0.27);
uniform vec3 near : source_color = vec3(0.02, 0.035, 0.105);
// How much of the mirror image is seen at the shore and at the lower edge.
uniform vec2 clear = vec2(0.72, 0.2);
// Place, age in seconds and strength of rings on the water.
uniform vec4 rings[RINGS];
// Something that shines on the water: place, reach, strength.
uniform vec4 shine = vec4(0.0);
uniform vec3 tint : source_color = vec3(1.0, 0.66, 0.34);

void fragment() {
	vec2 pixel = floor(UV * size);
	float share = clamp(pixel.y / size.y, 0.0, 1.0);
	// waves: close together at the shore, far apart in front
	float phase = 40.0 * log(1.0 + pixel.y * 0.035);
	float sway = sin(pixel.x * 0.021 + TIME * 0.35) * 1.8;
	float wave = sin(phase - TIME * 1.7 + sway) * 0.6 + sin(phase * 0.43 + TIME * 1.15 - sway * 0.7) * 0.4;
	vec2 way = vec2(wave * (0.8 + pixel.y * 0.02), 0.0);
	float ring_light = 0.0;
	for (int i = 0; i < RINGS; i++) {
		if (rings[i].w > 0.0) {
			vec2 off = (pixel - rings[i].xy) * vec2(1.0, 2.1);
			float away = length(off);
			float crest = (away - rings[i].z * 90.0) / 3.2;
			float pulse = exp(-crest * crest) * rings[i].w * max(0.0, 1.0 - rings[i].z / 1.4);
			way += off / max(away, 1.0) * pulse * 6.0;
			ring_light += pulse;
		}
	}
	// the mirror image, pixel by pixel below the upper picture
	vec2 seen = vec2(floor((above_size.x - size.x) * 0.5) + pixel.x, above_size.y - 2.0 * pond - 1.0 - pixel.y) + round(way);
	float left = smoothstep(4.0, 60.0, above_size.y - 2.0 * pond - pixel.y); // above the picture there is nothing to mirror
	vec3 mirrored = texture(above, (max(seen, vec2(0.0)) + 0.5) / above_size).rgb;
	float reflecting = mix(clear.x, clear.y, smoothstep(0.0, 0.8, share)) * left;
	vec3 color = mix(mix(far, near, floor(share * 12.0 + dots(pixel)) / 12.0), mirrored * vec3(0.86, 0.94, 1.0), reflecting);
	// light on the crests
	float turn = (phase - TIME * 1.7 + sway) / 6.283;
	float rows = 6.283 * (1.0 + pixel.y * 0.035) / 1.4; // from one crest to the next
	float glint = step(abs(fract(turn) - 0.5) * rows, 0.6) * step(0.66, clouds(vec2(pixel.x / (12.0 + 26.0 * share) + TIME * 0.3, floor(turn) * 7.3)));
	float pool = 0.0;
	if (shine.w > 0.0) {
		vec2 off = (pixel + round(way * 1.5) - shine.xy) * vec2(1.0, 1.75);
		pool = max(0.0, 1.0 - length(off) / shine.z);
		pool = pool * pool * shine.w;
	}
	color += tint * floor(pool * 9.0 + dots(pixel)) / 9.0 * 0.62;
	color += mix(vec3(0.1, 0.15, 0.28), tint, clamp(pool * 3.0, 0.0, 0.8)) * glint * (0.8 - 0.35 * share);
	color += mix(vec3(0.3, 0.42, 0.62), tint, clamp(shine.w, 0.0, 0.7)) * floor(min(ring_light, 1.0) * 3.0 + dots(pixel)) / 3.0;
	COLOR = vec4(color, 1.0);
}
