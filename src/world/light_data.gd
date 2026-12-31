class_name LightData
extends Resource
## How bright an arena is. Only the ground gets dark, the Pokémon on it stay as bright as ever.

@export var tint: Color = Color(0.9, 0.92, 0.94)
## Turns all colours of the ground, 1 is once around.
@export_range(0.0, 1.0) var hue: float = 0.0
## Colour of the ground far away from the player.
@export var far: Color = Color(0.9, 0.92, 0.94)
## Pixels around the player with the full tint. Zero: the same light everywhere.
@export var reach: float = 0.0
## Mist over the ground. Alpha: how thick.
@export var mist: Color = Color(1.0, 1.0, 1.0, 0.0)
## Pixels per second.
@export var mist_drift: Vector2 = Vector2(6.0, 2.0)
## Shadows of clouds that drift over the ground.
@export_range(0.0, 1.0) var clouds: float = 0.0
