class_name SaveDays
extends RefCounted
## Copies of the save, one for each day on which the game was played. They lie next to the save in the form of a SaveTransfer, so that
## the player can go back to one of them.

const KEPT: int = 7


## Keeps what there is now as the copy of this day, unless there is one already. Older ones than the last KEPT are deleted.
static func keep(path: String, day: int, own: Profile) -> void:
	if FileAccess.file_exists(_file(path, day)) or SaveFile.write(_file(path, day), own.to_transfer()) != OK:
		return
	for old: int in all(path).filter(func(one: int) -> bool: return one != day).slice(KEPT - 1):
		DirAccess.remove_absolute(_file(path, old))


## The days of which there is a copy, the last one first. See LocalText.day_number().
static func all(path: String) -> Array[int]:
	var found: Array[int] = []
	var beginning: String = path.get_file().get_basename() + "_day_"
	for file: String in DirAccess.get_files_at(path.get_base_dir()):
		var day: String = file.trim_prefix(beginning).trim_suffix(".json")
		if file.begins_with(beginning) and file.ends_with(".json") and day.is_valid_int():
			found.append(day.to_int())
	found.sort()
	found.reverse()
	return found


static func read(path: String, day: int) -> SaveTransfer:
	return SaveTransfer.read_file(_file(path, day))


static func _file(path: String, day: int) -> String:
	return "%s_day_%d.json" % [path.get_basename(), day]
