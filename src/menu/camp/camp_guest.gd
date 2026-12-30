class_name CampGuest
extends Node2D
## A Pokémon in the camp. Far away it is the small picture that walks and sleeps, closer its big one, and very close that one
## twice as large. Its feet are its place.

enum View { FRONT = 0, BACK = 2, SIDE = 4 }

const _SPEED: float = 46.0 # pixels per second
const _STEP: float = 6.0 # pixels until the next walking picture
const _BREATH: float = 1.25 # seconds
const _DREAM: float = 2.8 # seconds between two z
const _FALL: float = 520.0 # pixels per second squared
const _SHADOW: Texture2D = preload("res://assets/ui/shadow.png")

## Only for the small picture, and only while it stands still.
var view: View = View.FRONT
var looks_right: bool = false
var is_asleep: bool = false
## Where it wants to be. It walks there.
var goal: Vector2

var _is_person: bool = false
var _times: int = 0 # how large its big picture is, 0: the small one
var _aside: float = 0.0 # from the middle of the big picture to that of the body
var _picture: LitSprite = LitSprite.new()
var _foot: float = 0.0
var _time: float = randf() * 10.0
var _walked: float = 0.0
var _height: float = 0.0
var _rise: float = 0.0


func _init(number: int, is_shiny: bool = false, times: int = 0, person: Texture2D = null) -> void:
	_times = times
	_is_person = person != null
	var shadow: Sprite2D = Sprite2D.new()
	shadow.texture = _SHADOW
	if _is_person:
		_picture.texture = person
		_picture.hframes = TrainerPicture.FRAMES
		_picture.is_double = true
		_foot = (2.0 - TrainerPicture.SIDE * 0.5) * 2.0
		shadow.scale = Vector2(2, 2)
	elif times > 0:
		var close: HeroPicture = HeroBook.picture(number, is_shiny)
		_picture.texture = close
		_picture.hframes = 2
		_picture.is_double = times == 2
		_aside = roundf(close.get_height() * 0.5 - close.body.get_center().x)
		_foot = (close.get_height() * 0.5 - close.body.end.y) * times
		shadow.scale = Vector2(roundf(close.body.size.x / 16.0) * 0.5 + 0.5, 1.5) * times
	else:
		var record: SpeciesRecord = SpeciesBook.record(number)
		_picture.texture = record.picture(is_shiny)
		_picture.hframes = 6
		_foot = 2.0 - record.side * 0.5
	add_child(shadow)
	add_child(_picture)


func _ready() -> void:
	_pose(0.0)


## The trainer of the player, see TrainerPicture.sheet().
static func trainer(sheet: Texture2D) -> CampGuest:
	return CampGuest.new(0, false, 0, sheet)


## Is there at once, without walking.
func stand_at(place: Vector2) -> void:
	position = place
	goal = place


## Jumps up, so many pixels.
func hop(high: float) -> void:
	if _height <= 0.0:
		_rise = sqrt(2.0 * _FALL * high)
		_height = 0.01


func _process(delta: float) -> void:
	_time += delta
	if _height > 0.0:
		_height += _rise * delta
		_rise -= _FALL * delta
	_pose(delta)
	if is_asleep:
		queue_redraw()


func _pose(delta: float) -> void:
	var way: Vector2 = goal - position
	var is_moving: bool = way.length() > 1.0
	if is_moving:
		var stride: Vector2 = way.limit_length(_SPEED * delta)
		position += stride
		_walked += stride.length()
		if _times > 0: # the big ones have no walking pictures, so they come hopping
			hop(5.0)
	var is_calm: bool = _height <= 0.0 and not is_moving
	var to_the_right: bool = way.x > 0.0 if is_moving else looks_right
	if _is_person:
		_picture.frame = 3 + View.SIDE + floori(_walked / _STEP) % 2 if is_moving else floori(view * 0.5)
		_picture.flip_h = to_the_right and (is_moving or view == View.SIDE)
	elif _times > 0:
		_picture.frame = 1 if _height > 0.0 and not is_moving else 0
		_picture.flip_h = to_the_right
		_picture.offset.x = -_aside if to_the_right else _aside
	elif is_moving:
		_picture.frame = View.SIDE + floori(_walked / _STEP) % 2
		_picture.flip_h = to_the_right
	else:
		_picture.frame = view + (1 if _height > 0.0 else 0)
		_picture.flip_h = looks_right and view == View.SIDE
	_picture.position = Vector2(0, _foot - roundf(maxf(_height, 0.0)))
	_picture.breathe(is_calm and fmod(_time, _BREATH * 2.0) < _BREATH)


## Two z that rise from a sleeper.
func _draw() -> void:
	if not is_asleep or goal.distance_to(position) > 1.0:
		return
	for i: int in 2:
		var share: float = fmod(_time / _DREAM + i * 0.5, 1.0)
		var at: Vector2 = Vector2(6.0 + roundf(sin(share * 7.0) * 2.0 + share * 6.0), _foot - 9.0 - roundf(share * 16.0))
		Lettering.write(self, Lettering.FINE, at, "z", Color(0.78, 0.85, 1.0, 1.0 if share < 0.7 else 0.45))
