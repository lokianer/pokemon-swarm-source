class_name TrainerPicture
extends RefCounted
## Paints the trainer of the player: the figure in its colours and on it what it wears. See tools/draw_trainer.py for the sheets.

const SIDE: int = 32
## Pictures of a sheet: down, up and left standing, then two walking ones each.
const FRAMES: int = 9
const _FOLDER: String = "res://assets/people/trainer/%s.png"
const _ERASER: Color = Color(1, 0, 1)
const _ORDER: Array[TrainerBook.Part] = [TrainerBook.Part.BACK, TrainerBook.Part.NECK, TrainerBook.Part.FACE, TrainerBook.Part.HEAD, TrainerBook.Part.HAND]
const _DYED: Array[TrainerBook.Part] = [TrainerBook.Part.HAIR, TrainerBook.Part.CLOTHES, TrainerBook.Part.SKIN, TrainerBook.Part.PANTS] # red of the second sheet, from 1
const _BROW: int = 19 # the first line that belongs to the face
const _KEPT: int = 160

static var _pictures: Dictionary[String, Texture2D] = {}


## Like the big picture of a Pokémon, twice as large as it was drawn. In the second frame it walks.
static func hero(trainer: TrainerLook) -> HeroPicture:
	var key: String = "hero " + trainer.key()
	if not _pictures.has(key):
		var image: Image = paint(trainer, [0, 3])
		var made: HeroPicture = HeroPicture.new()
		var body: Rect2i = image.get_region(Rect2i(0, 0, SIDE, SIDE)).get_used_rect()
		image.resize(SIDE * 4, SIDE * 2, Image.INTERPOLATE_NEAREST)
		made.set_image(image)
		made.body = Rect2(body.position * 2, body.size * 2)
		_keep(key, made)
	return _pictures[key]


## The same, or null if the player does not want to see it.
static func wanted(profile: Profile) -> HeroPicture:
	return hero(profile.trainer) if profile.settings.trainer else null


## Standing and looking at the viewer, as small as it was drawn.
static func small(trainer: TrainerLook) -> Texture2D:
	var key: String = "small " + trainer.key()
	if not _pictures.has(key):
		_keep(key, ImageTexture.create_from_image(paint(trainer, [0])))
	return _pictures[key]


## All frames, for walking around.
static func sheet(trainer: TrainerLook) -> Texture2D:
	var key: String = "sheet " + trainer.key()
	if not _pictures.has(key):
		_keep(key, ImageTexture.create_from_image(paint(trainer, range(FRAMES))))
	return _pictures[key]


static func paint(trainer: TrainerLook, frames: Array) -> Image:
	var figure: StringName = trainer.worn(TrainerBook.Part.FIGURE)
	var style: StringName = trainer.worn(TrainerBook.Part.STYLE)
	var base: Image = _load(figure)
	var parts: Image = _load(figure + "_parts")
	var colours: Array[PackedColorArray] = []
	for part: TrainerBook.Part in _DYED:
		colours.append(TrainerBook.choice(part, trainer.worn(part)).shades)
	var top: int = 0 # the lower half of a sheet is the figure without its head
	var hat: StringName = trainer.worn(TrainerBook.Part.HEAD)
	var is_bared: bool = hat != TrainerBook.NONE and style == TrainerBook.OWN and TrainerBook.BARE.has(figure)
	var bare_colours: Array[PackedColorArray] = []
	if is_bared:
		style = TrainerBook.BARE[figure][0]
		bare_colours = colours.duplicate()
		if bare_colours[0].is_empty():
			bare_colours[0] = TrainerBook.choice(TrainerBook.Part.HAIR, TrainerBook.BARE[figure][1] as StringName).shades
		if bare_colours[2].is_empty():
			bare_colours[2] = _skin(base, parts)
	elif style != TrainerBook.OWN:
		top = SIDE
		if hat != TrainerBook.NONE and TrainerBook.PRESSED.has(style) and _load(hat).get_pixel(0, 0) == _ERASER:
			style = TrainerBook.PRESSED[style]
		if colours[2].is_empty():
			colours[2] = _skin(base, parts) # so that the head has the skin of the body
	var image: Image = Image.create_empty(SIDE * frames.size(), SIDE, false, Image.FORMAT_RGBA8)
	for i: int in frames.size():
		var frame: int = frames[i]
		var view: int = frame if frame < 3 else floori((frame - 3) * 0.5)
		var down: int = TrainerBook.eyes(figure) - 20 + int(frame > 2) # walking ones are one pixel lower
		_dye(image, Vector2i(i * SIDE, 0), base, parts, Vector2i(frame * SIDE, top), colours)
		if is_bared:
			image.fill_rect(Rect2i(i * SIDE, 0, SIDE, _BROW + down), Color(0, 0, 0, 0))
			_dye(image, Vector2i(i * SIDE, down), _load(style), _load(style + "_parts"), Vector2i(view * SIDE, 0), bare_colours, _BROW)
		elif style != TrainerBook.OWN:
			_dye(image, Vector2i(i * SIDE, down), _load(style), _load(style + "_parts"), Vector2i(view * SIDE, 0), colours)
		if hat != TrainerBook.NONE:
			_erase(image, i * SIDE, _load(hat), down)
		for part: TrainerBook.Part in _ORDER:
			if trainer.worn(part) != TrainerBook.NONE:
				_put_on(image, i * SIDE, _load(trainer.worn(part)), view, down - (_lift(hat, style) if part == TrainerBook.Part.HEAD else 0))
	return image


