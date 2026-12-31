class_name MoveMastery
extends RefCounted
## Attacks that have done much damage in all rounds together reach a rank. Silver brings a second colour, gold a small bonus.
## The damage is already in PlayerNumbers, so only what the player has chosen is kept here.

enum Rank { NONE, BRONZE, SILVER, GOLD }
enum Perk { LARGER, SOONER }

## Damage that each rank takes, from bronze on.
const GOALS: Array[float] = [1_000_000.0, 5_000_000.0, 10_000_000.0]
## How much larger or sooner a golden attack is.
const PERK: float = 0.05

var _usual: Array[String] = [] # keep their usual colour
var _sooner: Array[String] = []


static func rank_of(damage: float) -> Rank:
	return GOALS.filter(func(goal: float) -> bool: return damage >= goal).size() as Rank


## Damage for the next rank, 0 after the last one.
static func goal_after(damage: float) -> float:
	var rank: int = rank_of(damage)
	return GOALS[rank] if rank < GOALS.size() else 0.0


static func title(rank: Rank) -> String:
	match rank:
		Rank.BRONZE: return Say.text("Bronze")
		Rank.SILVER: return Say.text("Silber")
		Rank.GOLD: return Say.text("Gold")
	return Say.text("Kein Rang")


static func perk_title(perk: Perk) -> String:
	return Say.text("5 % größer") if perk == Perk.LARGER else Say.text("5 % schneller bereit")


func has_second_colour(key: String) -> bool:
	return not key in _usual


func perk_of(key: String) -> Perk:
	return Perk.SOONER if key in _sooner else Perk.LARGER


func switch_colour(key: String) -> void:
	_switch(_usual, key)


func switch_perk(key: String) -> void:
	_switch(_sooner, key)


func _switch(list: Array[String], key: String) -> void:
	if key in list:
		list.erase(key)
	else:
		list.append(key)


## Tells a round what the attacks of its leader have earned.
func prepare(setup: RoundSetup, damage: Dictionary[String, float]) -> void:
	for key: String in damage:
		var rank: Rank = rank_of(damage[key])
		if rank >= Rank.SILVER and has_second_colour(key):
			setup.second_colours.append(key)
		if rank == Rank.GOLD:
			setup.perks[key] = perk_of(key)


func to_table() -> Dictionary:
	return { "usual": _usual.duplicate(), "sooner": _sooner.duplicate() }


func restore(data: Dictionary) -> void:
	_usual.assign(RoundMemory.moves(SaveFile.take_list(data, "usual")))
	_sooner.assign(RoundMemory.moves(SaveFile.take_list(data, "sooner")))
