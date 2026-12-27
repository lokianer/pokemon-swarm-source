class_name NestVisit
extends RefCounted
## One visit to the nest, without looks and without entries: what waits there, how far the egg is, and what has come out of
## a mark. The hatching goes on by itself, a tap makes it quicker.

## Something else is there to choose, or another picture has begun.
signal changed
## The next part has begun: for sounds, cracks and light.
signal went_on(part: Part)

enum Part {
	EGGS, ## No mark waits, or nothing that it could bring: the nearest eggs.
	BAG, ## A mark waits, but everything that is still missing needs a thing that lies in the bag already.
	CARDS, ## A mark waits for a choice.
	GIFT, ## The thing or the trail of a golden mark, before the shiny egg that comes on top.
	EGG, ## The egg lies there.
	CRACK_1,
	CRACK_2,
	CRACK_3,
	SHAPE, ## Golden, or a second egg: who hatched stands there as a shape of light, and nobody knows yet whether it is shiny.
	REWARD, ## What the mark has brought.
}

## Seconds until something can be done with the reward: whoever is still tapping shall not start a round.
const CALM: float = 0.5
const MOST: int = 3 # eggs or things in a list
const _SOONEST: float = 0.12 # seconds between two taps that count
const _TIMES: Dictionary[Part, float] = { Part.GIFT: 1.4, Part.EGG: 0.8, Part.CRACK_1: 0.7, Part.CRACK_2: 0.65, Part.CRACK_3: 0.6 }
const _GOLDEN_TIMES: Dictionary[Part, float] = { Part.GIFT: 1.4, Part.EGG: 0.9, Part.CRACK_1: 0.8, Part.CRACK_2: 0.7, Part.CRACK_3: 0.65, Part.SHAPE: 1.5 }
const _WITH_CUT: Array[Part] = [Part.GIFT, Part.EGG, Part.SHAPE, Part.REWARD] # the others go on in the same picture

var part: Part = Part.EGGS
## What the mark has brought, null while nothing is chosen.
var result: NestResult
## Eggs that are paid and only wait for a mark, by number.
var ready: Array[int] = []
## The nearest eggs that are not paid yet.
var eggs: Array[Goal] = []
## What has to be used before the mark can be opened, only for BAG.
var things: Array[EvolutionThing] = []
## Seconds since the part began.
var age: float = 0.0

var _profile: Profile


func _init(profile: Profile) -> void:
	_profile = profile
	look_around()


## Forgets the last mark. The cards of the next one are there, or the nearest eggs.
func look_around() -> void:
	result = null
	age = 0.0
	eggs.assign(_profile.goals().filter(func(goal: Goal) -> bool: return goal.kind == Goal.Kind.EGG))
	ready.assign(Array(SpeciesBook.numbers_up_to(_profile.open_generation())).filter(func(number: int) -> bool: return _profile.entry(number).state == DexEntry.State.EGG_READY))
	ready = ready.slice(0, MOST - mini(eggs.size(), 1))
	eggs = eggs.slice(0, MOST - ready.size())
	things = _profile.bag().slice(0, MOST)
	if not cards().is_empty():
		part = Part.CARDS
	else:
		part = Part.BAG if _profile.nest.open_marks > 0 and not things.is_empty() else Part.EGGS


## Cards of the mark that waits.
func cards() -> Array[NestCard]:
	return _profile.nest.choices()


## The mark that is being opened, or the next one, is golden. A second egg lies in golden light as well.
func is_golden() -> bool:
	return result.is_exciting() if result != null else _profile.nest.is_golden_next


## Somebody comes out of an egg, or something is shown before it does. There is nothing to choose, only taps count.
func is_running() -> bool:
	return part > Part.CARDS and part < Part.REWARD


## The reward has been there long enough.
func is_calm() -> bool:
	return not is_running() and (part != Part.REWARD or age >= CALM)


## Who can lead the next round because of this mark: who hatched, who needs the thing, the legend that joined. Else 0.
func leader() -> int:
	if result == null:
		return 0
	if result.number > 0:
		return result.number
	if result.thing != null:
		return result.thing.from
	return result.legend.number if result.legend != null and result.legend.has_joined() else 0


## Takes a card. From now on everything belongs to the player, whatever happens to the app.
func open(index: int) -> void:
	result = _profile.nest.take(index)
	if result.number == 0:
		_begin(Part.REWARD)
	else:
		_begin(Part.EGG if result.card.kind == NestCard.Kind.EGG else Part.GIFT)


## A finger anywhere, or a button: the next part begins now.
func tap() -> void:
	if is_running() and age >= _SOONEST:
		_begin(_next_part())


## The way back: whoever takes it while an egg hatches sees at once who it is. False if there is nothing to skip.
func skip() -> bool:
	if is_running():
		_begin(Part.REWARD)
		return true
	return not is_calm()


func step(delta: float) -> void:
	age += delta
	if is_running() and age >= _time():
		_begin(_next_part())


## How much of the part is over, 0 to 1.
func share() -> float:
	return clampf(age / _time(), 0.0, 1.0) if is_running() else 1.0


func _next_part() -> Part:
	if part == Part.CRACK_3 and not result.is_exciting():
		return Part.REWARD
	return part + 1 as Part


func _time() -> float:
	return (_GOLDEN_TIMES if result.is_exciting() else _TIMES)[part]


func _begin(next: Part) -> void:
	part = next
	age = 0.0
	went_on.emit(part)
	if part in _WITH_CUT:
		changed.emit()
