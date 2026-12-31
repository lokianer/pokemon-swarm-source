extends TestCase
## The quiz with the cries.

const _DAY: float = 86400.0

var _now: float = 1782129600.0


func _player(from: Callable = Profiles.evenings) -> Profile:
	var profile: Profile = from.call()
	profile.clock = func() -> float: return _now
	return profile


func test_the_questions() -> void:
	for owned: Array[int] in [[] as Array[int], [4] as Array[int], _player().owned(), Profiles.everything().owned()]:
		var quiz: CryQuiz = CryQuiz.new()
		quiz.begin(owned, Luck.of(3, "quiz", owned.size()))
		equal(quiz.questions.size(), CryQuiz.QUESTIONS, "ten of them")
		var asked: Dictionary[int, bool] = {}
		for question: CryQuiz.Question in quiz.questions:
			asked[question.number] = true
			var different: Dictionary[int, bool] = {}
			for number: int in question.answers:
				different[number] = true
				check(Jukebox.cry_of(number) != null, "%d can be heard" % number)
			equal([different.size(), question.number in question.answers], [CryQuiz.ANSWERS, true], "four answers and one is right")
		equal(asked.size(), CryQuiz.QUESTIONS, "nobody twice")


func test_one_answer_for_each() -> void:
	var quiz: CryQuiz = CryQuiz.new()
	quiz.begin([], Luck.of(1, "quiz", 1))
	quiz.go_on()
	equal(quiz.place, 0, "nothing goes on without an answer")
	var question: CryQuiz.Question = quiz.question()
	check(not quiz.answer(9999), "only those that are there")
	var wrong: int = question.answers.filter(func(number: int) -> bool: return number != question.number)[0]
	check(quiz.answer(wrong) and not quiz.answer(question.number), "nobody can change it")
	equal(quiz.right(), 0, "wrong")
	quiz.go_on()
	quiz.answer(quiz.question().number)
	equal([quiz.place, quiz.right()], [1, 1], "right")


func test_coins_once_a_day() -> void:
	var profile: Profile = _player()
	var coins: int = profile.purse.coins
	var each: int = GrowthRules.values().coins_per_cry
	_play(profile, 7)
	equal([profile.purse.coins - coins, profile.quiz.best, profile.quiz.won], [7 * each, 7, 7 * each], "seven right ones")
	_play(profile, 10)
	equal([profile.purse.coins - coins, profile.quiz.best, profile.quiz.won], [7 * each, 10, 0], "the second game of the day only counts for the record")
	var again: Profile = Profile.new(JSON.parse_string(JSON.stringify(profile.to_table())) as Dictionary)
	equal([again.quiz.best, again.quiz.games, again.quiz.day], [10, 2, profile.quiz.day], "saved")
	_now += _DAY
	_play(profile, 1)
	equal([profile.purse.coins - coins, profile.quiz.best], [8 * each, 10], "the next day")
	_now += _DAY
	_play(profile, 0)
	check(profile.quiz.pays(profile.today()), "a game without a right answer does not use up the day")


func test_the_page() -> void:
	var profile: Profile = _player()
	var flow: MenuFlow = MenuFlow.new(profile)
	var heard: Array[int] = []
	flow.cry_wanted.connect(func(number: int) -> void: heard.append(number))
	for entry: StringName in [&"start", &"more", &"quiz", &"start"]:
		flow.choose_entry(entry)
	var quiz: CryQuiz = profile.quiz
	equal(heard, [quiz.question().number] as Array[int], "it is heard")
	flow.choose_entry(&"again")
	equal(heard.size(), 2, "as often as one likes")
	check(flow.page().poster(&"again").hero == null, "nobody is to be seen")
	flow.choose_entry(StringName("answer_%d" % quiz.question().answers.find(quiz.question().number)))
	equal([flow.marked(), quiz.right()], [&"next", 1], "guessed")
	check(flow.page().poster(&"next").hero != null, "now it is")
	flow.choose_entry(&"next")
	equal([quiz.place, heard.size(), heard[-1]], [1, 3, quiz.question().number], "the next one")
	flow.back()
	check(quiz.questions.is_empty() and quiz.games == 0, "who goes away gives up")


func _play(profile: Profile, right: int) -> void:
	profile.quiz.begin(profile.owned(), Luck.of(9, "quiz", right))
	for i: int in CryQuiz.QUESTIONS:
		var question: CryQuiz.Question = profile.quiz.question()
		profile.quiz.answer(question.number if i < right else question.answers.filter(func(number: int) -> bool: return number != question.number)[0] as int)
		profile.quiz.go_on()
	check(profile.quiz.is_over(), "all answered")
	profile.finish_quiz()
