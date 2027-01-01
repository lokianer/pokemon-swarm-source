class_name HeroPicture
extends ImageTexture
## A species as a big picture: two frames side by side, 64 x 64 each. In the second one it moves, if it has one of its own.

## How large a frame is.
var frame: Vector2 = Vector2(64, 64)
## The part of the first frame that is not empty.
var body: Rect2 = Rect2(0, 0, 64, 64)
