class_name Walker
extends Node2D
## A Pokémon seen from above. Shows the walking pictures for the direction it moves in.

const _STEP: float = 9.0 # pixels until the next walking picture
const _FLASH: float = 0.09 # seconds it lights up after a hit
const _DOWN: int = 0 # first picture of each direction
const _UP: int = 2
const _LEFT: int = 4
const _WHITE: ShaderMaterial = preload("res://src/battlefield/white.tres")
const _BRIGHT: ShaderMaterial = preload("res://src/battlefield/flash.tres")
const _SHINY: ShaderMaterial = preload("res://src/battlefield/shiny.tres")

var species: SpeciesData
var facing: Vector2 = Vector2.DOWN

var _row: int = _DOWN
var _walked: float = 0.0
var _white: float = 0.0
var _middle: Vector2 = Vector2.ZERO
var _usual: ShaderMaterial # what the picture wears between two hits
var _glow: ShinyGlow
## It has many stars of the Prestige and glitters like a shiny one, but golden and more.
var is_radiant: bool = false

@onready var _picture: Sprite2D = $Picture


func show_species(next: SpeciesData) -> void:
	species = next
	_wear(next)
	_usual = _SHINY if next.shiny and _is_wild() else null
	_picture.material = _usual
	_light_up(next)
	_middle = Vector2(0, -next.middle)


## Turns and steps for a way of so many pixels.
func walk(way: Vector2) -> void:
	if way.length_squared() < 0.0001:
		_picture.frame = _row
		return
	turn(way)
	_walked = fmod(_walked + way.length(), _STEP * 2.0)
	_picture.frame = _row + (1 if _walked >= _STEP else 0)


func turn(direction: Vector2) -> void:
	facing = direction.normalized()
	if absf(facing.x) > absf(facing.y) * (0.8 if _row == _LEFT else 1.25): # diagonals do not flicker
		_row = _LEFT
		_picture.flip_h = facing.x > 0.0
	else:
		_row = _DOWN if facing.y > 0.0 else _UP
		_picture.flip_h = false


func flash() -> void:
	_white = _FLASH
	_picture.material = _BRIGHT


func fade_flash(delta: float) -> void:
	if _white > 0.0:
		_white -= delta
		if _white <= 0.0:
			_picture.material = _usual


## Middle of the body, for effects and numbers.
func middle() -> Vector2:
	return position + _middle


## Not one of the player's own.
func _is_wild() -> bool:
	return true


func _light_up(kind: SpeciesData) -> void:
	if not kind.shiny and not is_radiant:
		if _glow:
			_glow.go_out()
		return
	if _glow == null:
		_glow = ShinyGlow.new()
		_glow.is_wild = _is_wild()
		_glow.is_radiant = is_radiant
		_glow.put_on(self)
	_glow.shine(kind)


## Changes only the picture. The feet stay where they are, also for the kinds with large pictures.
func _wear(kind: SpeciesData) -> void:
	_picture.texture = kind.sheet
	_picture.scale = Vector2.ONE * kind.picture_scale
	_picture.offset = Vector2(0, 2.0 - kind.record().side * 0.5)
