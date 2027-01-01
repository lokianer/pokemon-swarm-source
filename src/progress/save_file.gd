class_name SaveFile
extends RefCounted
## Stores a table as JSON so that a crash or an empty battery never costs more than the last save.
##
## Writing: everything goes into FILE.new, then FILE becomes FILE.old, then FILE.new becomes FILE.
## Reading: FILE, else what a crash has left. A file that cannot be read any more is put aside as FILE.broken1, never thrown away.

const _NEW: String = ".new"
const _OLD: String = ".old"
const _BROKEN: String = ".broken"


static func write(path: String, data: Dictionary) -> Error:
	if data.is_empty():
		return ERR_INVALID_DATA
	DirAccess.make_dir_recursive_absolute(path.get_base_dir())
	var file: FileAccess = FileAccess.open(path + _NEW, FileAccess.WRITE)
	if file == null:
		return FileAccess.get_open_error()
	file.store_string(_to_text(data))
	file.close()
	if _load(path + _NEW).is_empty(): # only what can be read again takes the place of the good file
		return ERR_FILE_CANT_WRITE
	if FileAccess.file_exists(path):
		DirAccess.rename_absolute(path, path + _OLD)
	return DirAccess.rename_absolute(path + _NEW, path)


## The table as it would come back from a file: numbers are floats, and all keys are texts.
static func as_read(data: Dictionary) -> Dictionary:
	return JSON.parse_string(_to_text(data))


## Empty if there is nothing usable.
static func read(path: String) -> Dictionary:
	var data: Dictionary = _load(path)
	if not data.is_empty():
		return data
	_put_aside(path)
	data = _load(path + _NEW)
	if not data.is_empty(): # the crash came between the two renames
		DirAccess.rename_absolute(path + _NEW, path)
		return data
	data = _load(path + _OLD)
	if data.is_empty():
		_put_aside(path + _OLD)
	return data


## Deletes the file and its copies, but nothing that was put aside.
static func remove(path: String) -> void:
	for file: String in [path, path + _NEW, path + _OLD]:
		if FileAccess.file_exists(file):
			DirAccess.remove_absolute(file)


## The take functions read a value and erase it. So what stays in the table is what this version does not know, and it can be saved again.
static func take_int(data: Dictionary, key: String, fallback: int = 0) -> int:
	return int(take_float(data, key, fallback))


static func take_float(data: Dictionary, key: String, fallback: float = 0.0) -> float:
	var value: Variant = _take(data, key)
	if not (value is float or value is int) or not is_finite(value as float):
		return fallback
	return value


static func take_bool(data: Dictionary, key: String, fallback: bool = false) -> bool:
	var value: Variant = _take(data, key)
	return value if value is bool else fallback


static func take_text(data: Dictionary, key: String) -> String:
	var value: Variant = _take(data, key)
	return value if value is String else ""


static func take_list(data: Dictionary, key: String) -> Array:
	var value: Variant = _take(data, key)
	return value if value is Array else []


static func take_table(data: Dictionary, key: String) -> Dictionary:
	var value: Variant = _take(data, key)
	return value if value is Dictionary else {}


## Writes a table over what was left over of it when it was read.
static func put_table(data: Dictionary, key: String, values: Dictionary) -> void:
	var table: Dictionary = (data.get(key, {}) as Dictionary).duplicate()
	table.merge(values, true)
	data[key] = table


static func _to_text(data: Dictionary) -> String:
	return JSON.stringify(data, "", false, true)


static func _take(data: Dictionary, key: String) -> Variant:
	var value: Variant = data.get(key)
	data.erase(key)
	return value


## Empty if the file is not there or is no complete table.
static func _load(path: String) -> Dictionary:
	if not FileAccess.file_exists(path):
		return {}
	var bytes: PackedByteArray = FileAccess.get_file_as_bytes(path)
	if bytes.is_empty() or bytes[0] != 0x7b: # every table begins with a brace, so rubbish is not even decoded
		return {}
	var json: JSON = JSON.new()
	if json.parse(bytes.get_string_from_utf8()) != OK or not json.data is Dictionary:
		return {}
	return json.data


static func _put_aside(path: String) -> void:
	if not FileAccess.file_exists(path):
		return
	var i: int = 1
	while FileAccess.file_exists("%s%s%d" % [path, _BROKEN, i]):
		i += 1
	DirAccess.rename_absolute(path, "%s%s%d" % [path, _BROKEN, i])
