class_name Sheet
extends Control
## The layers of one picture, from the light at the back to the words in front. A PageView says what is on them.

const _AREA: Vector2 = Vector2(272, 232) # of the big picture: larger than a sprite, for its shadow
const _CORNER: Vector2 = Vector2(40, 20)
const _FRAME: float = 64.0

static var _bodies: Dictionary[Texture2D, Rect2] = {}

var view: PageView = PageView.new()
var herd: Herd

var _species: PackedInt32Array = []
var _unknown: PackedInt32Array = []
var _split: float = 9999.0 # runners below this height are in front of the big picture
var _back: Color = Color(0, 0, 0, 0)
var _front: Color = Color(0, 0, 0, 0)
var _shape: Color = Color(0, 0, 0, 0)
var _hero_at: Vector2 = Vector2.ZERO
var _hero_from: Vector2 = Vector2.ZERO
var _hero_calm: float = 1.0
var _hero_moves: bool = true # it has a second frame, the pictures of older games have none

@onready var _living: TextureRect = $Living
@onready var _backdrop: ColorRect = $Backdrop
@onready var _shade: ColorRect = $Shade
@onready var _behind: Control = $Behind
@onready var _list: Control = $List
@onready var _surfaces: Control = $Surfaces
@onready var _hero: ColorRect = $Hero
@onready var _before: Control = $Before
@onready var _logo: Control = $Logo
@onready var _words: Control = $Words


func _ready() -> void:
	_behind.draw.connect(func() -> void: _draw_herd(_behind, -999.0, _split))
	_before.draw.connect(func() -> void: _draw_herd(_before, _split, 9999.0))
	_list.draw.connect(func() -> void: view.draw_list(_list))
	_surfaces.draw.connect(func() -> void: view.draw_surfaces(_surfaces))
	_logo.draw.connect(func() -> void: view.draw_logo(_logo))
	_words.draw.connect(func() -> void: view.draw_words(_words))
	set_process(false)


## `living` is the moving picture behind it, if the view has one.
func show_view(next: PageView, with: Herd, living: Texture2D = null) -> void:
	view = next
	herd = with
	view.sheet = self
	view.ramp = Ramp.of(view.kind)
	_backdrop.hide()
	_shade.hide()
	_hero.hide()
	_living.texture = living
	_living.visible = living != null
	_species = []
	_unknown = []
	_split = 9999.0
	_tell(_backdrop, &"ramp", view.ramp)
	_tell(_logo, &"ramp", view.ramp)
	view.set_up()
	_list.visible = view.list_edges() != Vector2.ZERO
	_tell(_list, &"upper", view.list_edges().x)
	_tell(_list, &"lower", view.list_edges().y)
	set_process(true)
	_logo.queue_redraw()
	_refresh()


## What was cut away is not needed any more, and neither is its page.
func forget() -> void:
	set_process(false)
	view = PageView.new()


func _process(delta: float) -> void:
	view.age += delta
	view.awake -= delta
	view.step(delta)
	_refresh()


func _refresh() -> void:
	_tell(_backdrop, &"pace", herd.pace)
	if _hero.visible:
		_hero.position = (_hero_at + view.hero_way(_hero_from)).round()
		var frame: float = 1.0 if view.age > 0.16 and view.age < 0.62 and _hero_calm > 0.0 and _hero_moves else 0.0
		_tell(_hero, &"cell", Vector2(frame, 0.0))
		_tell(_hero, &"breath", (1.0 + sin(view.age * 2.4)) * 1.5 * _hero_calm)
	for layer: Control in [_behind, _before]:
		layer.queue_redraw()
	if _list.visible:
		_list.queue_redraw()
	if view.awake > 0.0 or view.are_surfaces_moving:
		_surfaces.queue_redraw()
	if view.awake > 0.0 or view.are_words_moving:
		_words.queue_redraw()


## The light: where the beam stands on the plane, half of its width, the step of the ramp beside it, height of the dots.
func light(focus: float, beam: float, base: float = 2.0, dots: float = 1.0) -> void:
	_backdrop.show()
	_tell(_backdrop, &"size", view.size)
	_tell(_backdrop, &"focus", focus)
	_tell(_backdrop, &"beam", beam)
	_tell(_backdrop, &"base", base)
	_tell(_backdrop, &"dots", dots)


## The big picture. `feet` is the middle of the sprite at the ground; it comes from the side by `from` pixels.
func hero(texture: Texture2D, feet: Vector2, times: int = 3, from: Vector2 = Vector2(46, -4), calm: float = 1.0) -> void:
	_hero.show()
	_hero_calm = calm
	var used: Rect2 = body(texture)
	_hero_at = (feet - Vector2(used.get_center().x, used.end.y) * times - _CORNER).round()
	_hero_from = from
	_hero.size = _AREA
	_tell(_hero, &"sheet", texture)
	_tell(_hero, &"size", _AREA)
	_tell(_hero, &"corner", _CORNER)
	_tell(_hero, &"times", float(times))
	var frame: Vector2 = (texture as HeroPicture).frame if texture is HeroPicture else Vector2(_FRAME, _FRAME)
	_hero_moves = texture.get_width() >= frame.x * 2.0
	_tell(_hero, &"frame", frame)
	_tell(_hero, &"rim", view.ramp[Ramp.GLOW])
	_tell(_hero, &"shadow", view.ramp[Ramp.INK])
	_tell(_hero, &"flat_colour", Color(0, 0, 0, 0))


## Only its shape: it has not been met yet.
func hero_shape(colour: Color) -> void:
	_tell(_hero, &"flat_colour", colour)


## The giant shadow behind it.
func shade(texture: Texture2D, middle: Vector2, times: float, colour: Color) -> void:
	_shade.show()
	var used: Rect2 = body(texture)
	_tell(_shade, &"sheet", texture)
	_tell(_shade, &"size", view.size)
	_tell(_shade, &"times", times)
	_tell(_shade, &"corner", (middle - used.get_center() * times).round())
	_tell(_shade, &"colour", colour)


## Where the gleam on the logo is, in pixels from its left edge.
func gleam(place: float) -> void:
	_tell(_logo, &"gleam", place)


## Which species run, by national number, and in which light at the back and at the front. Those whose feet are below `split`
## pass in front of the big picture.
func swarm(species: PackedInt32Array, split: float, back: Color, front: Color) -> void:
	_species = species
	_split = split
	_back = back
	_front = front


## These are not known yet, so they are only shapes.
func swarm_unknown(species: PackedInt32Array, colour: Color) -> void:
	_unknown = species
	_shape = colour


## The part of the first frame that is not empty.
static func body(texture: Texture2D) -> Rect2:
	if texture is HeroPicture:
		return (texture as HeroPicture).body
	if not _bodies.has(texture):
		_bodies[texture] = Rect2(texture.get_image().get_region(Rect2i(0, 0, int(_FRAME), int(_FRAME))).get_used_rect())
	return _bodies[texture]


func _draw_herd(on: CanvasItem, above: float, below: float) -> void:
	if not _species.is_empty():
		herd.draw(on, _species, above, below, _back, _front, _unknown, _shape)


static func _tell(on: CanvasItem, title: StringName, value: Variant) -> void:
	(on.material as ShaderMaterial).set_shader_parameter(title, value)
