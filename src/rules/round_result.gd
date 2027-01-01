class_name RoundResult
extends RefCounted
## What there is to tell when a round is over, or so far while it is running. The Profile makes eggs, evolutions and the player's numbers out of it.

## Seconds of each entry of the history.
const STEP: int = 10

## Went home, or beat at least one boss.
var won: bool = false
var seconds: int = 0
var level: int = 1
var defeated: int = 0
var species: SpeciesData
var world_seed: int = 0
## Defeated enemies by national number, every stage for itself: {10: 120, 11: 34}.
var defeated_by_species: Dictionary[int, int] = {}
## National numbers of everything the leader has been in this round, in that order: [4, 5, 6].
var leader_stages: Array[int] = []
## Stages that were done. Each gives extra levels for the nest. A legend that fled with its wounds counts here too.
var stages: int = 0
## National numbers of the bosses that lost all of their health, in that order. A legend only when it was caught.
var bosses: Array[int] = []
## Seconds from the appearance of a boss to its defeat, the shortest of this round. 0 if none was beaten.
var fastest_boss: int = 0
## Who was beaten in the finale, and the seconds that took. 0 without a win there.
var finale_boss: int = 0
var finale_seconds: int = 0
## How much of its full health a boss lost in this round, 0 to 1, by national number. Also for those that were not beaten.
## In the same measure as StageSetup.boss_health.
var boss_damage: Dictionary[int, float] = {}
## Arenas of this round, in that order.
var arenas: Array[StringName] = []
## Damage by the key of the attack: {"ember": 1234.0}.
var damage_by_move: Dictionary[String, float] = {}
## Keys of the attacks each stage of the leader has known: {4: ["ember"], 5: ["ember", "slash"]}.
var learned: Dictionary[int, PackedStringArray] = {}
## See RoundSetup.
var mode: RoundMode.Kind = RoundMode.Kind.JOURNEY
var grade: int = 0
## Code of a challenge, else "".
var challenge: String = ""
## See RoundSetup.
var day: int = 0
var league: int = 0
var gift: String = ""
## Partner of the rival, for each time it was beaten.
var rivals: Array[int] = []
## What the leader did in each of its stages, by national number.
var deeds: Dictionary[int, Deeds] = {}
## Gangs that were beaten, for example Team Rocket.
var gangs: int = 0
## Giants with a pack that were beaten, see Alphas.
var alphas: int = 0
## Coins that were paid in this round.
var spent: int = 0
## Gym leaders that were beaten, by GymBook number.
var badges: Array[int] = []
## First stages of the fossils that were found, and kinds of the shiny ones that were beaten.
var fossils: Array[int] = []
var shinies: Array[int] = []
## Damage in every ten seconds.
var history: PackedInt32Array = []
## Attack cards that were taken: [how many entries the history had, key of the move].
var cards: Array[Array] = []
## How hard the enemies were at the end. The next round begins there. 0 leaves it as it was.
var director: float = 0.0


## What an attack has done, a fused one together with what its moves did before.
func damage_of(attack: AttackData) -> float:
	var sum: float = 0.0
	for move: String in attack.keys():
		sum += damage_by_move.get(move, 0.0)
	return sum


## Damage per second at an entry of the history, evened out with its neighbours.
func pace_at(place: int) -> float:
	return _mean(place - 1, place + 2) / STEP


## The card after which the damage grew most, as its place in `cards`. -1 if none helped.
func best_card() -> int:
	var best: int = -1
	var most: float = 0.0
	for i: int in cards.size():
		var at: int = cards[i][0]
		var growth: float = _mean(at + 1, at + 5) - _mean(at - 4, at)
		if at > 0 and at + 1 < history.size() and growth > most:
			most = growth
			best = i
	return best


func _mean(from: int, to: int) -> float:
	var part: PackedInt32Array = history.slice(clampi(from, 0, history.size()), clampi(to, 0, history.size()))
	var sum: float = 0.0
	for amount: int in part:
		sum += amount
	return sum / maxi(1, part.size())


static func time_text(total: int) -> String:
	return "%d:%02d" % [floori(total / 60.0), total % 60]
