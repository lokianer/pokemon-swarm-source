class_name RoundData
extends Resource
## All values of a round and the formulas that use them: data/round.tres.
## `minutes` is always the clock of the waves over all stages. It stands still while a boss is there.

## All items that can be on a card.
@export var upgrades: Array[StatUpgrade] = []
## What two of them can become together as soon as both have their highest level.
@export var fusions: Array[StatUpgrade] = []

@export_group("Level")
@export var start_level: int = 5
@export var highest_level: int = 100
## Points for the next level = first_step + (levels gained in this round)² / step_divisor.
@export var first_step: float = 3.0
@export var step_divisor: float = 12.5
## A card at every second level up to this one, afterwards at every fourth.
@export var card_every: int = 2
@export var cards_until: int = 20
@export var card_every_later: int = 4

@export_group("Cards")
## How often each sort comes, in the order of CardDeck.Sort, and how much less often when it is in the hand already.
@export var card_weights: PackedFloat32Array = [3.0, 3.5, 2.0, 2.6, 1.6, 1.4, 1.5, 3.0, 3.0]
@export var card_again: float = 0.25
## An item that fits one that is carried comes so many times as often as another one.
@export var partner_weight: float = 6.0
## Below this share of the health one of the cards is a berry.
@export var berry_below: float = 0.4
@export var item_slots: int = 5
@export var most_helpers: int = 2
## A helper is so strong compared to a leader of its kind.
@export var helper_share: float = 0.5

@export_group("Forms")
## Another form is offered from this level on.
@export var form_level: int = 20
## Levels until a leader that has declined to evolve is asked again.
@export var ask_again: int = 5
## A mega form stays for so many seconds and comes back after so many.
@export var mega_time: float = 30.0
@export var mega_pause: float = 60.0
@export var mega_power: float = 1.25
## A boss with a primal form takes it below this share of its health.
@export var primal_below: float = 0.5

@export_group("Waves")
## One after the other, then the boss comes.
@export var waves: Array[WaveData] = []
## Seconds of a wave, and how many of them belong to the flood. The rest is the ebb.
@export var wave_time: float = 40.0
@export var flood_time: float = 28.0
@export var flood: float = 1.32
@export var ebb: float = 0.25
## Enemies per second at the start, and how many more with every minute.
@export var per_second: float = 2.0
@export var per_second_growth: float = 0.75
## They come in bunches of up to so many, one more with every so many minutes.
@export var largest_bunch: int = 5
@export var minutes_per_bunch: float = 1.5
## A usual ring, and how much it grows with every minute.
@export var ring_size: float = 9.0
@export var ring_growth: float = 2.2
## Rushes in the first stage, one more in every further one. As large as a ring of that moment * rush_share.
@export var rushes: int = 1
@export var rush_share: float = 1.4
## New ones come at once when there are fewer than this, and how much that grows with every minute.
@export var fewest: float = 5.0
@export var fewest_growth: float = 2.0
## At the same time. Rings and rushes may bring so many more.
@export var most_enemies: int = 170
@export var most_on_top: int = 40

@export_group("Enemies")
## Wild level at the start, and how many more with every minute and every further generation.
@export var wild_level: float = 3.0
@export var wild_level_growth: float = 5.0
@export var wild_level_per_generation: float = 1.0
## Everyone is up to so many levels above or below.
@export var level_spread: int = 2
## Who needs no level to evolve in the games does it at this wild level, and the third stage at the other one.
@export var level_without_one: int = 28
@export var level_without_one_later: int = 36
## Minutes in which their health doubles.
@export var health_doubles: float = 5.0
## Share of the usual health of the leader that a touch costs, and how much it grows with every minute.
@export var touch: float = 0.05
@export var touch_growth: float = 0.002
## The first ones hardly hurt: this share of it at the very beginning, and all of it after so many minutes.
@export var gentle_start: float = 0.4
@export var gentle_minutes: float = 1.0
## National number of somebody whose values lie in the middle of everything: that is the usual health.
@export var usual_species: int = 2
## One of so many looks different.
@export var shiny_every: int = 12000
## So many beaten ones of a family in a round make a shiny one of it as likely again as at the beginning.
@export var shiny_hunt: int = 400
## So many times the health of an ordinary one.
@export var shiny_health: float = 10.0

