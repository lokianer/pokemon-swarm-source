// Small helpers for everything that is painted by a shader in the night world. All of it works on whole game pixels,
// and soft changes are done with a pattern of dots instead of in-between colours, like in a drawn picture.

float dots(vec2 pixel) {
	const float order[16] = float[16](0.0, 8.0, 2.0, 10.0, 12.0, 4.0, 14.0, 6.0, 3.0, 11.0, 1.0, 9.0, 15.0, 7.0, 13.0, 5.0);
	ivec2 p = ivec2(pixel) & ivec2(3);
	return (order[p.y * 4 + p.x] + 0.5) / 16.0;
}

float chance(vec2 p) {
	vec3 q = fract(vec3(p.xyx) * 0.1031);
	q += dot(q, q.yzx + 33.33);
	return fract((q.x + q.y) * q.z);
}

float clouds(vec2 p) {
	vec2 cell = floor(p);
	vec2 at = p - cell;
	at = at * at * (3.0 - 2.0 * at);
	return mix(mix(chance(cell), chance(cell + vec2(1.0, 0.0)), at.x), mix(chance(cell + vec2(0.0, 1.0)), chance(cell + vec2(1.0, 1.0)), at.x), at.y);
}
