class_name WaveData
extends Resource
## One of the waves of a stage. Says how many come, not who: that is decided by the ground.

## Compared with the average of this moment.
@export var amount: float = 1.0
## Size of the ring that closes in at the beginning, compared with the usual ring. 0: none.
@export var ring: float = 0.0
## A rush of one single family can break out in it.
@export var can_rush: bool = false
