class_name AttackLevel
extends Resource
## Values of an attack at one level.

@export var power: float = 10.0
## Seconds between two uses.
@export var cooldown: float = 1.0
## Claw marks or balls of fire at a time.
@export var count: int = 1
## Enemies a ball of fire flies through before it goes out.
@export var pierce: int = 0
## Pixels around the hit that count.
@export var size: float = 16.0
## Seconds it stays, for pools and what circles the user.
@export var time: float = 0.0
## What the card says about this level.
@export var text: String = "":
	get:
		return Say.text(text)
