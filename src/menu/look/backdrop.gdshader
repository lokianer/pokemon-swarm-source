shader_type canvas_item;
render_mode unshaded;
// The light behind everything: a dark ground, a beam with hard edges, lines of speed along the rise and, towards the
// lower edge, printed dots. Six colours, no gradients.

uniform vec4 ramp[6] : source_color;
uniform vec2 size = vec2(480.0, 270.0);
uniform float focus = 330.0; // where the beam stands, measured along the plane
uniform float beam = 84.0; // half of its width
uniform float pace = 0.0; // runs with the time, faster after a choice
uniform float base = 2.0; // step of the ramp beside the beam
uniform float dots = 1.0; // how high the printed dots reach, 0 for none

float chance(float n) {
	return fract(sin(n * 91.345) * 4745.545);
}

void fragment() {
	vec2 at = floor(UV * size);
	float u = at.x + floor(at.y / 3.0);
	float v = at.y + floor(at.x / 12.0);
	float off = abs(u - focus);
	float level = base;
	if (off < beam || (off >= beam + 5.0 && off < beam + 11.0) || (off >= beam + 16.0 && off < beam + 19.0)) {
		level = base + 1.0;
	}
	if (off < beam * 0.42) {
		level = base + 1.0;
	}
	// Lines of speed: each row has its own length, pace and place.
	float row = floor(v / 5.0);
	float luck = chance(row + 3.0);
	float way = fract((u + pace * (40.0 + 150.0 * luck)) / (170.0 + 260.0 * chance(row + 11.0)) + luck * 7.0);
	float thick = 1.0 + step(0.82, luck);
	if (luck > 0.42 && way < 0.05 + 0.16 * chance(row + 29.0) && mod(v, 5.0) < thick) {
		level += 1.0;
	}
	// Printed dots, larger towards the lower edge.
	float down = (at.y / size.y - (1.0 - 0.62 * dots)) / (0.62 * dots + 0.001);
	if (dots > 0.0 && down > 0.0) {
		vec2 cell = vec2(mod(u + 3.0 * mod(floor(v / 6.0), 2.0), 6.0), mod(v, 6.0)) - 2.5;
		if (dot(cell, cell) < down * down * 15.0) {
			level -= 1.0;
		}
	}
	COLOR = vec4(ramp[int(clamp(level, 0.0, 5.0))].rgb, 1.0);
}
