extends TestCase
## Deleting everything leaves nothing behind, and only what belongs to this save.

var _folder: String = "user://test/erase%d/" % OS.get_process_id()


func test_everything_is_gone() -> void:
	DirAccess.make_dir_recursive_absolute(_folder)
	SaveFile.write(_folder + "one.json", Profiles.evenings().to_table())
	SaveFile.write(_folder + "one_before_import.json", {"a": 1})
	SaveFile.write(_folder + "other.json", {"a": 1})
	var profile: Profile = Profile.load_or_new(_folder + "one.json")
	profile.settings.music = 0.1
	profile.settings.language = "en"
	profile.save()
	var settings: GameSettings = profile.settings
	var flow: MenuFlow = MenuFlow.new(profile)
	flow.open_main()
	flow.open(SettingsPage.new())
	flow.choose_entry(&"erase")
	equal(flow.marked(), &"keep", "nothing happens by accident")
	flow.choose()
	check(flow.page() is SettingsPage and not profile.needs_first_choice(), "back again, and all is there")
	flow.choose_entry(&"erase")
	flow.choose_entry(&"erase_now")
	check(flow.page() is TitlePage, "from the beginning")
	flow.choose()
	check(flow.page() is FirstPage, "with the first choice")
	flow.close_all()
	equal([profile.needs_first_choice(), profile.numbers.rounds, profile.nest.levels, profile.has_run()], [true, 0, 0, false], "nothing is left")
	equal(profile.settings, settings, "the app still listens to the same settings")
	near(settings.music, GameSettings.new().music, "as at first")
	equal(settings.language, "en", "the language stays")
	for file: String in DirAccess.get_files_at(_folder):
		check(file in ["one.json", "one.json.old", "other.json"], "no old copy: %s" % file)
		if file.begins_with("one"):
			check(Profile.load_or_new(_folder + file).needs_first_choice(), "%s knows nothing of before" % file)
	check(FileAccess.file_exists(_folder + "other.json"), "nothing else is touched")
	check(Profile.load_or_new(_folder + "one.json").needs_first_choice(), "also after the next start")
	for file: String in DirAccess.get_files_at(_folder):
		DirAccess.remove_absolute(_folder + file)
	DirAccess.remove_absolute(_folder)
