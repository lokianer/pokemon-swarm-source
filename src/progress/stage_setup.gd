class_name StageSetup
extends RefCounted
## What depends on the arena: who lives on its grounds and which boss waits at the end of the stage.
## The first one is in RoundSetup.stage, at a rest Profile.stage_for() gives the next one.

var arena: StringName = &""
## First stages that live on a ground of this type, missing ones first. There is an entry for each of the 18 types, never an empty one.
var families: Dictionary[PokeType.Kind, PackedInt32Array] = {}
## Species the stage is about, 0 for none. It appears more often than the others.
var target: int = 0
## For the panel: how many of a family are defeated already, and what its egg costs. Families whose egg is
## still missing, and those in `seconds`.
var defeated: Dictionary[int, int] = {}
var prices: Dictionary[int, int] = {}
## Families that are there already, but not shiny: these numbers are about their second egg.
var seconds: Array[int] = []
## National number of the boss.
var boss: int = 0
var boss_is_legend: bool = false
## A second boss that comes with it, 0 if it is alone.
var partner: int = 0
## The gym leader it belongs to, see GymBook. 0 for none.
var gym: int = 0
## The last fight of a round: nobody but the boss comes, it calls for help and changes its form, and a win ends the round.
var is_finale: bool = false
## Its full health is worth that of so many ordinary bosses: 1, for legends 2 or 3.
var boss_fights: int = 1
## Share of the full health that is left at the beginning, 1 for ordinary bosses.
var boss_health: float = 1.0


## The first egg of this family is still to be had.
func is_missing(first: int) -> bool:
	return prices.has(first) and not first in seconds


## Who comes out when an enemy appears on a ground of this type: a first stage. Rare ones come less often, the target more often.
func family_on(type: PokeType.Kind, rng: RandomNumberGenerator) -> int:
	var rules: GrowthRules = GrowthRules.values()
	var weights: PackedFloat32Array = []
	for first: int in families[type]:
		weights.append(pow(SpeciesBook.record(first).catch_rate / 255.0, rules.rarity_power) * (rules.target_weight if first == target else 1.0))
	return families[type][rng.rand_weighted(weights)]
