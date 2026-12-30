class_name Purse
extends RefCounted
## The coins of the player. Every round brings some, see GrowthRules.coins_of(). They never cost real money.

var coins: int = 0
## Everything that ever came in.
var earned: int = 0


func add(amount: int) -> void:
	coins += maxi(0, amount)
	earned += maxi(0, amount)


func can_pay(price: int) -> bool:
	return price >= 0 and coins >= price


## Says whether there was enough. Otherwise nothing changes.
func pay(price: int) -> bool:
	if not can_pay(price):
		return false
	coins -= price
	return true


func to_table() -> Dictionary:
	return { "coins": coins, "earned": earned }


func restore(data: Dictionary) -> void:
	coins = maxi(0, SaveFile.take_int(data, "coins"))
	earned = maxi(coins, SaveFile.take_int(data, "earned"))
