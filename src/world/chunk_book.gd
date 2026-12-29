class_name ChunkBook
extends Resource
## The pieces an arena is put together from, drawn as text. ChunkLayout lays them side by side.
##
## First come the letters: `ground p path` is a ground by its tiles, `thing b bush|rock|-` a thing or one of several by chance,
## `wall # cliff` a wall by its tiles.
## Then the pieces: `== Title | kind way | path ns,ew | water none | weight 2` and below it one line for every row of cells. A line has the
## things, one letter per cell at the upper left of the footprint, and in the upper half in front of them the floor, one letter per plot
## of 2 x 2 cells. A piece is 16 x 16 cells, a big one 32 x 32.
##
## Ways and brooks leave a piece in the middle of a side. `path` and `water` tell to which sides, `any` is every way there is. In the
## floor N E S W are way only if it leaves to that side, 1 2 3 4 are water in the same manner, otherwise the lowest ground.

const PLOTS: int = 8
const SIDES: String = "nesw"
const _WAYS: String = "NESW"
const _WATERS: String = "1234"

enum Kind { QUIET, WAY, PLACE, WATER, BIG }

@export_multiline var text: String = ""


class Piece:
	extends RefCounted
	var title: String
	var kind: Kind = Kind.QUIET
	var weight: float = 1.0
	## Plots per side.
	var side: int = PLOTS
	## Bits of the sides in the order of SIDES. Every piece fits at least one of them.
	var paths: PackedInt32Array = [0]
	var waters: PackedInt32Array = [0]
	## Letters, row by row.
	var floors: PackedStringArray = []
	var things: PackedStringArray = []

	## The same with left and right swapped.
	func mirrored(widths: Dictionary[String, int]) -> Piece:
		var other: Piece = Piece.new()
		other.title = title
		other.kind = kind
		other.weight = weight
		other.side = side
		for mask: int in paths:
			other.paths.append(_turned(mask))
		for mask: int in waters:
			other.waters.append(_turned(mask))
		other.paths.remove_at(0)
		other.waters.remove_at(0)
		for row: String in floors:
			var turned: String = row.reverse()
			for pair: String in ["EW", "24"]:
				turned = turned.replace(pair[0], "?").replace(pair[1], pair[0]).replace("?", pair[1])
			other.floors.append(turned)
		for row: String in things:
			var turned: String = ".".repeat(row.length())
			for x: int in row.length():
				if row[x] != ".":
					turned[maxi(0, row.length() - x - widths.get(row[x], 1))] = row[x]
			other.things.append(turned)
		return other

	static func _turned(mask: int) -> int:
		return mask & 5 | (mask & 2) << 2 | (mask & 8) >> 2


## Letter to the name of its tiles.
var grounds: Dictionary[String, StringName] = {}
## Letter to the name of its tiles, on top of the lowest ground.
var walls: Dictionary[String, StringName] = {}
## Letter to the names of the things, "-" is nothing.
var things: Dictionary[String, PackedStringArray] = {}
var pieces: Array[Piece] = []
## What cannot be read, for the tests.
var mistakes: PackedStringArray = []


func read() -> void:
	if not pieces.is_empty():
		return
	for line: String in text.split("\n"):
		line = line.strip_edges()
		if line.is_empty() or line.begins_with("# "):
			continue
		if line.begins_with("=="):
			_begin_piece(line.trim_prefix("=="))
		elif pieces.is_empty():
			var words: PackedStringArray = line.split(" ", false)
			if words.size() == 3 and words[0] == "ground":
				grounds[words[1]] = StringName(words[2])
			elif words.size() == 3 and words[0] == "wall":
				walls[words[1]] = StringName(words[2])
			elif words.size() == 3 and words[0] == "thing":
				things[words[1]] = words[2].split("|")
			else:
				mistakes.append("line " + line)
		else:
			var parts: PackedStringArray = line.split(" ", false)
			if parts.size() == 2:
				pieces[-1].floors.append(parts[0])
			pieces[-1].things.append(parts[-1])
	for piece: Piece in pieces:
		piece.side = PLOTS * 2 if piece.kind == Kind.BIG else PLOTS


## Which side a letter of the floor waits for: 0 to 3 for a way, 4 to 7 for water, -1 if it is a ground.
static func side_of(letter: String) -> int:
	var way: int = _WAYS.find(letter)
	var water: int = _WATERS.find(letter)
	return way if way >= 0 else water + 4 if water >= 0 else -1


static func mask_of(sides: String) -> int:
	var mask: int = 0
	for letter: String in sides:
		mask |= 1 << SIDES.find(letter)
	return mask


func _begin_piece(line: String) -> void:
	var piece: Piece = Piece.new()
	var parts: PackedStringArray = line.split("|")
	piece.title = parts[0].strip_edges()
	for part: String in parts.slice(1):
		var words: PackedStringArray = part.strip_edges().split(" ", false)
		match words[0]:
			"kind":
				piece.kind = Kind[words[1].to_upper()]
			"weight":
				piece.weight = words[1].to_float()
			"path":
				piece.paths = _masks_of(words[1])
			"water":
				piece.waters = _masks_of(words[1])
			_:
				mistakes.append("%s: %s" % [piece.title, part])
	pieces.append(piece)


func _masks_of(word: String) -> PackedInt32Array:
	if word == "none":
		return [0]
	if word == "any":
		return PackedInt32Array(range(1, 16))
	var masks: PackedInt32Array = []
	for sides: String in word.split(","):
		masks.append(mask_of(sides))
	return masks
