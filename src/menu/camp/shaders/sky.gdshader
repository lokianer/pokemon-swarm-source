shader_type canvas_item;
render_mode unshaded;
// The night sky: bands of colour down to the horizon, a milky way and stars that twinkle.

#include "res://src/menu/camp/shaders/night.gdshaderinc"

uniform vec2 size = vec2(480.0, 270.0);
// Row at which the sky meets the land.
uniform float horizon = 130.0;
// How far the stars have moved, in whole pixels.
uniform vec2 drift = vec2(0.0);
uniform vec3 high : source_color = vec3(0.035, 0.05, 0.15);
uniform vec3 middle : source_color = vec3(0.09, 0.1, 0.29);
uniform vec3 low : source_color = vec3(0.26, 0.22, 0.47);
uniform vec3 glow : source_color = vec3(0.62, 0.38, 0.5);
// 1: a clear night. Lower: fewer stars, for example behind text.
uniform float clear = 1.0;

vec3 star(vec2 p, float cell_size, float share, float salt) {
	vec2 cell = floor(p / cell_size);
	float luck = chance(cell + salt);
	if (luck > share) {
		return vec3(0.0);
	}
	vec2 place = floor(vec2(chance(cell + salt + 3.7), chance(cell + salt + 9.1)) * (cell_size - 4.0)) + 2.0;
	vec2 away = abs(p - cell * cell_size - place);
	float kind = chance(cell + salt + 5.3);
	float beat = 0.72 + 0.28 * sin(TIME * (0.7 + 2.0 * kind) + luck * 400.0);
	float body = 0.0;
	if (away.x + away.y < 0.5) {
		body = 1.0;
	} else if (cell_size > 20.0 && away.x + away.y < 1.5) {
		body = 0.42 * step(0.75, beat);
	}
	vec3 tint = kind < 0.33 ? vec3(0.72, 0.82, 1.0) : kind < 0.75 ? vec3(1.0, 0.97, 0.9) : vec3(1.0, 0.84, 0.7);
	return tint * body * (0.35 + 0.65 * kind) * beat;
}

// Every now and then one falls.
float falling(vec2 p) {
	float beat = TIME / 6.0;
	float turn = floor(beat);
	float age = fract(beat) * 6.0;
	if (age > 0.8 || chance(vec2(turn, 3.0)) > 0.6) {
		return 0.0;
	}
	vec2 way = normalize(vec2(chance(vec2(turn, 5.0)) > 0.5 ? 1.0 : -1.0, 0.45));
	vec2 head = vec2((0.15 + 0.7 * chance(vec2(turn, 1.0))) * size.x, 0.22 * chance(vec2(turn, 2.0)) * size.y) + way * age * 210.0;
	vec2 off = p - floor(head);
	float along = -dot(off, way);
	float side = abs(dot(off, vec2(way.y, -way.x)));
	return along < 0.0 || along > 44.0 || side > 0.62 ? 0.0 : (1.0 - along / 44.0) * sin(age / 0.8 * PI);
}

void fragment() {
	vec2 pixel = floor(UV * size);
	float up = clamp((horizon - pixel.y) / 250.0, 0.0, 1.0);
	float steps = 22.0;
	up = floor(up * steps + dots(pixel)) / steps;
	vec3 color = mix(glow, low, smoothstep(0.0, 0.16, up));
	color = mix(color, middle, smoothstep(0.1, 0.5, up));
	color = mix(color, high, smoothstep(0.4, 1.0, up));
	vec2 far = pixel + drift;
	float river = 1.0 - abs(far.y + far.x * 0.42 - 118.0) / 74.0;
	float haze = clouds(far / vec2(34.0, 21.0)) * 0.65 + clouds(far / vec2(11.0, 8.0)) * 0.35;
	float milk = clamp(river, 0.0, 1.0) * smoothstep(0.32, 0.8, haze);
	milk = floor(milk * 4.0 + dots(pixel)) / 4.0;
	float night = smoothstep(0.04, 0.3, up) * clear;
	color += vec3(0.1, 0.095, 0.17) * milk * night;
	vec3 light = star(far, 11.0, 0.2 + 0.3 * clamp(river, 0.0, 1.0), 1.0) * 0.75;
	light += star(far, 19.0, 0.3, 40.0);
	light += star(far, 53.0, 0.55, 80.0) * 1.25;
	light += vec3(0.86, 0.93, 1.0) * falling(pixel);
	COLOR = vec4(color + light * night, 1.0);
}
