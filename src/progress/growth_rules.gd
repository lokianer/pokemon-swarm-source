class_name GrowthRules
extends Resource
## All values of the collection in one place: data/growth.tres.

const _FILE: String = "res://data/growth.tres"

## One of these is chosen before the very first round.
@export var first_choices: PackedInt32Array = [1, 4, 7]

@export_group("Nest")
## Levels that make a mark. The level reached in a round counts, won or lost.
@export var mark_levels: int = 100
## Extra levels for the first, second and third boss of a round. The last value counts for every further one.
@export var boss_bonus: PackedInt32Array = [10, 15, 25]
## Every so many marks one is golden: a shiny can hatch.
@export var golden_every: int = 2
## Chance of a golden mark, and how much it grows with every miss.
@export_range(0.0, 1.0) var shiny_chance: float = 0.02
@export_range(0.0, 1.0) var shiny_step: float = 0.01

## Extra levels for each finished task of the professor.
@export var research_levels: int = 40
## Levels that the lot of the day gives for no or one right digit, and for two.
@export var lot_levels: Vector2i = Vector2i(5, 15)

@export_group("Coins")
## For each level reached in a round, each beaten boss, each new badge and each beaten gang, for example Team Rocket.
@export var coins_per_level: float = 1.0
@export var coins_per_boss: int = 25
@export var coins_per_badge: int = 50
@export var coins_per_gang: int = 40
## For every right answer in the first cry quiz of a day.
@export var coins_per_cry: int = 5

@export_group("Nest")

@export_group("Eggs")
## Price of an egg in defeated enemies of the family = price_factor / catch rate. Depends on how many enemies a round has.
@export var price_factor: float = 200000.0
## Rarer ones cost as much as this one.
@export var rarest_catch_rate: int = 25
@export var lowest_price: int = 10
## No egg of a mark is likelier to be shiny than this. The next egg of a family has it at once after a shiny one of it was beaten.
@export_range(0.0, 1.0) var highest_shiny_chance: float = 0.1
## A second egg of a family that is there costs the same again. Chance that a shiny hatches, and how much it grows with every miss.
@export_range(0.0, 1.0) var second_chance: float = 0.02
@export_range(0.0, 1.0) var second_step: float = 0.02

@export_group("Legends")
## How many ordinary bosses the health of a legend is worth.
@export var legend_fights: int = 2
@export var strong_legend_fights: int = 3
## Base values together from which a legend counts as one of the strongest.
@export var strong_legend_total: int = 660
## How eagerly unhurt legends show up, measured by the fights and marks that are still to come.
@export var legend_pace: float = 1.0
## Before so many species are owned, legends show up only for who wants them.
@export var legends_from: int = 10
## With so few missing species or less, a legend always waits in an arena of its type.
@export var legends_certain_from: int = 10

@export_group("Arenas")
## A type is the main ground of an arena when so many families of the open generations have it. Before, it is only found beside others.
@export var families_for_main_ground: int = 3
## How large the grounds of an arena are is known only to the generator. A guess for the collection: the first one of the list has this share,
## each further one less than the one before, and water, lava or a hole so much of that. Measured in 18 arenas, it is five points off.
@export_range(0.0, 1.0) var first_ground: float = 0.65
@export_range(0.0, 1.0) var barred_ground: float = 0.2
## Families that live on a ground of the main type, of the next most frequent type of the arena and of any other type.
@export var families_main: int = 3
@export var families_beside: int = 2
@export var families_guest: int = 1
## So many families of a main ground can be regional forms, and none on the other grounds. More only if there are not enough others,
## or if the stage is about one.
@export var regional_main: int = 1
## Share of the bosses that are regional forms, if there are both.
@export_range(0.0, 1.0) var regional_bosses: float = 0.25
## The species a stage is about appears so many times as often.
@export var target_weight: float = 2.0
## How much rarer species appear less often: (catch rate / 255) to this power.
@export var rarity_power: float = 0.35
## Whoever takes less than this from the grounds of an arena, by types, is not preferred any further as a leader there.
@export var least_harm: float = 0.2
## So many arenas that were played last are not on offer.
@export var arenas_to_skip: int = 2
## An ordinary boss is a last stage with at least these base values together, or one of the strongest if there are fewer than boss_choices.
@export var boss_total: int = 470
@export var boss_choices: int = 3

