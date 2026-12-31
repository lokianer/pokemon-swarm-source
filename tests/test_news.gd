extends TestCase
## The page that opens once after an update.


func test_this_version_has_news() -> void:
	var english: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://assets/text/english.json"))
	check(News.of(News.version()).size() in [1, 2, 3, 4, 5], "data/news.json has one to five for %s" % News.version())
	for which: String in (JSON.parse_string(FileAccess.get_file_as_string("res://data/news.json")) as Dictionary):
		Say.is_english = false
		for one: PackedStringArray in News.of(which):
			for text: String in one:
				check(english.has(text), "there is an English text for: " + text)
			for is_english: bool in [false, true]:
				Say.is_english = is_english
				check(Lettering.TEXT.get_string_size(Say.text(one[1]), HORIZONTAL_ALIGNMENT_LEFT, -1, Lettering.TEXT.fixed_size).x < 225.0, "fits into its line: " + one[1])
	Say.is_english = false


func test_they_open_once_after_an_update() -> void:
	var profile: Profile = Profiles.evenings()
	var flow: MenuFlow = MenuFlow.new(profile)
	flow.tells_news = true
	flow.choose()
	check(flow.page() is NewsPage, "a save from before")
	equal(Profile.new(profile.to_table()).seen_version, News.version(), "it is remembered")
	flow.choose()
	check(flow.page() is MainPage, "and on to the main menu")
	flow.open_title()
	flow.choose()
	check(flow.page() is MainPage, "never again")
	flow.close_all()


func test_nothing_is_new_for_a_new_player() -> void:
	var profile: Profile = Profile.new()
	var flow: MenuFlow = MenuFlow.new(profile)
	flow.tells_news = true
	flow.choose()
	check(flow.page() is FirstPage, "the first Pokémon comes first")
	check(not News.waits(profile) and profile.seen_version == News.version(), "and no news later")
	flow.close_all()
