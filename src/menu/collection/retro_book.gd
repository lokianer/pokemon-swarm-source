class_name RetroBook
extends RefCounted
## How the Pokémon looked in the older games: RetroBook.of(6) are all different pictures of number 6, the oldest first.
##
## They lie in one file: how many there are, for each of them its number, its games as bits and where it ends, then the pictures as
## WebP. tools/fetch_retro.py writes it. Without the file nobody has any.

const _PACK: String = "res://assets/menu/heroes/retro.pack"
const _ENTRY: int = 8 # bytes for each picture in the list
const _TITLES: Array[String] = ["Rot / Blau", "Gelb", "Gold", "Silber", "Kristall", "Rubin / Saphir", "Feuerrot / Blattgrün", "Smaragd",
	"Diamant / Perl", "Platin", "HeartGold / SoulSilver", "Schwarz / Weiß"]
## When they came out in Japan.
const _YEARS: Array[int] = [1996, 1998, 1999, 1999, 2000, 2002, 2004, 2004, 2006, 2008, 2009, 2010]


class Look:
	extends RefCounted
	var games: int = 0 # one bit for each title
	var from: int = 0
	var to: int = 0

	## "Gold, Silber"
	func title() -> String:
		var names: PackedStringArray = []
		for i: int in _TITLES.size():
			if games & 1 << i:
				names.append(Say.text(_TITLES[i]))
		return ", ".join(names)

	func year() -> int:
		for i: int in _YEARS.size():
			if games & 1 << i:
				return _YEARS[i]
		return 0

	func picture() -> HeroPicture:
		var file: FileAccess = FileAccess.open(_PACK, FileAccess.READ)
		file.seek(from)
		var image: Image = Image.new()
		image.load_webp_from_buffer(file.get_buffer(to - from))
		var made: HeroPicture = HeroPicture.new()
		made.set_image(image)
		made.frame = image.get_size()
		made.body = Rect2(Vector2.ZERO, made.frame)
		return made


static var _looks: Dictionary[int, Array] = {}
static var _is_read: bool = false


static func of(number: int) -> Array[Look]:
	if not _is_read:
		_is_read = true
		_read()
	var found: Array[Look] = []
	found.assign(_looks.get(number, []) as Array)
	return found


static func _read() -> void:
	var file: FileAccess = FileAccess.open(_PACK, FileAccess.READ)
	if file == null:
		return
	var count: int = file.get_32()
	var list: PackedByteArray = file.get_buffer(count * _ENTRY)
	var start: int = 4 + count * _ENTRY
	var at: int = start
	for i: int in count:
		var look: Look = Look.new()
		look.games = list.decode_u16(i * _ENTRY + 2)
		look.from = at
		look.to = start + list.decode_u32(i * _ENTRY + 4)
		at = look.to
		(_looks.get_or_add(list.decode_u16(i * _ENTRY), []) as Array).append(look)
