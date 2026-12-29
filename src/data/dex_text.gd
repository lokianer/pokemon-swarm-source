class_name DexText
extends RefCounted
## What the Pokédex writes about every kind, in both languages. The texts are those of the games, tools/fetch_entries.py brings them.

const _FILE: String = "res://assets/text/entries.json"

static var _texts: Dictionary = {}


## Regional forms have none of their own.
static func of(number: int) -> String:
	var record: SpeciesRecord = SpeciesBook.record(number)
	if SpeciesBook.is_regional(number):
		return Say.text("Eine Regionalform von %s.") % SpeciesBook.record(record.national).title
	if _texts.is_empty() and FileAccess.file_exists(_FILE):
		_texts = JSON.parse_string(FileAccess.get_file_as_string(_FILE))
	var all: Array = _texts.get("en" if Say.is_english else "de", [])
	return all[number - 1] if number <= all.size() else ""
