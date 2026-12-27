extends TestCase
## Somebody plays for the collection, all evenings in a few seconds: see collector.gd.
## In measurements the first 151 took 16 to 18 hours, everybody about 100 hours and 650 rounds.


func test_the_first_generation_takes_a_few_weeks_of_evenings() -> void:
	for luck: int in [1, 2, 3]:
		seed(luck)
		var player: Collector = Collector.new(Profile.new(), luck)
		while player.profile.open_generation() == 1 and player.rounds < 300:
			player.play_round()
		equal(player.complaints, [] as Array[String], "luck %d: every mark is of use" % luck)
		var hours: float = player.profile.numbers.seconds / 3600.0
		check(hours > 12.0 and hours < 24.0, "luck %d: %.1f hours for the first 151" % [luck, hours])


func test_everybody_can_be_collected() -> void:
	seed(4) # a new save file draws its luck from here
	var player: Collector = Collector.new(Profile.new(), 4)
	while not player.is_complete() and player.rounds < 1200:
		player.play_round()
	equal(player.complaints, [] as Array[String], "every mark is of use")
	equal(player.profile.owned().size(), 1082, "species")
	check(player.waited <= 3, "%d marks had to wait until a stone in the bag was used" % player.waited)
	check(player.rounds < 900, "%d rounds" % player.rounds)
