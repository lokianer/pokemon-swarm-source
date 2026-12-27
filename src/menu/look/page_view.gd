class_name PageView
extends RefCounted
## What one screen shows while one entry is marked. It puts the pictures on the layers of a sheet and draws the surfaces
## and the words. Made new for every choice; the sheet it replaces is cut away.

const _AWAKE: float = 2.0 # seconds until everything on a page stands in its place

## The type whose light fills the screen.
var kind: PokeType.Kind = PokeType.Kind.NORMAL
var ramp: PackedColorArray = Ramp.of(PokeType.Kind.NORMAL)
## Game pixels.
var size: Vector2 = Vector2(480, 270)
var sheet: Sheet
## A picture that moves on its own and fills the screen behind everything else. Any Control, on either screen. If the next
## view has the same one, it simply goes on. It is drawn in a viewport of its own: living.get_viewport().get_texture().
var living: Control
## This screen lies directly below the other one, on the same display. Then its upper edge is slanted as well.
var is_joined: bool = false
## There is nothing here: fingers reach the battlefield or the control panel below.
var is_empty: bool = false
## The battlefield can be seen between the surfaces.
var shows_field: bool = false
## Words and surfaces are only drawn again as long as something arrives, or always if they move on their own.
var are_words_moving: bool = false
var are_surfaces_moving: bool = false
## Seconds since it was shown.
var age: float = 0.0
## Seconds for which everything is still drawn again.
var awake: float = _AWAKE


## Room for a picture beside the words. Otherwise it stands below them.
func is_wide() -> bool:
	return size.x >= 400.0


## Neither beside nor below the words is much room: the big Pokémon is only twice its size there.
func is_small() -> bool:
	return not is_wide() and size.y < 300.0


## Picture, light and swarm. Called once, as soon as the sheet belongs to this view.
func set_up() -> void:
	pass


func step(_delta: float) -> void:
	pass


## Something is different: draw everything again.
func wake() -> void:
	awake = _AWAKE


## How far the big Pokémon is from its place while it arrives. `from` is where it comes from.
func hero_way(from: Vector2) -> Vector2:
	return from * (1.0 - arrival(0.0, 0.42))


## Dark surfaces, behind the big Pokémon.
func draw_surfaces(_on: CanvasItem) -> void:
	pass


## Below the surfaces, cut off at list_edges().
func draw_list(_on: CanvasItem) -> void:
	pass


func draw_logo(_on: CanvasItem) -> void:
	pass


## Words and small pictures, in front of everything.
func draw_words(_on: CanvasItem) -> void:
	pass


## Upper and lower edge of the list on the slanted plane, nothing if there is none.
func list_edges() -> Vector2:
	return Vector2.ZERO


## The entries for the thumb: their outlines on the screen.
func outlines() -> Dictionary[StringName, PackedVector2Array]:
	return {}


## The entry that lies there, or "".
func entry_at(at: Vector2) -> StringName:
	var all: Dictionary[StringName, PackedVector2Array] = outlines()
	for entry: StringName in all:
		if Geometry2D.is_point_in_polygon(at, all[entry]):
			return entry
	return &""


## An entry is marked as soon as a finger lies on it. Not in a list, where the finger may want to pull.
func marks_at_once(_entry: StringName) -> bool:
	return true


## Moves the mark without a new view. False if this view cannot do that.
func show_mark(_entry: StringName) -> bool:
	return false


## A finger touches down, moves and is lifted. dragged() says whether the movement was used: then it is no tap any more.
func touched(_at: Vector2) -> void:
	pass


func dragged(_at: Vector2, _way: Vector2) -> bool:
	return false


func lifted() -> void:
	pass


## A tap on an entry. Says whether the place mattered; otherwise the entry is chosen.
func pressed(_at: Vector2) -> bool:
	return false


## A tap beside all entries, or the button for choosing on a page without any.
func tap() -> void:
	pass


## 0 to 1 while something appears that begins after `wait` seconds and takes `time` seconds. Quick at first, then calm.
func arrival(wait: float, time: float) -> float:
	var share: float = clampf((age - wait) / time, 0.0, 1.0)
	return 1.0 - pow(1.0 - share, 3.0)