## So long everybody stands still when a legend comes into sight.
@export var legend_pause: float = 2.2
## Seconds on the same ground until it counts as the one under the feet.
@export var ground_time: float = 0.5

@export_group("Boss")
## Health of the first bosses. After the last one it grows like that of the enemies.
@export var boss_health: PackedFloat32Array = [1200.0, 3000.0, 4800.0]
## Base values together of a boss when the stage names none.
@export var boss_total: int = 470
## Share of the usual enemies that come while the boss is there.
@export var boss_company: float = 0.35

@export_group("Director")
## Factor for a player who is not known yet, and the two limits.
@export var director_first: float = 0.8
@export var director_least: float = 0.5
@export var director_most: float = 2.0
## Who loses less than these shares of the health in a wave gets the step with the same place, who loses more the last one.
@export var director_limits: PackedFloat32Array = [0.1, 0.35, 0.7]
@export var director_steps: PackedFloat32Array = [1.1, 1.0, 0.9, 0.8]
## The factor to these powers is what health and hits of the enemies are multiplied with.
@export var director_on_health: float = 0.7
@export var director_on_touch: float = 0.5

@export_group("Second wind")
## So many times in a round the leader gets up again, with this share of its health.
@export var second_winds: int = 1
@export var second_wind_heal: float = 0.4
## Everybody is thrown back as far as this, in pixels.
@export var second_wind_reach: float = 110.0
## Seconds in which nobody can hurt it afterwards, and in which everything holds its breath before.
@export var second_wind_safe: float = 2.0
@export var second_wind_pause: float = 0.35

@export_group("Rest")
## Seconds between the last blow and the rest or the end. What lies on the ground comes flying meanwhile.
@export var ending_time: float = 1.6
## Share of the health that the rest gives back.
@export var rest_heal: float = 0.5
## Seconds until the next arena is there, in the dark.
@export var travel_time: float = 0.7

@export_group("Berries")
## Share of defeated enemies that leave a berry, and how much of the health it gives back.
@export var berry_chance: float = 0.015
@export var berry_heal: float = 0.08

@export_group("Rare finds")
## Share of defeated enemies that leave the stone of a mega form, as long as the leader is ready for one and has none.
@export var stone_chance: float = 0.0006
## Share that leaves something that brings all experience on the ground at once.
@export var charm_chance: float = 0.0015
## The same for what makes everybody but a boss stand still for so many seconds, and for what beats everybody in sight but a boss.
@export var clock_chance: float = 0.0008
@export var clock_time: float = 5.0
@export var blast_chance: float = 0.0008
## The same for a TM with an attack that the leader can learn.
@export var machine_chance: float = 0.0002

@export_group("Team Rocket")
## They come in this share of the stages, so many seconds after its beginning, and go after so many.
@export var gang_chance: float = 0.35
@export var gang_from: float = 50.0
@export var gang_until: float = 150.0
@export var gang_time: float = 45.0
## So many Pokémon in the first stage, one more for every two stages, and at most so many. Each has so many times the health and
## the touch of an enemy of that moment.
@export var gang_team: int = 3
@export var gang_most: int = 6
@export var gang_health: float = 6.0
@export var gang_touch: float = 1.2
## The head comes instead in this share of the visits, from this stage on, counted from 0.
@export var gang_head_from: int = 2
@export var gang_head_chance: float = 0.25
@export var gang_head_health: float = 10.0

