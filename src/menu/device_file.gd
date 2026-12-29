class_name DeviceFile
extends RefCounted
## The window of the device in which a file is chosen, to write or to read one. A page waits for one answer at a time, and only gets it if
## it is still open.

static var _waiting: MenuPage # nothing else would keep it alive meanwhile
static var _answer: Callable


## `answer` gets the path. `ending` is that of the files, "json". False if the device has no such window.
static func ask(page: MenuPage, title: String, folder: OS.SystemDir, file: String, ending: String, answer: Callable) -> bool:
	if not DisplayServer.has_feature(DisplayServer.FEATURE_NATIVE_DIALOG_FILE):
		return false
	var filters: PackedStringArray = PackedStringArray() if OS.has_feature("android") else PackedStringArray(["*.%s;%s" % [ending, ending.to_upper()]]) # Android would hide files whose kind it does not know
	_waiting = page
	_answer = answer
	var mode: DisplayServer.FileDialogMode = DisplayServer.FILE_DIALOG_MODE_SAVE_FILE if file else DisplayServer.FILE_DIALOG_MODE_OPEN_FILE
	if DisplayServer.file_dialog_show(title, OS.get_system_dir(folder), file, false, mode, filters, _on_answered) == OK:
		return true
	_waiting = null
	return false


static func _on_answered(was_chosen: bool, paths: PackedStringArray, _filter: int) -> void:
	var page: MenuPage = _waiting
	var answer: Callable = _answer
	_waiting = null
	_answer = Callable()
	if was_chosen and not paths.is_empty() and page != null and page.flow != null and page.flow.page() == page:
		answer.call(paths[0])
