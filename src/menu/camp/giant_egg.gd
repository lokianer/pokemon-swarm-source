class_name GiantEgg
extends ColorRect
## One egg, as large as a tree. The middle of its foot is its place.

const AREA: Vector2 = Vector2(144, 146)
const _FOOT: Vector2 = Vector2(72, 146)
const _SHADER: Shader = preload("res://src/menu/camp/shaders/egg.gdshader")
const _MAP: Texture2D = preload("res://assets/menu/camp/egg.png")
const _MARKS: Texture2D = preload("res://assets/menu/camp/marks.png")

var _paint: ShaderMaterial = ShaderMaterial.new()
var _tilt: float = 0.0
var _push: float = 0.0
var _time: float = 0.0


func _init() -> void:
	size = AREA
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	_paint.shader = _SHADER
	tell(&"map", _MAP)
	tell(&"marks", _MARKS)
	material = _paint


## Whose egg it is. `light` is the colour of what comes out, else that of its type.
func hold(number: int, light: PackedColorArray = []) -> void:
	var type: PokeType.Kind = EggPicture.kind(number)
	var picture: HeroPicture = HeroBook.picture(number)
	tell(&"kind", float(type))
	tell(&"ramp", Ramp.of(type))
	tell(&"light", Ramp.of(type) if light.is_empty() else light)
	tell(&"inside", picture)
	tell(&"body", Vector4(picture.body.position.x, picture.body.position.y, picture.body.size.x, picture.body.size.y))


func stand_at(foot: Vector2) -> void:
	position = (foot - _FOOT).round()


## It gets a blow and rocks for a while.
func rock(strength: float) -> void:
	_push += strength * (1.0 if _tilt <= 0.0 else -1.0)


func tell(what: StringName, value: Variant) -> void:
	_paint.set_shader_parameter(what, value)


func _process(delta: float) -> void:
	_time += delta
	_push -= (_tilt * 420.0 + _push * 5.5) * delta # a spring that swings out
	_tilt += _push * delta
	tell(&"tilt", _tilt)
	tell(&"stir", Vector2(roundf(sin(_time * 1.7) * 2.0 + _tilt * 0.4), roundf(sin(_time * 3.1) * 1.2)))
