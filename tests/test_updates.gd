extends TestCase
## Which releases count as new, and what the menu makes of it. Nothing here goes online.


func test_versions_are_compared_by_number() -> void:
	for pair: Array in [["1.0.9", "1.0.8"], ["1.0.10", "1.0.9"], ["1.1", "1.0.9"], ["2.0", "1.9.9"], ["1.0.8.1", "1.0.8"]]:
		check(UpdateCheck.is_newer(pair[0] as String, pair[1] as String), "%s is newer than %s" % pair)
		check(not UpdateCheck.is_newer(pair[1] as String, pair[0] as String), "%s is not newer than %s" % [pair[1], pair[0]])
	check(not UpdateCheck.is_newer("1.0.8", "1.0.8"), "the same")
	check(not UpdateCheck.is_newer("1.0", "1.0.0"), "the same, written shorter")


func test_only_a_sensible_answer_counts() -> void:
	equal(UpdateCheck.read('{"tag_name": "v1.0.9"}', "1.0.8"), "1.0.9", "the usual tag")
	equal(UpdateCheck.read('{"tag_name": "v.1.0.9"}', "1.0.8"), "1.0.9", "a dot too many")
	for answer: String in ["", "<html>", "[]", "{}", '{"tag_name": null}', '{"tag_name": "newest"}', '{"tag_name": "v1.0.9-beta"}', '{"tag_name": "v1.0.8"}', '{"tag_name": "v1.0.7"}', '{"tag_name": "v99999999999"}', '{"message": "rate limit"}']:
		equal(UpdateCheck.read(answer, "1.0.8"), "", "answer %s" % answer)


func test_the_main_menu_tells_it() -> void:
	var page: MainPage = MainPage.new()
	page.profile = Profile.new()
	page.read()
	check(not page.has(&"update"), "nothing is new")
	UpdateCheck.newer = "1.0.9"
	check(page.has(&"update"), "a new version")
	equal(page.heights().size(), page.rows().size(), "every row has a height")
	equal(page.splits().size(), page.rows().size(), "every row has a split")
	check("1.0.9" in page.look(&"update").title, "with its number")
	UpdateCheck.newer = ""


func test_it_can_be_switched_off() -> void:
	var settings: GameSettings = GameSettings.new()
	check(settings.updates, "on at first")
	settings.updates = false
	var again: GameSettings = GameSettings.new()
	again.restore(settings.to_table())
	check(not again.updates, "stays off")


func test_the_entry_says_how_far_it_is() -> void:
	var page: MainPage = MainPage.new()
	page.profile = Profile.new()
	page.read()
	UpdateCheck.newer = "1.0.9"
	UpdateLoader.current = UpdateLoader.new()
	var titles: Array[String] = []
	for state: UpdateLoader.State in UpdateLoader.State.values():
		UpdateLoader.current.state = state
		UpdateLoader.current.share = 0.45
		titles.append(page.look(&"update").title)
		check(page.poster(&"update").lines.size() == 2, "and what a press does")
	equal(titles, ["VERSION 1.0.9 IST DA", "LÄDT 45 %", "NEU STARTEN", "DOWNLOAD FEHLGESCHLAGEN"] as Array[String], "one after the other")
	UpdateLoader.current.free()
	UpdateLoader.current = null
	UpdateCheck.newer = ""


func test_only_a_real_checksum_counts() -> void:
	var sum: String = "55d3946508e6423a701a70ad9bb0c5092efbad36ff55022bf9c5dbb7211b531d"
	equal(UpdateLoader.checksum_in(sum + " *pokemon-swarm-1.0.8.exe\n"), sum, "as sha256sum writes it")
	for text: String in ["", "<html>", "Not Found", sum.left(63), sum.left(63) + "x"]:
		equal(UpdateLoader.checksum_in(text), "", "not %s" % text)


func test_the_name_tells_the_version() -> void:
	for pair: Array in [["C:/a/pokemon-swarm-1.0.9.exe", "C:/a/pokemon-swarm-1.0.12.exe"], ["C:/v 2.5/swarm 1.0.10 (1).exe", "C:/v 2.5/swarm 1.0.12 (1).exe"], ["C:/1.0.9/swarm.exe", "C:/1.0.9/swarm.exe"], ["C:/a/swarm2.exe", "C:/a/swarm2.exe"], ["C:/a/pokemon-swarm-1.0.12.exe", "C:/a/pokemon-swarm-1.0.12.exe"]]:
		equal(UpdateLoader.named_for(pair[0] as String, "1.0.12"), pair[1], "only the version in the name of the file")
	equal(UpdateLoader.named_for("C:/a/swarm-1.0.9.exe", ""), "C:/a/swarm-1.0.9.exe", "nothing without a version")


func test_the_new_file_takes_the_place() -> void:
	var folder: String = OS.get_user_data_dir().path_join("update_test_%d" % OS.get_process_id())
	DirAccess.make_dir_recursive_absolute(folder)
	var program: String = folder.path_join("game.exe")
	_write(program, "old")
	check(not UpdateLoader.swap(program, program + ".new", program), "nothing was loaded")
	equal(FileAccess.get_file_as_string(program), "old", "so the old one stays")
	for text: String in ["new", "newer"]: # the second time the one before still lies there
		_write(program + ".new", text)
		check(UpdateLoader.swap(program, program + ".new", program), "replaced")
		equal(FileAccess.get_file_as_string(program), text, "by the new one")
	var next: String = folder.path_join("next.exe")
	_write(next, "loaded by hand")
	_write(program + ".new", "newest")
	check(UpdateLoader.swap(program, program + ".new", next), "with another name")
	equal(FileAccess.get_file_as_string(next), "newest", "the checked one")
	equal(FileAccess.get_file_as_string(next + ".old"), "newer", "the one before lies where the new one looks for it")
	check(not FileAccess.file_exists(program) and not FileAccess.file_exists(program + ".new"), "nothing is left under the old name")
	for file: String in DirAccess.get_files_at(folder):
		DirAccess.remove_absolute(folder.path_join(file))
	DirAccess.remove_absolute(folder)


func _write(path: String, text: String) -> void:
	var file: FileAccess = FileAccess.open(path, FileAccess.WRITE)
	file.store_string(text)
	file.close()
