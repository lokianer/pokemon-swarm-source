class_name NamePage
extends MenuPage
## Letters to put a nickname together, with one for a space and < to take the last one away. Every letter is an entry, so a thumb and a stick can write.

const _IN_A_ROW: int = 8
const _SPACE: StringName = &"space"
const _DELETE: StringName = &"delete"
const _DONE: StringName = &"done"
const _LETTER: String = "letter_"

var number: int
var text: String = ""

var _is_begun: bool = false


func _init(chosen: int = 1) -> void:
	number = chosen


func read() -> void:
	if not _is_begun:
		_is_begun = true
		text = profile.entry(number).nickname


func title() -> String:
	return Say.text("SPITZNAME")


func rows() -> Array[Array]:
	var keys: Array[StringName] = []
	for sign_: String in DexEntry.NAME_SIGNS:
		keys.append(StringName(_LETTER + sign_))
	keys.append(_DELETE)
	var all: Array[Array] = []
	for from: int in range(0, keys.size(), _IN_A_ROW):
		all.append(keys.slice(from, from + _IN_A_ROW))
	all.append([_DONE, _SPACE, BACK])
	return all


func kind(_entry: StringName) -> PokeType.Kind:
	return SpeciesBook.record(number).types[0]


func look(entry: StringName) -> EntryLook:
	match entry:
		_SPACE:
			return EntryLook.make(Say.text("LEER"), Lettering.SMALL, [], kind(entry))
		_DELETE:
			return EntryLook.make("<", Lettering.MEDIUM, [], kind(entry))
		_DONE:
			return EntryLook.make(Say.text("FERTIG"), Lettering.SMALL, [], kind(entry))
		BACK:
			return EntryLook.make(Say.text("ZURÜCK"), Lettering.SMALL, [], kind(entry))
	return EntryLook.make(String(entry).trim_prefix(_LETTER), Lettering.MEDIUM, [], kind(entry))


func upper_key(_entry: StringName) -> String:
	return "name %d %s" % [number, text]


func poster(_entry: StringName) -> Poster:
	var usual: String = SpeciesBook.record(number).title
	var show: Poster = Poster.make(kind(marked), Say.text("SPITZNAME"), text if text.strip_edges() else usual.to_upper(),
			[Say.text("%d von %d Zeichen") % [text.length(), DexEntry.NAME_LENGTH], Say.text("Leer: %s") % usual], HeroBook.picture(number, profile.is_shiny(number)))
	return show


func choose(entry: StringName) -> void:
	match entry:
		_DONE:
			profile.rename(number, text)
			flow.back()
			return
		_DELETE:
			text = text.left(-1)
		_SPACE:
			if text and text.length() < DexEntry.NAME_LENGTH:
				text += " "
		_:
			if text.length() < DexEntry.NAME_LENGTH:
				text += String(entry).trim_prefix(_LETTER)
	flow.change_picture()
