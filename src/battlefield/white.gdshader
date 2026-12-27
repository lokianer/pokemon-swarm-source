shader_type canvas_item;
// Keeps the outline and paints everything white: completely while evolving, only partly for a moment after a hit. A whole
// crowd that turns completely white would be a flash in a dark room.

uniform float share : hint_range(0.0, 1.0) = 1.0;

void fragment() {
	COLOR.rgb = mix(COLOR.rgb, vec3(1.0), share);
}
