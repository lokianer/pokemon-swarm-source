extends TestCase
## The lot of the day with its prizes, the trainer ID, and the coins.

const _DAY: float = 86400.0
const _START: float = 1782129600.0 # 22 June 2026, noon

var _now: float = _START


func _player(from: Callable = Profiles.evenings) -> Profile:
	var profile: Profile = from.call()
	profile.clock = func() -> float: return _now
	profile._collection.clock = profile.clock
	profile.lottery = Lottery.new()
	return profile


func _again(profile: Profile) -> Profile:
	var again: Profile = Profile.new(JSON.parse_string(JSON.stringify(profile.to_table())) as Dictionary)
	again.clock = profile.clock
	return again


## Hands out the prize for so many right digits.
func _win(profile: Profile, hits: int, turn: int = 0) -> void:
	profile.lottery.hits = hits
	profile.lottery._hand_out(Luck.of(5, "test", turn), profile._collection, profile.nest)


func test_digits_fit_from_the_end() -> void:
	for one: Array in [[12345, 12345, 5], [12345, 92345, 4], [12345, 12340, 0], [5, 15, 1], [0, 10000, 4], [0, 0, 5]]:
		equal(Lottery.fitting(one[0] as int, one[1] as int), one[2], "%s and %s" % [one[0], one[1]])
	equal(Lottery.text_of(42), "00042", "five digits")


func test_one_lot_a_day() -> void:
	var profile: Profile = _player()
	check(profile.draw_lot(), "the first")
	var kept: Dictionary = profile.lottery.to_table()
	check(not profile.draw_lot(), "no second one")
	equal(profile.lottery.to_table(), kept, "nothing has changed")
	check(not _again(profile).draw_lot(), "nor after a new start")
	_now -= _DAY
	check(not profile.draw_lot(), "nor with the clock set back")
	_now += 2.0 * _DAY
	check(profile.draw_lot(), "but on the next day")
	_now += 5.0 * _DAY
	check(profile.draw_lot() and not profile.draw_lot(), "missed days are gone")
	_now = _START


func test_the_best_one_counts() -> void:
	var profile: Profile = _player()
	for day: int in 30:
		_now = _START + day * _DAY
		check(profile.draw_lot(), "day %d" % day)
		var most: int = 0
		for number: int in profile.owned():
			most = maxi(most, Lottery.fitting(profile.lot_number(number), profile.lot_of_today()))
		check(profile.lottery.hits >= mini(most, 4), "nobody fits better on day %d" % day)
		check(profile.is_owned(profile.lottery.winner), "an own one wins")
	_now = _START


func test_everybody_makes_winning_more_likely() -> void:
	for digits: int in range(1, Lottery.DIGITS + 1):
		for count: int in [1, 20, 100]: # with many more one digit is as good as certain
			check(Lottery.chance(digits, count + 1) > Lottery.chance(digits, count), "%d digits with one more than %d" % [digits, count])
	near(Lottery.chance(1, 1), 0.271, "three numbers for one Pokémon", 0.0001)
	equal([Lottery.numbers_of(7, 25).size(), Lottery.numbers_of(7, 25)], [Lottery.EACH, Lottery.numbers_of(7, 25)], "always the same ones")


func test_prizes() -> void:
	var profile: Profile = _player()
	var rules: GrowthRules = GrowthRules.values()
	for one: Array in [[0, rules.lot_levels.x], [1, rules.lot_levels.x], [2, rules.lot_levels.y]]:
		var before: int = profile.nest.levels + profile.nest.open_marks * rules.mark_levels
		_win(profile, one[0] as int)
		equal(profile.nest.levels + profile.nest.open_marks * rules.mark_levels - before, one[1], "levels for %d" % one[0])
	for turn: int in 40:
		_win(profile, 3, turn)
		var item: StatUpgrade = Lottery.item(profile.lottery.items[-1])
		check(item != null and not item.is_cursed and item.most_levels > 0, "an item that is of use")
	var bag: int = profile.bag().size()
	_win(profile, 4)
	equal([profile.lottery.prize, profile.bag().size()], [Lottery.Prize.THING, bag + 1], "a thing in the bag")
	var shinies: int = profile._collection.count_shinies()
	_win(profile, 5)
	equal([profile.lottery.prize, profile._collection.count_shinies()], [Lottery.Prize.SHINY, shinies + 1], "a shiny one")
	check(profile.is_shiny(profile.lottery.amount) and not FamilyBook.is_legend(profile.lottery.amount), "and no legend")


