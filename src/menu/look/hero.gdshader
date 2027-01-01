shader_type canvas_item;
render_mode unshaded;
// A battle sprite, two or three times as large. Scale2x and Scale3x choose among the neighbours of each source pixel, so the
// result has only colours of the sprite and pixels as fine as everything else on the screen, without larger files.

uniform sampler2D sheet : filter_nearest, repeat_disable; // frames side by side, 64 x 64 each, shiny colours below
uniform vec2 frame = vec2(64.0); // size of a frame, the pictures of older games have other ones
uniform vec2 cell = vec2(0.0);
uniform vec2 size = vec2(240.0, 216.0); // of this area, in game pixels
uniform vec2 corner = vec2(24.0, 12.0); // of the sprite in it
uniform float times = 3.0;
uniform float breath = 0.0; // pixels the upper part sinks
uniform vec4 rim : source_color = vec4(1.0);
uniform vec4 shadow : source_color = vec4(0.0);
uniform vec2 shadow_way = vec2(9.0, 5.0);
uniform vec4 flat_colour : source_color = vec4(0.0); // alpha: how much the picture becomes one colour

vec4 source(vec2 q) {
	if (q.x < 0.0 || q.y < 0.0 || q.x > frame.x - 1.0 || q.y > frame.y - 1.0) {
		return vec4(0.0);
	}
	return texelFetch(sheet, ivec2(q + cell * frame), 0);
}

vec4 sprite(vec2 p) {
	p.y -= floor(breath * clamp(1.15 - p.y / (frame.y * times), 0.0, 1.0) + 0.5);
	vec2 q = floor(p / times);
	vec2 r = p - q * times;
	vec4 e = source(q);
	vec4 b = source(q + vec2(0.0, -1.0));
	vec4 h = source(q + vec2(0.0, 1.0));
	vec4 d = source(q + vec2(-1.0, 0.0));
	vec4 f = source(q + vec2(1.0, 0.0));
	if (b == h || d == f) {
		return e;
	}
	vec4 across = r.x < 1.0 ? d : f; // the neighbours on the side of this pixel
	vec4 upright = r.y < 1.0 ? b : h;
	bool corner_x = r.x < 1.0 || r.x > times - 1.5;
	bool corner_y = r.y < 1.0 || r.y > times - 1.5;
	if (corner_x && corner_y) {
		return across == upright ? across : e;
	}
	if (corner_x) {
		vec4 up = source(q + vec2(r.x < 1.0 ? -1.0 : 1.0, -1.0));
		vec4 down = source(q + vec2(r.x < 1.0 ? -1.0 : 1.0, 1.0));
		return (across == b && e != down) || (across == h && e != up) ? across : e;
	}
	if (corner_y) {
		vec4 left = source(q + vec2(-1.0, r.y < 1.0 ? -1.0 : 1.0));
		vec4 right = source(q + vec2(1.0, r.y < 1.0 ? -1.0 : 1.0));
		return (upright == d && e != right) || (upright == f && e != left) ? upright : e;
	}
	return e;
}

void fragment() {
	vec2 p = floor(UV * size) - corner;
	vec4 colour = sprite(p);
	if (colour.a > 0.5) {
		COLOR = vec4(mix(colour.rgb, flat_colour.rgb, flat_colour.a), 1.0);
	} else if (rim.a > 0.0 && (sprite(p + vec2(2.0, 2.0)).a > 0.5 || sprite(p + vec2(1.0, 1.0)).a > 0.5)) {
		COLOR = rim;
	} else if (shadow.a > 0.0 && sprite(p - shadow_way).a > 0.5) {
		COLOR = shadow;
	} else {
		COLOR = vec4(0.0);
	}
}
