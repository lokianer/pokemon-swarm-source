extends TestCase
## A save goes into a file and comes back on another device.

var _folder: String = "user://test/transfer%d/" % OS.get_process_id()


func test_to_another_device_and_on() -> void:
	_begin()
	SaveFile.write(_folder + "one.json", Profiles.evenings().to_table())
	var one: Profile = Profile.load_or_new(_folder + "one.json")
	var field: Battlefield = _played(one)
	one.checkpoint(field.so_far(), field.remember())
	field.free()
	equal(SaveTransfer.write_file(_folder + "file.json", one), OK, "written")

	var two: Profile = Profile.load_or_new(_folder + "two.json")
	two.choose_first(7)
	two.settings.music = 0.2
	var flow: MenuFlow = MenuFlow.new(two)
	flow.open_main()
	flow.open(SettingsPage.new())
	flow.choose_entry(&"transfer")
	(flow.page() as TransferPage).read_from(_folder + "file.json")
	check(flow.page() is ImportPage, "it asks first")
	equal(flow.marked(), MenuPage.BACK, "and nothing happens by accident")
	equal(two.owned(), [7] as Array[int], "still the old one")
	flow.choose_entry(&"take")
	check(flow.page() is MainPage, "back in the main menu")
	equal([two.owned(), two.numbers.rounds, two.nest.levels], [one.owned(), one.numbers.rounds, one.nest.levels], "everything is there")
	near(two.settings.music, 0.2, "the settings belong to the device")
	check(two.has_run(), "with the round")
	flow.close_all()

	var later: Profile = Profile.load_or_new(_folder + "two.json")
	equal([later.owned(), later.has_run(), later.recovered], [one.owned(), true, null], "and after the next start")
	var before: SaveTransfer = SaveTransfer.read_file(_folder + "two_before_import.json")
	equal(before.preview().owned(), [7] as Array[int], "what was there before is kept")
	later.choose_first(1)
	var counted: int = later.numbers.rounds
	later.finish_round(Profiles.result_of(later, &"volcano", 4, 1, RandomNumberGenerator.new()))
	equal(later.numbers.rounds, counted + 1, "it goes on as usual")
	_end()


func test_what_cannot_be_read_changes_nothing() -> void:
	_begin()
	var profile: Profile = Profiles.evenings()
	var before: String = JSON.stringify(profile.to_table())
	var newer: Dictionary = profile.to_transfer()
	newer["version"] = 99
	var newer_inside: Dictionary = profile.to_transfer()
	(newer_inside["profile"] as Dictionary)["version"] = 99
	var nobody: Dictionary = SaveTransfer.pack({}, {})
	var texts: Dictionary[String, SaveTransfer.Problem] = {
		"": SaveTransfer.Problem.FOREIGN, "hello": SaveTransfer.Problem.FOREIGN, "{\"game\":": SaveTransfer.Problem.FOREIGN, "{\"a\": 1}": SaveTransfer.Problem.FOREIGN,
		JSON.stringify(newer): SaveTransfer.Problem.NEWER, JSON.stringify(newer_inside): SaveTransfer.Problem.NEWER, JSON.stringify(nobody): SaveTransfer.Problem.FOREIGN,
	}
	for text: String in texts:
		var file: FileAccess = FileAccess.open(_folder + "bad.json", FileAccess.WRITE)
		file.store_string(text)
		file.close()
		var found: SaveTransfer = SaveTransfer.read_file(_folder + "bad.json")
		equal(found.problem, texts[text], text.left(30))
		check(profile.take_over(found) != OK, "it is not taken")
	equal(SaveTransfer.read_file(_folder + "nothing.json").problem, SaveTransfer.Problem.FOREIGN, "no file")
	equal(JSON.stringify(profile.to_table()), before, "nothing has changed")
	_end()


## A new device begins with a choice, and there the save can come in as well.
func test_on_a_new_device() -> void:
	_begin()
	SaveTransfer.write_file(_folder + "file.json", Profiles.evenings())
	var fresh: Profile = Profile.load_or_new(_folder + "fresh.json")
	var flow: MenuFlow = MenuFlow.new(fresh)
	flow.open(FirstPage.new())
	flow.choose_entry(&"transfer")
	check(not flow.page().has(&"export"), "nothing to export yet")
	(flow.page() as TransferPage).read_from(_folder + "file.json")
	flow.choose_entry(&"take")
	check(flow.page() is MainPage and not fresh.needs_first_choice(), "no first choice any more")
	flow.close_all()
	_end()


## The save of each day is kept, the oldest one goes, and the player can go back.
func test_back_to_an_earlier_day() -> void:
	_begin()
	SaveFile.write(_folder + "one.json", Profiles.evenings().to_table())
	var path: String = _folder + "one.json"
	var owned: Array[int] = Profile.load_or_new(path).owned()
	equal(Profile.load_or_new(path).kept_days().size(), 1, "one for today, however often it starts")
	var profile: Profile = Profile.load_or_new(path)
	for day: int in range(20260101, 20260110):
		SaveDays.keep(path, day, profile)
	equal(profile.kept_days().size(), SaveDays.KEPT, "a week")
	profile.erase()
	equal(SaveDays.all(path), [] as Array[int], "deleting leaves nothing")

	SaveFile.write(path, Profiles.evenings().to_table())
	profile = Profile.load_or_new(path)
	var day: StringName = StringName(str(profile.kept_days()[0]))
	profile.take_over(SaveTransfer.unpack(SaveTransfer.pack(_beginner().to_table(), {})))
	check(profile.owned() != owned, "the save has become another one")
	var flow: MenuFlow = MenuFlow.new(profile)
	flow.open_main()
	flow.open(SettingsPage.new())
	flow.choose_entry(&"transfer")
	flow.choose_entry(&"days")
	flow.choose_entry(day)
	check(flow.page() is ImportPage, "it asks first")
	flow.choose_entry(&"take")
	equal(profile.owned(), owned, "everything is there again")
	flow.close_all()
	_end()


func _beginner() -> Profile:
	var fresh: Profile = Profile.new({})
	fresh.choose_first(7)
	return fresh


func _begin() -> void:
	DirAccess.make_dir_recursive_absolute(_folder)


func _end() -> void:
	for file: String in DirAccess.get_files_at(_folder):
		DirAccess.remove_absolute(_folder + file)
	DirAccess.remove_absolute(_folder)


func _played(profile: Profile) -> Battlefield:
	var field: Battlefield = (load("res://src/battlefield/battlefield.tscn") as PackedScene).instantiate()
	tree.root.add_child(field)
	field.begin(profile.setup_for(4, &"volcano"))
	return field
