shader_type canvas_item;
render_mode unshaded;
// Draws a chunk of 16 x 16 cells as one picture. TEXTURE holds three numbers for each cell (WorldGenerator.Chunk.cells),
// the sheet of the arena holds the tiles. Light, mist and shadows of clouds only touch the ground, not the Pokémon.
// Pixels of a tile with an alpha of 254 instead of 255 glow: they stay bright in the dark.

uniform sampler2D sheet : filter_nearest;
uniform int still = 1;
uniform int moving = 0;
uniform float pace = 6.0; // pictures per second
uniform bool above = false;
uniform vec4 tint = vec4(1.0);
uniform vec4 far = vec4(1.0);
uniform float reach = 0.0; // pixels with the full tint
uniform vec2 middle; // of what can be seen, in the world
uniform vec4 mist = vec4(0.0);
uniform vec2 mist_drift;
uniform float clouds = 0.0;
uniform float flash = 0.0;
uniform float hue = 0.0; // turns all colours, 1 is once around
uniform int season = 0; // Season.Kind
uniform sampler2D mist_picture : filter_nearest, repeat_enable;
uniform sampler2D cloud_picture : filter_nearest, repeat_enable;

const int COLUMNS = 32;
const int PHASES = 8;

varying vec2 place;

void vertex() {
	place = (MODEL_MATRIX * vec4(VERTEX, 0.0, 1.0)).xy;
}

vec4 tile(int number, ivec2 pixel, int phase) {
	number += number >= still ? phase * moving : 0;
	return texelFetch(sheet, ivec2(number % COLUMNS, number / COLUMNS) * 16 + pixel, 0);
}

// Only what is green changes with the year. The brightness stays, so every pixel keeps its shape.
vec3 dress(vec3 color, bool is_plant) {
	float high = max(color.r, max(color.g, color.b));
	float low = min(color.r, min(color.g, color.b));
	float green = smoothstep(0.02, 0.1, color.g - max(color.r, color.b) + 0.04) * smoothstep(0.17, 0.3, (high - low) / max(high, 0.01));
	float light = dot(color, vec3(0.3, 0.59, 0.11));
	vec3 other = color;
	if (season == 4) {
		other = mix(vec3(0.2, 0.28, 0.42), is_plant ? vec3(0.9, 0.95, 1.0) : vec3(0.72, 0.79, 0.9), smoothstep(0.08, is_plant ? 0.62 : 0.55, light));
	} else if (season == 3) {
		vec3 leaves = light < 0.42 ? mix(vec3(0.28, 0.1, 0.08), vec3(0.78, 0.36, 0.14), light / 0.42) : mix(vec3(0.78, 0.36, 0.14), vec3(0.98, 0.82, 0.42), (light - 0.42) / 0.58);
		other = is_plant ? leaves : mix(color, vec3(light * 1.25, light * 1.0, light * 0.5), 0.6);
	} else if (season == 1 && is_plant) {
		other = mix(vec3(0.38, 0.14, 0.3), vec3(1.0, 0.86, 0.92), smoothstep(0.08, 0.7, light));
	}
	return mix(color, other, green);
}

vec3 turn(vec3 color) {
	const vec3 grey = vec3(0.57735);
	float angle = hue * 6.2831853;
	return clamp(color * cos(angle) + cross(grey, color) * sin(angle) + grey * dot(grey, color) * (1.0 - cos(angle)), 0.0, 1.0);
}

float glow(vec4 color) {
	return step(abs(color.a * 255.0 - 254.0), 0.5);
}

void fragment() {
	ivec2 at = clamp(ivec2(floor(fract(place / 256.0) * 256.0)), ivec2(0), ivec2(255));
	ivec2 cell = at / 16;
	ivec2 pixel = at % 16;
	int phase = int(TIME * pace) % PHASES;
	vec4 color;
	float shine;
	if (above) {
		ivec4 top = ivec4(texelFetch(TEXTURE, cell + ivec2(0, 32), 0) * 255.0 + 0.5);
		color = tile(top.r + top.g * 256, pixel, phase);
		shine = glow(color);
		color.rgb = dress(color.rgb, true);
		color.a *= mix(0.45, 1.0, smoothstep(10.0, 30.0, length(place - middle))); // nobody disappears under a tree
	} else {
		ivec4 low = ivec4(texelFetch(TEXTURE, cell, 0) * 255.0 + 0.5);
		ivec4 high = ivec4(texelFetch(TEXTURE, cell + ivec2(0, 16), 0) * 255.0 + 0.5);
		color = tile(low.r + low.g * 256, pixel, phase);
		vec4 edge = tile(low.b + low.a * 256, pixel, phase);
		vec4 second = tile(high.r + high.g * 256, pixel, phase);
		vec4 thing = tile(high.b + high.a * 256, pixel, phase);
		shine = mix(mix(mix(glow(color), glow(edge), edge.a), glow(second), second.a), glow(thing), thing.a);
		color.rgb = dress(mix(mix(color.rgb, edge.rgb, edge.a), second.rgb, second.a), false);
		color.rgb = mix(color.rgb, dress(thing.rgb, true), thing.a);
	}
	if (hue > 0.0) {
		color.rgb = turn(color.rgb);
	}
	vec2 spot = floor(place) + 0.5;
	float light = reach > 0.0 ? 1.0 - smoothstep(reach, reach * 2.0, length(spot - middle)) : 1.0;
	color.rgb *= mix(mix(far.rgb, tint.rgb, light), vec3(1.0), shine);
	if (clouds > 0.0) {
		color.rgb *= 1.0 - clouds * texture(cloud_picture, (spot + floor(vec2(9.0, 3.0) * TIME)) / 256.0).a;
	}
	if (mist.a > 0.0) {
		color.rgb = mix(color.rgb, mist.rgb, mist.a * (1.0 - 0.7 * shine) * texture(mist_picture, (spot - floor(mist_drift * TIME)) / 256.0).a);
	}
	color.rgb *= 1.0 + flash;
	COLOR = color;
}
