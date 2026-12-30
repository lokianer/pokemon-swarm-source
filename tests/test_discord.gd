extends TestCase
## What Discord may show, and how it is told. Discord itself is never asked here.

const _NOW: int = 1767000000


func test_nothing_goes_out_unless_it_is_wanted() -> void:
	var main: Main = await _started()
	equal(GameSettings.new().discord, false, "off at first")
	equal(main._discord_news(), {}, "nothing")
	main.profile.settings.discord = true
	equal(main._discord_news(), {"details": "Im Menü"}, "in the menus")
	equal(Profile.new(main.profile.to_table()).settings.discord, true, "it is saved")
	check(main.find_children("*", "DiscordStatus", true, false).is_empty(), "a test never talks to Discord")
	main.queue_free()


func test_a_round_is_told() -> void:
	var main: Main = await _started()
	main.profile.settings.discord = true
	main.new_round(Setups.round_of(101))
	main.field.clock = 90.0
	main.field.enter(Battlefield.State.RUNNING)
	var news: Dictionary = DiscordStatus.activity(main.field, _NOW)
	equal(news["details"], "%s, Level %d" % [main.field.sheet.species.title, main.field.progress.level], "who and at which level")
	equal(news["state"], ArenaBook.find(main.field.stage.arena).title, "where")
	equal(news["timestamps"], {"start": _NOW - 90}, "since when")
	main.field.enter(Battlefield.State.PAUSED)
	news = DiscordStatus.activity(main.field, _NOW)
	equal([news["state"], news.has("timestamps")], ["Pause", false], "the time stands still")
	main.queue_free()


func test_the_start_does_not_tremble() -> void:
	var before: Dictionary = {"details": "a", "timestamps": {"start": 100}}
	equal(DiscordStatus.steady({"details": "a", "timestamps": {"start": 102}}, before), before, "off by a moment")
	equal(DiscordStatus.steady({"details": "a", "timestamps": {"start": 140}}, before)["timestamps"], {"start": 140}, "after a break")


func test_a_message_has_kind_and_length() -> void:
	var bytes: PackedByteArray = DiscordLine.pack(DiscordLine.Kind.NEWS, "ü!")
	equal([bytes.decode_u32(0), bytes.decode_u32(4), bytes.size()], [1, 3, 11], "bytes are counted, not letters")
	check(DiscordLine.is_fine("{\"evt\":null}") and not DiscordLine.is_fine("{\"evt\":\"ERROR\"}") and not DiscordLine.is_fine("nonsense"), "answers")


func _started() -> Main:
	var main: Main = (load("res://src/main/main.tscn") as PackedScene).instantiate()
	tree.root.add_child(main)
	await tree.process_frame
	return main
