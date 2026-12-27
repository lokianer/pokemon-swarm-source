class_name WeatherData
extends Resource
## What falls, drifts or rises in the air of an arena.

enum Kind {
	PLAIN, ## Only something to look at.
	RAIN,
	SUN,
	SANDSTORM,
	HAIL,
}

const TITLES: Dictionary[Kind, String] = {
	Kind.RAIN: "Regen",
	Kind.SUN: "Sonne",
	Kind.SANDSTORM: "Sandsturm",
	Kind.HAIL: "Hagel",
}
## Whose attacks are stronger in it.
const STRONGER: Dictionary[Kind, PokeType.Kind] = {
	Kind.RAIN: PokeType.Kind.WATER,
	Kind.SUN: PokeType.Kind.FIRE,
	Kind.SANDSTORM: PokeType.Kind.ROCK,
	Kind.HAIL: PokeType.Kind.ICE,
}

@export var title: String
## Pictures of one flake, side by side.
@export var picture: Texture2D
@export var frames: int = 1
## Pictures per second.
@export var frame_speed: float = 4.0
## Flakes in a view of 480 x 270 pixels.
@export var amount: int = 40
## Pixels per second.
@export var speed: Vector2 = Vector2(-10.0, 30.0)
## Pixels to both sides while falling, and how often per second.
@export var sway: float = 6.0
@export var sway_speed: float = 0.3
@export_range(0.0, 1.0) var alpha: float = 0.8
## Seconds between two flashes of lightning on average. Zero: none.
@export var lightning: float = 0.0
@export var kind: Kind = Kind.PLAIN
## Factor on the light when it comes over an arena that usually has another weather.
@export var tint: Color = Color.WHITE
