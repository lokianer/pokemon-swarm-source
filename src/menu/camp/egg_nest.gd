class_name EggNest
extends Node2D
## A giant egg in its nest. The foot of the nest is its place.

const TALL: float = 158.0 # from the foot of the nest to the top of the egg
const MIDDLE: Vector2 = Vector2(0, -92) # of the egg
const _EGG_FOOT: Vector2 = Vector2(0, -20)
const _NEST_MIDDLE: Vector2 = Vector2(0, -31)
const _DARK: Vector3 = Vector3(0.2, 0.25, 0.47)

var egg: GiantEgg = GiantEgg.new()

var _light: Lamp = Lamp.new()


## `is_alone`: no CanvasModulate makes it night around here.
func _init(is_alone: bool) -> void:
	add_child(_layer("back", is_alone))
	add_child(egg)
	egg.stand_at(_EGG_FOOT)
	add_child(_layer("front", is_alone))
	_light.reach = 130.0
	_light.position = Vector2(0, -44)
	_light.height = 90.0
	_light.strength = 0.0
	add_child(_light)


## Light from the egg on the nest.
func light_up(tint: Color, strength: float) -> void:
	_light.color = tint
	_light.strength = strength


func _layer(title: String, is_alone: bool) -> LitSprite:
	var layer: LitSprite = LitSprite.new()
	layer.texture = load("res://assets/menu/camp/nest_large_%s.png" % title)
	layer.directions = load("res://assets/menu/camp/nest_large_%s_n.png" % title)
	layer.position = _NEST_MIDDLE + Vector2(-0.5, 0)
	if is_alone:
		layer.night = _DARK
	return layer