@export_group("Modes")
## Factors for health and touch of the enemies, by grade.
@export var grade_health: PackedFloat32Array = [1.0, 1.35, 1.8, 2.4]
@export var grade_touch: PackedFloat32Array = [1.0, 1.25, 1.5, 1.8]
## Endless: a beaten boss heals this share of the health.
@export var endless_heal: float = 0.25
## Bosses only: how many there are, the level at the start and what each brings, the share of the usual health of each, and the
## seconds before the next one comes.
@export var rush_bosses: int = 5
@export var rush_level: int = 30
@export var rush_step: int = 12
@export var rush_health: PackedFloat32Array = [0.7, 0.5, 0.4, 0.35, 0.35]
## What a beaten boss heals there.
@export var rush_heal: float = 0.6
## Share of the usual damage that hits do there.
@export var rush_harm: float = 0.5
@export var rush_pause: float = 3.0
## The Elite Four has so many times the health of the bosses there.
@export var league_health: float = 1.1
## Share of the usual damage that hits do in its fights.
@export var league_harm: float = 0.33

@export_group("Badges and friendship")
## The boss of a gym leader has so many times the health.
@export var gym_health: float = 1.4
## What a badge adds to all attacks, and a heart to the health.
@export var badge_attack: float = 0.01
@export var heart_health: float = 0.02

@export_group("Choices")
## So many times in a round all cards can be drawn again, and so many of them can be locked for the rest of it.
@export var redraws: int = 2
@export var locks: int = 2
## How often a cursed item comes, compared to others.
@export var cursed_weight: float = 0.6

@export_group("Treasures")
## So many balls lie in each stage, between so many pixels away from its start.
@export var treasures: int = 6
@export var treasure_near: float = 450.0
@export var treasure_far: float = 1700.0
## So many items to choose from in each of them.
@export var ball_items: int = 3

@export_group("Rare enemy")
## Somebody shiny and strong comes in this share of the stages and always leaves a ball.
@export var rare_chance: float = 0.05
@export var rare_from: float = 40.0
@export var rare_until: float = 180.0
@export var rare_levels: int = 5
@export var rare_health: float = 25.0
@export var rare_touch: float = 1.4

@export_group("Alpha")
## A giant rests with its pack in this share of the stages, so many pixels away from the start.
@export var alpha_chance: float = 0.2
@export var alpha_near: float = 500.0
@export var alpha_far: float = 1500.0
@export var alpha_levels: int = 6
@export var alpha_health: float = 24.0
@export var alpha_touch: float = 1.8
## Share of the usual push of a hit.
@export var alpha_weight: float = 0.12
@export var alpha_pack: int = 6
@export var alpha_pack_health: float = 2.0
## So many times what one of its kind leaves behind.
@export var alpha_experience: int = 12

@export_group("Rift")
## A rift to another world opens in this share of the stages.
@export var rift_chance: float = 0.08
@export var rift_from: float = 40.0
@export var rift_until: float = 160.0
## Seconds it stays open, and those in the other world.
@export var rift_open: float = 25.0
@export var rift_time: float = 60.0
## Seconds between two who come there, how many are there at once, and what they can stand.
@export var rift_every: float = 1.5
@export var rift_most: int = 26
@export var rift_health: float = 1.3
@export var rift_giant_after: float = 6.0
@export var rift_giant_health: float = 14.0

@export_group("Defense")
## Share of the shell that a touch costs, compared with what it costs the leader. The same for an attack of a boss.
@export var egg_touch: float = 0.07
@export var egg_blow: float = 0.15
## What it gets back after a wave and after a boss. A ball comes after every second wave.
@export var egg_heal: float = 0.12
@export var egg_boss_heal: float = 0.4

@export_group("Sky")
## Share of the stages under an open sky with night and with another weather.
@export var night_chance: float = 0.3
@export var weather_chance: float = 0.4
## At night so many of all who come are ghosts. Attacks of the type of the weather are so many times as strong, those of everybody.
@export var night_ghosts: float = 0.25
## So many more in the week of Halloween, also by day.
@export var halloween_ghosts: float = 0.2
@export var weather_power: float = 1.3

@export_group("Rival")
## Comes once in so many stages, so many seconds after the beginning, and goes after so many.
@export var rival_every: int = 3
@export var rival_from: float = 60.0
@export var rival_until: float = 140.0
@export var rival_time: float = 50.0
## At most so many in the team, however often it was beaten. Each has so many times the health and the touch of an enemy of that moment.
@export var rival_team: int = 6
@export var rival_health: float = 10.0
@export var rival_touch: float = 1.4

