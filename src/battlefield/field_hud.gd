class_name FieldHud
extends CanvasLayer
## What lies over the battlefield: its lettering, a dark or a warm light, and the curtain between two arenas.

const _CURTAIN_TIME: float = 0.4 # seconds until everything is black
const _GLOW: Color = Color(1.0, 0.94, 0.8, 0.34)
const _GLOW_TIME: float = 0.7

var _dim_goal: float = 0.0
var _curtain_goal: float = 0.0

@onready var _dim: ColorRect = $Root/Dim
@onready var _white: ColorRect = $Root/White
@onready var _curtain: ColorRect = $Root/Curtain
@onready var _letters: FieldLetters = $Root/Letters
@onready var _arrows: WayArrows = $Root/Arrows
@onready var map: MiniMap = $Root/Map


func show_leader(species: SpeciesData) -> void:
	_letters.ramp = Ramp.of(species.types[0])


func show_title(title: String, hint: String, type: PokeType.Kind) -> void:
	_letters.show_title(title, hint, type)


func hide_title() -> void:
	_letters.hide_title()


## Everything becomes black, for the way to another arena.
func close_curtain() -> void:
	_curtain_goal = 1.0


func open_curtain() -> void:
	_curtain_goal = 0.0


func show_banner(text: String) -> void:
	_letters.show_news(text)


func show_boss(record: SpeciesRecord, is_legend: bool, share: float, partner: SpeciesRecord = null) -> void:
	_letters.show_boss(record, is_legend, share, partner)


## Arrows with this letter to those of them who are out of sight.
func point_to(targets: Array[Enemy], view: Rect2, letter: String, is_urgent: bool = false) -> void:
	_arrows.targets = targets
	_arrows.view = view
	_arrows.letter = letter
	_arrows.is_urgent = is_urgent


## The leader is in the middle. Balls and other things by their places in the world.
func show_map(world: World, middle: Vector2, balls: Array[Vector2], others: Dictionary[Vector2, Color], places: Dictionary[Vector2, Color] = {}, knows_all: bool = false) -> void:
	map.world = world
	map.middle = middle
	map.balls = balls
	map.others = others
	map.places = places
	map.knows_all = knows_all


## Stays at the upper edge until it is empty.
func show_count(text: String) -> void:
	_letters.show_count(text)


## So many pixels in the upper left corner are taken, the boss comes beside them.
func make_room(pixels: float) -> void:
	_letters.taken = pixels


func hide_boss() -> void:
	_letters.hide_boss()


func dim(alpha: float) -> void:
	_dim_goal = alpha


## Soft and warm: a white screen would hurt in a dark room.
func flash() -> void:
	_white.color = _GLOW


func _process(delta: float) -> void:
	_dim.color.a = move_toward(_dim.color.a, _dim_goal, delta * 1.5)
	_white.color.a = move_toward(_white.color.a, 0.0, delta * _GLOW.a / _GLOW_TIME)
	_curtain.color.a = move_toward(_curtain.color.a, _curtain_goal, delta / _CURTAIN_TIME)
