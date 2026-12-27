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
