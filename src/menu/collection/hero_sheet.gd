class_name HeroSheet
extends Resource
## The big pictures of one generation, each a PNG file taken apart. tools/import_menu.py writes it, HeroBook reads it.
## Normal and shiny share the picture and differ in the colours, so both together need about a kilobyte.

## National number of the first one.
@export var first: int = 1
## What all the files have in common: the beginning, what stands between the colours and the picture, and the end.
@export var head: PackedByteArray = PackedByteArray()
@export var middle: PackedByteArray = PackedByteArray()
@export var tail: PackedByteArray = PackedByteArray()
## For each kind the normal colours, the shiny ones and the picture.
@export var pieces: PackedByteArray = PackedByteArray()
## Where each kind begins in there, and where the last one ends.
@export var starts: PackedInt32Array = PackedInt32Array()
## The part of the first frame that is not empty, four numbers for each kind.
@export var bodies: PackedByteArray = PackedByteArray()

const _COLOURS: int = 60 # bytes: 16 colours and what a PNG file adds to them


func has(number: int) -> bool:
	return number >= first and number < first + starts.size() - 1


## The PNG file of this kind.
func file(number: int, shiny: bool) -> PackedByteArray:
	var at: int = starts[number - first]
	var colours: int = at + (_COLOURS if shiny else 0)
	return head + pieces.slice(colours, colours + _COLOURS) + middle + pieces.slice(at + 2 * _COLOURS, starts[number - first + 1]) + tail


func body(number: int) -> Rect2:
	var at: int = (number - first) * 4
	return Rect2(bodies[at], bodies[at + 1], bodies[at + 2], bodies[at + 3])
