extends TestCase
## The save file: nothing may ever get lost, whatever happens while it is written.

## Every run has its own folder, because the same tests can run in two worktrees at once.
var _folder: String = "user://test/%d/" % OS.get_process_id()


func _notification(what: int) -> void:
	if what == NOTIFICATION_PREDELETE:
		for file: String in DirAccess.get_files_at(_folder) if DirAccess.dir_exists_absolute(_folder) else PackedStringArray():
			DirAccess.remove_absolute(_folder + file)
		DirAccess.remove_absolute(_folder)


func test_what_was_written_comes_back() -> void:
	var path: String = _folder + "a.json"
	equal(SaveFile.read(path), {}, "nothing there yet")
	equal(SaveFile.write(path, {"levels": 74, "name": "Flügel", "list": [1, 2]}), OK, "writing")
	var data: Dictionary = SaveFile.read(path)
	equal(SaveFile.take_int(data, "levels", 0), 74, "a number")
	equal(SaveFile.take_text(data, "name"), "Flügel", "umlauts")
	equal(SaveFile.take_list(data, "list"), [1.0, 2.0], "a list")
	equal(data, {}, "what was taken is gone from the dictionary")
	check(not FileAccess.file_exists(path + ".new"), "nothing half finished is left")


func test_exact_numbers() -> void:
	var path: String = _folder + "a.json"
	for value: float in [0.1, 1.0 / 3.0, 123456789.123456, 1e-7, 0.35 - 0.05, 987654321012.0]:
		SaveFile.write(path, {"value": value})
		equal(SaveFile.take_float(SaveFile.read(path), "value", -1.0), value, "a fraction comes back exactly")


func test_one_older_copy_is_kept() -> void:
	var path: String = _folder + "a.json"
	for i: int in 3:
		equal(SaveFile.write(path, {"round": i}), OK, "writing %d" % i)
	equal(SaveFile.take_int(SaveFile.read(path), "round", -1), 2, "the last one counts")
	equal(SaveFile.take_int(SaveFile.read(path + ".old"), "round", -1), 1, "the one before is still there")


func test_a_broken_file_falls_back_to_the_copy() -> void:
	var zeros: PackedByteArray = [0, 0, 0, 0, 0, 0, 0, 0] # what an empty battery often leaves
	var texts: Array[String] = ["", "{\"round\": 1", "[1, 2]", "{}", "null", "not json at all", "{\"round\": 1}}"]
	var all: Array[PackedByteArray] = [zeros, PackedByteArray([0xff, 0xfe, 0x7b, 0x80])]
	for text: String in texts:
		all.append(text.to_utf8_buffer())
	for garbage: PackedByteArray in all:
		var path: String = _folder + "a.json"
		DirAccess.remove_absolute(path)
		SaveFile.write(path, {"round": 1})
		SaveFile.write(path, {"round": 2})
		_put_bytes(path, garbage)
		equal(SaveFile.take_int(SaveFile.read(path), "round", -1), 1, "the copy helps against <%s>" % garbage)
		SaveFile.write(path, {"round": 3})
		equal(SaveFile.take_int(SaveFile.read(path), "round", -1), 3, "saving goes on")
		_put_bytes(path, garbage)
		equal(SaveFile.take_int(SaveFile.read(path), "round", -1), 1, "the good copy was not replaced by the broken file")


## Power off at each possible moment of writing.
func test_a_crash_while_writing() -> void:
	var path: String = _folder + "a.json"
	SaveFile.write(path, {"round": 1})
	SaveFile.write(path, {"round": 2})
	_put(path + ".new", "{\"round\": 3")
	equal(SaveFile.take_int(SaveFile.read(path), "round", -1), 2, "stopped in the middle of the new file")
	_put(path + ".new", "{\"round\": 3}")
	DirAccess.rename_absolute(path, path + ".old")
	equal(SaveFile.take_int(SaveFile.read(path), "round", -1), 3, "stopped between the two renames")
	SaveFile.write(path, {"round": 4})
	equal(SaveFile.take_int(SaveFile.read(path), "round", -1), 4, "and on it goes")
	equal(SaveFile.take_int(SaveFile.read(path + ".old"), "round", -1), 3, "with the right copy")


## Beginning anew must not destroy what is left of the old files: maybe somebody can repair them.
func test_unreadable_files_are_put_aside() -> void:
	var path: String = _folder + "a.json"
	_put(path, "{\"round\": 777")
	_put(path + ".old", "{\"round\": 776")
	equal(SaveFile.read(path), {}, "nothing usable")
	SaveFile.write(path, {"round": 1})
	SaveFile.write(path, {"round": 2})
	var kept: PackedStringArray = []
	for file: String in DirAccess.get_files_at(_folder):
		kept.append(FileAccess.get_file_as_string(_folder + file))
	check("{\"round\": 777" in kept and "{\"round\": 776" in kept, "both broken files are still there: %s" % [kept])


func test_writing_into_nowhere_is_reported() -> void:
	SaveFile.write(_folder + "a.json", {"round": 1})
	check(SaveFile.write(_folder + "a.json/b.json", {"round": 1}) != OK, "a file is no folder")


func test_values_of_the_wrong_kind() -> void:
	var data: Dictionary = {"a": "text", "b": 5.7, "c": null, "d": [1], "e": {"f": 1}, "g": true, "h": INF, "i": -3.0}
	equal(SaveFile.take_int(data.duplicate(), "a", 7), 7, "text is no number")
	equal(SaveFile.take_int(data.duplicate(), "b", 7), 5, "a fraction is cut")
	equal(SaveFile.take_int(data.duplicate(), "c", 7), 7, "nothing is no number")
	equal(SaveFile.take_int(data.duplicate(), "h", 7), 7, "infinite is no number")
	equal(SaveFile.take_int(data.duplicate(), "i", 7), -3, "a negative number")
	equal(SaveFile.take_int(data.duplicate(), "missing", 7), 7, "not there")
	equal(SaveFile.take_float(data.duplicate(), "g", 0.5), 0.5, "true is no number")
	equal(SaveFile.take_bool(data.duplicate(), "g", false), true, "true")
	equal(SaveFile.take_bool(data.duplicate(), "b", false), false, "a number is not true")
	equal(SaveFile.take_text(data.duplicate(), "b"), "", "a number is no text")
	equal(SaveFile.take_list(data.duplicate(), "e"), [], "a table is no list")
	equal(SaveFile.take_table(data.duplicate(), "d"), {}, "a list is no table")
	equal(SaveFile.take_table(data.duplicate(), "e"), {"f": 1}, "a table")


func test_nothing_is_no_save_file() -> void:
	var path: String = _folder + "a.json"
	SaveFile.write(path, {"round": 1})
	equal(SaveFile.write(path, {}), ERR_INVALID_DATA, "an empty table is refused")
	equal(SaveFile.take_int(SaveFile.read(path), "round", -1), 1, "and the good file stays")


func _put(path: String, text: String) -> void:
	_put_bytes(path, text.to_utf8_buffer())


func _put_bytes(path: String, bytes: PackedByteArray) -> void:
	DirAccess.make_dir_recursive_absolute(path.get_base_dir())
	var file: FileAccess = FileAccess.open(path, FileAccess.WRITE)
	file.store_buffer(bytes)
	file.close()
