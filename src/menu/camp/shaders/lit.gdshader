shader_type canvas_item;
// Everything a lamp can reach. The light comes in steps with a pattern of dots between them, so it looks drawn.
// With a map of directions the side that looks at the lamp is brighter, without one only the edges are.

#include "res://src/menu/camp/shaders/night.gdshaderinc"

uniform sampler2D directions : filter_nearest, hint_default_transparent;
uniform bool has_directions = false;
// How much brighter an edge gets that looks at the lamp, for pictures without a map.
uniform float rim = 0.9;
uniform float steps = 7.0;
// 1: the upper part lies one pixel lower. Switched back and forth this is somebody breathing in the sleep.
uniform float squash = 0.0;
// Row, as a share of the picture, above which that happens.
uniform float chest = 0.62;
// Colour of the night, where no CanvasModulate brings it.
uniform vec3 night = vec3(1.0);
// Drawn twice as large: Scale2x chooses among the neighbours, so that its pixels are as fine as all the others.
uniform bool is_double = false;

varying vec3 skin;

void fragment() {
	if (squash > 0.5 && UV.y < chest) {
		COLOR = texture(TEXTURE, UV - vec2(0.0, TEXTURE_PIXEL_SIZE.y));
	}
	if (is_double) {
		vec2 one = TEXTURE_PIXEL_SIZE;
		vec2 part = fract(UV / one);
		vec4 b = texture(TEXTURE, UV - vec2(0.0, one.y));
		vec4 h = texture(TEXTURE, UV + vec2(0.0, one.y));
		vec4 d = texture(TEXTURE, UV - vec2(one.x, 0.0));
		vec4 f = texture(TEXTURE, UV + vec2(one.x, 0.0));
		vec4 across = part.x < 0.5 ? d : f;
		if (b != h && d != f && across == (part.y < 0.5 ? b : h)) {
			COLOR = across;
		}
	}
	if (has_directions) {
		vec3 way = texture(directions, UV).rgb * 2.0 - 1.0;
		NORMAL = normalize(vec3(way.x, -way.y, way.z));
	} else {
		vec2 one = TEXTURE_PIXEL_SIZE;
		vec2 open = vec2(texture(TEXTURE, UV - vec2(one.x, 0.0)).a - texture(TEXTURE, UV + vec2(one.x, 0.0)).a,
				texture(TEXTURE, UV - vec2(0.0, one.y)).a - texture(TEXTURE, UV + vec2(0.0, one.y)).a);
		open.x *= dFdx(UV.x) < 0.0 ? -1.0 : 1.0; // mirrored pictures
		NORMAL = vec3(open * rim, 1.0);
	}
	skin = COLOR.rgb;
	COLOR.rgb *= night;
}

void light() {
	float share = max(LIGHT_COLOR.r, max(LIGHT_COLOR.g, LIGHT_COLOR.b));
	if (share > 0.004) {
		vec3 way = LIGHT_IS_DIRECTIONAL ? LIGHT_DIRECTION : normalize(LIGHT_POSITION - vec3(LIGHT_VERTEX.xy, 0.0));
		float facing = has_directions ? max(dot(NORMAL, way), 0.0) : max(0.55 + dot(NORMAL.xy, way.xy), 0.0);
		float amount = floor(share * facing * steps + dots(FRAGCOORD.xy) * 0.88) / steps; // very weak light is none
		vec3 plain = mix(skin, vec3(dot(skin, vec3(0.3, 0.59, 0.11))), 0.4); // green grass by a fire is not green
		LIGHT = vec4(plain * LIGHT_COLOR.rgb / share * amount * LIGHT_ENERGY, 1.0);
	}
}
