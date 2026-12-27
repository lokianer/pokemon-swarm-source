shader_type canvas_item;
render_mode unshaded;
// Colour of a drawing order = colour of the light, its alpha = how much of the picture's own colours it covers.

varying vec4 light;

void vertex() {
	light = COLOR;
}

void fragment() {
	vec4 colour = texture(TEXTURE, UV);
	COLOR = vec4(mix(colour.rgb, light.rgb, light.a), colour.a);
}
