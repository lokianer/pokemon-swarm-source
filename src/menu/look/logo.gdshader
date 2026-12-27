shader_type canvas_item;
render_mode unshaded;
// The logo is stored as steps of a ramp, so it shines in the light of the stage. A gleam runs over it now and then.

uniform vec4 ramp[6] : source_color;
uniform float gleam = -100.0; // place of the gleam in pixels of the picture

void fragment() {
	vec4 colour = texture(TEXTURE, UV);
	vec2 at = floor(UV / TEXTURE_PIXEL_SIZE);
	at.y = mod(at.y, 0.5 / TEXTURE_PIXEL_SIZE.y);
	float level = floor(colour.r * 5.1 + 0.5);
	float off = at.x + floor(at.y / 3.0) - gleam;
	if (level >= 3.0 && ((off > 0.0 && off < 16.0) || (off > 21.0 && off < 26.0))) {
		level = min(level + 1.0, 5.0);
	}
	COLOR = vec4(ramp[int(level)].rgb, colour.a);
}
