class_name QuizPage
extends MenuPage
## A cry is heard, four Pokémon could be the one. Ten times, then it says how many were right.

const _ANSWER: String = "answer_"

var quiz: CryQuiz


func title() -> String:
	return Say.text("RUFE-QUIZ")


func read() -> void:
	quiz = profile.quiz


func closed() -> void:
	profile.quiz.questions = []


func _is_playing() -> bool:
	return quiz.question() != null


func _is_answered() -> bool:
	return _is_playing() and quiz.question().given > 0


func rows() -> Array[Array]:
	if not _is_playing():
		return [[&"start"], [BACK]]
	return [[&"answer_0", &"answer_1"], [&"answer_2", &"answer_3"], [&"next"] if _is_answered() else [&"again"], [BACK]]


func heights() -> Array[float]:
	if _is_playing():
		return [84.0, 84.0, 60.0, 50.0]
	return [100.0, 60.0]


func _number(entry: StringName) -> int:
	return quiz.question().answers[int(String(entry).trim_prefix(_ANSWER))] if _is_playing() and String(entry).begins_with(_ANSWER) else 0


func kind(entry: StringName) -> PokeType.Kind:
	if _is_answered():
		return SpeciesBook.record(quiz.question().number).types[0]
	return PokeType.Kind.NORMAL if entry == BACK else PokeType.Kind.FLYING


func look(entry: StringName) -> EntryLook:
	match entry:
		&"start":
			return EntryLook.make(Say.text("NOCH EINMAL") if quiz.is_over() else Say.text("SPIELEN"), Lettering.LARGE, [_prize_text()], kind(entry), HeroBook.picture(441))
		&"again":
			return EntryLook.make(Say.text("NOCH MAL HÖREN"), Lettering.MEDIUM, [], kind(entry))
		&"next":
			return EntryLook.make(Say.text("WEITER"), Lettering.MEDIUM, [], kind(entry))
	var number: int = _number(entry)
	if number == 0:
		return super(entry)
	var answer: EntryLook = EntryLook.make(SpeciesBook.record(number).title.to_upper(), Lettering.SMALL, [], kind(entry), HeroBook.picture(number))
	if _is_answered():
		answer.glows = number == quiz.question().number
		answer.is_pale = not answer.glows
		if answer.glows:
			answer.facts = [Say.text("Richtig")]
		elif number == quiz.question().given:
			answer.facts = [Say.text("Falsch")]
	return answer


func _prize_text() -> String:
	return Say.text("%d Münzen je Richtige") % GrowthRules.values().coins_per_cry if quiz.pays(profile.today()) else Say.text("Münzen gibt es morgen wieder")


func upper_key(_entry: StringName) -> String:
	return "quiz %d %s" % [quiz.place if _is_playing() else -1, _is_answered()]


func poster(entry: StringName) -> Poster:
	var show: Poster = Poster.make(kind(entry), title(), "", [])
	if _is_playing():
		show.kicker = Say.text("RUF %d VON %d") % [quiz.place + 1, CryQuiz.QUESTIONS]
		show.lines = [Say.text("%d richtig") % quiz.right()]
		if _is_answered():
			show.hero = HeroBook.picture(quiz.question().number)
			show.headline = SpeciesBook.record(quiz.question().number).title.to_upper()
			show.lines.push_front(Say.text("Richtig!") if quiz.question().is_right() else Say.text("Leider falsch."))
		else:
			show.headline = Say.text("WER IST DAS?")
	elif quiz.is_over():
		show.hero = HeroBook.picture(441)
		show.kicker = Say.text("ERGEBNIS")
		show.headline = Say.text("%d VON %d") % [quiz.right(), CryQuiz.QUESTIONS]
		if quiz.won > 0:
			show.lines.append(Say.text("Gewinn: %s") % LocalText.many(quiz.won, Say.text("Münze"), Say.text("Münzen")))
		show.lines.append(Say.text("Bestes Ergebnis: %d") % quiz.best)
	else:
		show.hero = HeroBook.picture(441)
		show.headline = Say.text("WER RUFT DA?")
		show.lines = [Say.text("Hör den Ruf und errate das Pokémon.")]
		if quiz.games > 0:
			show.lines.append(Say.text("Bestes Ergebnis: %d") % quiz.best)
	if profile.settings.cries <= 0.0:
		show.lines.append(Say.text("Die Rufe sind stumm, siehe Optionen."))
	show.flock = Flock.of(show.kind, profile)
	return show


func choose(entry: StringName) -> void:
	match entry:
		&"start":
			var rng: RandomNumberGenerator = RandomNumberGenerator.new()
			rng.randomize()
			quiz.begin(profile.owned(), rng)
			_show()
			_play()
		&"again":
			_play()
		&"next":
			quiz.go_on()
			if quiz.is_over():
				profile.finish_quiz()
			marked = &"start" if quiz.is_over() else &"answer_0"
			_show()
			_play()
		_:
			if quiz.answer(_number(entry)):
				marked = &"next"
				_show()


func _show() -> void:
	flow.refresh()
	flow.change_picture()


func _play() -> void:
	if _is_playing():
		flow.hear(quiz.question().number)
