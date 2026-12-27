extends SceneTree
## Prints a fingerprint of every stored property of every .tres file. tools/check_export.py compares those of the project with
## those of an exported pack.

const _FOLDERS: PackedStringArray = ["res://data", "res://assets", "res://src"]
const _SKIPPED: PackedStringArray = ["script", "resource_path", "resource_name", "metadata/_custom_type_script"]
const _DEEPEST: int = 5


func _initialize() -> void:
	for folder: String in _FOLDERS:
		_walk(folder)
	quit()


func _walk(folder: String) -> void:
	for inner: String in DirAccess.get_directories_at(folder):
		_walk(folder + "/" + inner)
	for file: String in DirAccess.get_files_at(folder):
		var path: String = folder + "/" + file.trim_suffix(".remap") # that is what the files are called in a pack
		if not path.ends_with(".tres"):
			continue
		var resource: Resource = load(path)
		if resource == null:
			print("RESOURCE %s cannot be loaded" % path)
			continue
		for title: String in _stored(resource):
			print("RESOURCE %s %s %s" % [path, title, _mark(resource.get(title), 0)])


func _stored(resource: Resource) -> PackedStringArray:
	var titles: PackedStringArray = []
	for property: Dictionary in resource.get_property_list():
		var usage: int = property["usage"]
		if usage & PROPERTY_USAGE_STORAGE and not property["name"] in _SKIPPED:
			titles.append(property["name"] as String)
	return titles


func _mark(value: Variant, depth: int) -> String:
	var text: String = ""
	if value is Resource:
		var resource: Resource = value
		if resource.resource_path != "" and not "::" in resource.resource_path:
			return resource.resource_path
		if depth > _DEEPEST:
			return "deep"
		for title: String in _stored(resource):
			text += "%s=%s," % [title, _mark(resource.get(title), depth + 1)]
	elif value is Array:
		for one: Variant in value as Array:
			text += _mark(one, depth + 1) + ","
	elif value is Dictionary:
		var table: Dictionary = value
		for key: Variant in table:
			text += "%s>%s," % [_mark(key, depth + 1), _mark(table[key], depth + 1)]
	else:
		text = str(value)
	return "%d:%d" % [text.length(), text.hash()]
