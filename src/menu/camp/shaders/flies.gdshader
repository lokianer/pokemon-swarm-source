shader_type canvas_item;
render_mode unshaded, blend_add;
// Fireflies. They wander about, gather at their places to write a word, and stream away downwards.
// Each one brings its place (x, y) and two numbers of its own in the custom data.

#include "res://src/menu/camp/shaders/night.gdshaderinc"

uniform vec2 size = vec2(480.0, 270.0);
// Added to the places: where the word stands.
uniform vec2 corner = vec2(0.0);
uniform float gather : hint_range(0.0, 1.0) = 0.0;
uniform float leave : hint_range(0.0, 1.0) = 0.0;
// Whole pixels the camera has moved, for those that belong to the world.
uniform vec2 drift = vec2(0.0);
uniform vec3 tint : source_color = vec3(0.74, 0.95, 0.24);
uniform float strength = 1.0;

varying float beat;
varying vec2 place;

void vertex() {
	float a = INSTANCE_CUSTOM.z;
	float b = INSTANCE_CUSTOM.w;
	vec2 free = vec2(chance(vec2(a, b) * 91.7) * (size.x + 60.0), chance(vec2(b, a) * 57.3) * size.y * 0.92);
	free += vec2(sin(TIME * (0.31 + a * 0.4) + b * 40.0) * 26.0 + sin(TIME * 1.7 + a * 60.0) * 5.0, cos(TIME * (0.27 + b * 0.36) + a * 50.0) * 17.0 + cos(TIME * 2.1 + b * 30.0) * 4.0);
	free.x = mod(free.x - drift.x, size.x + 60.0) - 30.0;
	vec2 goal = INSTANCE_CUSTOM.xy + corner + round(vec2(sin(TIME * (1.1 + a) + b * 30.0), cos(TIME * (1.3 + b) + a * 30.0)) * 0.75);
	float there = clamp(gather * 1.7 - 0.7 * a, 0.0, 1.0);
	there = there * there * (3.0 - 2.0 * there);
	vec2 way = goal - free;
	vec2 at = free + way * there + vec2(-way.y, way.x) * sin(there * PI) * (b - 0.5) * 0.7;
	float gone = clamp(leave * 1.5 - 0.5 * b, 0.0, 1.0);
	gone *= gone;
	at = mix(at, vec2(size.x * 0.5 + (a - 0.5) * size.x * 0.5, size.y + 24.0), gone) + vec2(sin(gone * 9.0 + a * 20.0) * 14.0 * gone * (1.0 - gone), 0.0);
	beat = 0.5 + 0.5 * sin(TIME * (1.2 + 2.2 * a) + b * 60.0);
	beat = mix(smoothstep(0.25, 0.8, beat), 0.55 + 0.45 * beat, there);
	place = UV * 7.0;
	VERTEX = floor(at) + (UV - 0.5) * 7.0 + 0.5;
}

void fragment() {
	vec2 away = abs(floor(place) - 3.0);
	float ring = away.x + away.y;
	float light = ring < 0.5 ? 1.0 : ring < 1.5 ? 0.5 : ring < 2.5 ? 0.2 : ring < 3.5 ? 0.07 : 0.0;
	vec3 color = mix(tint, vec3(1.0, 1.0, 0.72), step(ring, 0.5) * 0.8);
	COLOR = vec4(color * light * beat * strength, 1.0);
}
