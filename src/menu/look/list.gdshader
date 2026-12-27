shader_type canvas_item;
render_mode unshaded;
// Like tint.gdshader, for the rows of a list: they are cut off along two slanted edges. Glyphs, pictures and surfaces alike.

uniform float upper = -9999.0; // edges on the plane, see slant.gd
uniform float lower = 9999.0;

varying vec4 light;
varying vec2 place;

void vertex() {
	light = COLOR;
	place = VERTEX;
}

void fragment() {
	float v = floor(place.y) + floor(floor(place.x) / 12.0);
	if (v < upper || v >= lower) {
		discard;
	}
	vec4 colour = texture(TEXTURE, UV);
	COLOR = vec4(mix(colour.rgb, light.rgb, light.a), colour.a);
}
