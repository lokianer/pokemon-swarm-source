class_name TitlePage
extends MenuPage
## The title picture. The player's own Pokémon take turns on it, before the first round some famous ones do.

const _FAMOUS: Array[int] = [6, 94, 9, 3, 150, 149]
const _STARS: int = 5
const _TIME: float = 7.0 # seconds each of them stays

var _stars: Array[int] = []
var _turn: int = 0
var _age: float = 0.0


## Who led last, then the strongest ones the player has.
func read() -> void:
	_stars = profile.owned()
	_stars.sort_custom(func(a: int, b: int) -> bool: return SpeciesBook.record(a).total() > SpeciesBook.record(b).total())
	_stars.erase(profile.partner())
	_stars.push_front(profile.partner())
	_stars = _stars.filter(func(number: int) -> bool: return number > 0).slice(0, _STARS)
	for number: int in _FAMOUS:
		if _stars.size() < _STARS and not number in _stars:
			_stars.append(number)


func rows() -> Array[Array]:
	return [[&"start"]]


func star() -> int:
	return _stars[_turn % _stars.size()]


func step(delta: float) -> void:
	_age += delta
	if _age > _TIME:
		next_star()


func next_star() -> void:
	_age = 0.0
	_turn += 1
	flow.turn_over()


func kind(_entry: StringName) -> PokeType.Kind:
	return SpeciesBook.record(star()).types[0]


func upper_key(_entry: StringName) -> String:
	return "title %d" % _turn


func upper(entry: StringName) -> PageView:
	return TitleUpper.new(star(), profile.is_shiny(star()), Flock.of(kind(entry), profile), _beam(true))


func lower(entry: StringName) -> PageView:
	return TitleLower.new(kind(entry), Flock.of(kind(entry), profile), _beam(false), room.is_joined or not room.is_below())


func choose(_entry: StringName) -> void:
	if profile.needs_first_choice():
		profile.seen_version = News.version() # nothing is new for somebody who begins
		flow.open(FirstPage.new())
	elif profile.recovered != null:
		var saved: RoundReward = profile.recovered
		profile.recovered = null
		flow.open_main(ResultPage.new(saved, null, true))
	elif flow.tells_news and News.waits(profile):
		profile.seen_version = News.version()
		profile.save()
		flow.open_main(NewsPage.new())
	else:
		flow.open_main()


func tap() -> void:
	flow.choose()


## One beam of light falls through both screens, over the big Pokémon and over the word. If they stand beside each other,
## each has its own.
func _beam(is_upper: bool) -> float:
	var pokemon: float = Slant.to_plane(TitleUpper.feet_on(room.upper) - Vector2(0, 92)).x
	var word: float = Slant.to_plane(room.lower * 0.5).x
	if not room.is_below():
		return pokemon if is_upper else word
	var both: float = (pokemon + word + room.lower_at.x + room.lower_at.y * Slant.LEAN) * 0.5
	return roundf(both if is_upper else both - room.lower_at.x - room.lower_at.y * Slant.LEAN)
