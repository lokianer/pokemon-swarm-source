class_name News
extends RefCounted
## What is new in a version, for the page that opens once after an update. Every version has its part in the file.

const _PATH: String = "res://data/news.json"


static func version() -> String:
	return ProjectSettings.get_setting("application/config/version", "") as String


## Pairs of a title and a sentence, both in the language of the game.
static func of(which: String) -> Array[PackedStringArray]:
	var found: Array[PackedStringArray] = []
	var all: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(_PATH))
	for pair: Array in all.get(which, []):
		found.append(PackedStringArray([Say.text(pair[0] as String), Say.text(pair[1] as String)]))
	return found


## Whether somebody who has played before is here with this version for the first time.
static func waits(profile: Profile) -> bool:
	return not profile.needs_first_choice() and profile.seen_version != version() and not of(version()).is_empty()
