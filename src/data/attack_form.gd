class_name AttackForm
extends Resource
## What all attacks of one form share: how they reach the enemies and how they grow. AttackBook adds the values of the single move.

@export var form: AttackData.Form = AttackData.Form.SHOT
@export var title: String = "":
	get:
		return Say.text(title)
## First half of the line that describes an attack.
@export var text: String = ""
## Makes all forms equally strong against a crowd. Set by tests/attack_yardstick.gd.
@export var factor: float = 1.0
## Pixels: how far enemies are looked for.
@export var reach: float = 100.0
## Pixels per second, for everything that moves.
@export var speed: float = 150.0
## Seconds until the same enemy can be hit again, 0: only once. For a chain the time from one jump to the next.
@export var again: float = 0.0
## Space between several of them: radians for what flies, pixels for what lies on the ground, seconds between two rings.
@export var spread: float = 0.0
@export var levels: Array[AttackLevel] = []
