class_name EggPicture
extends RefCounted
## Small eggs for the entries, in the colours of the type. Whoever is inside can be seen through the shell: as a shape, or
## in its own colours if it has been met already.

const _SIZE: Vector2i = Vector2i(46, 56) # of an egg in eggs.png, one for each type
const _MIDDLE: Vector2i = Vector2i(23, 32)
const _WALL: int = 2 # pixels
const _HIDDEN: float = 0.75 # how dark the shape of a stranger is
const _EGGS: Texture2D = preload("res://assets/menu/camp/eggs.png")

static var _made: Dictionary[String, Texture2D] = {}


## The type of an egg: the one that says more, if somebody is normal and something else.
static func kind(number: int) -> PokeType.Kind:
	var types: Array[PokeType.Kind] = SpeciesBook.record(number).types
	return types[1] if types[0] == PokeType.Kind.NORMAL and types.size() > 1 else types[0]


static func of(number: int, is_met: bool) -> Texture2D:
	var key: String = "%d %s" % [number, is_met]
	if not _made.has(key):
		var egg: Image = _read(_EGGS).get_region(Rect2i(Vector2i(kind(number) * _SIZE.x, 0), _SIZE))
		var body: Rect2i = Rect2i(HeroBook.picture(number).body)
		var who: Image = _read(HeroBook.picture(number))
		var ink: Color = Ramp.of(kind(number))[Ramp.INK]
		var picture: Image = egg.duplicate() as Image
		for y: int in range(_WALL, _SIZE.y - _WALL):
			for x: int in range(_WALL, _SIZE.x - _WALL):
				var from: Vector2i = Vector2i(x, y) - _MIDDLE + body.get_center()
				if body.has_point(from) and who.get_pixelv(from).a > 0.5 and _is_inside(egg, x, y):
					picture.set_pixel(x, y, who.get_pixelv(from) if is_met else egg.get_pixel(x, y).lerp(ink, _HIDDEN))
		_made[key] = ImageTexture.create_from_image(picture)
	return _made[key]


## Only the shape of somebody nobody has seen yet.
static func shape(number: int) -> Texture2D:
	var key: String = "shape %d" % number
	if not _made.has(key):
		var ink: Color = Ramp.of(kind(number))[Ramp.INK]
		var picture: Image = _read(HeroBook.picture(number)).get_region(Rect2i(0, 0, 64, 64))
		for y: int in 64:
			for x: int in 64:
				if picture.get_pixel(x, y).a > 0.5:
					picture.set_pixel(x, y, ink)
		_made[key] = ImageTexture.create_from_image(picture)
	return _made[key]


static func _is_inside(egg: Image, x: int, y: int) -> bool:
	return egg.get_pixel(x - _WALL, y).a > 0.5 and egg.get_pixel(x + _WALL, y).a > 0.5 and egg.get_pixel(x, y - _WALL).a > 0.5 and egg.get_pixel(x, y + _WALL).a > 0.5


static func _read(texture: Texture2D) -> Image:
	var picture: Image = texture.get_image()
	if picture.is_compressed():
		picture.decompress()
	picture.convert(Image.FORMAT_RGBA8)
	return picture