func test_nothing_left_to_win() -> void:
	var profile: Profile = _player(Profiles.everything)
	for number: int in profile.owned():
		profile._collection.make_shiny(number)
	for hits: int in [4, 5]:
		var marks: int = profile.nest.open_marks
		_win(profile, hits)
		equal([profile.lottery.prize, profile.nest.open_marks], [Lottery.Prize.MARK, marks + 1], "a mark instead for %d" % hits)


func test_the_item_is_for_one_round() -> void:
	var profile: Profile = _player()
	profile.lottery.items = ["leftovers", "scope_lens"]
	equal(profile.daily_setup().gift, "", "not in the round of the day")
	var setup: RoundSetup = profile.setup_for(4, profile.offers()[0].arena)
	equal(setup.gift, "leftovers", "the first one")
	equal(RoundMemory.setup_from(JSON.parse_string(JSON.stringify(RoundMemory.of_setup(setup))) as Dictionary, setup.stage).gift, "leftovers", "kept with the round")
	equal(RoundLog.new(setup).copy().gift, "leftovers", "the round tells of it")
	var result: RoundResult = Profiles.result_of(profile, setup.stage.arena, 4, 0, RandomNumberGenerator.new())
	result.gift = setup.gift
	profile.finish_round(result)
	equal(profile.lottery.items, ["scope_lens"] as Array[String], "used up")
	equal(_again(profile).lottery.items, ["scope_lens"] as Array[String], "saved")


func test_the_page() -> void:
	var profile: Profile = _player()
	var menu: MainPage = MainPage.new()
	menu.profile = profile
	menu.read()
	check(menu.look(&"more").glows, "the main menu tells that there is one")
	profile.draw_lot()
	check(not menu.look(&"more").glows, "until it is drawn")
	var page: LotteryPage = LotteryPage.new()
	page.profile = profile
	for hits: int in 6:
		_win(profile, hits)
		check(page.prize_text() != "" and page.poster(&"draw").headline == Lottery.text_of(profile.lot_of_today()), "says what %d brings" % hits)
	profile.lottery.items.clear()
	profile.lottery.prize = Lottery.Prize.ITEM
	check(page.prize_text() != "", "also when the item is used")


func test_trainer_id() -> void:
	var profile: Profile = _player()
	var id: String = profile.trainer_id()
	check(id.length() == 7 and id.is_valid_int(), "seven digits: %s" % id)
	equal([_again(profile).trainer_id(), profile.trainer_id()], [id, id], "for good")
	check(Profile.new({ "luck": 8 }).trainer_id() != Profile.new({ "luck": 9 }).trainer_id(), "another one for another save")


func test_coins() -> void:
	var rules: GrowthRules = GrowthRules.values()
	var result: RoundResult = RoundResult.new()
	result.level = 30
	var plain: int = rules.coins_of(result, 0)
	check(plain > 0, "also for a lost round")
	equal(rules.coins_of(result, 1) - plain, rules.coins_per_badge, "a badge")
	result.gangs = 2
	equal(rules.coins_of(result, 0) - plain, 2 * rules.coins_per_gang, "gangs")
	result.gangs = 0
	result.bosses = [6]
	equal(rules.coins_of(result, 0) - plain, rules.coins_per_boss, "a boss")
	var log_book: RoundLog = RoundLog.new(RoundSetup.new())
	log_book.beat_gang()
	equal(log_book.copy().gangs, 1, "a gang is counted")
	result.gangs = 3
	equal(RoundMemory.result_from(JSON.parse_string(JSON.stringify(RoundMemory.of_result(result))) as Dictionary).gangs, 3, "gangs are kept with the round")


func test_the_purse() -> void:
	var profile: Profile = _player()
	var before: int = profile.purse.coins
	var reward: RoundReward = profile.finish_round(Profiles.result_of(profile, profile.offers()[0].arena, 4, 1, RandomNumberGenerator.new()))
	check(reward.coins > 0, "a round brings some")
	equal(profile.purse.coins, before + reward.coins, "in the purse")
	var had: int = profile.purse.coins
	check(not profile.pay(had + 1) and not profile.pay(-5) and profile.purse.coins == had, "nobody pays more than there is")
	check(profile.pay(had) and profile.purse.coins == 0, "all of it")
	equal(_again(profile).purse.to_table(), profile.purse.to_table(), "saved")
	equal(Profile.new({ "luck": 3 }).purse.coins, 0, "older saves begin at nothing")