@export_group("Fossils")
## Per beaten enemy where rock is one of the two main grounds, one in a stage.
@export var fossil_chance: float = 0.0007

@export_group("Attacks of the wild ones")
## From this minute on, at most so many at the same time. See RangedBook and EnemyFire.
@export var ranged_from: float = 2.0
@export var ranged_most: int = 5
## Seconds everything is shown before it hurts, and until the same one attacks again.
@export var ranged_warning: float = 0.7
@export var ranged_pause: float = 2.6
## Share of what a touch costs.
@export var ranged_share: float = 0.5
## They attack from so many pixels away at most, and shooters stay that far away.
@export var ranged_reach: float = 170.0
@export var ranged_distance: float = 95.0
## Pixels per second, and pixels until it is gone.
@export var shot_speed: float = 105.0
@export var shot_range: float = 230.0
@export var throw_time: float = 0.9
@export var throw_radius: float = 17.0
@export var cloud_time: float = 2.0
@export var cloud_radius: float = 20.0
## Whoever rushes begins between so many pixels away from the leader, runs so far and so fast. It costs what a touch costs.
@export var rush_from: float = 34.0
@export var rush_reach: float = 105.0
@export var rush_length: float = 135.0
@export var rush_speed: float = 230.0

@export_group("Two bosses")
## From this stage on, in this share of the stages, each with this share of the health.
@export var pair_from: int = 3
@export var pair_chance: float = 0.6
@export var pair_health: float = 0.6

@export_group("Finale")
## The first stage that can be the finale, and who waits there.
@export var finale_from: int = 10
@export var finale_boss: int = 150
## Share of the health of an ordinary boss of that stage. Those take minutes already.
@export var finale_health: float = 0.5
## It calls these at this share of its health. Each has this share of its own.
@export var finale_call: float = 0.6
@export var finale_helpers: PackedInt32Array = [3, 9]
@export var finale_helper_health: float = 0.25
## From this share on it stands there in its mega form.
@export var finale_mega: float = 0.25

@export_group("Horde")
## In this share of the stages only one family comes for so many seconds. It begins in one of these waves, so many seconds after it.
@export var horde_chance: float = 0.6
@export var horde_time: float = 60.0
@export var horde_waves: PackedInt32Array = [1, 2, 3]
@export var horde_delay: float = 8.0
## They are so much weaker, in health and in what a touch costs.
@export var horde_strength: float = 0.7


func enemies_per_second(minutes: float) -> float:
	return per_second + per_second_growth * minutes


func ring_at(minutes: float) -> float:
	return ring_size + ring_growth * minutes


func bunch_at(minutes: float) -> int:
	return mini(largest_bunch, 1 + floori(minutes / minutes_per_bunch))


func fewest_at(minutes: float) -> int:
	return roundi(fewest + fewest_growth * minutes)


func wild_level_at(minutes: float, generation: int) -> int:
	return roundi(wild_level + wild_level_growth * minutes + wild_level_per_generation * (generation - 1))


## Factor for the health of enemies.
func toughness_at(minutes: float) -> float:
	return pow(2.0, minutes / health_doubles)


func touch_at(minutes: float) -> float:
	return (touch + touch_growth * minutes) * lerpf(gentle_start, 1.0, minf(1.0, minutes / gentle_minutes))


func boss_health_at(stage: int) -> float:
	var last: int = boss_health.size() - 1
	if stage <= last:
		return boss_health[stage]
	return boss_health[last] * toughness_at((stage - last) * stage_minutes())


func stage_minutes() -> float:
	return waves.size() * wave_time / 60.0


func gives_card(level: int) -> bool:
	return level % (card_every if level <= cards_until else card_every_later) == 0


func points_for(level: int) -> int:
	return roundi(first_step + (level - start_level) ** 2 / step_divisor)
