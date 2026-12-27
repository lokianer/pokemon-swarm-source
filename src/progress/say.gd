class_name Say
extends RefCounted
## The language of everything the player can read. German is written directly into the code and the data files, and is at the same time
## the key for the English text in assets/text/english.json: Say.text(German). Texts with gaps are translated before they
## are filled.
##
## Names of Pokémon and moves come from the SpeciesBook in both languages.

const _FILE: String = "res://assets/text/english.json"

static var is_english: bool = false

static var _english: Dictionary = {}


static func text(german: String) -> String:
	return english(german) if is_english and german != "" else german


## The German one if there is no English one, so that nothing is ever empty. The tests find those.
static func english(german: String) -> String:
	if _english.is_empty():
		_english = JSON.parse_string(FileAccess.get_file_as_string(_FILE))
	return _english.get(german, german)


static func is_known(german: String) -> bool:
	english("")
	return _english.has(german)
