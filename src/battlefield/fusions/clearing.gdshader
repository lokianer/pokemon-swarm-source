shader_type canvas_item;
// Fused attacks fill the screen. Around their user they become transparent, or nobody could see where the user is.

uniform vec2 middle = vec2(0.0);
// Pixels from the user up to which they are faintest, and from which on they are complete.
uniform float near = 15.0;
uniform float far = 34.0;
uniform float faintest : hint_range(0.0, 1.0) = 0.12;

varying vec2 place;

void vertex() {
	place = VERTEX;
}

void fragment() {
	COLOR.a *= mix(faintest, 1.0, smoothstep(near, far, distance(floor(place) + 0.5, middle)));
}
