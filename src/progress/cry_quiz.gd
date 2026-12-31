class_name CryQuiz
extends RefCounted
## The game in which a cry is heard and the player says whose it is. What stays in the save file is the best result, and the day on which
## it has brought coins: only the first game of a day does.

const QUESTIONS: int = 10
const ANSWERS: int = 4

const _LAST: int = 1025 # whoever comes behind it has the cry of somebody else
const _FEW: int = 24 # with fewer own ones those of the first generation help out
const _SLIP: int = 200 # days, see Lottery


class Question:
	extends RefCounted
	var number: int
	var answers: Array[int] = []
	## 0 as long as nothing was said.
	var given: int = 0

	func is_right() -> bool:
		return given == number


## Most right answers in one game, and the days.
var best: int = 0
var games: int = 0
var day: int = 0

## The game that is played now. Closing the page ends it.
var questions: Array[Question] = []
var place: int = 0
## Coins that the last game has brought.
var won: int = 0


func pays(today: int) -> bool:
	return today > day or day > today + _SLIP


## Whose cries the player can know.
static func possible(owned: Array[int]) -> Array[int]:
	var found: Array[int] = owned.filter(func(number: int) -> bool: return number <= _LAST)
	if found.size() < _FEW:
		for number: int in range(1, 152):
			if not number in found:
				found.append(number)
	return found


func begin(owned: Array[int], rng: RandomNumberGenerator) -> void:
	var left: Array[int] = possible(owned)
	var all: Array[int] = left.duplicate()
	questions = []
	place = 0
	won = 0
	for i: int in QUESTIONS:
		var next: Question = Question.new()
		next.number = left.pop_at(rng.randi() % left.size())
		next.answers = [next.number]
		while next.answers.size() < ANSWERS:
			var other: int = all[rng.randi() % all.size()]
			if not other in next.answers:
				next.answers.append(other)
		for from: int in range(ANSWERS - 1, 0, -1):
			var to: int = rng.randi() % (from + 1)
			var kept: int = next.answers[from]
			next.answers[from] = next.answers[to]
			next.answers[to] = kept
		questions.append(next)


## Null before the first game and after the last question.
func question() -> Question:
	return questions[place] if place < questions.size() else null


## Says whether that was counted: every question takes one answer.
func answer(number: int) -> bool:
	if question() == null or question().given or not number in question().answers:
		return false
	question().given = number
	return true


func go_on() -> void:
	if question() and question().given:
		place += 1


func right() -> int:
	return questions.filter(func(one: Question) -> bool: return one.is_right()).size()


func is_over() -> bool:
	return not questions.is_empty() and place >= questions.size()


## After the last question. Gives back the coins.
func finish(today: int, per_answer: int) -> int:
	games += 1
	best = maxi(best, right())
	won = 0
	if pays(today) and right() > 0:
		day = today
		won = right() * per_answer
	return won


func to_table() -> Dictionary:
	return {"best": best, "games": games, "day": day}


func restore(data: Dictionary) -> void:
	best = clampi(SaveFile.take_int(data, "best"), 0, QUESTIONS)
	games = maxi(0, SaveFile.take_int(data, "games"))
	day = maxi(0, SaveFile.take_int(data, "day"))