@export_group("Rounds")
## Level at which a prepared evolution from the bag happens.
@export var thing_level: int = 16
## How hard the very first round is, see RoundSetup.director.
@export var first_director: float = 0.8
## Owned species that can come as helper cards, and how many of them are the ones that joined last.
@export var helpers: int = 12
@export var fresh_helpers: int = 6

@export_group("Modes")
## Share of the levels that the nest gets, by RoundMode.Kind, and how many more by grade.
@export var mode_levels: PackedFloat32Array = [1.0, 1.0, 0.5, 0.5, 1.0, 1.0, 1.0, 1.0]
@export var grade_levels: PackedFloat32Array = [0.0, 0.25, 0.5, 1.0]
## The same for a challenge with nothing but the boss, because it is short, and how much more every rule brings.
@export var duel_levels: float = 0.25
@export var rule_levels: float = 0.1

@export_group("Badges")
## Gym leaders show up when so many species are owned.
@export var gyms_from: int = 4

@export_group("Legends")
## So many beaten ones of its type call a legend that has no other task.
@export var legend_call: int = 800

@export_group("Friendship")
## Rounds that a Pokémon has to lead for each heart.
@export var heart_rounds: PackedInt32Array = [1, 3, 6, 10, 15]
## Hearts from which on it evolves by friendship.
@export var hearts_to_evolve: int = 2

@export_group("Goals")
## So many eggs, evolutions and legends are goals at the same time, the nearest ones.
@export var goals_per_kind: int = 5
## So many of the last rounds are kept for the statistics page.
@export var rounds_to_show: int = 12
## Rounds from which the average is taken to say how far away a goal is.
@export var rounds_to_remember: int = 5
## Averages to begin with: levels for the nest and defeated enemies of a round.
@export var usual_levels: int = 80
@export var usual_defeated: int = 2400
## Share of the enemies of a round that belong to the species one is after.
@export_range(0.0, 1.0) var target_share: float = 0.35
## The pinned species is named first if it is not further away than this, in rounds.
@export var pinned_first_within: float = 3.0

static var _values: GrowthRules


## What a round gives the nest, and how much of it is for bosses.
func levels_of(result: RoundResult) -> Vector2i:
	var bonus: int = 0
	var challenge: Challenge = Challenge.read(result.challenge)
	if result.mode == RoundMode.Kind.JOURNEY or RoundMode.is_endless(result.mode) or challenge and challenge.aim != Challenge.Aim.BOSS:
		for boss: int in maxi(0, result.stages):
			bonus += boss_bonus[mini(boss, boss_bonus.size() - 1)]
	var factor: float = _share_of(result)
	return Vector2i(roundi((maxi(0, result.level) + bonus) * factor), roundi(bonus * factor))


## Coins of a round, won or lost. Mode and grade change them as they change the levels.
func coins_of(result: RoundResult, new_badges: int) -> int:
	var sum: float = maxi(0, result.level) * coins_per_level + result.bosses.size() * coins_per_boss + new_badges * coins_per_badge + maxi(0, result.gangs + result.alphas) * coins_per_gang
	return roundi(sum * _share_of(result))


func _share_of(result: RoundResult) -> float:
	var share: float = mode_levels[result.mode] * (1.0 + grade_levels[result.grade])
	var challenge: Challenge = Challenge.read(result.challenge)
	if challenge:
		share *= (duel_levels if challenge.aim == Challenge.Aim.BOSS else 1.0) * (1.0 + rule_levels * challenge.rules.size())
	return share


func hearts_after(rounds: int) -> int:
	var hearts: int = 0
	while hearts < heart_rounds.size() and rounds >= heart_rounds[hearts]:
		hearts += 1
	return hearts


## Rounds that somebody still has to lead until it can evolve by friendship.
func rounds_to_evolve(rounds: int) -> int:
	return maxi(0, heart_rounds[hearts_to_evolve - 1] - rounds)


static func values() -> GrowthRules:
	if _values == null:
		_values = load(_FILE)
	return _values