## One picture of a sheet onto what is there, in the chosen colours.
static func _dye(image: Image, to: Vector2i, source: Image, parts: Image, from: Vector2i, colours: Array[PackedColorArray], lines: int = SIDE) -> void:
	for y: int in range(maxi(0, -to.y), mini(lines, SIDE - to.y)):
		for x: int in SIDE:
			var at: Vector2i = from + Vector2i(x, y)
			if source.get_pixelv(at).a8 == 0:
				continue
			var part: Color = parts.get_pixelv(at)
			var shades: PackedColorArray = colours[part.r8 - 1] if part.r8 > 0 else PackedColorArray()
			if part.b8 == 1 and shades.is_empty(): # legs in the colours of the clothes
				shades = colours[1]
			image.set_pixelv(to + Vector2i(x, y), source.get_pixelv(at) if shades.is_empty() else shades[part.g8])


## The three shades a figure was drawn with.
static func _skin(base: Image, parts: Image) -> PackedColorArray:
	var shades: PackedColorArray = TrainerBook.choice(TrainerBook.Part.SKIN, &"light").shades
	for y: int in SIDE:
		for x: int in SIDE * 3:
			var part: Color = parts.get_pixel(x, y)
			if part.r8 == 3:
				shades[part.g8] = base.get_pixel(x, y)
	return shades


## How much higher something sits because of the hair below it. Hats that press the hair down stay where they are.
static func _lift(hat: StringName, style: StringName) -> int:
	if hat in TrainerBook.AROUND or not TrainerBook.HIGH.has(style):
		return 0
	var picture: Image = _load(hat)
	if picture.get_pixel(0, 0) == _ERASER:
		return 0
	return mini(TrainerBook.HIGH[style], picture.get_used_rect().position.y)


## Hair that would look out of a hat, and below its edge what would stand off like a brim. Before anything is put on, because wings and
## the like stay.
static func _erase(image: Image, left: int, hat: Image, down: int) -> void:
	for y: int in range(maxi(0, -down), mini(SIDE, SIDE - down)):
		if hat.get_pixel(0, y) == _ERASER:
			image.fill_rect(Rect2i(left, 0, SIDE, y + down + 1), Color(0, 0, 0, 0))
			for i: int in 3:
				var free: int = 9 - i
				image.fill_rect(Rect2i(left, y + down + 1 + i, free, 1), Color(0, 0, 0, 0))
				image.fill_rect(Rect2i(left + SIDE - free, y + down + 1 + i, free, 1), Color(0, 0, 0, 0))


static func _put_on(image: Image, left: int, thing: Image, view: int, down: int) -> void:
	for y: int in range(maxi(0, -down), mini(SIDE, SIDE - down)):
		for x: int in SIDE:
			var pixel: Color = thing.get_pixel(view * SIDE + x, y)
			if pixel.a8 == 0 or pixel == _ERASER:
				continue
			if pixel.a8 == 255 or image.get_pixel(left + x, y + down).a8 == 0: # the others lie behind the figure
				image.set_pixel(left + x, y + down, Color(pixel, 1.0))


static func _load(name: String) -> Image:
	return (load(_FOLDER % name) as Texture2D).get_image()


static func _keep(key: String, picture: Texture2D) -> void:
	if _pictures.size() >= _KEPT:
		_pictures.erase(_pictures.keys()[0])
	_pictures[key] = picture
