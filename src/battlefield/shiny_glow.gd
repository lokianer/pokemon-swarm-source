class_name ShinyGlow
extends Node2D
## The stars of a shiny Pokémon in a round: a short twinkle now and then, nothing in between. Wild ones have some more, and a golden
## edge around their picture (shiny.gdshader).

const _STAR: Color = Color("fffbe0")
const _GOLD: Color = Color("ffd84a")
const _EVERY: float = 3.0 # seconds from one twinkle to the next
const _LASTS: float = 0.9

var is_wild: bool = true
## See Walker.is_radiant.
var is_radiant: bool = false

var _age: float = 0.0
var _middle: float = 12.0 # pixels above the ground
var _wide: float = 14.0 # half of what it covers


## In front of all of its pictures.
func put_on(walker: Walker) -> void:
	walker.add_child(self)


func shine(kind: SpeciesData) -> void:
	_middle = kind.middle
	_wide = maxf(14.0, kind.radius * 1.5)
	visible = true


func go_out() -> void:
	visible = false


func _process(delta: float) -> void:
	if is_visible_in_tree():
		_age += delta
		queue_redraw()


func _draw() -> void:
	var share: float = fmod(_age, _EVERY if not is_radiant else _EVERY * 0.5) / _LASTS
	if share < 1.0:
		var area: Rect2 = Rect2(-_wide - 4.0, -_middle * 2.0 - 6.0, _wide * 2.0 + 8.0, _middle * 2.0 + 6.0)
		Sparkle.paint(self, area, 6 if is_radiant else 5 if is_wild else 3, _age, sin(share * PI) * (5.0 if is_wild or is_radiant else 4.0), _STAR if not is_radiant else _GOLD)
