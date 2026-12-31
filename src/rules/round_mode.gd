class_name RoundMode
extends RefCounted
## The ways a round can be played, and how hard it is.

const MEGA_FROM: int = 3 ## The first stage in which bosses take their mega form.
const _MEGA_CHANCE: float = 0.5

enum Kind {
	JOURNEY, ## Arena after arena with a rest between them.
	ENDLESS, ## One arena without a rest, until the leader falls.
	BOSSES, ## Nothing but bosses, one after the other, against the clock.
	SAFARI, ## Nobody can hurt the leader, and no boss comes.
	DAILY, ## Like endless, in a world that is the same all day. The longest round of the day counts.
	LEAGUE, ## The Elite Four of a generation and its champion, one after the other.
	DEFENSE, ## An egg in the middle has to be guarded, wave after wave without a rest.
	CHALLENGE, ## What a player has put together, see Challenge.
}

const TITLES: Array[String] = ["REISE", "ENDLOS", "BOSS-RAUSCH", "SAFARI", "TAGESRUNDE", "TOP VIER", "VERTEIDIGUNG", "HERAUSFORDERUNG"]
const TEXTS: Array[String] = ["Etappen mit Rast", "Ohne Rast", "5 Bosse auf Zeit", "Kein Schaden, halbe Level", "Täglich neue Arena", "Vier Kämpfe und der Champ", "Beschütze das Ei", "Eigene Regeln und Code"]
## Those that can be played in any arena.
const FREE: Array[Kind] = [Kind.JOURNEY, Kind.ENDLESS, Kind.BOSSES, Kind.SAFARI, Kind.DEFENSE]
const GRADES: Array[String] = ["NORMAL", "SCHWER", "EXPERTE", "MEISTER"]


## Makes the first stage fit. Only a journey meets legends and gym leaders.
static func prepare(setup: RoundSetup, mode: Kind, grade: int) -> void:
	setup.mode = mode
	setup.grade = clampi(grade, 0, GRADES.size() - 1) if not mode in [Kind.SAFARI, Kind.DAILY] else 0
	if mode == Kind.JOURNEY:
		return
	var luck: RandomNumberGenerator = RandomNumberGenerator.new()
	luck.seed = hash([setup.world_seed, "first boss"])
	put_boss(setup.stage, boss_at(setup, 0, luck) if mode != Kind.SAFARI else 0)


## Who comes at the end of this stage, in a mode without a rest.
static func boss_at(setup: RoundSetup, stage: int, luck: RandomNumberGenerator) -> int:
	if setup.challenge and setup.challenge.boss > 0:
		return setup.challenge.boss
	return LeagueBook.of(setup.league)[mini(stage, LeagueBook.EACH - 1)].species if setup.mode == Kind.LEAGUE else next_boss(setup.generation, luck, stage)


static func put_boss(stage: StageSetup, number: int) -> void:
	stage.boss = number
	stage.boss_is_legend = false
	stage.boss_fights = 1
	stage.boss_health = 1.0
	stage.gym = 0


## In later stages every second time only those who have a mega form, if there are any.
static func with_mega(numbers: Array, stage: int, luck: RandomNumberGenerator) -> Array:
	if stage + 1 < MEGA_FROM or luck.randf() >= _MEGA_CHANCE:
		return numbers
	var found: Array = numbers.filter(func(number: int) -> bool: return not SpeciesForm.with_stone(number).is_empty())
	return found if not found.is_empty() else numbers


## Somebody strong of any type.
static func next_boss(generation: int, luck: RandomNumberGenerator, stage: int = 0) -> int:
	var strong: PackedInt32Array = FamilyBook.of(generation).strongest_of(luck.randi_range(0, PokeType.Kind.size() - 1) as PokeType.Kind)
	var wanted: Array = with_mega(Array(strong), stage, luck)
	return wanted[luck.randi_range(0, wanted.size() - 1)]


## Runs in this mode have a list of the best ones.
static func has_list(mode: Kind) -> bool:
	return is_endless(mode) or mode == Kind.BOSSES


## Nothing but bosses.
static func is_rush(mode: Kind) -> bool:
	return mode == Kind.BOSSES or mode == Kind.LEAGUE


## One stage after the other without a rest.
static func is_endless(mode: Kind) -> bool:
	return mode in [Kind.ENDLESS, Kind.DAILY, Kind.DEFENSE]


## The leader goes wherever it likes and can find things and places far away.
static func is_wide(mode: Kind) -> bool:
	return not is_rush(mode) and mode != Kind.DEFENSE
