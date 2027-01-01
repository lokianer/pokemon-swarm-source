class_name RoundSetup
extends RefCounted
## Everything a round needs to know about the player's progress. Ask Profile.setup_for() for it.

## National number of the Pokémon that leads.
var leader: int = 0
var shiny: bool = false
## Highest open generation. Nobody from a later one appears.
var generation: int = 1
var world_seed: int = 0
## The very first round of all. It leaves out what would be too much at once.
var is_first: bool = false
## How hard the enemies are at the beginning. Comes from RoundResult.director of the round before, 0.8 for the very first one.
var director: float = 0.8
## Owned species that can appear as a helper card, in the order in which they come, at most 12. Never the leader.
var helpers: Array[int] = []
## Those of them that are shiny.
var shiny_helpers: Array[int] = []
## Evolution from the bag that happens in this round, null if there is none.
var prepared: EvolutionThing
## What the leader and its later stages turn into, and at which level.
var evolves_into: Dictionary[int, int] = {}
var evolves_at: Dictionary[int, int] = {}
## Where there are several ways: the others that the player can choose instead, and at which level. By what it turns into.
var branches: Dictionary[int, int] = {}
## How it is played, and how hard: 0 to 3, see RoundMode.
var mode: RoundMode.Kind = RoundMode.Kind.JOURNEY
var grade: int = 0
## Of a daily round, as LocalText.day_number(), else 0.
var day: int = 0
## The day on which it began, as LocalText.day_number(): it decides about the Season. 0 for none.
var date: int = 0
## An item from the lottery that the leader has from the beginning, by the name of its file. "" for none.
var gift: String = ""
## Generation of the Elite Four in RoundMode.LEAGUE, else 0.
var league: int = 0
## In RoundMode.CHALLENGE, else null.
var challenge: Challenge
## Generations of which the player has a starter. The gangs of these can come.
var starters_from: Array[int] = [1]
## How often the rival was beaten.
var rival_wins: int = 0
## Badges the player has. Each makes attacks a little stronger.
var badges: int = 0
## Hearts of the leader, 0 to 5. Each gives it a little more health.
var hearts: int = 0
## Stars of its Prestige, 0 to 5.
var stars: int = 0
## Coins the player can spend on the way.
var coins: int = 0
## Attacks that are shown in their second colour, and the small bonuses of golden ones: MoveMastery.Perk by the key of the move.
var second_colours: PackedStringArray = []
var perks: Dictionary[String, int] = {}
## Key of the leader's nature, "" for neutral. See NatureBook.
var nature: String = ""
## What the player calls the leader, "" for its usual name.
var nickname: String = ""
## First stages of the fossils that would bring somebody new.
var fossils: Array[int] = []
## The first stage of the round.
var stage: StageSetup


## Nothing but bosses.
func is_rush() -> bool:
	return RoundMode.is_rush(mode) or challenge != null and challenge.aim == Challenge.Aim.BOSS


## One stage after the other without a rest.
func is_endless() -> bool:
	return RoundMode.is_endless(mode) or challenge != null and challenge.aim == Challenge.Aim.ENDLESS


## The leader goes wherever it likes and can find things and places far away.
func is_wide() -> bool:
	return RoundMode.is_wide(mode) and not is_rush()


## The same for everybody, so nothing can be bought.
func is_even() -> bool:
	return mode == RoundMode.Kind.DAILY or challenge != null


func has_rule(rule: Challenge.Rule) -> bool:
	return challenge != null and challenge.has(rule)


func most_attacks() -> int:
	return 1 if has_rule(Challenge.Rule.ONE_ATTACK) else AttackBook.rules().slots


## What the leader turns into when it has reached this level, 0 if it stays as it is. Ask at every level-up.
func next_stage(current: int, level: int) -> int:
	return evolves_into[current] if evolves_into.has(current) and level >= evolves_at[current] else 0


## Everything the leader can turn into now, next_stage() first.
func stages(current: int, level: int) -> Array[int]:
	var found: Array[int] = []
	var first: int = next_stage(current, level)
	if first > 0:
		found.append(first)
	for evolution: EvolutionRecord in SpeciesBook.record(current).evolutions:
		if branches.has(evolution.into) and level >= branches[evolution.into] and evolution.into != first:
			found.append(evolution.into)
	return found
